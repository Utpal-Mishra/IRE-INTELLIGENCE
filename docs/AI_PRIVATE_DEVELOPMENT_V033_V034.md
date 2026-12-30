# v0.33.0 / v0.34.0-dev — Corporate delivery and regional intelligence

Status: combined private technical candidate, following v0.32.0-dev (9433114).
Public dashboard v0.22.0 and the frozen canonical snapshot are unchanged.
All coverage figures below describe the selected snapshot, not national completeness.

## v0.33: Corporate finance and investment delivery (P1)

- Explicit company IDs, 27 profiles, 38 issuer financial observations in 14 homogeneous
  series across five companies. 24 consecutive-year changes are computed only within
  matching geography, metric, unit, period, status, definition and filing. Nonpositive
  baselines do not produce percentage changes. No FX conversion, peer rankings or ROIs.
- Filing-listed entities retain source, relationship and missing identifiers without
  inferred direct ownership, subsidiary turnover, manufacturing output or site links.
- 35 project/funding records, 14 source-linked milestone event rows, separate cohort
  scope, plans, approximate reports, reported actuals and missing realised spend.
  Freudenberg 2024 is the one exact reported filled-role cohort (250/250); this is not
  verified net employment. Dexcom's almost 500 remains approximate, Stripe and
  doTERRA stock reports are not cohort hires, funding is not realised capex.
- The private workbench adds Corporate finance and Delivery tracker views, linking
  financial profiles, project details, timelines and primary-source metadata.

## v0.34: Regional, sector and infrastructure research (P1)

- 26 county and 8 NUTS 3 profiles; regional workplace employment and nominal household
  disposable income series 2016–2024 remain distinct from county measures.
- 31 local authority housing evidence records reconcile to county Q3 2026 totals.
  28 explicit county/project links; 3 unresolved locations and 4 funding records
  remain unmapped. No automated geocoding or inference from a city label.
- 19 selected settlement-level water records; water, wastewater and grid registers
  linked for research, with site-level capacity unverified. No connection approvals,
  site readiness score, rankings or implied available capacity.
- 30 survey sector profiles, 94 distinct ABSEI/AES metric series including missing
  observations. Explicit survey and measure selection; no sector/region join.
  ABSEI 2024 and AES 2025 are different survey populations and vintages.
- The private workbench adds Regional intelligence and Sector surveys, with the
  full selected data, source references, crosswalk exclusions and capacity gaps.

## Runtime integration

An additional explicit read-only stdio MCP server (`python -m ai_workflow.intelligence_mcp`)
exposes five tools: discover_investment_research, get_corporate_financial_intelligence,
get_investment_delivery, get_regional_intelligence, get_sector_intelligence.
The existing 21 canonical, five profile and four ingestion tools remain unchanged;
these new tools are opt-in, not automatically callable by the bounded assistant.
No external model, network ingestion, secrets or candidate ledger access. No change
to the canonical retrieval inventory or public APIs.

`python -m ai_workflow.intelligence_eval` verifies actual stdio inventory, successful
and negative calls, and exact parity with the derived views; CI and the installed
rollback drill enforce the check. `python -m ai_workflow.private_workbench --output
/path/to/0700-directory/workbench.html` generates an offline file (0600).
The release archive includes the runtime modules, not the generated workbench.

## Outstanding gates

Independent evidence/source-rights/methodology review, security and accessibility,
formal product acceptance, private persistent hosting, comprehensive corporate financial
coverage, reported exact realised spend, regional site-level infrastructure capacity,
and a verified geographic/sector statistical crosswalk are not completed here.
No public AI activation or merge. Local-only deployment and rollback.
