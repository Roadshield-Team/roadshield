
from pathlib import Path
import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

roads = gpd.read_file(DATA / "mostafa nahas roads.gpkg")
highways = gpd.read_file(DATA / "highways.gpkg")
population = gpd.read_file(DATA / "population.gpkg")

features = pd.DataFrame({
    "segment_id": roads["segment_id"],
    "road_name": roads["name:en"],
    "road_type": roads["highway"],
    "segment_length_m": roads["length_m"],
    "speed_limit_kmh": pd.to_numeric(
        roads["maxspeed"], errors="coerce"
    ),
    "lanes": pd.to_numeric(
        roads["lanes"], errors="coerce"
    ),
    "junction_density": None,
    "crossing_density": None,
    "uturn_access_density": None,
    "population_density": None,
    "sidewalk_status": roads["sidewalk"],
    "lighting_status": roads["lit"],
    "land_use": None
})


road_types = [
    "primary", "secondary", "tertiary",
    "residential", "unclassified",
    "primary_link", "secondary_link",
    "tertiary_link", "trunk", "trunk_link",
    "service"
]

network = highways[highways["highway"].isin(road_types)]

junction_counts = []
junction_densities = []

for _, road in roads.iterrows():
    road_vertices = set(road.geometry.coords)
    junctions = set()

    nearby = network[network.intersects(road.geometry)]

    for _, other in nearby.iterrows():
        if other["osm_id"] == road["osm_id"]:
            continue

        if (
            pd.notna(road["name:en"])
            and other["name:en"] == road["name:en"]
        ):
            continue

        other_vertices = set(other.geometry.coords)
        junctions.update(road_vertices & other_vertices)

    count = len(junctions)
    length_km = road["length_m"] / 1000

    junction_counts.append(count)
    junction_densities.append(
        count / length_km if length_km > 0 else None
    )

features["junction_count"] = junction_counts
features["junction_density"] = junction_densities

additional = gpd.read_file(DATA / "osm_additional.geojson")

roads_m = roads.to_crs(epsg=32636)
additional_m = additional.to_crs(epsg=32636)

land = additional_m[
    additional_m["landuse"].notna()
    & additional_m.geometry.geom_type.isin(
        ["Polygon", "MultiPolygon"]
    )
].copy()

land_mapping = {
    "residential": "residential",
    "commercial": "commercial",
    "retail": "retail",
    "industrial": "industrial",
    "meadow": "open_space",
    "village_green": "open_space",
    "grass": "open_space",
    "education": "education"
}

land_results = []
land_coverage = []
mapped_crossings = []

crossings = additional_m[
    additional_m["highway"] == "crossing"
]

for _, road in roads_m.iterrows():
    zone = road.geometry.buffer(100)

    nearby_land = land[land.intersects(zone)].copy()

    nearby_land["area"] = (
        nearby_land.geometry.intersection(zone).area
    )

    areas = nearby_land.groupby("landuse")["area"].sum()

    coverage = (
        nearby_land.geometry.intersection(zone)
        .union_all().area / zone.area
    )

    land_coverage.append(round(coverage * 100, 2))

    if areas.empty or coverage < 0.5:
        land_results.append(None)
    else:
        dominant = areas.idxmax()
        land_results.append(land_mapping.get(dominant))

    count = crossings[
        crossings.distance(road.geometry) <= 30
    ].shape[0]

    mapped_crossings.append(count)

features["land_use"] = land_results
features["land_use_mapping_coverage"] = land_coverage
features["mapped_crossings"] = mapped_crossings

samples = population.groupby("segment_id")["SAMPLE_1"].mean()

features["population_sample_raw"] = features["segment_id"].map(samples)

from pyproj import Geod

geod = Geod(ellps="WGS84")
half = 1 / 2400
densities = {}

for _, point in population.to_crs(epsg=4326).iterrows():
    lon = point.geometry.x
    lat = point.geometry.y

    area, _ = geod.polygon_area_perimeter(
        [lon-half, lon+half, lon+half, lon-half],
        [lat-half, lat-half, lat+half, lat+half]
    )

    area_km2 = abs(area) / 1000000

    densities[point["segment_id"]] = (
        point["SAMPLE_1"] / area_km2
    )

