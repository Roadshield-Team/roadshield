"""Turn raw GIS columns into normalized factor scores in [0, 1] (higher = more concern).
Missing / unknown / invalid values become NaN - NEVER 0."""
from __future__ import annotations
import warnings
import numpy as np
import pandas as pd
from . import config as cfg

_NULL_STRINGS = {"", "nan", "unknown", "na", "n/a", "null", "?"}


def _clean_str(v):
    if v is None or v is pd.NA:
        return None
    if isinstance(v, float) and np.isnan(v):
        return None
    s = str(v).strip().lower().replace("-", "_").replace(" ", "_")
    return None if s in _NULL_STRINGS else s


def _numeric(series: pd.Series) -> pd.Series:
    x = pd.to_numeric(series, errors="coerce").astype(float)
    return x.where(np.isfinite(x))


def score_categorical(series: pd.Series, mapping: dict, strip_link: bool = False):
    """Return (scores, set_of_unrecognised_values). Blank/unknown -> NaN."""
    out, unrecognised = [], set()
    for v in series:
        k = _clean_str(v)
        if k is None:
            out.append(np.nan)
            continue
        if strip_link and k.endswith("_link"):
            k = k[:-5]
        if k in mapping:
            out.append(mapping[k])
        else:
            out.append(np.nan)
            unrecognised.add(k)
    return pd.Series(out, index=series.index, dtype=float), unrecognised


def score_speed(series: pd.Series) -> pd.Series:
    x = _numeric(series).where(lambda s: s > 0)           # 0 or negative speed = invalid
    vals = np.interp(x.to_numpy(), cfg.SPEED_ANCHORS_KMH, cfg.SPEED_ANCHORS_SCORE)
    return pd.Series(vals, index=series.index, dtype=float)


def score_linear(series: pd.Series, lo: float, hi: float, strictly_positive: bool = False) -> pd.Series:
    x = _numeric(series)
    x = x.where(x > 0) if strictly_positive else x.where(x >= 0)
    return ((x - lo) / (hi - lo)).clip(0.0, 1.0)


def score_crossings(series: pd.Series) -> pd.Series:
    """Provision factor: few crossings per km -> high score."""
    x = _numeric(series)
    x = x.where(x >= 0)
    return 1.0 - (x / cfg.CROSSING_ADEQUATE_PER_KM).clip(0.0, 1.0)


def score_all(df: pd.DataFrame) -> pd.DataFrame:
    """Normalized score per factor (columns = cfg.WEIGHTS keys, same index as df)."""
    idx = df.index

    def col(key):
        name = cfg.FACTOR_COLUMNS[key]
        return df[name] if name in df.columns else pd.Series(np.nan, index=idx, dtype=object)

    S = pd.DataFrame(index=idx, columns=list(cfg.WEIGHTS), dtype=float)
    S["speed_limit"] = score_speed(col("speed_limit"))
    S["lanes"] = score_linear(col("lanes"), *cfg.LINEAR_BOUNDS["lanes"], strictly_positive=True)
    S["junction_density"] = score_linear(col("junction_density"), *cfg.LINEAR_BOUNDS["junction_density"])
    S["crossing_infrastructure"] = score_crossings(col("crossing_infrastructure"))
    S["uturn_access"] = score_linear(col("uturn_access"), *cfg.LINEAR_BOUNDS["uturn_access"])
    S["population_density"] = score_linear(col("population_density"), *cfg.LINEAR_BOUNDS["population_density"])
    
    if "segment_length_m" in df.columns:        # per-km densities are meaningless on very short segments
        short = pd.to_numeric(df["segment_length_m"], errors="coerce") < cfg.MIN_LENGTH_FOR_DENSITY_M
        S.loc[short, ["junction_density", "crossing_infrastructure", "uturn_access"]] = np.nan
        
    unrec = {}
    for key, mapping, link in [("road_type", cfg.ROAD_TYPE_SCORES, True),
                               ("sidewalks", cfg.SIDEWALK_SCORES, False),
                               ("lighting", cfg.LIGHTING_SCORES, False),
                               ("land_use", cfg.LAND_USE_SCORES, False)]:
        S[key], bad = score_categorical(col(key), mapping, strip_link=link)
        if bad:
            unrec[cfg.FACTOR_COLUMNS[key]] = sorted(bad)
    if unrec:
        warnings.warn(f"Unrecognised category values treated as UNKNOWN (add to config if valid): {unrec}")
    return S


def suggest_bounds(df: pd.DataFrame, lower_q: float = 5, upper_q: float = 95) -> pd.DataFrame:
    """Run on the REAL pooled GIS CSV (all corridors together) to sanity-check / set LINEAR_BOUNDS."""
    cols = ["lanes", "junction_density", "crossing_density", "uturn_access_density", "population_density"]
    rows = []
    for c in cols:
        if c in df.columns:
            x = pd.to_numeric(df[c], errors="coerce").dropna()
            if len(x):
                rows.append({"column": c, "n_valid": len(x), "min": x.min(),
                             f"p{lower_q:g}": np.percentile(x, lower_q), "median": x.median(),
                             f"p{upper_q:g}": np.percentile(x, upper_q), "max": x.max()})
    return pd.DataFrame(rows)
