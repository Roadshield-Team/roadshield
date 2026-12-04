"""
Match historical crash/near-miss reports to road segments (VALIDATION ONLY - never used to train/score).
  python scripts/match_crashes.py <Incident_Reports_All.xlsx> <road_segments.gpkg> [risk_results.csv] [max_dist_m]
Example:
  python scripts/match_crashes.py data/Incident_Reports_All.xlsx data/mostafa_nahas_roads.gpkg outputs/risk_results.csv 50
Writes:  outputs/crash_counts_by_segment.csv   (safe to share: aggregated)
         outputs/crashes_matched_points.csv    (point-level, professor's data -> do NOT commit)
Cleaning is minimal and logged below; if Member 2 gives a cleaned file, the same steps should already be done.
"""
import sys, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import geopandas as gpd

ROOT = Path(__file__).resolve().parents[1]
xlsx, gpkg = sys.argv[1], sys.argv[2]
risk_csv = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3].lower().endswith(".csv") else None
max_dist = float(sys.argv[-1]) if len(sys.argv) > 3 and sys.argv[-1].replace(".", "").isdigit() else 50.0
YEARS = (2018, 2024)

# ---------------------------------------------------------------- load + clean (every drop is counted)
raw = pd.read_excel(xlsx, header=0).iloc[1:].copy()      # row 0 under the header is a sub-header
raw = raw.rename(columns={"Number of involved": "bikes", "Unnamed: 6": "vehicles", "Unnamed: 7": "peds",
                          "Collision": "collision_type", "Unnamed: 11": "n_injuries", "Unnamed: 12": "n_fatalities"})
log = [("rows in file", len(raw))]
df = raw.copy()
ll = df["Location"].astype(str).str.extract(r"(-?\d+\.\d+)\s*,\s*(-?\d+\.\d+)")
df["lat"], df["lon"] = pd.to_numeric(ll[0]), pd.to_numeric(ll[1])
swap = (df.lat.between(31, 32)) & (df.lon.between(29, 31))           # lat/lon typed the wrong way round
df.loc[swap, ["lat", "lon"]] = df.loc[swap, ["lon", "lat"]].to_numpy()
log.append(("lat/lon swapped and fixed", int(swap.sum())))
n = len(df); df = df.dropna(subset=["lat", "lon"]); log.append(("dropped: no parsable coordinates", n - len(df)))
n = len(df); df = df[df.lat.between(22, 32) & df.lon.between(25, 35)]; log.append(("dropped: outside Egypt", n - len(df)))
df["date"] = pd.to_datetime(df["Date"], errors="coerce")
n = len(df); df = df[df.date.dt.year.between(*YEARS)]; log.append((f"dropped: date missing/outside {YEARS[0]}-{YEARS[1]}", n - len(df)))
df["type"] = df["Type"].astype(str).str.lower().str.replace("nearmiss", "near miss").where(lambda s: s.isin(["crash", "near miss"]), "unknown")
n = len(df); df = df.drop_duplicates(["date", "lat", "lon", "type"]); log.append(("dropped: duplicates (same date, place, type)", n - len(df)))
log.append(("rows kept", len(df)))
print("CLEANING LOG"); [print(f"  {k:55s}{v:6d}") for k, v in log]

# ---------------------------------------------------------------- match to nearest segment (metres, UTM 36N)
seg = gpd.read_file(gpkg).to_crs(32636)
pts = gpd.GeoDataFrame(df, geometry=gpd.points_from_xy(df.lon, df.lat), crs=4326).to_crs(32636)
m = gpd.sjoin_nearest(pts, seg[["segment_id", "geometry"]], how="inner", max_distance=max_dist, distance_col="dist_m")
m = m.sort_values("dist_m")
m = m[~m.index.duplicated(keep="first")]          # a point equidistant to 2 segments is counted once
print(f"\nMatched {len(m)} incidents within {max_dist:g} m of a segment "
      f"({(m['type'] == 'crash').sum()} crashes, {(m['type'] == 'near miss').sum()} near misses)")

seg["length_m"] = seg.geometry.length
counts = (m.groupby("segment_id").agg(n_incidents=("type", "size"),
                                      n_crashes=("type", lambda s: (s == "crash").sum()),
                                      n_near_miss=("type", lambda s: (s == "near miss").sum()),
                                      first_year=("date", lambda s: s.dt.year.min()),
                                      last_year=("date", lambda s: s.dt.year.max()))
          .reindex(seg["segment_id"]).fillna(0).reset_index())
counts = counts.merge(seg[["segment_id", "length_m"]], on="segment_id")
counts["incidents_per_km"] = (counts.n_incidents / (counts.length_m / 1000)).round(1)
out = ROOT / "outputs"; out.mkdir(exist_ok=True)
counts.round(1).to_csv(out / "crash_counts_by_segment.csv", index=False)
m.drop(columns="geometry")[["segment_id", "date", "lat", "lon", "type", "collision_type", "dist_m"]].to_csv(
    out / "crashes_matched_points.csv", index=False)
print("\n", counts.round(1).to_string(index=False))

# ---------------------------------------------------------------- optional: compare with risk scores
if risk_csv:
    r = pd.read_csv(risk_csv, dtype={"segment_id": str}).merge(counts, on="segment_id")
    r = r[r.risk_level != "Not rated"]
    print(f"\nVALIDATION: {len(r)} rated segments with crash counts")
    if len(r) < 8:
        print("  Too few segments for a meaningful correlation - report as illustrative only, do not claim validation.")
    if len(r) >= 3:
        rho = r.risk_score.corr(r.incidents_per_km, method="spearman")
        print(f"  Spearman rank correlation, risk_score vs incidents_per_km: {rho:.2f}")
        print("  (crowdsourced reports, no traffic-volume control: a weak/zero result is not proof the score is wrong)")
