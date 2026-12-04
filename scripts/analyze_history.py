from pathlib import Path
import pandas as pd
import geopandas as gpd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

incidents = pd.read_excel(
    DATA / "Incident Reports_All (1).xlsx",
    sheet_name="Crashes & Near miss",
    skiprows=2,
    header=None
)

incidents.columns = [
    "incident_id", "date", "location", "type",
    "old", "bikes", "vehicles", "pedestrians",
    "reporter", "reporter_type", "collision",
    "injuries", "fatalities", "raw_description",
    "description", "speeding", "pedestrian_crossing",
    "driver_behaviour", "geometric_design",
    "control_device", "weather", "pavement",
    "infrastructure", "vehicle_issue"
]

incidents = incidents.dropna(
    subset=["incident_id", "location"]
).drop_duplicates("incident_id")

coords = incidents["location"].astype(str).str.extract(
    r"^\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*$"
)

incidents["latitude"] = pd.to_numeric(
    coords[0], errors="coerce"
)

incidents["longitude"] = pd.to_numeric(
    coords[1], errors="coerce"
)

incidents = incidents[
    incidents["latitude"].between(-90, 90)
    & incidents["longitude"].between(-180, 180)
].copy()

incidents["type"] = (
    incidents["type"].astype(str).str.strip().str.lower()
    .replace({"nearmiss": "near miss"})
)

incidents = incidents[
    incidents["type"].isin(["crash", "near miss"])
].copy()

factors = [
    "speeding",
    "pedestrian_crossing",
    "driver_behaviour",
    "geometric_design",
    "control_device",
    "weather",
    "pavement",
    "infrastructure",
    "vehicle_issue"
]

for col in factors:
    incidents[col] = pd.to_numeric(
        incidents[col], errors="coerce"
    )
    incidents[col] = incidents[col].where(
        incidents[col].isin([0, 1])
    )

for col in [
    "injuries", "fatalities",
    "bikes", "vehicles", "pedestrians"
]:
    incidents[col] = pd.to_numeric(
        incidents[col], errors="coerce"
    )
    incidents[col] = incidents[col].where(
        incidents[col] >= 0
    )

incidents["date"] = pd.to_datetime(
    incidents["date"], errors="coerce"
)

incidents["date"] = incidents["date"].where(
    incidents["date"].dt.year.between(2000, 2026)
)

roads = gpd.read_file(
    DATA / "road_segments.geojson"
).to_crs(epsg=32636)

points = gpd.GeoDataFrame(
    incidents,
    geometry=gpd.points_from_xy(
        incidents["longitude"],
        incidents["latitude"]
    ),
    crs="EPSG:4326"
).to_crs(epsg=32636)

matched = gpd.sjoin_nearest(
    points,
    roads[["segment_id", "geometry"]],
    how="inner",
    max_distance=50,
    distance_col="distance_m"
)

matched = matched.sort_values(
    ["distance_m", "segment_id"]
).drop_duplicates("incident_id")

actions = {
    "speeding": "Review speed limits and speed management.",
    "pedestrian_crossing": "Inspect pedestrian crossing provision.",
    "driver_behaviour": "Review traffic enforcement and signage.",
    "geometric_design": "Conduct a road geometry safety audit.",
    "control_device": "Inspect signals and traffic control devices.",
    "weather": "Review drainage and wet-weather safety.",
    "pavement": "Inspect pavement condition.",
    "infrastructure": "Conduct an infrastructure safety inspection.",
    "vehicle_issue": "Review vehicle safety and enforcement needs."
}

summary = []
factor_rows = []

for segment_id in roads["segment_id"]:

    group = matched[
        matched["segment_id"] == segment_id
    ]

    crashes = group[group["type"] == "crash"]

    row = {
        "segment_id": segment_id,
        "reported_incidents": len(group),
        "reported_crashes": len(crashes),
        "reported_near_misses": (
            group["type"] == "near miss"
        ).sum(),
        "reported_injuries": crashes["injuries"].sum(
            min_count=1
        ),
        "reported_fatalities": crashes["fatalities"].sum(
            min_count=1
        ),
        "injury_records_available": crashes["injuries"].count(),
        "fatality_records_available": crashes["fatalities"].count(),
        "pedestrian_involved_reports": (
            group["pedestrians"] > 0
        ).sum(),
        "bicycle_involved_reports": (
            group["bikes"] > 0
        ).sum()
    }

    counts = {}

    for factor in factors:

        count = int((group[factor] == 1).sum())
        counts[factor] = count

        factor_rows.append({
            "segment_id": segment_id,
            "factor": factor,
            "reported_count": count,
            "records_available": group[factor].count()
        })

    ranked = sorted(
        counts,
        key=counts.get,
        reverse=True
    )

    dominant = [
        factor for factor in ranked
        if counts[factor] > 0
    ][:3]

    row["dominant_reported_factors"] = "; ".join(
        factor.replace("_", " ")
        for factor in dominant
    )

    row["historical_recommendations"] = " | ".join(
        actions[factor] for factor in dominant
    )

    summary.append(row)

summary = pd.DataFrame(summary)

summary.to_csv(
    DATA / "historical_summary.csv",
    index=False
)

pd.DataFrame(factor_rows).to_csv(
    DATA / "historical_factors.csv",
    index=False
)

dated = matched.dropna(subset=["date"]).copy()

dated["year"] = dated["date"].dt.year
dated["month"] = dated["date"].dt.month
dated["weekday"] = dated["date"].dt.day_name()

dated.groupby(
    ["segment_id", "year", "month", "type"]
).size().reset_index(
    name="count"
).to_csv(
    DATA / "historical_temporal.csv",
    index=False
)

matched.dropna(subset=["collision"]).groupby(
    ["segment_id", "collision"]
).size().reset_index(
    name="count"
).to_csv(
    DATA / "historical_collisions.csv",
    index=False
)

print("\nHistorical analysis completed.")
print("Total matched incidents:", len(matched))
print("Records with valid dates:", len(dated))

print(summary[[
    "segment_id",
    "reported_incidents",
    "reported_injuries",
    "reported_fatalities",
    "dominant_reported_factors"
]].to_string(index=False))

print("\nHistorical contributing factors:")

print(
    matched[factors].sum(min_count=1)
    .sort_values(ascending=False)
)