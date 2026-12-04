"""Rule-based, data-tied recommendations. A rule fires only if the factor is KNOWN and its
normalized score >= REC_MIN_SCORE. Output is ordered by contribution to the score (priority order).
These are proposed interventions for engineering review, not confirmed solutions."""
from __future__ import annotations
import numpy as np
from . import config as cfg


def _num(raw, col, fmt):
    try:
        return fmt.format(float(raw[col]))
    except Exception:
        return ""


def _txt(raw, col):
    v = raw.get(col)
    return "" if v is None else str(v).replace("_", " ")


RULES = {
    "speed_limit": ("Speed management / traffic calming",
                    lambda r: _num(r, "speed_limit_kmh", "speed limit {:.0f} km/h")),
    "junction_density": ("Junction conflict management / redesign review",
                         lambda r: _num(r, "junction_density", "{:.1f} junctions/km")),
    "crossing_infrastructure": ("Improve crossing provision and visibility",
                                lambda r: _num(r, "crossing_density", "{:.1f} crossings/km")),
    "uturn_access": ("Review access and U-turn management",
                     lambda r: _num(r, "uturn_access_density", "{:.1f} U-turns/access points per km")),
    "sidewalks": ("Improve pedestrian continuity and separation",
                  lambda r: "sidewalks: " + _txt(r, "sidewalk_status")),
    "lighting": ("Lighting assessment and upgrades",
                 lambda r: "lighting: " + _txt(r, "lighting_status")),
    "population_density": ("Prioritize pedestrian safety measures",
                           lambda r: _num(r, "population_density", "{:,.0f} people/km2 nearby")),
}


def build_recommendations(scores: dict, points: dict, raw: dict) -> list:
    """scores: factor->normalized (None if unknown); points: factor->contribution in score points."""
    fired = []
    for key, (text, evidence) in RULES.items():
        s = scores.get(key)
        if s is None or (isinstance(s, float) and np.isnan(s)) or s < cfg.REC_MIN_SCORE:
            continue
        fired.append((points.get(key) or 0.0, f"{text} ({evidence(raw)})" if evidence(raw) else text))
    fired.sort(key=lambda t: -t[0])
    return [t for _, t in fired]
