# Historical Evidence & National Impact Intelligence — v0.18.0
Review: 19 December 2026. Core snapshot date remains 8 December 2026.

## Integration
- CSO Measuring Ireland's Progress 2026, Economy, Table 2.1 and Figures 2.11/2.13: 11 annual observations for each of 10 measures (110 values), including GDP, GNI, GNI*, GNI* per capita, GNI*/GDP, total/male/female employment rates and Ireland/EU27 unemployment rates. Monetary values nominal; 2025 accounts subject to revision.
- CSO New Dwelling Completions Q3 2026, Table 1: 47 quarter rows and 11 full-year rows, each with single/scheme/apartment/total (232 values). Quarterly and annual are different grains and must not be added together. No Q4 or annual 2026 observation. Annual sums reconcile by dwelling type and total.
- Source links and measurement definitions are in data/historical-impact-2026.json. The historical module is mirrored into the canonical snapshot and the observations and dedicated historical APIs. Build and live health check enforce equality.
- Existing original-vintage core housing 2025 (36,246) is preserved for benchmark reproducibility, new vintage (36,215) reconciles to the annual refresh. Likewise, national income series are labelled according to their respective release vintage. No core or prior forecast model is silently revised.
- Overview shows consistent national historical plots, National development adds annual and same-quarter dwelling type history and quarterly totals, Impact Explorer offers historical national outcomes, Allocation Lab provides descriptive national context without changing weights or optimisation.
- Existing 20 views, original profile/sector, corporate, survey, forecast and evaluation modules preserved.

## Open research and acceptance gates
2025 ABSEI not verified during this review; retain 2024 ABSEI and 2025 AES. Historical local authority maps and infrastructure joins, complete company and investment history, realised capex, ownership/financial geography, causal sector/company-level public outcomes, independent calibration/validation and institutional/public alpha acceptance remain open. No user adoption, policy endorsement or return on investment is inferred. The national measures are not project or investor effects.

## Release gate
Local schema/reconciliation, JavaScript smoke and Python tests must pass. PR hosted browser and build checks precede merge. Production gate checks exact deployed HTML SHA-256, API, manifest and historical endpoint parity. Independent acceptance remains open regardless of technical release.
