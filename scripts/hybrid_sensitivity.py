
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import risk_engine.hybrid as hybrid

roads = pd.read_csv(ROOT / "data" / "road_features.csv")
history = pd.read_csv(ROOT / "data" / "historical_summary.csv")

features = roads.merge(
    history,
    on="segment_id",
    validate="one_to_one"
)

scenarios = [
    ("Baseline", 0.60, 0.40),
    ("Equal weighting", 0.50, 0.50),
    ("Geospatial emphasis", 0.70, 0.30),
    ("Historical emphasis", 0.40, 0.60)
]

all_results = []

for name, geo_weight, history_weight in scenarios:

    hybrid.GEOSPATIAL_WEIGHT = geo_weight
    hybrid.HISTORICAL_WEIGHT = history_weight

    results = hybrid.calculate_hybrid_risk(features)

    results["scenario"] = name
    results["geospatial_weight"] = geo_weight
    results["historical_weight"] = history_weight

    all_results.append(results)

    print(f"\n{name}")
    print(f"Geospatial: {geo_weight:.0%}")
    print(f"Historical: {history_weight:.0%}")

    print(results[[
        "segment_id",
        "hybrid_score",
        "hybrid_class",
        "hybrid_rank",
        "hybrid_coverage"
    ]].sort_values("hybrid_rank").to_string(index=False))

combined = pd.concat(all_results, ignore_index=True)

summary = combined.groupby("segment_id").agg(
    minimum_score=("hybrid_score", "min"),
    maximum_score=("hybrid_score", "max"),
    best_rank=("hybrid_rank", "min"),
    worst_rank=("hybrid_rank", "max"),
    classification_count=("hybrid_class", "nunique")
).reset_index()

summary["score_variation"] = (
    summary["maximum_score"] - summary["minimum_score"]
).round(2)

summary["classification_stable"] = (
    summary["classification_count"] == 1
)

outputs = ROOT / "outputs"
outputs.mkdir(exist_ok=True)

combined.to_csv(
    outputs / "hybrid_sensitivity_scenarios.csv",
    index=False
)

summary.to_csv(
    outputs / "hybrid_sensitivity_summary.csv",
    index=False
)

print("\nSensitivity analysis summary:")
print(summary.to_string(index=False))

print("\nSensitivity analysis completed successfully.")
