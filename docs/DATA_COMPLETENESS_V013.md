# v0.13.0 — Data Completeness and Evidence Intelligence
Date: 18 December 2026. Technical preview; not formal Alpha acceptance.

## Survey review
Archived official acquisition: [run 48992598548](https://github.com/Utpal-Mishra/IRE-INTELLIGENCE/actions/runs/48992598548), artifact 16624705745. The three CSV hashes were checked against the manifest. Reproduce the selected data with `python scripts/review_enterprise_surveys.py <extracted artifact directory>`. No raw files or private data are republished; derived, attributed published statistics only. [DETE PSI reuse terms](https://enterprise.gov.ie/en/re-use-of-public-service-info/) apply; independent rights acceptance is outstanding.

* [ABSEI 2024](https://www.enterprise.gov.ie/en/publications/annual-business-survey-of-economic-impact-2024.html): tables 1, 2, 4, 6, 9, 12, 14 and 19; six broad sectors plus published total, 2000–2024. Current-price EUR millions except employment. The anomalous extra 2025 column is explicitly excluded. Pre-2014 Irish services are estimated; suppressed observations are null. Published totals agree to within rounding (at most two units for complete sector rows).
* [AES 2025](https://enterprise.gov.ie/en/publications/annual-employment-survey-2025.html): A7 and A8, 2016–2025; 23 non-overlapping subsectors and national total. All 20 annual sector sums exactly reconcile. Total employment 325,288 and permanent full-time employment 306,679 in 2025. Different survey populations must not be joined as if equivalent.
* 2024 direct expenditure €43,314m, payroll €26,029m, exports €474,982m, value added €199,737m. Observed outcomes not causal ROI. No R&D or capex is inferred.
* Prior 2025 annual refresh and outcome contribution datasets are now included in the static observation API without replacing their series or vintages. Core 203 observations and 58 sources retain their original snapshot date.
* Impact Explorer adds selectable survey series (including sectors and totals) with units and source links; Allocation Lab adds descriptive 2024 expenditure and share context only. Seven-sector capex weights/capacity/returns remain illustrative: no one-to-one mapping from surveys.

## Open gates
2025 ABSEI, detailed sector capex and realized returns, fiscal outcomes, corporate accounts, domestic ownership history, research metrics, crosswalk validation, causal and sector model validation, formal accessibility/rights/owner acceptance and institutional pilot all remain open. No confidential or interview-specific records published. No deadline reset. Existing functionality and forecast assumptions retained.

## Verification
Build checks enforce survey vintages, row counts, headline totals and reconciliation; API and embedded data parity. Smoke, Python, Chromium and Pages verification required. The service monitor additionally checks new API payloads against live embedded data.

## Backlog reconciliation
59 of 59 open tasks reviewed against their existing acceptance descriptions (22 previously completed left unchanged). All 59 remain open; the evidence subset is partial progress, not acceptance. Public workstreams are listed in GitHub issue #7; private interview tasks remain only in Asana.
