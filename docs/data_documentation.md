# Data documentation | ROADSHIELD

## Source register
| Source | Use | Provenance / limitations |
|---|---|---|
| OpenStreetMap | Road geometry/type, junctions, nearby features | © OpenStreetMap contributors; ODbL, https://www.openstreetmap.org/copyright. Extraction date not established in package. |
| WorldPop | Residential population density | App and preprocessing identify Egypt 2024, ~100 m. QGIS project references a different 2026 raster filename; exact release, count units and license must be confirmed with GIS member. Raw raster absent. |
| Manual observations | Lanes, speed, sidewalks, lighting, land use | `manual_observations.csv`; El-Nahas axis study DOI 10.21608/ERJENG.2023.208786.1177, imagery links, MEN_007 Street View April 20 2026. No field survey established. |
| Historical research | Crash/near-miss counts, severity, reported factors | Crowdsourced workbook supplied by Dr. Mahmoud Farrag (Ain Shams University, affiliation as supplied by team). Original workbook absent. Provider permission and preferred citation must be confirmed. |

## Files and intended use
| File | Role |
|---|---|
| data/road_features.csv | Final seven-segment input; one row per segment |
| data/historical_summary.csv | Aggregated historical evidence; eight original IDs, only seven joined for final scope |
| data/manual_observations.csv | Provenance and overrides; includes exclusion note for MEN_001 |
| data/road_segments.geojson | Source geometry, includes original scope; filtered at dashboard build |
| data/segments_scored.geojson | Final app input, seven enriched geometries |
| data/mostafa_nahas_roads.gpkg, population.gpkg | GIS source snapshots; population point samples are not the final buffer estimates |
| data/road_features_preliminary.csv | Earlier pipeline snapshot, not final assessment input |
| data/mock_road_features.csv | Synthetic testing data only |
| outputs/hybrid_assessment_results.csv | Final joined assessment table |
| outputs/risk_results.csv | Geospatial-only results, regenerated from final prepared features |
| outputs/hybrid_sensitivity_*.csv | Four hybrid weighting scenarios and summary |
| outputs/sensitivity_*.csv | Geospatial-only sensitivity outputs, distinct from hybrid |
| gis/ROADSHIELD_GIS.qgs | GIS working project; references missing/local and temporary layers, not a portable standalone QGIS project |

## Input dictionary
Join key `segment_id` (unique string); `road_name`, `road_type` (OSM category), `segment_length_m` (metres). Scored numeric fields: `speed_limit_kmh` (km/h), `lanes` (total), `junction_density`, `crossing_density`, `uturn_access_density` (per km), `population_density` (intended people/km²). Categorical: `sidewalk_status`, `lighting_status`, `land_use`. See methodology for normalization.

Context fields: `junction_count`, `mapped_crossings`, `nearby_buildings`, `nearby_shops`, `nearby_schools`, `nearby_healthcare`, `nearby_amenities`, `nearby_offices` are mapped counts; `land_use_mapping_coverage`, `building_coverage_pct` are percentages; `population_sample_raw` is a legacy point sample. Nearby features are counted in a 100 m buffer; categories can overlap. Mapped crossings within 30 m are contextual, not verified crossing density. Junctions are shared OSM vertices with selected intersecting road types, excluding same OSM ID/name; not an audited conflict inventory.

Historical fields: `historical_crashes`, `historical_near_misses`, `historical_incidents` are matched counts; `reported_incidents`, `reported_crashes`, `reported_near_misses` duplicate summary counts; `reported_injuries`, `reported_fatalities` are recorded person totals from crash records, not complete casualty estimates; `injury_records_available`, `fatality_records_available` count crash records with numeric severity; `pedestrian_involved_reports`, `bicycle_involved_reports` count flagged reports; `dominant_reported_factors`, `historical_recommendations` are descriptive text. Factors can co-occur and are not causal estimates.

Output fields: `geospatial_score`, `historical_score`, `hybrid_score`, respective coverage/class/rank fields where available; `frequency_score`, `severity_score` are 0–100, `severity_coverage` is a 0–1 fraction. `factor_scores` and `factor_contributions` describe geospatial factors; recommendations and inspection priorities are lists. GeoJSON stores structured lists/dicts; CSV serializes them as text. `incidents_per_km` and `crashes_per_km` are blank below 100 m. Historical assessment uses a separate 250 m effective length floor.

## Quality and processing
Geometry is geographic for display; spatial buffers and nearest joins use EPSG:32636. Population script masks a 100 m buffer, sums valid nonnegative raster cell values and divides by summed geodesic full-cell areas. This assumes people per cell, not density; boundary cells are not fractionally weighted. Raw product cannot be verified from ZIP. Historical matching filters IDs, coordinates and incident types, uses nearest within 50 m, and deduplicates ties. Raw workbook cannot be independently audited here.

Manual values: all seven use 60 km/h and mixed land use from corridor-level study, not segment-specific measurements. Six use 10 lanes and no sidewalks; MEN_006 uses 6 lanes and both sidewalks, with split-level ambiguity in notes. All use good lighting as a proxy for lamp presence, not verified operation. MEN_008 copies neighboring observations. Crossing/U-turn densities are blank for all; junction density is excluded from scoring for MEN_008 by the <100 m rule. Do not equate blank with absence.

## Reproduction and access
Prepared inputs suffice for dashboard build, sensitivity and tests. Full raw reconstruction additionally needs `highways.gpkg`, `osm_additional.geojson`, `osm_expanded.geojson`, `egy_population_2024.tif`, and `Incident Reports_All (1).xlsx` in data/; `prepare_real_data.py` expects `mostafa nahas roads.gpkg` while archive uses `mostafa_nahas_roads.gpkg`. Resolve filenames and source versions locally before running raw preprocessing. Typical sequence: prepare_real_data, add_population, analyze_history, apply_manual_observations, build_dashboard_data, hybrid_sensitivity. Do not overwrite final prepared inputs without a backup. QGIS sources require relinking/re-extraction. `preview_gis.py` is empty. No raw-data reconstruction was attempted.

Keep raw records private, minimize personal identifiers, and use only authorized aggregates. Private GitHub access does not itself establish redistribution permission. Confirm rights for judges and any public video, including map imagery and derived data. Do not publish original reports or exact incident coordinates. Confirm WorldPop attribution and OSM derivative database obligations before wider distribution.
