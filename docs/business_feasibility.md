# Business and operational feasibility | ROADSHIELD
GIW26 · Proposed pilot and illustrative financial model (EGP, December 2026 planning assumptions; not supplier quotations)

## 1. Customer problem and value proposition
Road authorities must allocate limited inspection and maintenance capacity across many corridors. Disconnected GIS layers, incident reports and manual surveys make it difficult to compare locations consistently. ROADSHIELD offers a transparent, ranked inspection shortlist and evidence trail rather than an automated decision or a consumer navigation product. The pilot demonstrates how seven segments can be compared, and why a raw incident-count map differs from a hybrid priority map.

Primary prospective buyers: Cairo Governorate road/transport departments, road asset managers and engineering consultancies working for public authorities. Users: GIS analysts, traffic engineers and inspection teams. Beneficiaries: pedestrians, drivers, cyclists and local businesses. No customer commitment, market survey or procurement approval is claimed.

## 2. Delivery and funding model
Start with a paid corridor assessment pilot or university/public-sector innovation grant. Convert successful pilots into annual managed-service contracts covering hosting, data refresh, analyst support, audit exports and training. Charge per defined corridor portfolio and update frequency, not per citizen or incident. Keep sensitive data in authorized environments; use open-source software and licensed datasets. A consultancy partnership can provide field validation and procurement access. No sale of personal incident data.

Proposed package: EGP 120,000 one-time 12-week pilot, then EGP 180,000/year for a managed portfolio of up to 10 corridors, subject to data availability and agreed service scope. Pricing is a hypothesis to test with buyers, not observed willingness to pay. Field construction, enforcement equipment, formal data acquisition fees and major custom integrations are excluded and separately quoted.

## 3. Pilot cost estimate (12 weeks)
| Item | Quantity × assumed unit cost | EGP |
|---|---|---:|
| GIS/data engineering | 80 hours × 350 | 28,000 |
| Application/integration | 60 hours × 350 | 21,000 |
| Traffic engineer review | 30 hours × 600 | 18,000 |
| Field verification | 4 team-days × 2,500 | 10,000 |
| Hosting/storage | 3 months × 1,000 | 3,000 |
| Training/reporting | 20 hours × 300 | 6,000 |
| Subtotal | | 86,000 |
| Contingency | 15% × 86,000 | 12,900 |
| **Total** | | **98,900** |

At proposed pilot price 120,000, contribution before taxes and additional overhead is 21,100 (17.6%). Existing student development is sunk/in-kind; the budget estimates professional delivery, not what the team already spent. Open-source software has no assumed license fee; hosting, labor, data rights and support still cost money. Verify local quotes, tax treatment, inflation and procurement requirements before contracting.

## 4. Annual operating model and break-even
Assume shared annual fixed costs of 240,000: maintenance/security 120,000; base hosting/backups 36,000; administration/training/sales 60,000; contingency 24,000. Variable delivery cost per annual client 90,000: data refresh/QA 36,000; engineering review 30,000; field checks 18,000; incremental hosting 6,000. Revenue per client 180,000; contribution 90,000. Break-even = ceiling(240,000/90,000) = 3 clients.

| Annual clients | Revenue | Total cost | Operating surplus/(loss) |
|---:|---:|---:|---:|
| 1 | 180,000 | 330,000 | (150,000) |
| 3 | 540,000 | 510,000 | 30,000 |
| 5 | 900,000 | 690,000 | 210,000 |

If price falls 20% to 144,000, break-even rises to 5 clients; if variable costs rise 25% to 112,500, break-even rises to 4. These are simple steady-state scenarios, not forecasts; exclude taxes, financing, major data licensing and capital expenditure. Pilot and annual budgets are separate phases, not additive revenue assumptions.

## 5. Buyer-side measurable benefits
Illustrative planning case: 100 segment reviews per quarter, 2 analyst-hours per review today versus 1 hour with prepared evidence, at 350 EGP/hour. Annual time value = 100 × 4 × (2−1) × 350 = 140,000 EGP. If the service also avoids 20 redundant field visits/year at 2,500 EGP each, additional value = 50,000; total 190,000 vs annual fee 180,000, illustrative net benefit 10,000 (5.6% of fee). Without visit savings, time value alone does not cover the fee. At the assumed visit savings, break-even time saved is 0.93 hours/review. Avoid double counting staff time included in visit costs. These are hypotheses to measure, not achieved savings; no crash reduction or monetized casualty benefit is claimed. Inspection visits required for safety must not be skipped.

## 6. Implementation and accountability
| Phase | Timing | Deliverable / gate |
|---|---|---|
| Data agreement and baseline | Weeks 1–2 | Authorized sources, scope, existing review-time baseline |
| GIS preparation and QA | Weeks 3–5 | Segment inventory, verified attributes, coverage review |
| Dashboard deployment | Weeks 6–8 | Access-controlled prototype, reproducible outputs, staff training |
| Field review and evaluation | Weeks 9–12 | Engineer checks shortlist, logs disagreements, evaluates costs and usability |
| Scale | After acceptance | More corridors, scheduled refreshes, formal records, separate predictive research |

Roles: authority owns decisions and data permissions; GIS analyst maintains geometry and provenance; engineer validates interventions; software team maintains dashboard, security and backups; business lead manages contracts, costs and KPIs. Monthly data refresh where sources allow; quarterly review and versioned audit trail. Proposed operational targets: 100% traceable segment IDs, 100% of high-priority segments reviewed by an engineer, 25% reduction in median evidence-preparation time, documented coverage and field agreement. Establish baseline before measuring. Longer-term crash outcomes require exposure-adjusted before/after evaluation with comparison sites; not a short pilot success claim.

## 7. Risks and mitigation
Data access: formal agreements and aggregate-only sharing. Bias: formal crash and exposure data plus field audits. Operational safety: human review, no automatic interventions. Procurement: small pilot and staged acceptance. Hosting/security: role-based access, backups, retention controls and approved deployment; these are proposed production capabilities, not implemented in current local app. Scaling: consistent segmentation and shared normalization reference; avoid comparing separately normalized historical scores as absolute risk. Inflation: obtain quotes and reprice periodically.

## 8. Video takeaway
A modest, measurable pilot can test whether transparent prioritization saves analyst time and improves inspection targeting before authorities commit to larger contracts. The commercial model is managed decision support, not accident prediction or sale of data.
