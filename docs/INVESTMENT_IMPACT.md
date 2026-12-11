# Annual investment impact explorer — 11 December 2026

## Placement
Same component in Investment Performance and Investment Outlook. No additional navigation item. Reuses existing curated dataset; no new observations or forecasts are introduced.

## Measures
Investment: IDA annual secured project counts (2015–2025); nominal client capex (2016, 2017, 2023, 2024); signed CSO net inward FDI (2017–2024 original annual-release vintage, no mixing of revisions).
Outcomes: IDA employment, new RD&I commitments, in-house R&D, nominal GNI*, housing completions, Irish expenditure, foreign-owned agency-client direct expenditure, exports, renewable energy share and inward FDI income rate. National and broader agency outcomes are contextual, not IDA-only and not causal. RD&I commitments are not spend. GNI* level is not a real growth rate.

## Comparison
Default projects versus employment from 2015–2025 due to greater annual coverage. Indexed mode uses first common positive year as 100 separately for both series. Pre-baseline observations may appear on the same index scale. No signed or non-comparable baseline index: fall back to actual values, separate scales. Native units kept in accessible table and CSV. Negative FDI values below zero, missing bars blank; zero values distinguished in source table. No imputation. Matched observation counts and sources visible. Annual years 2000–2025 only; no partial 2026 annualisation. 
## Tests
Local syntax and mock DOM smoke passed: default index, development filter, signed-flow fallback, sparse capex/innovation, invalid dates, reset and CSV. Hosted browser tests include both views and mobile overflow. Source parity checked in smoke. Production deployment requires passing CI.
