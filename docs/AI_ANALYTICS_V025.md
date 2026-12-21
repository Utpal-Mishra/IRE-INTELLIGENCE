# v0.25.0-dev governed MCP analytical services

## Integration history
- PR #23: company profile, editorial sector projects and historical observation retrieval integrated into main; hosted private AI, dashboard and preview checks passed.
- PR #24: guarded observation comparison integrated into main after all three hosted checks passed. Only same-vintage nominal Modified GNI* 2024–2025 is allowlisted. Independent methodology/source-rights review remains open.
- Regional/policy candidate: adds five local MCP tools and explicit host routes; existing dashboard and canonical data unchanged. Version envelope is now 0.25.0-dev, not a public release.

## New contracts
| Tool | Scope |
| --- | --- |
| get_county_profile | Exact county; selected source-linked income deviations, foreign compensation share, reconciled Q3 housing, mapped projects and water supply indicators. |
| get_region_profile | Exact stored region, county evidence only; no inferred regional averages. |
| get_survey_series | Exact published survey sector/measure, original units, years, nulls and source; paginated via limit/offset. |
| get_policy_evidence | Selected IDA and government policy source catalogue or exact source plus linked observations; original targets remain targets. |
| get_planning_context | Existing outlook assumptions, historical anchors, targets and allocation evidence gates. Neither forecasting nor optimization executed. |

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
- Expand explicitly reviewed comparable observation pairs.
- Connect validated forecasting/backtests and allocation simulation execution (existing planning context is not model output).
- Hybrid lexical/semantic retrieval and benchmark; no embeddings presently indexed.
- Authenticated private service with rate limits, privacy and logging review, staging endpoint, deployment/smoke tests and rollback plan.
- Do not expose the private MCP process to the public frontend or mark v0.25.0 production-ready based on preview publishing alone.
