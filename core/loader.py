import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

def load_data():
    path = ROOT / "data" / "segments_scored.geojson"

    with open(path, encoding="utf-8") as f:
        gj = json.load(f)

    df = pd.DataFrame([
        f["properties"] for f in gj["features"]
    ])

    return gj, df