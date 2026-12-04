"""
python scripts/run_demo.py                          # uses data/mock_road_features.csv
python scripts/run_demo.py path/to/road_features.csv   # real GIS file (from Dec 1)
Writes outputs/risk_results.csv + sensitivity tables. Add a .gpkg path as 2nd arg to also get GeoJSON.
"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import pandas as pd
from risk_engine import calculate_risk, load_features, results_to_csv, export_geojson
from risk_engine.mock_data import make_mock_features
from risk_engine.normalization import suggest_bounds
from risk_engine.sensitivity import run_sensitivity

pd.set_option("display.width", 200); pd.set_option("display.max_columns", 30); pd.set_option("display.max_colwidth", 60)
out_dir = ROOT / "outputs"; out_dir.mkdir(exist_ok=True)

if len(sys.argv) > 1:
    features = load_features(sys.argv[1]); print(f"Loaded {len(features)} segments from {sys.argv[1]}")
else:
    csv = ROOT / "data" / "mock_road_features.csv"
    if not csv.exists():
        make_mock_features().to_csv(csv, index=False)
    features = load_features(csv); print(f"Loaded {len(features)} MOCK segments (not real data)")

print("\nDistribution of continuous inputs (use to sanity-check LINEAR_BOUNDS in config.py):")
print(suggest_bounds(features).round(1).to_string(index=False))

results = calculate_risk(features)
results_to_csv(results, out_dir / "risk_results.csv")
print("\nLevel counts:\n", results["risk_level"].value_counts().to_string())
print("\nTop 10 by risk score:")
print(results.sort_values("risk_rank")[["segment_id", "risk_score", "risk_level", "data_coverage",
                                         "dominant_factors"]].head(10).to_string(index=False))
print("\nExample explanation for rank-1 segment:")
top = results.sort_values("risk_rank").iloc[0]
print(" segment:", top.segment_id, "| score:", top.risk_score, "| coverage:", top.data_coverage, "%")
print(" contributions (points):", {k: v for k, v in top.factor_contributions.items() if v is not None})
print(" recommendations:", top.recommendations)
print(" warning:", top.data_warning)

if (results["risk_level"] != "Not rated").sum() >= 2:
    per_seg, summary, oat = run_sensitivity(features)
    per_seg.to_csv(out_dir / "sensitivity_per_segment.csv", index=False)
    oat.to_csv(out_dir / "sensitivity_one_at_a_time.csv", index=False)
    print("\nSensitivity summary (weights perturbed):", summary)
else:
    print("\n[skipped] sensitivity analysis needs at least 2 rated segments. "
          "Too many segments are 'Not rated' (not enough known factors) - fill in more data first.")

if len(sys.argv) > 2:
    export_geojson(results, sys.argv[2], out_dir / "risk_results.geojson")
    print("wrote outputs/risk_results.geojson")
print(f"\nWrote results to {out_dir}")
