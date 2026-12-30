# IRE INTELLIGENCE
Ireland's Economic, Innovation & National Development Intelligence Platform

An independent public-interest initiative to connect Ireland's economic performance, investment, innovation, infrastructure, environmental sustainability and societal well-being with transparent, reproducible evidence.

**Status:** Integrated decision-support technical candidate (v0.22.0); production release recorded verified 20 December 2026. Formal Public Alpha acceptance remains open; 13 December target has passed. See latest reconciliation. This is not an official Irish Government, IDA Ireland or other agency product. No endorsement, partnership or confidential access is implied.

## Mission
Help residents, policymakers, enterprises, researchers and prospective investors understand Ireland's past, present and possible futures, and assess development opportunities and trade-offs.

## Product
- Public Explorer: national and regional indicators, local development, investment, jobs, housing, infrastructure, health access, climate and well-being.
- Investment & Innovation: FDI, indigenous enterprise, RD&I, sector and partner ecosystems, technology transformation.
- Policy Observatory: versioned national and EU targets, spending, milestones, outcomes and evaluation.
- Strategy Lab: explainable opportunity assessments and conditional scenarios, not automatic decisions.
- Open Evidence: source URLs, dates, methods, revisions, reusable licensed data and corrections.

## Principles
Official data first; distinguish actuals, announcements, commitments, targets and scenarios. No causal claims without a defensible design. Never invent investor intent or confidential project pipelines. Publish only licensed data, preserve statistical disclosure controls, use accessible interfaces, and disclose uncertainty and limitations. Public access should not require an account for basic research.

## Roadmap
- December 2026: focused evidence-backed prototype.
- Q1 2027: reproducible data pipelines, public alpha, accessibility and stakeholder discovery.
- Q2 2027: regional and societal intelligence, policy observatory, public beta.
- H2 2027: validated scenarios, partner discovery, research API and pilot evaluation.
- 2028 onward: institutional collaboration and service maturity, subject to funding, feedback and independent review.

See [product charter](docs/PRODUCT_CHARTER.md), [architecture and governance](docs/ARCHITECTURE.md), [roadmap](docs/ROADMAP.md), [source register](docs/SOURCES.md).

## Development
Open `index.html` directly in any modern browser after downloading it; no installation, API credentials, server, or internet connection required for dashboard interactions. Internet access is needed for original source links. Alternatively run `python -m http.server 8000` from the repository root and open `http://localhost:8000/`.

Current preview includes nineteen views, 203 observations, ten selected announcements, eight regional growth rates, 58 source records, seven policy entries, citizen outcomes and domestic enterprise, a strategy target monitor, and two scenario tools. Evidence snapshot is 2026-12-08; reporting periods vary. `data/phase0-snapshot.json` is the reviewable snapshot embedded in the HTML; edits must update both and pass reconciliation checks. Run `node tests/smoke.mjs` for source checks and mock-DOM interaction tests. Seven CSO dataset candidate ingestion, reproducible snapshot build, browser test suite and GitHub Actions workflows are implemented but hosted runs must be verified. Candidate data must pass semantic review before publication. Previous v0.6.0 Pages workflow succeeded; verify each new release in Actions. Licensing of software and each dataset remains subject to review. See [Phase 0 release notes](docs/PHASE_0.md).

## Accelerated release deadline — 13 December 2026
See [release plan](docs/ALPHA_RELEASE.md). Public Alpha is a gated delivery milestone, not a claim that all subsequent national-development features are complete.

## Phase 1 integration
See [Phase 1 delivery and governance](docs/PHASE_1.md). Preview deployment automatically requires successful data, scripted and Chromium tests on main. Enable GitHub Pages with GitHub Actions as publishing source; see Settings → Pages. The project is independent and does not represent Irish Government or IDA Ireland. Report corrections through repository issues.

## Phase 2 and 3
National development includes all 31 local authorities' Q3 2026 housing completions, climate/energy, well-being, public health waiting list and peer comparisons. Foresight includes a revised-vintage dwelling forecast backtest and conditional NPV sensitivity. Research hub includes six documented relationships, keyword search, CSV/JSON exports and a static read-only JSON endpoint. See [implementation](docs/PHASE_2_3.md). No causal effects, official forecasts, ongoing partnerships or full county boundary coverage asserted.

## Investment performance
Annual FDI transactions and income-to-position rates, actual IDA client expenditure, exports, R&D and capex, retention and expansion, immediate/ultimate investor comparison and corporate group evidence with annual filters. Announced values and actual audited spending are separate; project values not additive across currencies. See [methodology](docs/INVESTMENT_PERFORMANCE.md).

