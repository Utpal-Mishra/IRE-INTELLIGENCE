# Release reconciliation — 13 December 2026

## Actual status at deadline
The four-day sprint produced a publicly deployed **v0.12.0 technical candidate** on 12 December 2026. Production commit: 47701ae450e8389b461a3d489d6bd2de07a10654. This is not a formal v1.0.0 acceptance. The user-set Public Alpha deadline remains 13 December; the gate is open and at risk. Do not backdate approvals, change the deadline or call the full programme complete.

## Verified technical evidence
- 19 application views, 203 core observations, 58 core source records; supplemental lifecycle and sector evidence kept separately.
- [CI run 48992598475](https://github.com/Utpal-Mishra/IRE-INTELLIGENCE/actions/runs/48992598475): successful build/JS tests, 15 Python unit tests, 11 Chromium browser tests.
- [Pages run 48992598499](https://github.com/Utpal-Mishra/IRE-INTELLIGENCE/actions/runs/48992598499): successful validation, deployment, live verification. Production URL https://utpal-mishra.github.io/IRE-INTELLIGENCE/.
- Public static API: /api/v1/observations.json, /api/v1/forecast.json, /api/v1/prospects.json. Nine scenario/horizon combinations (3/5/10 years × 3 scenarios); seven research records, none qualified.
- [Scheduled service integrity 49046156396](https://github.com/Utpal-Mishra/IRE-INTELLIGENCE/actions/runs/49046156396): 13 Dec 00:32:06 UTC, passed on live 0.12.0. Scheduled execution is now observed; no rollback drill claimed.
- [Scheduled CSO acquisition 49175325626](https://github.com/Utpal-Mishra/IRE-INTELLIGENCE/actions/runs/49175325626): 13 Dec 22:54:32 UTC, eight datasets, 31,560 numeric candidate values, no failures. Candidate-only; ABS03 10,246. Scheduled execution is now observed; exact timing is not guaranteed by GitHub.
- [Enterprise survey acquisition 48992598548](https://github.com/Utpal-Mishra/IRE-INTELLIGENCE/actions/runs/48992598548): 12 Dec successful retrieval of official ABSEI 2000–2024 foreign-owned CSV (381 nonempty rows), ABSEI table dictionary (28), AES 2016–2025 foreign-firm CSV (157). These are file rows, not economic observation counts; semantic/rights review still needed. Raw files are not automatically published.

## Sprint disposition
- Historical and sector evidence: existing 2015–25 annual IDA project series, rounded ABSEI history, three supplemental sector employment observations, newly acquired enterprise survey candidates. Comparable sector capex/returns, deflator and complete historical crosswalk not complete.
- National model evaluation: last-year, trailing three-year mean and three-year drift, rolling 2020–24 validation and independent 2025 holdout. Selected trailing mean MAE 6.07, RMSE 6.95, bias +5.13 projects on validation; 2025 predicted 241.33 vs 323 actual, error −81.67 (25.28%). Abstain from validated forward projections; capex and sector forecasts unavailable, conditional scenarios explicitly labelled. Baseline evaluation deliverable completed, not a validated decade model.
- Investment Impact Explorer and Allocation Lab: implemented and deployed. Annual comparison with native units, indexed comparison where valid, focused/diversified sector allocations with capacity assumptions. No actual sector ROI or independently measured capacity.
- Investor Discovery: seven research records, six unknown presence and one announced Irish project, gated user-entered scoring. Target 20–30 screened research leads not met. No registry/legal absence claim, no qualified prospects or investment probabilities. 
- Client transformation worksheet: implemented, user-supplied evidence and readiness gates, pilot/scale and local export. Actual client outcomes and any missing funding/partner design checks remain open.
- Lifecycle: startup, retention and industry views deployed; initial seven startup milestones and five events for four companies, not full registries; no comparable target/actual delivery pairs or causal Brexit attribution.
- Formal Alpha: owner acceptance, independent methodology, source-specific rights, accessibility/security assessment and controlled rollback remain unverified. Interview/demo approval is separate. Retain v0.12.0 label; do not mark v1.0.0 released.

## Project control
Reconcile Asana task notes against the above verified evidence, preserving original due dates and explicitly keeping incomplete acceptance criteria open. Project-level header currently 31 March 2027, distinct from user-set Alpha task 13 December 2026; available integration does not expose a project-level due-date edit. No new product feature or formal approval is implied by this documentation update.
