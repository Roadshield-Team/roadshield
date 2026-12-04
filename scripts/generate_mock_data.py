"""python scripts/generate_mock_data.py  ->  data/mock_road_features.csv"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from risk_engine.mock_data import make_mock_features

out = ROOT / "data" / "mock_road_features.csv"
make_mock_features().to_csv(out, index=False)
print(f"wrote {out}")
