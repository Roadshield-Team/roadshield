import random
from .config import FACTORS, WEIGHTS, HIGH, MEDIUM

RECS = {
    "G": ["Review speed limit", "Improve lane markings"],
    "J": ["Add signalized crossing", "Redesign junction geometry"],
    "P": ["Build sidewalks", "Add pedestrian crossing"],
    "I": ["Install street lighting", "Add guardrails and signage"],
    "E": ["Improve drainage", "Add anti-skid surfacing"],
}

def make_mock(n=60, seed=7):
    rng = random.Random(seed)
    feats = []
    for i in range(n):
        lat = 30.03 + rng.uniform(-.02, .02)
        lon = 31.47 + rng.uniform(-.03, .03)
        end = [lon + rng.uniform(-.004, .004), lat + rng.uniform(.001, .005)]
        f = {k: round(rng.random(), 2) for k in FACTORS}
        score = round(100 * sum(WEIGHTS[k] * v for k, v in f.items()), 1)
        cls = "High" if score >= HIGH else "Medium" if score >= MEDIUM else "Low"
        top = sorted(f, key=f.get, reverse=True)[:2]
        feats.append({
            "type": "Feature",
            "geometry": {"type": "LineString", "coordinates": [[lon, lat], end]},
            "properties": {
                "segment_id": f"S{i:04d}", "name": f"Road segment {i}",
                "road_class": rng.choice(["primary", "secondary", "tertiary"]),
                "risk_score": score, "risk_class": cls, "factors": f,
                "top_factors": top,
                "recommendations": [r for k in top for r in RECS[k]],
            },
        })
    return {"type": "FeatureCollection", "features": feats}