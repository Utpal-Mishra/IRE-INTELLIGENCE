# Investment lifecycle information architecture — 9 December 2026

Status: implemented on feature branch; browser, Python, release and public deployment gates pending. Core snapshot 2026-12-08, lifecycle supplement reviewed 2026-12-09. Independent public-interest prototype, not an IDA Ireland product or confidential investment pipeline.

## Reading journey
1. Executive overview: national indicators, decision navigation, history.
2. Investment explorer: selected announcements, sector/year/company/location filters, source URLs and export. Coverage is not exhaustive.
3. Industry intelligence: sector selector across AI/digital, chips, health, sustainability, finance, manufacturing and agrifood; dated events, evidence, opportunity hypothesis and constraint. Existing four profiles remain available. Annual comparable sector outcomes remain a gap.
4. Irish startups: EI annual supported cohort/funding, seven selected enterprise milestones, sector/search filters and export. Funding or approval is not evidence of growth. Directory is not all Irish startups; verify current ownership, revenue, jobs, survival, funding stage and regional footprint.
5. Investment performance: existing signed FDI flows, income-to-position measures, expenditure, exports, RD&I, expansion and group ledger; distinguish gross/ net, stocks/flows and client/ national universes.
6. Retention, exits and Brexit: five dated events for four companies, sources and scope; 2019 authorisation evidence, UK engagement hypotheses. Retail exits are not attributed to Brexit. Event count is not unique investor count. No company level delivery failure claim.
7. Investment outlook: existing 5/10-year illustrative scenario engine with 2027–29 added; assumptions and sector shares remain unvalidated. Fitted models, backtests and capacity constraints remain open.
8. Investor discovery: existing seven screening records; six unqualified leads and one announced Irish project. Registry presence, ownership, EU footprint, decision signals and investor scoring remain open.
9. National development and evidence/service: existing supporting views preserved, logically grouped.

## Source and outcome contract
The canonical snapshot includes a separate lifecycle object with nine source records; static API investment_lifecycle mirrors it. Core 58-source audit remains scoped to core evidence; extend review/licensing inventory before production. New sources are linked directly, not copied as source content. Each company event preserves source, evidence period, scope, status and null planned/actual outcomes. The current selected cohort has no comparable disclosed target/actual pairs. Unknown must remain null, never zero. Do not conflate legal closure with retail exit or authorisation with new FDI. Do not treat direct expenditure, exports, RD&I, taxes and capex as additive return.

## Next implementation acceptance criteria
- Complete investment register: stable project, company, legal entity/group, region, sector, source, announcement, planned/realised amounts and jobs, target due date, currency, status, evidence date; deduplicate follow-on announcements. Export and disclose completeness.
- Sector annual panel: AES/ABSEI/CSO/IDA by comparable sector definitions, year and units; show actuals, coverage, growth, retention, spillovers, infrastructure constraints. Reconcile national totals and leave suppressed observations missing.
- Delivery gap tracker: only calculate actual minus target for same metric, scope, currency, due date and source. Classify not due, unassessed, on track, delivered, delayed, below comparable target, reduced, withdrawn, exited. Separate actual job losses from planned jobs and job transfers.
- Irish startup registry: EI directory, public issuer milestones, funding type, stage, founded in Ireland versus Irish-owned/current headquarters, research spin-outs, local jobs, exports and scale-up; current status verified.
- UK/Brexit: pre/post comparative series by finance subsector, country, authorisations, realised employment and activity, market exits; do not imply causality without appropriate design.
- Forecast: 2027–29 interview horizon and 2031/2036 long horizons, baseline and scenarios, rolling-origin validation and uncertainty; conditional scenarios until statistically justified. No assumed sector shares portrayed as forecast.
- Target companies: classify new attraction versus expansion versus existing unknown presence; cite issuer locations and CRO/CBI where applicable; no claimed absence from incomplete searches. Score RD&I, jobs/skills, domestic linkages, capital additionality, strategic fit, infrastructure feasibility, sustainability and diversification; unknown dimensions remain unscored. No outreach or confidential intent.
- Release gate: Python build --check, Node smoke, Python unit tests, Chromium mobile/desktop, verify static API parity, source rights and accessibility, public deployment smoke. No formal alpha until gates pass.

## Implementation log
- Grouped 18 views, added overview navigation cards; preserved existing views.
- Added investment year filter and sector union, industry timeline selector, indigenous startup directory, retention and Brexit evidence, 3-year scenario option.
- Added canonical evidence, API/build/monitor parity, updated smoke and browser tests, README.
- JavaScript parse and mock-DOM smoke passed in code runtime before commits. Browser/Python tests and live deployment not yet verified.
