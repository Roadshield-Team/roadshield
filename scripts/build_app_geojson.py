"""
Bridge between the risk engine and the Streamlit app.
  python scripts/build_app_geojson.py <road_features.csv> <road_segments.gpkg> [out.geojson]
Default output: data/segments_scored.geojson  (the file core/loader.py already looks for).

Runs calculate_risk() on the features, joins the result to the segment geometry by segment_id and writes
the properties the app expects (segment_id, name, road_class, risk_score, risk_class, factors, top_factors,
recommendations) plus: data_coverage, coverage_level, data_warning, score_lower, score_upper,
contributions, risk_rank.  'Not rated' segments have risk_score = null.
"""
import sys, json, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import pandas as pd
import geopandas as gpd
from shapely.geometry import mapping
from risk_engine import calculate_risk, load_features

LABELS = {"speed_limit": "Speed limit", "lanes": "Number of lanes", "road_type": "Road type",
          "junction_density": "Junction density", "crossing_infrastructure": "Pedestrian crossings",
          "uturn_access": "U-turn / access density", "population_density": "Population density",
          "sidewalks": "Sidewalks", "lighting": "Street lighting", "land_use": "Land use"}

features = load_features(sys.argv[1])
geo = gpd.read_file(sys.argv[2]).to_crs(4326)
geo["segment_id"] = geo["segment_id"].astype(str)
res = calculate_risk(features).set_index("segment_id")
road_type = features.set_index("segment_id").get("road_type")

def clean(v):
    return None if v is None or (isinstance(v, float) and pd.isna(v)) else v

feats, skipped = [], []
for _, g in geo.iterrows():
    sid = g["segment_id"]
    if sid not in res.index:
        skipped.append(sid); continue
    r = res.loc[sid]
    rated = r.risk_level != "Not rated"
    feats.append({
        "type": "Feature",
        "geometry": mapping(g.geometry),
        "properties": {
            "segment_id": sid,
            "name": clean(r.road_name) or sid,
            "road_class": clean(road_type.get(sid)) if road_type is not None else None,
            "risk_score": float(r.risk_score) if rated else None,
            "risk_class": r.risk_level,
            "risk_rank": int(r.risk_rank) if pd.notna(r.risk_rank) else None,
            "factors": {LABELS[k]: v for k, v in r.factor_scores.items() if v is not None},
            "contributions": {LABELS[k]: v for k, v in r.factor_contributions.items() if v is not None},
            "top_factors": list(r.dominant_factors),
            "recommendations": list(r.recommendations),
            "data_coverage": float(r.data_coverage),
            "coverage_level": r.coverage_level,
            "score_lower": float(r.score_lower_bound),
            "score_upper": float(r.score_upper_bound),
            "data_warning": clean(r.data_warning),
        },
    })
out = Path(sys.argv[3]) if len(sys.argv) > 3 else ROOT / "data" / "segments_scored.geojson"
out.write_text(json.dumps({"type": "FeatureCollection", "features": feats}, ensure_ascii=False), encoding="utf-8")
no_geom = sorted(set(res.index) - set(geo["segment_id"]))
print(f"wrote {out}  ({len(feats)} segments; "
      f"{sum(f['properties']['risk_class'] == 'Not rated' for f in feats)} Not rated)")
if no_geom: print(f"[warn] {len(no_geom)} scored segments have no geometry: {no_geom[:5]}")
if skipped: print(f"[warn] {len(skipped)} geometries have no features row: {skipped[:5]}")
