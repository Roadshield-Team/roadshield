"""
ROADSHIELD - all methodology parameters live here (one place to edit/justify).

STATUS KEY
  [BASELINE]    agreed in the project handover (weights, thresholds, bands for speed)
  [PLACEHOLDER] my starting assumption; MUST be re-checked on Dec 1 against the real GIS data
                (use risk_engine.normalization.suggest_bounds on the real CSV).
None of these are official accident-risk thresholds.
"""

# ---------------------------------------------------------------- weights [BASELINE]
WEIGHTS = {
    "speed_limit": 0.12,
    "lanes": 0.08,
    "road_type": 0.05,
    "junction_density": 0.12,
    "crossing_infrastructure": 0.10,
    "uturn_access": 0.08,
    "population_density": 0.15,
    "sidewalks": 0.10,
    "lighting": 0.10,
    "land_use": 0.10,
}

# factor key -> column in road_features.csv  [BASELINE interface]
FACTOR_COLUMNS = {
    "speed_limit": "speed_limit_kmh",
    "lanes": "lanes",
    "road_type": "road_type",
    "junction_density": "junction_density",
    "crossing_infrastructure": "crossing_density",
    "uturn_access": "uturn_access_density",
    "population_density": "population_density",
    "sidewalks": "sidewalk_status",
    "lighting": "lighting_status",
    "land_use": "land_use",
}

# neutral names (used in "unknown factors" warnings)
FACTOR_NAMES = {
    "speed_limit": "speed limit",
    "lanes": "number of lanes",
    "road_type": "road type",
    "junction_density": "junction density",
    "crossing_infrastructure": "pedestrian crossings",
    "uturn_access": "U-turn/access density",
    "population_density": "population density",
    "sidewalks": "sidewalks",
    "lighting": "street lighting",
    "land_use": "land use",
}

# phrases used in "dominant_factors" (only used when the factor's normalized score is high)
DOMINANT_LABELS = {
    "speed_limit": "High speed environment",
    "lanes": "Wide carriageway (many lanes)",
    "road_type": "Road type / function",
    "junction_density": "High junction density",
    "crossing_infrastructure": "Limited pedestrian crossing provision",
    "uturn_access": "High U-turn/access density",
    "population_density": "High population density",
    "sidewalks": "Inadequate sidewalks",
    "lighting": "Inadequate street lighting",
    "land_use": "Activity-heavy land use",
}

# ---------------------------------------------------------------- normalization
# Speed: piecewise-linear through the illustrative bands [BASELINE]
SPEED_ANCHORS_KMH = [30, 40, 50, 60, 70]
SPEED_ANCHORS_SCORE = [0.00, 0.25, 0.50, 0.75, 1.00]

# Continuous factors: FIXED (not data-derived) bounds -> same scale for every corridor.
# score = clip((x - lo) / (hi - lo), 0, 1)                         [PLACEHOLDER]
LINEAR_BOUNDS = {
    "lanes": (2, 8),                      # total lanes, both directions
    "junction_density": (0, 20),          # junctions per km
    "uturn_access": (0, 15),              # U-turns + access points per km
    "population_density": (5_000, 40_000) # people per km2 inside the 100 m buffer
}

# Crossings are a PROVISION factor: more crossings per km = lower risk.
# score = 1 - clip(density / CROSSING_ADEQUATE_PER_KM, 0, 1)        [PLACEHOLDER]
CROSSING_ADEQUATE_PER_KM = 6.0
MIN_LENGTH_FOR_DENSITY_M = 100   # per-km densities are not computed on segments shorter than this

# Categorical scores (higher = more concern). Unknown/blank -> missing, never 0.   [PLACEHOLDER]
ROAD_TYPE_SCORES = {
    "motorway": 0.70, "trunk": 1.00, "primary": 0.80, "secondary": 0.60,
    "tertiary": 0.40, "unclassified": 0.30, "residential": 0.20,
    "service": 0.10, "living_street": 0.10,
}
SIDEWALK_SCORES = {   # "none"/"no" = VERIFIED absence (1.0). "unknown"/blank = missing.
    "both": 0.0, "yes": 0.0, "separate": 0.0,
    "one_side": 0.5, "left": 0.5, "right": 0.5, "partial": 0.5,
    "none": 1.0, "no": 1.0,
}
LIGHTING_SCORES = {
    "good": 0.0, "yes": 0.0, "lit": 0.0,
    "partial": 0.5,
    "poor": 1.0, "none": 1.0, "no": 1.0, "unlit": 1.0,
}
LAND_USE_SCORES = {
    "commercial": 1.0, "retail": 1.0, "education": 0.9, "educational": 0.9,
    "mixed": 0.8, "mixed_use": 0.8, "institutional": 0.7, "residential": 0.6,
    "recreation": 0.6, "industrial": 0.5, "open_space": 0.2,
    "vacant": 0.1, "agricultural": 0.1,
}

# ---------------------------------------------------------------- classification [BASELINE]
CLASS_MEDIUM_MIN = 34.0   # score <  34  -> Low
CLASS_HIGH_MIN = 67.0     # score >= 67  -> High ; otherwise Medium

# ---------------------------------------------------------------- data coverage [BASELINE]
COVERAGE_GOOD_MIN = 80.0
COVERAGE_MODERATE_MIN = 60.0
# [ADDED SAFEGUARD - tell the team] below this coverage the segment gets risk_level "Not rated".
# Without it, a segment with a single known factor would be scored 0-100 on that factor alone.
MIN_COVERAGE_TO_RATE = 40.0

# ---------------------------------------------------------------- explanations
DOMINANT_MIN_SCORE = 0.5   # a factor can only be "dominant" if its normalized score >= this
DOMINANT_TOP_N = 3
REC_MIN_SCORE = 0.6        # recommend an intervention only if factor score >= this AND data is known