## Phase 4 service foundation
See [service governance and runbook](docs/PHASE_4.md). The Service assurance view exposes source review status and missing financial evidence. A daily service probe checks published HTML, manifest and API parity; no uptime guarantee or institutional endorsement. Formal Alpha still pending acceptance.

## Planned: investment outlook 2027–2036
[Development plan](docs/INVESTMENT_OUTLOOK_PLAN.md), [illustrative assumptions](data/planning/investment_outlook_seed.json), [preliminary investor research leads](data/planning/investor_watchlist_seed.json). Reproduce the illustrative scenarios with `python scripts/investment_outlook_seed.py`. These are planning artifacts, not deployed forecast modules, validated estimates or confirmed investor pipeline.

### Accelerated investment outlook delivery
[Four-day delivery sprint, 9–12 December 2026](docs/INVESTMENT_OUTLOOK_SPRINT.md) supersedes the earlier 2027 implementation dates. Target: integrated and tested Investment Outlook and Global Investor Discovery modules; empirical forecasts only where supported, otherwise labelled scenarios. Existing Public Alpha target 13 December remains unchanged. This is a plan update, not a claim of implementation.

## 9 December sprint checkpoint (v0.11.1)
Day 1 evidence and conditional scenario preview: Investment outlook and Investor discovery views; see [execution log](docs/SPRINT_DAY_1_2026-12-09.md). Model fitting, exact sector data and registry matching remain pending.

## Investment lifecycle layout (9 December 2026 candidate)
Grouped decision-first navigation, sector timeline and opportunity explorer, investment-year filtering, indigenous startup directory, retention/exit and Brexit evidence and three-year scenario horizon. See [layout contract and implementation log](docs/INVESTMENT_LIFECYCLE_LAYOUT.md). The supplemental evidence is separate from the original 58-source core inventory, with independent source identifiers in the canonical snapshot and static API. Selected records only; no verified company-level delivery gaps, validated sector forecasts or qualified investor pipeline yet. Release remains subject to tests and deployment evidence.

## Sector allocation lab (9 December 2026)
Conditional 3/5/10-year capital target optimiser with scenario baseline, editable headroom and return preference indices, explicit numerical weights, minimum-sector and diversified paths, shortfall disclosure, annual schedules and JSON export. See [allocation methodology](docs/SECTOR_ALLOCATION.md). Uses assumed capex shares and neutral return defaults; not measured sector ROI, new FDI or validated forecasts. No canonical historical data modified.

## Annual investment impact explorer (11 December 2026)
Investment Performance and Investment Outlook now include historical annual grouped bars, investment measure (projects, client capex or signed net inward FDI), ten outcome filters, indexed common-year comparison or separate native-unit panels, date range, coverage counts, source table and CSV. Default is projects versus IDA employment for coverage. Missing years remain blank; signed series fall back to raw scales. No causal inference or forecasts. See docs/INVESTMENT_IMPACT.md.

## v0.12.0 candidate — 12 December 2026
National project count rolling-origin benchmark with separate 2025 holdout, descriptive investment intensity, gated investor assessment worksheet, client transformation readiness worksheet, supplemental source inventory and release readiness. Existing investment impact and allocation tools preserved. See [candidate handover](docs/ALPHA_CANDIDATE.md). Independent evidence, rights, accessibility, operational and institutional gates are still open. Three official sector employment indicators are supplemental evidence (not IDA-only); no company qualification asserted.

Dedicated read-only [forecast endpoint](api/v1/forecast.json) (nine conditional scenario combinations and count model benchmark) and [prospect endpoint](api/v1/prospects.json) (unqualified public research records). Enterprise survey candidate acquisition runs on relevant main pushes and weekly; no automatic publication. Source retrieval/semantic review remain gates.

## Current verified production release — 13 December 2026
v0.12.0 technical candidate deployed 12 December. [Release reconciliation](docs/RELEASE_RECONCILIATION_2026-12-13.md) records successful CI/Pages and scheduled monitoring/acquisition. Forecast and prospect API endpoints are live. Conditional scenarios only; no formal v1.0.0 approval, qualified investor pipeline, or independent certification. Earlier release descriptions above are historical.

## Analytical journey navigation
20 views; the six decision modules appear together in this exact order: Investment Performance → Investment Impact Explorer → Investment Outlook → Investment Allocation Lab → Investor Discovery → Strategic Transformation Lab. Overview shortcuts and previous/next actions follow this sequence. Outlook compares all three conditional scenario trajectories; Allocation Lab alone contains the target simulator. Data and API unchanged. See [navigation notes](docs/ANALYTICAL_JOURNEY.md).

