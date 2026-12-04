# Final package verification | 4 December 2026

Reviewed uploaded GitHub archive commit marker f0e9e7c7773cbcb51f950797c2c50dc8a4a6a7c1. No application, engine, test or preprocessing source code changed. Prepared source data retained. Documentation rewritten and generated outputs refreshed with existing scripts.

Checks completed in review environment:
- `python -m pytest tests -q`: 26 passed, before and after output regeneration.
- `python -m compileall -q app.py core risk_engine scripts tests`: successful.
- `python scripts/build_dashboard_data.py`: successful, seven segments.
- `python scripts/hybrid_sensitivity.py`: successful, four scenarios.
- `python scripts/run_demo.py data/road_features.csv`: successful, geospatial-only outputs and sensitivity.

Original dashboard CSV/GeoJSON had MEN_008 at 61.57 with 82% geospatial coverage; current normalization excludes per-km factors below 100 m, producing 58.17 and 70% coverage. Rebuilding aligns the dashboard with frozen code. Original hybrid sensitivity summary contained eight segments and outdated values; replaced with current seven-segment results. No methodology changes made.

Remaining checks: Streamlit and streamlit-folium are not installed in the review runtime, so interactive UI/browser behavior was not tested here. Launch locally and check all tabs and map modes before recording. Online tiles require network access. Raw historical workbook, population raster and several OSM extracts absent; cannot independently reproduce raw processing or confirm source accuracy. QGIS project references missing/temporary layers and a different raster filename; relink if demonstrating QGIS. Confirm WorldPop product, units, license, historical provider attribution and sharing authorization. Manual assumptions require field validation. Business figures are illustrative, not quotations or measured savings. No predictive model or independent validation exists.
