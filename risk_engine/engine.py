"""Core scoring.  R_i = 100 * sum(w_j * s_ij over KNOWN factors) / sum(w_j over KNOWN factors)
Contribution of factor j (in score points) = 100 * w_j * s_ij / sum(known weights)  -> contributions sum to R_i.
NOTE: a factor's normalized score (severity, 0-1) is NOT the same as its contribution (points of the final score)."""
from __future__ import annotations
import numpy as np
import pandas as pd
from . import config as cfg
from .normalization import score_all
from .recommendations import build_recommendations

FACTOR_KEYS = list(cfg.WEIGHTS)


def resolve_weights(weights=None) -> pd.Series:
    w = dict(cfg.WEIGHTS if weights is None else weights)
    if set(w) != set(FACTOR_KEYS):
        raise ValueError(f"weights must have exactly these keys: {FACTOR_KEYS}")
    s = pd.Series({k: float(w[k]) for k in FACTOR_KEYS})
    if (s < 0).any() or s.sum() <= 0:
        raise ValueError("weights must be non-negative and not all zero")
    return s / s.sum()


def classify_series(score, coverage, min_coverage=None) -> np.ndarray:
    """Low / Medium / High, or 'Not rated' (no score or coverage below the minimum)."""
    min_cov = cfg.MIN_COVERAGE_TO_RATE if min_coverage is None else min_coverage
    score, cov = np.asarray(score, float), np.asarray(coverage, float)
    return np.select(
        [np.isnan(score) | (cov < min_cov), score < cfg.CLASS_MEDIUM_MIN, score < cfg.CLASS_HIGH_MIN],
        ["Not rated", "Low", "Medium"], default="High")


def coverage_level_series(coverage) -> np.ndarray:
    cov = np.asarray(coverage, float)
    return np.select([cov >= cfg.COVERAGE_GOOD_MIN, cov >= cfg.COVERAGE_MODERATE_MIN],
                     ["Good", "Moderate"], default="Limited")


def _validate(road_features: pd.DataFrame) -> pd.DataFrame:
    if not isinstance(road_features, pd.DataFrame):
        raise TypeError("road_features must be a pandas DataFrame")
    if "segment_id" not in road_features.columns:
        raise ValueError("road_features needs a 'segment_id' column")
    df = road_features.reset_index(drop=True)
    if df["segment_id"].isna().any():
        raise ValueError("segment_id contains empty values")
    if df["segment_id"].duplicated().any():
        dups = df.loc[df["segment_id"].duplicated(), "segment_id"].tolist()[:5]
        raise ValueError(f"duplicate segment_id values, e.g. {dups}")
    return df


def compute_scores(df: pd.DataFrame, weights=None) -> dict:
    """Numeric core (also used by the sensitivity analysis). df must already be validated."""
    w = resolve_weights(weights)
    S = score_all(df)
    W = w.to_numpy()
    avail = S.notna().to_numpy()
    contrib = np.nan_to_num(S.to_numpy(float), nan=0.0) * W          # fractions of 1
    avail_w = (avail * W).sum(axis=1)
    ok = avail_w > 0

    score = np.full(len(df), np.nan)
    score[ok] = 100.0 * contrib.sum(axis=1)[ok] / avail_w[ok]
    points = np.full(contrib.shape, np.nan)
    points[ok] = 100.0 * contrib[ok] / avail_w[ok, None]
    points[~avail] = np.nan

    lower = 100.0 * contrib.sum(axis=1)                               # unknown factors = 0 (best case)
    upper = lower + 100.0 * ((~avail) * W).sum(axis=1)                # unknown factors = 1 (worst case)
    return {
        "S": S,
        "points": pd.DataFrame(points, columns=FACTOR_KEYS),
        "score": pd.Series(score),
        "coverage": pd.Series(np.round(100.0 * avail_w / W.sum(), 4)),
        "lower": pd.Series(lower),
        "upper": pd.Series(upper),
    }


def _warning(level, cov, cov_level, missing_keys):
    parts = []
    if level == "Not rated":
        parts.append(f"Not rated: data coverage {cov:.0f}% is below the {cfg.MIN_COVERAGE_TO_RATE:.0f}% minimum")
    elif cov_level == "Limited":
        parts.append(f"Limited data coverage ({cov:.0f}%): interpret score with caution")
    elif cov_level == "Moderate":
        parts.append(f"Moderate data coverage ({cov:.0f}%)")
    if missing_keys:
        parts.append("Unknown, excluded from score: " + ", ".join(cfg.FACTOR_NAMES[k] for k in missing_keys))
    return "; ".join(parts) if parts else None


def calculate_risk(road_features: pd.DataFrame, weights=None) -> pd.DataFrame:
    """Main entry point (called by the Streamlit app). One row in -> one result row out.

    Returns columns: segment_id, road_name, risk_score, risk_level, risk_rank, data_coverage,
    coverage_level, score_lower_bound, score_upper_bound, dominant_factors (list),
    factor_scores (dict), factor_contributions (dict), recommendations (list), data_warning (str|None).
    """
    df = _validate(road_features)
    core = compute_scores(df, weights)
    S, P = core["S"], core["points"]

    score = core["score"].round(1)
    cov_raw = core["coverage"]
    level = classify_series(score, cov_raw)
    cov_level = coverage_level_series(cov_raw)

    rows = []
    for i in range(len(df)):
        s_row = {k: (None if np.isnan(S.iat[i, j]) else round(float(S.iat[i, j]), 3))
                 for j, k in enumerate(FACTOR_KEYS)}
        p_row = {k: (None if np.isnan(P.iat[i, j]) else round(float(P.iat[i, j]), 2))
                 for j, k in enumerate(FACTOR_KEYS)}
        missing = [k for k in FACTOR_KEYS if s_row[k] is None]
        rated = level[i] != "Not rated"

        if rated:
            strong = [(p_row[k], k) for k in FACTOR_KEYS
                      if s_row[k] is not None and s_row[k] >= cfg.DOMINANT_MIN_SCORE]
            strong.sort(reverse=True)
            dominant = [cfg.DOMINANT_LABELS[k] for _, k in strong[:cfg.DOMINANT_TOP_N]]
            recs = build_recommendations(s_row, p_row, df.iloc[i].to_dict())
        else:
            dominant, recs = [], []

        rows.append({
            "segment_id": df.at[i, "segment_id"],
            "road_name": df.at[i, "road_name"] if "road_name" in df.columns else None,
            "risk_score": score.iat[i],
            "risk_level": level[i],
            "data_coverage": round(float(cov_raw.iat[i]), 1),
            "coverage_level": cov_level[i],
            "score_lower_bound": round(float(core["lower"].iat[i]), 1),
            "score_upper_bound": round(float(core["upper"].iat[i]), 1),
            "dominant_factors": dominant,
            "factor_scores": s_row,
            "factor_contributions": p_row,
            "recommendations": recs,
            "data_warning": _warning(level[i], float(cov_raw.iat[i]), cov_level[i], missing),
        })

    out = pd.DataFrame(rows)
    rank_src = out["risk_score"].where(out["risk_level"] != "Not rated")
    out.insert(4, "risk_rank", rank_src.rank(ascending=False, method="min").astype("Int64"))
    return out
