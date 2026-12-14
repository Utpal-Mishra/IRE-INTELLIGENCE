# Annual investment impact explorer — 11 December 2026

## Placement
Dedicated Investment Impact Explorer tab (step 2 of the analytical journey). Former embedded copies in Investment Performance and Investment Outlook removed; adjacent steps link to the standalone tool. Reuses existing curated dataset; no new observations or forecasts are introduced.

## Measures
Investment: IDA annual secured project counts (2015–2025); nominal client capex (2016, 2017, 2023, 2024); signed CSO net inward FDI (2017–2024 original annual-release vintage, no mixing of revisions).
Outcomes: IDA employment, new RD&I commitments, in-house R&D, nominal GNI*, housing completions, Irish expenditure, foreign-owned agency-client direct expenditure, exports, renewable energy share and inward FDI income rate. National and broader agency outcomes are contextual, not IDA-only and not causal. RD&I commitments are not spend. GNI* level is not a real growth rate.

## Comparison
Default projects versus employment from 2015–2025 due to greater annual coverage. Indexed mode uses first common positive year as 100 separately for both series. Pre-baseline observations may appear on the same index scale. No signed or non-comparable baseline index: fall back to actual values, separate scales. Native units kept in accessible table and CSV. Negative FDI values below zero, missing bars blank; zero values distinguished in source table. No imputation. Matched observation counts and sources visible. Annual years 2000–2025 only; no partial 2026 annualisation. 
## Tests
Local syntax and mock DOM smoke passed: default index, development filter, signed-flow fallback, sparse capex/innovation, invalid dates, reset and CSV. Hosted browser tests include both views and mobile overflow. Source parity checked in smoke. Production deployment requires passing CI.

## Chart refinement — 13 December 2026
Default Auto uses annual line charts with markers and gaps (no line across missing years). Indexed mode shares a scale with reference 100; raw mode uses aligned panels; explicit dual-axis line overlay uses separately labelled, colour-matched axes and a warning that crossovers/slopes are not comparable. Optional bars retained; dual-axis bar requests fall back to separate panels. Dynamic zero-inclusive/signed scales use 1/2/2.5/5/10 tick steps and approximately 10% headroom before rounding. Tooltip includes raw unit, indexed value where applicable, status and source URL; accessible source table retained. Coverage annotation reports observed/matched years; endpoint growth shown over matched dates when comparable, relative percentage change not percentage-point difference. No new data, causal inference or forecasts. Current v0.12.0 candidate identifier retained for visual-only refinement. Precommit: 180 chart combinations checked for finite geometry, tick coverage and gap segmentation; 81 mock-DOM checks passed. Hosted validation and deployment required.

## Navigation refinement
All original plot modes, filters and CSV export retained. Investment Outlook now shows scenario trajectories and selected baseline assumptions only; Allocation Lab is the separate target-optimisation tool.