## Website chart refinement
Shared signed bar and trend chart system, rounded dynamic axes, separate partial periods, target styling, source-linked contextual notes, holdout/NPV and authority comparisons. Existing data and API unchanged. See [visualisation notes](docs/VISUALISATION_STANDARD.md).

Navigation: four primary categories with one active horizontal child row. All 20 views remain available, including the ordered six-step analytical journey. Each category remembers the last viewed page for the current browser session.

A site-wide investor ticker above the footer displays 12 distinct companies from the existing documented investment and expansion records, links to the underlying sources, and supports hover/focus pausing, keyboard Space or non-link strip click to toggle motion, and reduced motion; no visible pause button. Announcements are not represented as audited realised expenditure.

Investor ticker logo cards use locally bundled source-attributed assets, with fallback company names and the existing investment source links. See assets/logos/credits.json and docs/INVESTOR_TICKER.md.

## v0.13.0 — Data Completeness and Evidence Intelligence

Reviewed foreign-owned AES 2016–2025 and ABSEI 2000–2024 survey subset in canonical snapshot, Impact Explorer and API; Allocation Lab displays descriptive expenditure context without changing assumed weights. [Evidence audit](docs/DATA_COMPLETENESS_V013.md). Formal acceptance remains open.

## v0.14.0 — Investment Lifecycle and Corporate Intelligence

Selected 7 investment cohorts, 18 filing-listed Irish entities and 4 startup financing milestones. New registers supplement existing lifecycle views and are linked to 16 public sources; precise versus approximate job evidence, potential funding and legal entity gaps explicitly retained. [Evidence audit](docs/CORPORATE_INTELLIGENCE_V014.md). Formal acceptance remains open.

## v0.15.0 — Predictive and Forecasting Intelligence

104 enterprise survey series screened at 1, 3, 5 and 10 years against a chronological holdout. Experimental outcome benchmarks only; failure/insufficient history withholds estimates; no validated capex weights or forecasts. [Methodology](docs/PREDICTIVE_INTELLIGENCE_V015.md).

## v0.16.0 — Strategic Investment Optimisation Intelligence

Adds an explicitly conditional, multi-objective comparison in the Allocation Lab with actual-delivered concentration constraints, capacity stress and transparent preference trade-offs. Existing historical evidence and models are unchanged. No measured sector weights, outcome coefficients or policy recommendations are asserted. See [methodology](docs/STRATEGIC_ALLOCATION_V016.md).

## v0.17.0 — Investment, Client & Sector Transparency Intelligence

Explore linked selected project/cohort and financing records, company profiles, editorial themes and published survey sectors in Investment. The profile register includes source-linked geographic financial disclosures and explicit missing outcomes. Not a complete national register or confirmed IDA client list. See [profile methodology](docs/PROFILE_INTELLIGENCE_V017.md).

### v0.17.1 — Institutional interface refresh
Compact visual shell, curated cross-section/profile search, profile evidence summaries, consistent semantic styling and responsive layouts. All existing evidence and analytical views remain intact. See [release scope](docs/INSTITUTIONAL_UI_V0171.md).

### v0.17.2 — Adaptive visual intelligence and evidence comparison
Responsive shared line plots, source-qualified two-record comparison, official survey overlays, regional evidence layers and local-authority drill-through. See [release scope and limits](docs/VISUAL_WORKBENCH_V0172.md).

## v0.18.0 — Historical Evidence & National Impact Intelligence

Adds an independent historical national context register (342 published measure-period cells, including annual and quarterly housing grains), national source-linked charts, expanded annual Impact Explorer factors, and descriptive Allocation Lab context. Original core observations and predictive model vintage are preserved; the new housing vintage is explicitly separated. See [review and release gates](docs/HISTORICAL_IMPACT_V018.md). No causal attribution, new sector weights, or formal acceptance is asserted.

## v0.19.0 — Corporate Performance, Investment Delivery & Accountability Intelligence

Four additional project/cohort profiles and three companies, 14 supplemental source-linked milestones, 16 issuer financial observations, and five years of national fiscal concentration context. Site or country employment stocks, announced lower bounds and reported facility values do not become matched hiring or actual expenditure. [Evidence audit and scope](docs/ACCOUNTABILITY_V019.md). Formal acceptance remains open.

