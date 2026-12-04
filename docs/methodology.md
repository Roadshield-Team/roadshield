# ROADSHIELD | Final assessment methodology
4 December 2026 · Documentation of the frozen implementation

## 1. Purpose and scope
The geospatial component is a relative road-risk indicator; the **hybrid priority** combines that indicator with historical incident evidence to prioritize preventive inspection. Neither is a probability, forecast, causal estimate or calibrated safety measure. The original geospatial-only concept used incidents for comparison; the final hybrid implementation explicitly uses historical frequency and recorded severity as inputs. Agreement with those same reports is therefore not independent validation.

Seven selected OSM-derived segments (MEN_002–MEN_008) of Mostafa El Nahas Street, Nasr City, total 3.66 km. MEN_001 is excluded as a different residential street. The selected geometry is not a claim of complete corridor coverage. See [data documentation](data_documentation.md) for provenance.

## 2. Geospatial factors
The ten nominal weights sum to one. Fixed normalization rules in `risk_engine/config.py` and `normalization.py` are prototype assumptions, not official standards or fitted coefficients.

| Factor | Weight | Input | Normalization / rationale |
|---|---:|---|---|
| Speed environment | 12% | speed_limit_kmh | 30/40/50/60/70 km/h → 0/.25/.5/.75/1; higher speed concern |
| Lanes | 8% | lanes | linear 2–8; wider carriageway and conflicts |
| Road type | 5% | road_type | categorical; primary=.8, trunk=1 |
| Junction density | 12% | junction_density | linear 0–20/km; conflict proxy |
| Crossing provision | 10% | crossing_density | 1 − clip(density/6); fewer crossings higher concern |
| U-turn/access density | 8% | uturn_access_density | linear 0–15/km; merging/turning proxy |
| Population density | 15% | population_density | linear 5,000–40,000 people/km²; exposure proxy |
| Sidewalks | 10% | sidewalk_status | both=0, one side=.5, none=1 |
| Lighting | 10% | lighting_status | good=0, partial=.5, poor/none=1 |
| Land use | 10% | land_use | categorical; mixed=.8, commercial=1, residential=.6 |

Linear scores are clipped to [0,1]; categorical tables are fully specified in config.py. Speed interpolates between anchors and clips at endpoints. Lane counts above eight saturate. For segments shorter than 100 m, all three per-km conflict/provision factors are excluded by normalization (MEN_008). This is distinct from the historical length floor.

For known factor set K, normalized factor s_j and weight w_j:

- Geospatial coverage fraction c_g = sum(w_j for j in K).
- Geospatial score G = 100 × sum(w_j × s_j for j in K) / c_g (rounded to one decimal).
- Factor contribution = 100 × w_j × s_j / c_g; rounded contributions approximately sum to G, not to the hybrid priority.
- Unknown, blank or invalid values are excluded, not assigned zero. Verified absence may be a meaningful value. Geospatial coverage is 82% for six segments and 70% for MEN_008. Crossing and U-turn densities remain unknown.

## 3. Historical component
Reported crashes and near misses are deduplicated by incident ID, filtered to parseable coordinates and recognized incident types, and assigned to the nearest road geometry within 50 m in UTM zone 36N; ties are resolved by distance then segment ID. The prepared summary includes severity totals from crash records and counts of available severity fields. Historical data are crowdsourced, not a comprehensive official crash registry.

Let C=reported crashes, N=near misses, I=recorded injuries, D=recorded fatalities, L=segment length in km. Effective length L*=max(L,0.25) for positive L. Frequency index F=(2C+N)/L*; severity index V=(I+5D)/L*. Normalize each index separately to 0–100 by dividing by its maximum across the seven assessed segments and multiplying by 100 (if maximum is nonpositive, finite values become zero). Call these F100 and V100. This makes historical scores dependent on the comparison set.

Frequency availability c_f=1 when F100 is available, otherwise 0. Severity availability c_s=(a_i+5a_d)/6, where a_i and a_d are available injury and fatality record counts divided by C+N, clipped to [0,1]; missing/undefined combined availability becomes zero. Note that the numerator counts come from crash records, so near misses also reduce this coverage fraction. No missing severity is imputed.

