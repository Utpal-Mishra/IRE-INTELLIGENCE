# v0.35.0 / v0.36.0-dev — Opportunity research and unified private analytical workbench

Combined private technical candidate after v0.34.0-dev (434c145).
The public dashboard v0.22.0, canonical snapshot and evidence index are unchanged.

## v0.35 — Opportunity and predictive scenario research

- Seven selected stored prospect dossiers, explicitly split between six unknown-presence
  leads and one existing/project-announced expansion track. No qualified first-entry
  candidates, rankings, inferred Irish entity, site feasibility, probability or intent.
  Dossiers preserve original dated signals, recorded footprint checks, hypotheses,
  limitations, URLs, and six verification gates. CRO links are resources, not company
  evidence. No live fetch, registry verification or new facts in this stage.
- Compare three illustrative client-investment pathways at the same 3/5/10-year
  horizon. Explicit separate project-count and real client-capex level shocks from
  -100 to +100 percent in the runtime; offline view offers 27 configurations
  (three horizons × three project shocks × three capex shocks), each including all
  three pathways. Shock applies to stored rounded annual project counts, half-up,
  and real capex (2024 EUR billion); no modelled relationship between variables.
  Client capex is not new FDI. No sector or geographic forecast, no probabilities.
- Both historical count series have a retrospective 2015–2019 initial train,
  rolling 2020–2024 one-step validation, and 2025 holdout excluded from model selection.
  Three fixed candidates, MAE selection and deterministic tie-break. This is a
  chronological diagnostic of stored release vintages, not a reconstruction of what
  was known at each origin or independently validated operational forecast.
- Four opt-in read-only tools in `python -m ai_workflow.opportunity_mcp`:
  discover_opportunity_research, get_opportunity_dossier, compare_conditional_pathways,
  get_retrospective_holdout.

## v0.36 — Unified analytical research workflow

- `python -m ai_workflow.unified_research '<JSON array>'` accepts one to six explicit
  independent research sections with exact allowed routes and argument keys. It routes
  through four stdio MCP services (canonical, profile, investment and opportunity),
  checks each expected inventory, brackets calls with release manifest parity,
  verifies exact source-backed payload and input/result digests, independently
  reconstructs the packet and withholds everything upon mismatch or invalid selection.
  Co-selection does not infer a relationship; no model-generated synthesis, recommendations,
  writes, arbitrary tool calling, candidate-ledger access, or persistent conversation state.
  A digest is not a cryptographic signature or proof of independent source review.
- Example:
  `python -m ai_workflow.unified_research '[{"route":"opportunity","args":{"name":"Form Energy"}},{"route":"regional","args":{"geography_type":"county","name":"Galway"}}]'`
  The selected sections are independent; this does not assert Galway is related to
  the company.
- Three offline workbench tabs: Opportunities, Scenario lab, Research packet.
  The packet composer supports exact selections, removal, reset, source registers,
  reviewing complete stored sections, print and an explicit JSON plan for the local
  runtime. Offline preview does not execute MCP or certify a transport trace.
  Existing workbench views and 21 canonical, five profile, five investment and four
  ingestion tools remain unchanged.

## Verification and release

- `python -m ai_workflow.unified_eval`: real multi-service calls, reconstructed
  packets, invalid input and tampering checks. CI and installed rollback smoke run it.
- Local only; GitHub draft remains unmerged and the public site unchanged.
- Unresolved: new live data, independent source rights and methodology reviews,
  verified Irish legal entities and operational status, validated predictions,
  calibrated capacity, independently approved targeting criteria, security/accessibility
  and product acceptance, persistent private hosting.
