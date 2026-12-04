
import sys
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from risk_engine import calculate_risk
from risk_engine.hybrid import calculate_hybrid_risk

DATA = ROOT / "data"

features = pd.read_csv(DATA / "road_features.csv")
history = pd.read_csv(DATA / "historical_summary.csv")

features = features.merge(
    history,
    on="segment_id",
    how="left",
    validate="one_to_one",
    indicator=True
)

if not features["_merge"].eq("both").all():
    raise ValueError("Missing historical summary for a road segment.")

features = features.drop(columns="_merge")

features["length_km"] = features["segment_length_m"] / 1000

features["incidents_per_km"] = (
    features["historical_incidents"]
    / features["length_km"].where(features["length_km"] >= 0.1)
).round(2)

features["crashes_per_km"] = (
    features["historical_crashes"]
    / features["length_km"].where(features["length_km"] >= 0.1)
).round(2)

features["incident_count_rank"] = (
    features["historical_incidents"]
    .rank(method="min", ascending=False)
    .astype(int)
)


def inspection_priorities(row):
    actions = []

    if row["reported_fatalities"] > 0:
        actions.append(
            "Prioritize a detailed safety investigation of reported fatal incidents."
        )

    if row["reported_injuries"] > 0:
        actions.append(
            "Review injury-related collision patterns and severity."
        )

    if pd.notna(row["historical_recommendations"]):
        historical_actions = str(
            row["historical_recommendations"]
        ).split("|")

        for action in historical_actions:
            action = action.strip()

            if action:
                actions.append(action)

    if row["historical_crashes"] > 0:
        actions.append(
            "Review reported crash locations and collision patterns."
        )

    if row["historical_near_misses"] > 0:
        actions.append(
            "Investigate potential traffic conflict points."
        )

    if row["nearby_schools"] > 0:
        actions.append(
            "Assess school-zone pedestrian safety and crossing provision."
        )

    if row["nearby_healthcare"] > 0:
        actions.append(
            "Review pedestrian access near healthcare facilities."
        )

    if row["nearby_shops"] > 0:
        actions.append(
            "Assess roadside parking, pedestrian activity and vehicle access."
        )

    if row["junction_count"] > 0:
        actions.append(
            "Inspect junction visibility and traffic management."
        )

    if pd.isna(row["lighting_status"]):
        actions.append(
            "Conduct a street-lighting assessment."
        )

    if pd.isna(row["sidewalk_status"]):
        actions.append(
            "Survey sidewalk availability and continuity."
        )

    if pd.isna(row["speed_limit_kmh"]):
        actions.append(
            "Verify posted speed limits and operating speeds."
        )

    return list(dict.fromkeys(actions))


features["inspection_priorities"] = features.apply(
    inspection_priorities, axis=1
)

results = calculate_risk(features)

hybrid = calculate_hybrid_risk(features)

results["geospatial_score"] = results["risk_score"]
results["geospatial_class"] = results["risk_level"]
results["geospatial_coverage"] = results["data_coverage"]
results["geospatial_rank"] = results["risk_rank"]

results["geospatial_coverage_level"] = results["coverage_level"]
results["geospatial_data_warning"] = results["data_warning"]
results["geospatial_score_lower_bound"] = results["score_lower_bound"]
results["geospatial_score_upper_bound"] = results["score_upper_bound"]

hybrid_columns = [
    "hybrid_score",
    "hybrid_class",
    "hybrid_coverage",
    "hybrid_rank",
    "historical_score",
    "historical_coverage",
    "frequency_score",
    "severity_score",
    "severity_coverage"
]

results = results.merge(
    hybrid[["segment_id"] + hybrid_columns],
    on="segment_id",
    how="left",
    validate="one_to_one"
)

results["risk_score"] = results["hybrid_score"]
results["risk_level"] = results["hybrid_class"]
results["data_coverage"] = results["hybrid_coverage"]
results["risk_rank"] = results["hybrid_rank"]


def coverage_level(value):
    if value >= 80:
        return "Good"

    if value >= 60:
        return "Moderate"

    return "Limited"


results["coverage_level"] = results["hybrid_coverage"].apply(
    coverage_level
)

results["data_warning"] = results["hybrid_coverage"].apply(
    lambda value: (
        f"Hybrid input coverage: {value:.2f}%. "
        "Assessment based on available evidence. "
        "Missing infrastructure and severity records "
        "require further investigation."
    )
)

results["score_lower_bound"] = (
    results["hybrid_score"]
    * results["hybrid_coverage"] / 100
).round(2)

results["score_upper_bound"] = (
    results["score_lower_bound"]
    + 100
    - results["hybrid_coverage"]
).clip(upper=100).round(2)

results["model_type"] = "Hybrid road safety assessment"

with open(DATA / "road_segments.geojson", encoding="utf-8") as f:
    geojson = json.load(f)

records = features.merge(
    results,
    on="segment_id",
    suffixes=("", "_result"),
    validate="one_to_one"
)

lookup = {
    row["segment_id"]: row
    for row in json.loads(records.to_json(orient="records"))
}

kept = []
for feature in geojson["features"]:
    segment_id = feature["properties"]["segment_id"]
    if segment_id not in lookup:          # excluded segment (e.g. MEN_001): no geometry in the app
        continue
    row = lookup[segment_id]

    feature["properties"].update(row)
    feature["properties"]["name"] = row["road_name"]
    feature["properties"]["risk_class"] = row["risk_level"]
    feature["properties"]["factors"] = row["factor_scores"]
    kept.append(feature)

geojson["features"] = kept

with open(
    DATA / "segments_scored.geojson",
    "w",
    encoding="utf-8"
) as f:
    json.dump(
        geojson,
        f,
        indent=2,
        ensure_ascii=False,
        allow_nan=False
    )

OUTPUTS = ROOT / "outputs"
OUTPUTS.mkdir(exist_ok=True)

records.to_csv(
    OUTPUTS / "hybrid_assessment_results.csv",
    index=False
)

print("Hybrid dashboard data created successfully.")
print("Total segments:", len(geojson["features"]))

print("\nHybrid road safety assessment results:")

print(records[[
    "segment_id",
    "risk_score",
    "risk_level",
    "geospatial_coverage",
    "hybrid_coverage",
    "historical_incidents",
    "reported_injuries",
    "reported_fatalities",
    "risk_rank"
]].to_string(index=False))

print("\nRisk classification summary:")
print(results["risk_level"].value_counts().to_string())

print("\nAverage geospatial coverage:")
print(round(results["geospatial_coverage"].mean(), 2))

print("\nAverage hybrid coverage:")
print(round(results["hybrid_coverage"].mean(), 2))

print("\nAssessment files saved:")
print(DATA / "segments_scored.geojson")
print(OUTPUTS / "hybrid_assessment_results.csv")
