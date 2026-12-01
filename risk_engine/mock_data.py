"""MOCK data following the agreed road_features.csv schema. NOT real Cairo data - for testing only."""
from __future__ import annotations
import numpy as np
import pandas as pd

COLUMNS = ["segment_id", "road_name", "road_type", "segment_length_m", "speed_limit_kmh", "lanes",
           "junction_density", "crossing_density", "uturn_access_density", "population_density",
           "sidewalk_status", "lighting_status", "land_use"]

_CORRIDORS = {
    "MN": dict(name="Mostafa El Nahas St [MOCK]", n=12, types=["primary", "secondary"], speed=(50, 60),
               lanes=(4, 6), junc=(4, 14), cross=(1, 6), uturn=(1, 8), pop=(20000, 45000)),
    "HG": dict(name="El Hegaz St [MOCK]", n=10, types=["secondary", "primary"], speed=(40, 50),
               lanes=(3, 4), junc=(8, 18), cross=(0.5, 5), uturn=(2, 10), pop=(25000, 50000)),
    "GS": dict(name="Gesr El Suez [MOCK]", n=10, types=["trunk", "primary"], speed=(60, 80),
               lanes=(6, 8), junc=(2, 8), cross=(0, 3), uturn=(0.5, 5), pop=(8000, 25000)),
}
_MISS_PROB = {"speed_limit_kmh": .10, "lanes": .10, "junction_density": .05, "crossing_density": .15,
              "uturn_access_density": .15, "population_density": .03, "sidewalk_status": .25,
              "lighting_status": .30, "land_use": .15, "road_type": .02}


def make_mock_features(seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    for code, c in _CORRIDORS.items():
        for i in range(1, c["n"] + 1):
            rows.append({
                "segment_id": f"{code}_{i:03d}", "road_name": c["name"],
                "road_type": rng.choice(c["types"]),
                "segment_length_m": round(float(rng.uniform(150, 900)), 1),
                "speed_limit_kmh": int(rng.choice(np.arange(c["speed"][0], c["speed"][1] + 1, 10))),
                "lanes": int(rng.integers(c["lanes"][0], c["lanes"][1] + 1)),
                "junction_density": round(float(rng.uniform(*c["junc"])), 2),
                "crossing_density": round(float(rng.uniform(*c["cross"])), 2),
                "uturn_access_density": round(float(rng.uniform(*c["uturn"])), 2),
                "population_density": round(float(rng.uniform(*c["pop"])), 0),
                "sidewalk_status": rng.choice(["both", "one_side", "none"], p=[.4, .35, .25]),
                "lighting_status": rng.choice(["good", "partial", "poor"], p=[.4, .35, .25]),
                "land_use": rng.choice(["commercial", "mixed", "residential", "educational", "industrial"]),
            })
    df = pd.DataFrame(rows, columns=COLUMNS).astype(object)
    for col, p in _MISS_PROB.items():
        df.loc[rng.random(len(df)) < p, col] = None

    edge = pd.DataFrame([
        {"segment_id": "MN_013", "road_name": "Mostafa El Nahas St [MOCK]", "segment_length_m": 300, "speed_limit_kmh": 60},  # only speed known
        {"segment_id": "HG_011", "road_name": "El Hegaz St [MOCK]", "segment_length_m": 250},                                  # nothing known
        {"segment_id": "GS_011", "road_name": "Gesr El Suez [MOCK]", "road_type": "trunk", "segment_length_m": 800,
         "speed_limit_kmh": 80, "lanes": 8, "junction_density": 18, "crossing_density": 0, "uturn_access_density": 14,
         "population_density": 38000, "sidewalk_status": "none", "lighting_status": "poor", "land_use": "commercial"},       # worst case
    ], columns=COLUMNS).astype(object)
    return pd.concat([df, edge], ignore_index=True)
