# ROADSHIELD: Risk Methodology

**Status:** working draft, 2 Dec 2026. Items marked **[TBD]** are filled in after the real GIS data is scored. Nothing in this document is a measured result unless it says so.

## 1. What the score is, and is not

ROADSHIELD gives every road segment a **relative risk score from 0 to 100**, built from road, traffic-conflict and exposure indicators. Higher means "more indicators of concern", compared with other segments scored under the same rules.

It is **not** a probability of a crash, a predicted crash count, or a calibrated safety measure. It is a prioritisation tool: it helps decide which segments to look at first, and why. Historical crash reports are used only to sanity-check the scores (section 9), never to produce them.

## 2. Study area

Pilot corridor: **Mostafa El Nahas Street, Nasr City** (8 OSM-derived segments, about 4.1 km at the time of writing). El Hegaz Street (Heliopolis) and Gesr El Suez are candidate extensions **[TBD: team decision]**. The same scoring rules are applied to every corridor, with no corridor-specific thresholds.

## 3. Data used

| Data | Source | Used for | Status |
|---|---|---|---|
| Road geometry, road type, optional tags | OpenStreetMap (ODbL) | segments, road type, lanes/speed/lighting/sidewalk where mapped | OSM tags are empty for the corridor segments, so these are filled by manual observation (section 5) |
| Population | WorldPop 100 m raster (CC BY 4.0) | population density near each segment | single raster sample per segment so far; a 100 m buffer average is planned **[TBD]** |
| Junctions, crossings, U-turns/access points | derived from OSM by the GIS member | conflict-point densities | **[TBD: not yet delivered]** |
| Land use | OSM land-use polygons or observation | land-use context | **[TBD]** |
| Historical crash/near-miss reports | crowdsourced reports shared by Dr. M. Farrag (Ain Shams) | validation only | received; 2,918 rows |

Manual observations (lanes, speed limit, sidewalks, lighting, land use) are recorded in `data/manual_observations.csv` with the source and date, and left blank when the value could not be determined.

## 4. Factors, weights and direction

Ten factors. Weights are **expert-informed starting values, not empirically optimised**, and are tested in section 8.

| Factor | Weight | Input column | Direction (higher score means) | Rationale |
|---|---|---|---|---|
| Speed environment | 12% | `speed_limit_kmh` | higher speed | higher speeds increase crash severity potential |
| Number of lanes | 8% | `lanes` | more lanes | wider crossings, more lane-change conflicts |
| Road type | 5% | `road_type` | higher-order road | road function and operating context |
| Junction density | 12% | `junction_density` | more per km | more conflict points |
| Pedestrian crossing provision | 10% | `crossing_density` | **fewer** per km | inadequate provision for pedestrians |
| U-turn / access density | 8% | `uturn_access_density` | more per km | merging and turning conflicts |
| Population density | 15% | `population_density` | denser | proxy for pedestrian activity and exposure |
| Sidewalks | 10% | `sidewalk_status` | fewer sidewalks | pedestrians pushed toward traffic |
| Street lighting | 10% | `lighting_status` | poorer lighting | reduced night visibility |
| Land-use context | 10% | `land_use` | more activity-heavy | more road-user interaction |

Population density and land use both describe surroundings, and lanes overlaps with road type. These pairs are partly correlated, so some double-counting is possible. This is stated as a limitation, and the sensitivity analysis shows how much it matters.

## 5. Normalisation

Every factor becomes a score in [0, 1], higher meaning more concern. Bounds and bands are **fixed in advance** (not taken from the data being scored), so a given road gets the same score whichever corridor it is in.

- **Speed:** piecewise-linear through 30, 40, 50, 60, 70+ km/h, scoring 0, 0.25, 0.5, 0.75, 1.0. These are illustrative bands, not official thresholds.
- **Continuous factors:** `score = clip((x - low) / (high - low), 0, 1)` with fixed bounds: lanes 2 to 8, junctions 0 to 20 per km, U-turns/access 0 to 15 per km, population 5,000 to 40,000 people/km². **These bounds are placeholders** to be reviewed against the real distribution **[TBD]**.
- **Crossings:** `1 - clip(density / 6, 0, 1)`; six or more crossings per km counts as adequate provision (placeholder).
- **Categorical factors:** lookup tables in `risk_engine/config.py` (e.g. sidewalks: both = 0, one side = 0.5, none = 1). They are judgement-based and documented in the code.

