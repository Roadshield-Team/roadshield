"""Read GIS CSV, write/read results, join to geometry."""
from __future__ import annotations
import json
import pandas as pd

_JSON_COLS = ["dominant_factors", "factor_scores", "factor_contributions", "recommendations"]


def load_features(path) -> pd.DataFrame:
    return pd.read_csv(path, dtype={"segment_id": str})


def _serialise(results: pd.DataFrame) -> pd.DataFrame:
    out = results.copy()
    for c in _JSON_COLS:
        if c in out.columns:
            out[c] = out[c].apply(lambda v: json.dumps(v, ensure_ascii=False))
    return out


def results_to_csv(results: pd.DataFrame, path) -> None:
    """risk_results.csv: list/dict columns stored as JSON strings."""
    _serialise(results).to_csv(path, index=False, encoding="utf-8")


def load_results(path) -> pd.DataFrame:
    """Read risk_results.csv back into Python lists/dicts (for the app)."""
    df = pd.read_csv(path, dtype={"segment_id": str})
    for c in _JSON_COLS:
        if c in df.columns:
            df[c] = df[c].apply(json.loads)
    return df


def export_geojson(results: pd.DataFrame, gpkg_path, out_path, layer=None) -> None:
    """Join results to road_segments.gpkg on segment_id and write GeoJSON (EPSG:4326)."""
    import geopandas as gpd
    geo = gpd.read_file(gpkg_path, layer=layer)
    geo["segment_id"] = geo["segment_id"].astype(str)
    merged = geo.merge(_serialise(results).drop(columns=["road_name"], errors="ignore"),
                       on="segment_id", how="left", validate="one_to_one")
    merged.to_crs(4326).to_file(out_path, driver="GeoJSON")
    missing = merged["risk_score"].isna().sum()
    if missing:
        print(f"[warn] {missing} geometries have no risk result (segment_id mismatch or not rated).")
