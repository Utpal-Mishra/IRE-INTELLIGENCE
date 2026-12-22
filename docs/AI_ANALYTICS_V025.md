# v0.25.0-dev governed MCP analytical services

## Integration history
- PR #23: company profile, editorial sector projects and historical observation retrieval integrated into main; hosted private AI, dashboard and preview checks passed.
- PR #24: guarded observation comparison integrated into main after all three hosted checks passed. Only same-vintage nominal Modified GNI* 2024–2025 is allowlisted. Independent methodology/source-rights review remains open.
- PR #25: regional/policy services integrated and verified; 17 local MCP tools. Static Pages deployment and live API/HTML parity passed. Version envelope is 0.25.0-dev, not a public release.

## New contracts
| Tool | Scope |
| --- | --- |
| get_county_profile | Exact county; selected source-linked income deviations, foreign compensation share, reconciled Q3 housing, mapped projects and water supply indicators. |
| get_region_profile | Exact stored region, county evidence only; no inferred regional averages. |
| get_survey_series | Exact published survey sector/measure, original units, years, nulls and source; paginated via limit/offset. |
| get_policy_evidence | Selected IDA and government policy source catalogue or exact source plus linked observations; original targets remain targets. |
| get_planning_context | Existing outlook assumptions, historical anchors, targets and allocation evidence gates. Context-only; execution is provided by the separate P0 model tools below. |

County and regional source identifiers can be resolved via get_source; they are not added to the lexical index. Missing or unreconciled authority data is withheld rather than reported as zero. Region and county names are matched independently; explicit project links only. Sector survey and editorial project categories remain separate. Exact indicator IDs for get_indicator_series now resolve to the original metric label; all returned observations retain their source, status, unit and period and are not assumed comparable. Comparison refuses non-finite numeric inputs, unapproved pairs and reverse chronology.

## Local host examples
```bash
python -m ai_workflow.agent "county: Cork"
python -m ai_workflow.agent "region: West"
python -m ai_workflow.agent "survey: absei:food-drink-primary-production | employment"
python -m ai_workflow.agent "policy: core:Y"
python -m ai_workflow.agent "policy:"
python -m ai_workflow.agent "planning: outlook"
python -m ai_workflow.agent "compare: gni24 | gni"
python -m ai_workflow.agent "company: analog-devices"
```

All explicit routes independently compute expected results and check exact MCP stdio payload parity. No LLM-generated tool calls or remote evidence transmission. Test regional mappings, all existing survey measures, null-preserving pagination, malformed input, reconciliation failure, target semantics, and real MCP transport. The local candidate test suite must pass in hosted CI before merging. Dashboard regression and preview publishing are separate gates.

## Remaining release gates
- Regional capacity data and policy coverage are selected, not comprehensive; independent source-rights and methodology review.
- P1 candidate: 17 same-vintage comparison groups (208 chronological pairs); independent statistical review remains open.
- Execute the existing historical and conditional models using the P0 contracts below; independent empirical forecast/optimization methodology and input validation remain open.
- P1 candidate: FTS5 lexical + curated concept-vector rank fusion, developer-labelled benchmark; learned dense embeddings and independent retrieval evaluation remain open.
- P1 candidate: authenticated loopback-only MCP HTTP staging with rate/concurrency/body limits, real transport smoke and rollback plan. Persistent private hosting, independent security/privacy review, credential rotation and remote smoke remain open.
- Do not expose the private MCP process to the public frontend or mark v0.25.0 production-ready based on preview publishing alone.

## P0 model execution checkpoint

Four additional local MCP tools execute the actual dashboard model contracts, taking the advertised inventory from 17 to 21. The service uses the same canonical observations and stored planning assumptions; the public HTML/data are unchanged.

| Tool | Purpose and evidence gate |
| --- | --- |
| `get_forecast_benchmark` | `housing_completions` — rolling 2021–2025 evaluation of naive and three-year drift, selection on the same five years, revised CSO vintage; largest historical error envelope is not a calibrated interval. `ida_projects` — initial 2015–2019 training, rolling 2020–2024 selection, untouched 2025 selection holdout; MAE, RMSE, bias and MASE. Both produce the historical-only 2026 benchmark ignoring available 2026 partial data. No validated forecast. |
| `run_outlook_scenario` | Three stored downside/base/upside paths over 3, 5 or 10 years, annual and cumulative projects/client capex, constant 2024 EUR billion. Illustrative sector shares; not new FDI. |
| `run_sector_allocation` | Dashboard focused (minimum number of sectors, then weighted preference) and diversified (weighted water-filling, share of requested uplift) allocation. Bounded hypothetical headroom, relative preference, return weight and target; reports shortfalls and exact sector/annual totals. |
| `run_strategic_allocation` | Dashboard max-deliverable-target solver with actual-delivered concentration, then linear weighted preference; normal, fixed clipped stress and reoptimised stress; four single-objective alternatives. Fixed stress can breach concentration and is flagged. |

All APIs are read-only and local. Inputs are explicit and bounded; no model-supplied SQL, URL, shell or arbitrary model code. Use the sector order from `get_planning_context("outlook")` and objective order from `get_planning_context("allocation")`; typed inputs accept exactly seven sector values and four objective weights (or a seven-by-four preference matrix). Omitted assumptions use dashboard neutral defaults. All results return the workflow/snapshot envelope, specific historical sources and/or method gates, and model contract version. A model benchmark is not an empirically validated forecast; no causal outcomes, expected returns or policy recommendation are generated.

### Local host examples

```bash
python -m ai_workflow.agent "benchmark: housing_completions"
python -m ai_workflow.agent "benchmark: ida_projects"
python -m ai_workflow.agent "outlook: upside | 10"
python -m ai_workflow.agent "allocation: base | 5 | 20"
python -m ai_workflow.agent "strategic: base | 5 | 20"
```

The simple explicit command forms use neutral defaults and validate parsed numbers; custom scenario vectors are supported through typed MCP tool calls. The optional LLM planner cannot select these tools or generate numeric inputs. Full dashboard parity tests evaluate the actual JavaScript function bodies in Node using 31 deterministic scenario fixtures (including 15 seeded varied cases), compare both historical benchmarks and three scenario outputs for each fixture, and check accounting, capacity, concentration, invalid schema, source lineage, unsupported requests and full stdio transport. No browser model changes or extra packages in the public dashboard.

P0 integration acceptance means those existing models are callable, bounded and numerically consistent; empirical forecast validation, sector capital data, estimated outcome coefficients, calibrated uncertainty, and independent methodology review are not implied. The P1 technical candidate implements hybrid retrieval, a developer benchmark, wider conditional comparisons and authenticated loopback staging. Independent review, learned embedding evaluation if required, and persistent private hosting remain open. See [AI_P1_STAGING.md](AI_P1_STAGING.md). Public GitHub Pages serves only the static dashboard and must not be described as a remote AI endpoint.
