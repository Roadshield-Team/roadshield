# ROADSHIELD
**Geospatial road safety assessment and preventive intervention prioritization**  
GIW26 Geospatial Innovation Hackathon · Track 1: Improving Urban Mobility in Greater Cairo

ROADSHIELD helps transport engineers and road authorities decide where to investigate safety concerns first. The prototype combines mapped infrastructure, surrounding population, manual observations and historical incident evidence in an explainable interactive dashboard. It is not an accident prediction system or a navigation application.

## Pilot results
Seven selected segments of Mostafa El Nahas Street, Nasr City, Cairo (3.66 km of selected geometry). MEN_001 was excluded because it belongs to a different residential street. The included segments contain 43 matched reports (39 crashes, 4 near misses), with 51 recorded injuries and 9 recorded fatalities; severity reporting is incomplete.

| Segment | Hybrid priority (0–100) | Class | Rank |
|---|---:|---|---:|
| MEN_007 | 75.66 | High | 1 |
| MEN_002 | 63.68 | Medium | 2 |
| MEN_006 | 61.44 | Medium | 3 |
| MEN_004 | 59.58 | Medium | 4 |
| MEN_008 | 58.17 | Medium | 5 |
| MEN_005 | 45.51 | Medium | 6 |
| MEN_003 | 43.40 | Medium | 7 |

Mean geospatial factor coverage: 80.29%; mean hybrid weighted coverage: 86.80%. Coverage measures input availability, not accuracy. MEN_007 remains first in all four tested hybrid weighting scenarios; six of seven classifications remain unchanged.

## Run locally
From the extracted project root, using Python 3 and a virtual environment if possible:

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
Open the local URL printed by Streamlit. The dashboard reads the included `data/segments_scored.geojson`; internet access is needed for online basemap tiles. Use the segment selector and map modes, Risk Analytics and Methodology tabs. No raw incident workbook is needed to launch the prepared dashboard.

## Reproduce the assessment from prepared inputs
```sh
python scripts/build_dashboard_data.py
python scripts/hybrid_sensitivity.py
python -m pytest tests -q
```
Optional geospatial-only analysis: `python scripts/run_demo.py data/road_features.csv`. Running `run_demo.py` without arguments uses synthetic data and overwrites the geospatial-only outputs; it does not update the dashboard. Raw-data preprocessing requires additional source files and GIS path repair; see data documentation.

## Documentation
- [Methodology](docs/methodology.md): frozen scoring rules, limitations and future research.
- [Data documentation](docs/data_documentation.md): sources, provenance, schema and access restrictions.
- [Sensitivity report](docs/sensitivity_report.md): regenerated scenario results and interpretation.
- [Business and financial feasibility](docs/business_feasibility.md): proposed pilot, funding and cost assumptions.
- [Verification report](docs/verification.md): checks, output refresh and remaining limitations.

## Acknowledgments and data rights
Historical crash and near-miss research data were provided by Dr. Mahmoud Farrag, Department of Civil Engineering, Faculty of Engineering, Ain Shams University (affiliation as supplied by the team; confirm preferred attribution). This acknowledgment does not imply endorsement. Raw incident records are not included. Share derived data only with the provider's authorization. Road and urban features: © OpenStreetMap contributors ([copyright and ODbL](https://www.openstreetmap.org/copyright)). Population: WorldPop ([source](https://www.worldpop.org/)); confirm exact raster release, units and license. Manual inputs cite the El-Nahas axis study ([DOI](https://doi.org/10.21608/ERJENG.2023.208786.1177)) and imagery observations; see provenance notes.

## Roadmap
Expand to more Cairo corridors, collect verified infrastructure and formal crash/exposure records, and eventually develop a separately validated predictive AI model estimating conditional crash probability over a defined exposure and time horizon. No such model is trained or deployed in this prototype.

**Evidence first. Prevention always.**
