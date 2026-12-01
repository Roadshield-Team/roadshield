"""Weight-sensitivity analysis. Answers: 'do the classifications/rankings survive reasonable
changes to the expert weights?'  Uses fixed seed -> reproducible."""
from __future__ import annotations
import warnings
import numpy as np
import pandas as pd
from . import config as cfg
from .engine import _validate, compute_scores, classify_series, FACTOR_KEYS


def _scores_levels(df, weights):
    res = compute_scores(df, weights)
    s = res["score"].round(1)
    return s.to_numpy(), classify_series(s, res["coverage"])


def run_sensitivity(features: pd.DataFrame, n_runs: int = 500, perturbation: float = 0.30, seed: int = 42):
    """Monte-Carlo: each run multiplies every weight by U(1-p, 1+p) (then renormalizes).
    Returns (per_segment_df, summary_dict, one_at_a_time_df)."""
    df = _validate(features)
    n = len(df)
    base_w = np.array([cfg.WEIGHTS[k] for k in FACTOR_KEYS])
    base_s, base_l = _scores_levels(df, None)
    rated = base_l != "Not rated"
    n_rated = int(rated.sum())
    if n_rated < 2:
        raise ValueError("need at least 2 rated segments for sensitivity analysis")

    rng = np.random.default_rng(seed)
    all_s, all_l = np.empty((n_runs, n)), np.empty((n_runs, n), dtype=object)
    for r in range(n_runs):
        w = dict(zip(FACTOR_KEYS, base_w * rng.uniform(1 - perturbation, 1 + perturbation, len(FACTOR_KEYS))))
        all_s[r], all_l[r] = _scores_levels(df, w)

    base_rank = pd.Series(base_s)[rated].rank(ascending=False, method="min")
    k = max(1, int(round(0.2 * n_rated)))
    top_base = set(base_rank.nsmallest(k).index)
    spearman, overlap = [], []
    run_ranks = np.full((n_runs, n), np.nan)
    for r in range(n_runs):
        rk = pd.Series(all_s[r])[rated].rank(ascending=False, method="min")
        run_ranks[r, rated] = rk.to_numpy()
        spearman.append(float(np.corrcoef(base_rank.to_numpy(), rk.to_numpy())[0, 1]))
        overlap.append(len(top_base & set(rk.nsmallest(k).index)) / k)

    warnings.filterwarnings("ignore", category=RuntimeWarning)   # unrated segments are all-NaN columns
    per_seg = pd.DataFrame({
        "segment_id": df["segment_id"],
        "base_score": base_s,
        "base_level": base_l,
        "level_stability_pct": np.round(100 * (all_l == base_l[None, :]).mean(axis=0), 1),
        "score_p5": np.round(np.nanpercentile(all_s, 5, axis=0), 1),
        "score_p95": np.round(np.nanpercentile(all_s, 95, axis=0), 1),
        "rank_mean": np.round(np.nanmean(run_ranks, axis=0), 1),
        "rank_std": np.round(np.nanstd(run_ranks, axis=0), 2),
    })
    per_seg.loc[~rated, ["level_stability_pct", "score_p5", "score_p95", "rank_mean", "rank_std"]] = np.nan

    summary = {
        "n_runs": n_runs, "weight_perturbation": f"+/-{int(perturbation * 100)}%", "n_rated_segments": n_rated,
        "mean_spearman_rank_corr": round(float(np.mean(spearman)), 3),
        "min_spearman_rank_corr": round(float(np.min(spearman)), 3),
        f"mean_top{k}_overlap": round(float(np.mean(overlap)), 3),
        "mean_level_stability_pct": round(float(per_seg.loc[rated, "level_stability_pct"].mean()), 1),
    }

    oat = []
    for j, key in enumerate(FACTOR_KEYS):
        for label, mult in [("-50%", 0.5), ("+50%", 1.5)]:
            w = base_w.copy(); w[j] *= mult
            s, l = _scores_levels(df, dict(zip(FACTOR_KEYS, w)))
            oat.append({"factor": key, "weight_change": label,
                        "mean_abs_score_change": round(float(np.nanmean(np.abs(s - base_s)[rated])), 2),
                        "segments_changing_level": int(((l != base_l) & rated).sum())})
    return per_seg, summary, pd.DataFrame(oat)
