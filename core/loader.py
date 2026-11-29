import json, os
import pandas as pd
from .mock_data import make_mock

def load_data():
    """Returns (geojson_dict, dataframe). Swap in real files here on Dec 2."""
    path = "data/segments_scored.geojson"
    if os.path.exists(path):
        with open(path) as f:
            gj = json.load(f)
    else:
        gj = make_mock()
    df = pd.DataFrame([f["properties"] for f in gj["features"]])
    return gj, df