### v0.20.0 Regional investment and infrastructure readiness
Eight NUTS 3 regional histories (2016–2024), 26 county profiles, reconciled housing completions, selected project links and selected water indications. Regional feasibility evidence is available from the Allocation Lab without a site suitability score. See [method and evidence limits](docs/REGIONAL_READINESS_V020.md) and [regional API](api/v1/regional-readiness.json).

### v0.21.0 Public value and socioeconomic outcomes
Compare Irish- and foreign-owned enterprises across 2023–2024 by sector and ownership geography; separate agency-assisted domestic expenditure evidence and explicit outcome gates. See [method and evidence limits](docs/PUBLIC_VALUE_V021.md) and [public value API](api/v1/public-value.json).

### v0.22.0 Economic resilience and dependency risk
Observed trade, employment and fiscal exposure with explicit denominators and an isolated conditional stress-test calculator. See [method and evidence limits](docs/RESILIENCE_V022.md) and [resilience API](api/v1/resilience.json).

## Dashboard Plan Part 2 — Proposed AI intelligence workstream (20 December 2026)
Governed multi-source RAG and MCP-enabled deterministic analytical tools, optional AI research copilot and source-linked news/policy event intelligence. The existing public dashboard remains unchanged; no AI features built/deployed by this documentation update. [AI architecture and rollout plan](docs/AI_RAG_MCP_PLAN.md) · [Development and decision log](docs/DASHBOARD_PLAN_PART2_LOG_2026-12-20.md).

### Private AI workflow prototype (v0.23.0-dev)
A local, read-only workflow now indexes selected existing dashboard records with SQLite FTS5, verifies source references, and exposes six analytical tools using real MCP stdio transport. The optional local model planner is unverified and disabled by default; no new generative AI, vector index or public AI deployment. See [prototype guide](docs/AI_WORKFLOW_PROTOTYPE.md). Current public dashboard version remains v0.22.0.

### Curated evidence relationships (v0.24.0-dev)
Read-only exact entity resolution and one-hop relationship traversal over published project, listed-entity, milestone and partnership records. Eight MCP tools including two graph tools; unresolved legacy references remain candidates. Public dashboard stays v0.22.0; no hosted AI service or public copilot. See [relationship implementation and gates](docs/AI_RELATIONSHIPS_V024.md).

### Private v0.33–v0.34 investment research

The combined private development candidate adds source-linked corporate financial
series, matched-cohort delivery tracking, county/region infrastructure research,
and survey-specific sector views. Run `python -m ai_workflow.intelligence_eval`
for local MCP parity and see [the stage notes](docs/AI_PRIVATE_DEVELOPMENT_V033_V034.md).
The public dashboard and evidence snapshot remain unchanged.

### Private v0.35–v0.36 opportunity and unified research

The next private candidate introduces selected opportunity dossiers, separate
conditional project/capex sensitivities, retrospective holdout checks and an explicit
multi-MCP research packet. See [stage notes](docs/AI_PRIVATE_DEVELOPMENT_V035_V036.md).
Run `python -m ai_workflow.unified_eval` for actual local tool verification.

### Private v0.37–v0.38 actionable research and controlled beta

Explicit research mandates, source-linked dependency-ordered due diligence, read-only targeting MCP routes, and local controlled-beta rehearsal with independent human gates. Participant access and production promotion remain disabled. See [stage notes](docs/AI_PRIVATE_DEVELOPMENT_V037_V038.md).

### Private v0.39–v0.40 monitoring and beta operations

Evidence-maintenance queues and explicit local snapshot comparison, read-only monitoring MCP, structured local issue and incident rehearsal with deny-by-default role labels. Actual participant authorization and persistent hosting remain withheld. See [stage notes](docs/AI_PRIVATE_DEVELOPMENT_V039_V040.md).

### Private v0.41–v0.42 measured intelligence quality

Scope-aware hybrid retrieval, paired developer benchmark, evidence coverage and source portfolio review, unresolved conflict queue and real-MCP decision-task evaluation with independent operator handoff. No external source acquisition or participant access. See [stage notes](docs/AI_PRIVATE_DEVELOPMENT_V041_V042.md).

### Private v0.43–v0.44 source-checked evidence and independent holdout

Selected published statistics form a separate candidate layer with attribution, explicit vintages and no canonical promotion. CRO open-data resource metadata and normalized local extract validation address financial evidence gaps; no company account rows imported. Two-phase independent-label commitment, question-only prediction and replay-verified scoring support an external reviewer without granting participant access. See [stage notes](docs/AI_PRIVATE_DEVELOPMENT_V043_V044.md).
