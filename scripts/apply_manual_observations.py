"""
Put the hand-collected values from data/manual_observations.csv into data/road_features.csv
(lanes, speed_limit_kmh, sidewalk_status, lighting_status, land_use) and drop excluded segments.
  python scripts/apply_manual_observations.py
Then rebuild the app data:  python scripts/build_dashboard_data.py
Blank cells in the observations file stay unknown (they do NOT overwrite existing values with blanks).
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FEATURES = ROOT / "data" / "road_features.csv"
MANUAL = ROOT / "data" / "manual_observations.csv"
COLS = ["lanes", "speed_limit_kmh", "sidewalk_status", "lighting_status", "land_use"]
EXCLUDE = {"MEN_001"}     # Abou Gaafar Al Nahas St: residential side street, not on the Mostafa El Nahas corridor

feat = pd.read_csv(FEATURES, dtype={"segment_id": str})
for enc in ("utf-8-sig", "cp1252"):                       # Excel on Windows often saves cp1252
    try:
        man = pd.read_csv(MANUAL, dtype={"segment_id": str}, encoding=enc)
        break
    except UnicodeDecodeError:
        continue
man = man.set_index("segment_id")

feat = feat[~feat["segment_id"].isin(EXCLUDE)].copy()
changed = 0
for c in COLS:
    if c not in man.columns:
        continue
    new = pd.Series(man[c].reindex(feat["segment_id"]).to_numpy(), index=feat.index)
    if c in ("lanes", "speed_limit_kmh"):
        new = pd.to_numeric(new, errors="coerce")
    else:
        new = new.astype("object").where(new.notna() & (new.astype(str).str.strip() != ""), None)
    before = feat[c].copy()
    feat[c] = new.where(new.notna(), before)          # observed value wins; blank keeps what was there
    changed += int((feat[c].astype(str) != before.astype(str)).sum())

feat.to_csv(FEATURES, index=False)
print(f"excluded: {sorted(EXCLUDE)} | cells filled/changed: {changed}")
print(feat[["segment_id"] + COLS].to_string(index=False))
