"""
Sanity-check the GIS output BEFORE scoring.
  python scripts/check_features.py road_features.csv [road_segments.gpkg]
Prints OK / WARN / FAIL lines. Nothing here changes any data.
"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import pandas as pd
from risk_engine import config as cfg
from risk_engine.normalization import score_all, _clean_str

REQUIRED = ["segment_id", "road_name", "road_type", "segment_length_m", "speed_limit_kmh", "lanes",
            "junction_density", "crossing_density", "uturn_access_density", "population_density",
            "sidewalk_status", "lighting_status", "land_use"]
fails = warns = 0
def ok(m):   print(f"  OK    {m}")
def warn(m):
    global warns; warns += 1; print(f"  WARN  {m}")
def fail(m):
    global fails; fails += 1; print(f"  FAIL  {m}")

df = pd.read_csv(sys.argv[1], dtype={"segment_id": str})
print(f"\nFile: {sys.argv[1]}  ({len(df)} rows)\n\n[1] Structure")
miss = [c for c in REQUIRED if c not in df.columns]
extra = [c for c in df.columns if c not in REQUIRED]
fail(f"missing columns: {miss}") if miss else ok("all 13 agreed columns present")
if extra: warn(f"extra columns (ignored by engine): {extra}")
if "segment_id" in df.columns:
    if df.segment_id.isna().any(): fail("empty segment_id values")
    elif df.segment_id.duplicated().any(): fail(f"duplicate segment_id: {df.segment_id[df.segment_id.duplicated()].tolist()[:5]}")
    else: ok("segment_id unique")

print("\n[2] Corridor / geometry sanity")
if "road_name" in df.columns:
    print("  road_name counts:", df.road_name.fillna("(empty)").value_counts().to_dict())
    warn("compare these names with the agreed corridors: Mostafa El Nahas / El Hegaz / Gesr El Suez")
if "segment_length_m" in df.columns:
    L = pd.to_numeric(df.segment_length_m, errors="coerce")
    print(f"  segment length m: min {L.min():.0f} | median {L.median():.0f} | max {L.max():.0f} | total {L.sum()/1000:.1f} km")
    if (L < 20).any(): warn(f"{int((L < 20).sum())} segments shorter than 20 m (density per km becomes unstable)")
    if (L > 2000).any(): warn(f"{int((L > 2000).sum())} segments longer than 2 km (probably not split at junctions)")

print("\n[3] Missing data per factor (empty = unknown, handled by engine)")
S = score_all(df)
for key, col in cfg.FACTOR_COLUMNS.items():
    pct = 100 * S[key].isna().mean()
    msg = f"{col:22s} unknown {pct:5.1f}%"
    (fail if pct == 100 else warn if pct > 40 else ok)(msg + ("  <- column empty/unusable" if pct == 100 else ""))

print("\n[4] Suspicious values")
for c in ["junction_density", "crossing_density", "uturn_access_density", "population_density", "speed_limit_kmh", "lanes"]:
    if c in df.columns:
        x = pd.to_numeric(df[c], errors="coerce")
        if x.notna().sum() == 0: continue
        z = 100 * (x == 0).sum() / x.notna().sum()
        print(f"  {c:22s} min {x.min():g} | median {x.median():g} | max {x.max():g} | zeros {z:.0f}%")
        if c in ("crossing_density", "uturn_access_density", "junction_density") and z > 50:
            warn(f"{c}: {z:.0f}% zeros. Is 0 'verified none' or 'not mapped in OSM'? If not mapped, leave empty.")
        if (x < 0).any(): fail(f"{c} has negative values")
if "speed_limit_kmh" in df.columns:
    x = pd.to_numeric(df.speed_limit_kmh, errors="coerce")
    if ((x > 0) & (x < 20)).any() or (x > 140).any(): warn("speed_limit_kmh has implausible values (<20 or >140)")
if "population_density" in df.columns:
    x = pd.to_numeric(df.population_density, errors="coerce")
    if x.notna().any() and x.max() < 500: warn("population_density max < 500: probably people per m2 or per ha, not per km2")

print("\n[5] Category values the engine does not recognise (would be treated as unknown)")
for key, mapping, link in [("road_type", cfg.ROAD_TYPE_SCORES, True), ("sidewalks", cfg.SIDEWALK_SCORES, False),
                           ("lighting", cfg.LIGHTING_SCORES, False), ("land_use", cfg.LAND_USE_SCORES, False)]:
    col = cfg.FACTOR_COLUMNS[key]
    if col not in df.columns: continue
    vals = {}
    for v in df[col]:
        k = _clean_str(v)
        if k and link and k.endswith("_link"): k = k[:-5]
        if k and k not in mapping: vals[k] = vals.get(k, 0) + 1
    warn(f"{col}: unrecognised {vals}") if vals else ok(f"{col}: all values recognised")

if len(sys.argv) > 2:
    print("\n[6] CSV <-> GeoPackage match")
    import geopandas as gpd
    g = gpd.read_file(sys.argv[2]); print("  CRS:", g.crs)
    if "segment_id" not in g.columns: fail("gpkg has no segment_id column")
    else:
        a, b = set(df.segment_id.astype(str)), set(g.segment_id.astype(str))
        fail(f"{len(a - b)} ids in CSV not in gpkg, {len(b - a)} in gpkg not in CSV") if a != b else ok("segment_id sets identical")
        if g.crs is None: fail("gpkg has no CRS")
        if (~g.geometry.is_valid).any(): warn("invalid geometries present")

print(f"\nResult: {fails} FAIL, {warns} WARN")
print("Fix FAILs first; WARNs are questions to ask GIS, not necessarily errors.")
