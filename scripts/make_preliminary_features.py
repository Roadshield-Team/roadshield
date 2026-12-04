"""
PRELIMINARY road_features.csv from the GIS member's current files (pipeline test only, NOT final).
  python scripts/make_preliminary_features.py data/mostafa_nahas_roads.gpkg data/population.gpkg
Only fills what the files really contain; everything else stays EMPTY (= unknown).
ASSUMPTION (confirm with GIS): SAMPLE_1 = WorldPop people per 100 m cell -> x100 = people/km2.
"""
import sys, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
roads = gpd.read_file(sys.argv[1])
pop = gpd.read_file(sys.argv[2])[["segment_id", "SAMPLE_1"]]
df = roads.merge(pop, on="segment_id", how="left")

# Segments deliberately left out. MEN_001 = Abou Gaafar Al Nahas St (residential side street): a different
# street that OSM name-matching pulled in, NOT part of the Mostafa El Nahas corridor. Keep this list documented.
EXCLUDE = {"MEN_001"}
df = df[~df["segment_id"].isin(EXCLUDE)].copy()
print("excluded (not on corridor):", sorted(EXCLUDE))
cols = ["segment_id", "road_name", "road_type", "segment_length_m", "speed_limit_kmh", "lanes",
        "junction_density", "crossing_density", "uturn_access_density", "population_density",
        "sidewalk_status", "lighting_status", "land_use"]
out = pd.DataFrame({
    "segment_id": df["segment_id"],
    "road_name": df["name:en"].fillna(df["name"]),
    "road_type": df["highway"],
    "segment_length_m": df["length_m"].round(1),
    "population_density": (df["SAMPLE_1"] * 100).round(0),
})
out = out.reindex(columns=cols)

# optional: hand-collected values (Street View etc.) from data/manual_observations.csv.
# Blank cells there stay UNKNOWN; filled cells override.
manual = ROOT / "data" / "manual_observations.csv"
if manual.exists():
    for enc in ("utf-8-sig", "cp1252"):          # Excel on Windows often saves CSV as cp1252, not UTF-8
        try:
            m = pd.read_csv(manual, dtype={"segment_id": str}, encoding=enc).set_index("segment_id")
            break
        except UnicodeDecodeError:
            continue
    out = out.set_index("segment_id")
    for c in ["lanes", "speed_limit_kmh", "sidewalk_status", "lighting_status", "land_use"]:
        if c in m.columns:
            out[c] = m[c].reindex(out.index).combine_first(out[c])
    out = out.reset_index().reindex(columns=cols)
    print("merged manual observations from", manual)
dest = ROOT / "data" / "road_features_preliminary.csv"
out.to_csv(dest, index=False)
print(out.to_string(index=False)); print(f"\nwrote {dest}")