features["population_density"] = (
    features["segment_id"].map(densities).round(2)
)

expanded = gpd.read_file(DATA / "osm_expanded.geojson")
expanded_m = expanded.to_crs(epsg=32636)

activity = []

for _, road in roads_m.iterrows():
    zone = road.geometry.buffer(100)

    nearby = expanded_m[
        expanded_m.intersects(zone)
    ].copy()

    buildings = nearby[nearby["building"].notna()]
    shops = nearby[nearby["shop"].notna()]
    schools = nearby[nearby["amenity"] == "school"]

    healthcare = nearby[
        nearby["amenity"].isin([
            "hospital", "clinic", "doctors", "dentist"
        ])
        | nearby["healthcare"].notna()
    ]

    amenities = nearby[nearby["amenity"].notna()]
    offices = nearby[nearby["office"].notna()]

    area = buildings.geometry.intersection(
        zone
    ).union_all().area

    activity.append({
        "segment_id": road["segment_id"],
        "nearby_buildings": len(buildings),
        "nearby_shops": len(shops),
        "nearby_schools": len(schools),
        "nearby_healthcare": len(healthcare),
        "nearby_amenities": len(amenities),
        "nearby_offices": len(offices),
        "building_coverage_pct": round(
            area / zone.area * 100, 2
        )
    })

features = features.merge(
    pd.DataFrame(activity),
    on="segment_id",
    how="left"
)

incidents = pd.read_excel(
    DATA / "Incident Reports_All (1).xlsx",
    sheet_name="Crashes & Near miss"
)

incidents = incidents.dropna(subset=["ID#", "Location"])
incidents = incidents.drop_duplicates(subset=["ID#"])

coords = incidents["Location"].astype(str).str.extract(
    r"^\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*$"
)

incidents["latitude"] = pd.to_numeric(
    coords[0], errors="coerce"
)

incidents["longitude"] = pd.to_numeric(
    coords[1], errors="coerce"
)

incidents = incidents.dropna(
    subset=["latitude", "longitude"]
)

incidents = incidents[
    incidents["latitude"].between(-90, 90)
    & incidents["longitude"].between(-180, 180)
].copy()

incidents["Type"] = (
    incidents["Type"].astype(str).str.strip().str.lower()
)

incidents["Type"] = incidents["Type"].replace(
    {"nearmiss": "near miss"}
)

incident_points = gpd.GeoDataFrame(
    incidents[["ID#", "Type"]].copy(),
    geometry=gpd.points_from_xy(
        incidents["longitude"],
        incidents["latitude"]
    ),
    crs="EPSG:4326"
).to_crs(epsg=32636)

matched = gpd.sjoin_nearest(
    incident_points,
    roads_m[["segment_id", "geometry"]],
    how="inner",
    max_distance=50,
    distance_col="distance_m"
)

matched = matched.sort_values(
    ["distance_m", "segment_id"]
).drop_duplicates(subset=["ID#"])

crashes = matched[
    matched["Type"] == "crash"
].groupby("segment_id").size()

near_misses = matched[
    matched["Type"] == "near miss"
].groupby("segment_id").size()

features["historical_crashes"] = (
    features["segment_id"].map(crashes).fillna(0).astype(int)
)

features["historical_near_misses"] = (
    features["segment_id"].map(near_misses).fillna(0).astype(int)
)

features["historical_incidents"] = (
    features["historical_crashes"]
    + features["historical_near_misses"]
)

print("\nHistorical incident analysis:")
print(features[[
    "segment_id",
    "historical_crashes",
    "historical_near_misses",
    "historical_incidents"
]].to_string(index=False))

print("\nTotal matched records:", len(matched))



features.to_csv(DATA / "road_features.csv", index=False)

roads.to_crs(epsg=4326).to_file(
    DATA / "road_segments.geojson",
    driver="GeoJSON"
)

print("Real road features created successfully.")
print(features.to_string(index=False))
print("\nTotal segments:", len(features))
print("Road network features:", len(highways))
print("\nAvailable values per column:")
print(features.notna().sum())
