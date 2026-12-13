# v0.12.0 integrated decision-support candidate — 12 December 2026

## Release scope
The 19-view v0.11.1 production release (main 5e3805573102b31586058b374c2ecf006dfcb47f, Pages run 48780615535) passed the hosted deployment job. This candidate consolidates remaining implementable analytical features before the 13 December formal Public Alpha gate; it is not v1.0.0 acceptance.

## Implemented
- Investment Impact Explorer and Investment Allocation Lab remain fully interactive, with historical data and conditional scenarios separated.
- National project count benchmark: 2015–19 initial training; expanding rolling origins predict 2020–24; choose model by validation MAE, then evaluate withheld 2025. Trailing three-year mean MAE 6.0667 projects, RMSE 6.9458, bias +5.1333; 2025 forecast 241.3333 versus actual 323, error −81.6667 (25.28%). Original release vintages, not a contemporaneous vintage reconstruction. 2026 history-only benchmark 268.3333, excluding H1, is explicitly not an operational forecast. The poor holdout and sparse capital series preclude validated forward projections. Python build independently checks rolling predictions, selection and abstention.
- Investment effectiveness: 2023–24 nominal Irish spending, reported in-house R&D and gross exports relative to IDA client capex; descriptive intensity, not causal return, profit or additional jobs per project. No automatic transfer to sector weights.
- Three official 2025 sector employment observations, from DETE 12 February 2026: medical devices 47,112 (+3.3%), financial services 43,282 (+2.7%), chemicals 47,771 (+4.4%). Scope covers agency-client firms of both ownership groups, not IDA-only and not the seven planning sectors. Source: https://www.enterprise.gov.ie/en/news-and-events/department-news/2026/february/202602122.html. No direct weight calibration.
- Investor opportunity worksheet: eight criteria, weights sum to 100; missing ratings never substituted; score withheld until all rated plus user-reported evidence review and feasibility gate. Worksheet scores never qualify a prospect. Seven public research records remain unqualified; no legal-entity absence asserted.
- Client transformation worksheet: discovery, readiness, feasibility, pilot and scale stages, explicit gate and next action, local export. User-entered assumptions are not verified client information.
- Release readiness and supplemental lifecycle source inventory: nine links; source-specific rights and independent semantic review outstanding. Core 58-source inventory unchanged.
- Static API /api/v1/forecast.json (nine conditional horizon/scenario combinations, national count model evaluation), /api/v1/prospects.json (research records), and updated observations.json. Build and live service monitor verify parity. The forecast endpoint's capex aggregates are rounded to six decimals, so sums may differ slightly.
- Candidate-only enterprise survey acquisition, official ABSEI 2024 foreign-owned CSV, table dictionary, AES 2025 foreign-firm CSV. Government publication pages verified; direct retrieval unsuccessful in authoring session. Weekly Monday 08:15 UTC and relevant main pushes; inspect encoding, CSV structure, hash, and archive with review-only manifest. Candidate acquisition failure does not invalidate the reviewed public snapshot. No automatic publication. Sources: https://enterprise.gov.ie/en/publications/annual-business-survey-of-economic-impact-2024.html and https://enterprise.gov.ie/en/publications/annual-employment-survey-2025.html.
- Production gates: local JavaScript smoke, Python validation/unit checks, Chromium regressions and responsive checks, static API parity, deployed HTML hash against manifest, version-specific verification. Production success must be verified from actual workflow logs.

## Phase and version disposition
| Gate | Functional disposition | Unresolved acceptance |
|---|---|---|
| v0.1–0.3 | Overview, history, regional tiles, public Pages | More comparable county data, actual boundary map |
| v0.4 | Policy catalogue, investment records, performance and retention | Comprehensive policy delivery and audited company outcomes |
| v0.5 | CSO acquisition, review manifests; enterprise candidate adapter | Actual new-source runs, semantic mapping, rights and promotion approval |
| v0.6–0.11.1 | National development, research, service assurance, outlook, impact, allocation | Empirical capacity and returns, source-wide audit |
| v0.12.0 | Integrated analytics, model evaluation and assessment tools | Hosted validation/deployment, independent review |
| v1.0.0 | Public Alpha acceptance target 13 Dec | Owner approval, source-specific rights, independent methodology/accessibility/security and tested rollback |
| Post-Alpha Phases 2–4 | Technical foundations already deployed | Stakeholder research, pilots, governance, service funding, comprehensive validation |

## Explicit blockers
Full comparable historical sector series, lawful corporate registry/group/account verification, 20–100 qualified prospects, verified local grid/water/skills capacity, measured client outcomes, independent licence/accessibility/methodology review, causal evaluation, actual institutional partners and funding are not completed. No fabricated numbers, records or approval. No external outreach.

## Demo and recovery
Open the public app; start Overview, Investment Performance (Impact Explorer), Investment Outlook (Allocation Lab and count model benchmark), Sectors and Investor Discovery, Strategy Lab transformation, Service Assurance for limitations. Export JSON/CSV for reproducible evidence. Use the downloaded index.html as offline fallback (source links need internet). Recovery: retain previous verified commit 5e3805573102b31586058b374c2ecf006dfcb47f; if release fails, leave last deployed version live. A rollback drill should use a separate controlled test environment; no destructive production rollback claimed. Track actual CI and Pages run evidence in Asana before closing delivery tasks.

## 13 December verification
The v0.12.0 technical candidate was deployed on 12 December (production commit 47701ae450e8389b461a3d489d6bd2de07a10654; CI 48992598475; Pages 48992598499). Scheduled service integrity 49046156396 and acquisition 49175325626 passed on 13 December; enterprise survey CSV acquisition 48992598548 passed on 12 December. Formal Public Alpha acceptance remains open. See [verified reconciliation](RELEASE_RECONCILIATION_2026-12-13.md) for precise scope and blockers. Historical entries above are retained as execution history, not current release status.
