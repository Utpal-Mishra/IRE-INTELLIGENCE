# Public Alpha release plan
Deadline: 2026-12-13 (user-set). Long-term 2027 roadmap remains post-alpha expansion.

| Gate | Due | Acceptance |
|---|---|---|
| v0.2.0 | Dec 4 | Expanded history, UI refinement, verified browser checks |
| v0.3.0 | Dec 6 | Regional tile interaction and live staging URL verified |
| v0.4.0 | Dec 8 | Policy register, investment cases, source review |
| v0.5.0 | Dec 10 | First scheduled acquisition verified, schema and semantic review, validated release snapshot |
| v1.0.0 | Dec 13 | Browser/mobile/accessibility, licensing, review, merge, Pages deployment and rollback verified |

Implemented: 55 observations, 29 sources, 10 case records, five policies, seven views, regional schematic tiles, historical employment and investments, policy CSV export. 21 mock-DOM interaction checks passed. Real browser test suite and scheduled workflows committed, execution not verified.

Refresh: python scripts/refresh.py reads CSO QLF01 and validates JSON-stat dimensions and numeric observations, hashes raw response, writes atomic candidate snapshot and manifest. Candidate artifacts are not public dashboard data; human review must confirm semantic mappings and licensing. Schedule runs from default branch only after merge. No live update of approved metrics until review and snapshot regeneration.

Hosting: after review, merge PR #2, enable Settings > Pages > Source: GitHub Actions, then manually run Publish reviewed dashboard on main. Verify resulting URL, browser/mobile and accessibility. No live URL or completed release asserted. If any gate fails, retain last validated snapshot, record blocker, and do not label v1.0.0 released.

## 8 December release checkpoint
v0.10.0 previous release verified: CI 48081813309, acquisition 48081813451, deployment 48081813508. v0.11.0 Phase 4 operational foundation added: source rights inventory, coverage disclosure, service monitoring and correction runbook. Formal gate remains 13 December; independent rights and accessibility review, scheduled monitoring evidence and review/acceptance remain open. No certification claimed.

## Forecasting sprint revision — 2026-12-08
Target deployment of Investment Outlook and Global Investor Discovery by 12 December after data, model-status, browser, API and deployment checks. Four-day sprint 9–12 December. Formal Public Alpha acceptance remains 13 December. See [sprint](INVESTMENT_OUTLOOK_SPRINT.md); unsupported estimates and unverified company presence must not be published as established facts.

## 13 December verification
The v0.12.0 technical candidate was deployed on 12 December (production commit 47701ae450e8389b461a3d489d6bd2de07a10654; CI 48992598475; Pages 48992598499). Scheduled service integrity 49046156396 and acquisition 49175325626 passed on 13 December; enterprise survey CSV acquisition 48992598548 passed on 12 December. Formal Public Alpha acceptance remains open. See [verified reconciliation](RELEASE_RECONCILIATION_2026-12-13.md) for precise scope and blockers. Historical entries above are retained as execution history, not current release status.
