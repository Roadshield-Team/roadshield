from pathlib import Path
import geopandas as gpd
import pandas as pd
import rasterio
from rasterio.mask import mask
from pyproj import Geod
from shapely.geometry import mapping
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

roads = gpd.read_file(DATA / "road_segments.geojson")
features = pd.read_csv(DATA / "road_features.csv")

roads_m = roads.to_crs(epsg=32636)

geod = Geod(ellps="WGS84")
densities = {}

with rasterio.open(DATA / "egy_population_2024.tif") as src:

    print("Raster CRS:", src.crs)
    print("Raster resolution:", src.res)
    print("Raster metadata:", src.tags())

    if not src.crs.is_geographic:
        raise ValueError("Expected a geographic population raster.")

    for _, road in roads_m.iterrows():

        zone = road.geometry.buffer(100)

        zone_raster = gpd.GeoSeries(
            [zone], crs=roads_m.crs
        ).to_crs(src.crs).iloc[0]

        values, transform = mask(
            src,
            [mapping(zone_raster)],
            crop=True,
            filled=False
        )

        band = values[0]

        total_population = 0
        total_area = 0

        for r, c in np.ndindex(band.shape):

            if np.ma.is_masked(band[r, c]):
                continue

            value = float(band[r, c])

            if not np.isfinite(value) or value < 0:
                continue

            x1, y1 = transform * (c, r)
            x2, y2 = transform * (c + 1, r + 1)

            area, _ = geod.polygon_area_perimeter(
                [x1, x2, x2, x1],
                [y1, y1, y2, y2]
            )

            total_population += value
            total_area += abs(area) / 1000000

        density = (
            total_population / total_area
            if total_area > 0 else None
        )

        densities[road["segment_id"]] = density

features["population_density"] = (
    features["segment_id"].map(densities).round(2)
)

features.to_csv(DATA / "road_features.csv", index=False)

print("\nPopulation density calculated:")
print(features[[
    "segment_id",
    "population_density"
]].to_string(index=False))