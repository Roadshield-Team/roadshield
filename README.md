# ROADSHIELD risk engine (v0.1, mock-data build)

Explainable **relative** road-risk scoring. It does NOT predict accident probability.
Everything below the "MOCK" label in `data/` and `outputs/` is fake test data, not Cairo results.

## Run
    pip install pandas numpy            # geopandas only for GeoJSON export
    python tests/test_engine.py         # 17 tests, should all PASS
    python scripts/run_demo.py          # mock data -> outputs/risk_results.csv + sensitivity tables
    python scripts/run_demo.py road_features.csv road_segments.gpkg   # real GIS files (adds GeoJSON)

## Use from Streamlit (Member 4)
    from risk_engine import calculate_risk, load_features
    results = calculate_risk(load_features("road_features.csv"))   # DataFrame, merge on segment_id
Result columns: segment_id, road_name, risk_score, risk_level, risk_rank, data_coverage, coverage_level,
score_lower_bound, score_upper_bound, dominant_factors (list), factor_scores (dict), factor_contributions (dict),
recommendations (list), data_warning (str or None).
`risk_level` can be "Not rated" (coverage < 40%) -> app should grey these out, not colour them by score.
From CSV use `load_results()` (it parses the JSON columns back to lists/dicts).

## Files
    risk_engine/config.py           ALL weights, bands, thresholds (edit here only)
    risk_engine/normalization.py    raw column -> 0..1 score; unknown -> NaN, never 0
    risk_engine/engine.py           calculate_risk(), coverage, classification, explanations
    risk_engine/recommendations.py  rule-based, fires only on KNOWN data, ordered by contribution
    risk_engine/sensitivity.py      Monte-Carlo weight perturbation + one-at-a-time
    risk_engine/io_utils.py         CSV / GeoJSON helpers
    risk_engine/mock_data.py        mock road_features generator (schema-compliant)

## Method in one paragraph
Each factor -> score s in [0,1] using FIXED bounds/bands (same for every corridor).
R = 100 * sum(w*s over known factors) / sum(w over known factors). Coverage = 100 * known weight.
Factor contribution (points) = 100*w*s / known weight; contributions sum to R.
Low <34, Medium 34-<67, High >=67. score_lower/upper_bound = score if every unknown factor were 0 / 1.

## Needs confirming with GIS (Member 3) -- send before they finalise the CSV
1. **Unknown = empty cell, not 0.** A 0 in `crossing_density` etc. means "verified none". If OSM simply has no crossings mapped, leave it empty.
2. `population_density` unit = people per km2 within the 100 m buffer; densities (`junction_density`, `crossing_density`, `uturn_access_density`) = per km.
3. Category values: sidewalk `both|one_side|none|(empty)`, lighting `good|partial|poor|(empty)`, road_type = OSM `highway` value, land_use e.g. `commercial|residential|mixed|educational|industrial`. Anything else is treated as unknown with a warning.

## Placeholders to recalibrate on Dec 1 (config.py)
LINEAR_BOUNDS, CROSSING_ADEQUATE_PER_KM, and all categorical score tables are my starting assumptions.
Run `suggest_bounds` (printed by run_demo) on the real pooled data and adjust once, then freeze.

## Addition to the agreed baseline
`MIN_COVERAGE_TO_RATE = 40`: below this a segment is "Not rated". Otherwise one known factor gives a 0-100 score.