## 6. Scoring formula

For segment *i* with weights *w_j* and factor scores *s_ij*, summing over the factors whose data is **known**:

```
R_i = 100 × Σ(w_j × s_ij) / Σ(w_j)
```

If all ten factors are known the denominator is 1. The contribution of factor *j* to the score, in score points, is `100 × w_j × s_ij / Σ(w_j)`. Contributions add up exactly to the score. A factor's normalised score (its severity) and its contribution (its share of the final score) are different quantities and are reported separately.

## 7. Missing data

- **Unknown is never zero.** Blank, "unknown" or unrecognised values are excluded from the score; weights are renormalised over the known factors.
- Verified absence (for example `sidewalk = none`) is a real value and scores as high concern. It is not treated as missing.
- **Data coverage** = share of total weight that is known. Good ≥ 80%, Moderate 60 to 79%, Limited < 60%.
- **Safeguard:** below 40% coverage a segment is labelled **Not rated**. Without this, a segment with one known factor could score 100 on that factor alone.
- Every segment also reports a **lower and upper bound**: its score if every unknown factor were 0, and if every unknown factor were 1. A wide interval signals a score that should not be over-interpreted.
- The renormalisation can make a poorly documented segment look better or worse than it is. Coverage and the bounds are shown next to every score for this reason.

## 8. Classification, explanation, recommendations

- **Classes:** Low < 34, Medium 34 to < 67, High ≥ 67, identical for all corridors. These are prototype operating thresholds, not calibrated safety thresholds.
- **Dominant factors:** up to the three largest contributors whose normalised score is at least 0.5.
- **Recommendations:** rule-based. A rule fires only if the factor's data is known and its score is at least 0.6; the observed value is quoted next to it (e.g. "crossings: 1.2 per km"). They are ordered by contribution. These are suggestions for engineering review, not confirmed solutions.

## 9. Sensitivity analysis and validation

**Sensitivity (implemented, `risk_engine/sensitivity.py`).** Two tests: (a) 500 random runs in which every weight is multiplied by a random factor between 0.7 and 1.3 and then renormalised; (b) one-at-a-time changes of ±50% on each weight. Reported: share of segments keeping the same class, rank correlation with the baseline, and overlap of the top-ranked segments. Results: **[TBD, run on the final data]**.

**Validation against crash reports (implemented, `scripts/match_crashes.py`).** Crash and near-miss reports with coordinates are matched to the nearest segment within 50 m, and incidents per km are compared with the risk score using Spearman rank correlation. Details of the data as received (preliminary counts, 2 Dec):

- File: 2,918 reports from across Egypt, almost all dated 2020 to 2022. After cleaning (fixing swapped coordinates, removing rows with no usable location or date), 2,721 remained.
- 44 incidents (40 crashes, 4 near misses) fall within 50 m of the 8 corridor segments.
- Correlation result: **[TBD]**. With about 8 segments any correlation is **illustrative only** and is not claimed as validation.

## 10. Why there is no machine-learning model

A predictive model needs crash counts for every segment of a network, including the segments with none, together with traffic volume and road features. We have 44 incidents on 8 segments, mostly empty feature columns, and no traffic counts. Any accuracy figure from such a model would reflect overfitting and reporting patterns, not road safety. The weighted score is transparent and every number traces to a documented input. A statistical crash model on a larger, fully attributed network is future work.

## 11. Limitations

1. Weights, bounds and category scores are expert-informed, not empirically calibrated.
2. OSM attributes for lanes, speed, lighting and sidewalks are missing in the study area; manual observations from street imagery are subjective and dated.
3. Population is a coarse 100 m raster proxy for pedestrian activity, not a count of pedestrians.
4. No traffic volume data, so exposure is approximated.
5. Crash reports are crowdsourced and include news-derived entries: they under-report minor crashes and are biased toward where users report. Cause flags are subjective.
6. Coverage differs between segments, so scores for low-coverage segments are less reliable (see bounds).
7. Pedestrian and vehicle risks are not separated.

## 12. Reproducibility

All parameters are in `risk_engine/config.py`. Tests: `python tests/test_engine.py`. Data checks: `python scripts/check_features.py`. The sensitivity analysis uses a fixed random seed.