Historical coverage c_h=0.6c_f+0.4c_s. Historical score H=(0.6c_f F100+0.4c_s V100)/c_h when c_h>0. Missing component values are filled with zero in the weighted numerator as implemented. Multipliers, coverage convention and length floor are heuristic design choices, not estimated effects.

## 4. Hybrid priority
Nominal geospatial/historical weights are 60%/40%. Actual contributions depend on coverage:

```
a = 0.6 × c_g
b = 0.4 × c_h
P = (a × G + b × H) / (a + b)
Hybrid coverage (%) = 100 × (a + b)
```
P and hybrid coverage are rounded to two decimals. For missing scores the implementation fills the numerator value with zero; undefined denominator gives no score. Coverage below 40% or unavailable score gives Not rated; otherwise Low <34, Medium 34–<67, High ≥67. Rank descending among rated segments, ties use minimum rank. Coverage labels: Good ≥80%, Moderate ≥60% and <80%, Limited <60%.

Geospatial bounds represent unknown factors set to 0 or 1. Hybrid output bounds are algebraic scenarios: lower=P×coverage/100; upper=min(100,lower+100−coverage), with rounding. They are not statistical confidence intervals and do not capture reporting bias or normalization changes.

Legacy output keys `risk_score`, `risk_level`, `risk_rank`, `data_coverage` in the hybrid CSV/GeoJSON refer to P, hybrid class/rank/coverage. Explicit `geospatial_*` and `hybrid_*` fields distinguish components. Use “hybrid priority” in communication.

## 5. Explanation and intervention workflow
The geospatial engine reports up to three dominant known factors (normalized score ≥.5, ordered by contribution) and rule-based recommendations for known factors scoring ≥.6. The dashboard also presents inspection suggestions derived from recorded severity, reported contributing factors, nearby facilities, junctions and missing attributes. Historical factor flags inform recommendations, not the numeric historical formula. Urban activity counts are contextual, not additional weighted factors. Recommendations are for professional review, not automatic engineering prescriptions.

## 6. Results and verification
See README for the final ranking and [sensitivity report](sensitivity_report.md) for four hybrid weighting scenarios. MEN_007 is the highest priority (75.66), with geospatial score 68.7 and historical score 84.22. Junction density, sidewalk provision and speed environment are its leading geospatial contributors. Its reported incident count is four; MEN_002 has the highest raw count (11). This distinction illustrates why priority is not simply a count map.

## 7. Limitations
- Historical reports may be selective, incomplete, duplicated beyond ID checks, inaccurately located or temporally inconsistent; no exposure denominator or standardized observation period is used. Nearest geometry may misassign parallel or grade-separated roads.
- Manual inputs mix imagery, corridor-level assumptions and copied neighboring values; lamp presence is not proof of functioning lighting. MEN_006 has split-level ambiguity; MEN_008 is only 52 m. No field audit is claimed.
- Population is residential exposure proxy, not actual traffic or pedestrian flow. Exact WorldPop product/units need confirmation. OSM mapping completeness varies; missing crossings do not imply none.
- Correlated factors (lanes/road type, population/land use) can double-count context. Fixed thresholds, weights and multipliers are uncalibrated. Historical normalization is cohort-dependent; do not compare separately normalized corridors as absolute values.
- Coverage is availability, not reliability. Software tests and sensitivity checks do not establish predictive accuracy or intervention effectiveness.

## 8. Future development (not implemented)
Expand to additional Greater Cairo roads using consistent segmentation, field audits and common data definitions. Seek formal, permissioned, geocoded crash records from traffic authorities, road agencies and relevant emergency/health sources, with standardized dates, severity and location quality. Supplement with verified geospatial infrastructure, operating speeds, traffic/pedestrian volumes, weather and time-of-day data. Collect exposure observations with and without crashes, including speeding episodes that do not result in crashes; crash-only reports cannot estimate conditional probability.

Define an explicit prediction target, for example probability of a crash during a specified trip/segment traversal or time window given measured speeding and other pre-event conditions. Train a separate statistical/ML model only after sufficient representative labeled data are available. Use spatial and temporal holdouts, leakage prevention, calibration, uncertainty estimates, subgroup checks and external validation. Compare against simple baselines and monitor drift. Conditional association is not causal effect. Maintain privacy, data-sharing agreements and human oversight. The current hybrid priority remains an inspection tool until a predictive model is independently validated.
