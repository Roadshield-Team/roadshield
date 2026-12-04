# Sensitivity report | Final seven-segment assessment

Recomputed using the unchanged `scripts/hybrid_sensitivity.py` and final prepared inputs. The earlier eight-segment summary was stale. Only nominal geospatial/historical weights vary; all other parameters and data remain fixed.

| Scenario (geo/history) | MEN_007 | MEN_002 | MEN_006 | MEN_004 | MEN_008 | MEN_005 | MEN_003 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline 60/40 | 75.66 | 63.68 | 61.44 | 59.58 | 58.17 | 45.51 | 43.40 |
| Equal 50/50 | 77.23 | 64.38 | 64.86 | 57.65 | 57.53 | 41.95 | 39.61 |
| Geospatial 70/30 | 74.03 | 62.95 | 57.93 | 61.57 | 58.86 | 49.15 | 47.30 |
| Historical 40/60 | 78.73 | 65.07 | 68.20 | 55.81 | 56.93 | 38.47 | 35.92 |

| Segment | Min–max | Rank range | Class stability |
|---|---|---|---|
| MEN_007 | 74.03–78.73 | 1 | High throughout |
| MEN_002 | 62.95–65.07 | 2–3 | Medium throughout |
| MEN_006 | 57.93–68.20 | 2–5 | Medium/High |
| MEN_004 | 55.81–61.57 | 3–5 | Medium throughout |
| MEN_008 | 56.93–58.86 | 4–5 | Medium throughout |
| MEN_005 | 38.47–49.15 | 6 | Medium throughout |
| MEN_003 | 35.92–47.30 | 7 | Medium throughout |

MEN_007 is first in all four scenarios; 6/7 (85.7%) retain class and 3/7 (42.9%) retain exact rank. MEN_006 becomes High only under historical emphasis. Middle ranks are sensitive; avoid claiming a uniquely robust ordering beyond the top segment. The scenario range is not a confidence interval. Coverage also changes with nominal weights.

## Separate geospatial-only check
Running `python scripts/run_demo.py data/road_features.csv` regenerates geospatial-only results and sensitivity outputs. The existing routine ran 500 weight perturbations (±30%): mean Spearman rank correlation 0.973, minimum 0.802, mean top-one overlap 0.996, mean classification stability 92.3%. These are results for the geospatial component, not the hybrid priority. See `outputs/sensitivity_per_segment.csv` and `outputs/sensitivity_one_at_a_time.csv`.

Neither check varies source reliability, length floor, severity multipliers, normalization bounds, incident matching radius or thresholds. Neither proves predictive accuracy or causal validity. Future research should test these choices, collect field observations and use independent formal records. Reproduce with `python scripts/hybrid_sensitivity.py` and the optional geospatial command above.
