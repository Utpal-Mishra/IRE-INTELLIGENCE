# Private AI workflow prototype — v0.23.0-dev
20 December 2026 | Local technology candidate, not public deployment or complete v0.23.0. Dashboard/API release v0.22.0 unchanged.

## Flow
```mermaid
flowchart TD
    A[Existing versioned observation API] --> B[Validate source IDs and URLs; quarantine gaps]
    B --> C[In-memory FTS5 evidence index]
    Q[Question] --> R[Intent guard and exact metric routing]
    R -->|Exact metric| M[Read-only MCP indicator tool]
    R -->|Exploratory| P[Optional local LLM query planner]
    P --> S[Read-only MCP search tool]
    C --> M
    C --> S
    M --> V[Snapshot hash and exact evidence parity]
    S --> V
    V --> D[Deterministic cited result or labelled candidates]
    R -->|Unsupported| U[Abstain or clarify period]
```
The index uses existing published technical-candidate snapshot fields only. No external web retrieval, no full document ingestion, no vector embedding or semantic RAG yet, no rights clearance implied. Search is ranked lexical FTS5; source IDs and URL aliases are preserved, not treated as independent corroboration. Project amounts, units, dates and status are not reinterpreted. Existing source-specific rights, independent methodology and formal Public Alpha remain open. No private GitHub/Asana data in corpus.

## Run locally
From repository root, Python 3.12 with SQLite FTS5:
```sh
python -m ai_workflow manifest
python -m ai_workflow ask 'What was Modified GNI* in 2025?'
python -m ai_workflow search 'Analog Devices manufacturing'
python -m ai_workflow indicator gni --period 2025
python -m ai_workflow scenario foreign-tax 10
python -m pip install -r requirements-ai.txt
python -m ai_workflow.agent 'What was Modified GNI* in 2025?'
python -m ai_workflow.mcp_server
python -m unittest discover -s tests -p 'test_ai*.py' -v
```
The MCP host starts an actual local stdio server, initializes the session, lists its advertised tools, calls the selected read-only tool, checks the snapshot hash and exact metric evidence, then renders the result. Six tools: search_evidence, get_indicator, get_investment_profile, get_source, run_resilience_scenario, get_release_manifest. The dev agent returns candidate evidence for exploratory questions; no generative synthesis or open-ended economic conclusions. Local client handles tool error without claiming an answer. Missing/ambiguous periods and unsupported causal/forward-looking questions abstain or ask for clarification; this simple guard is not a comprehensive semantic/safety classifier.

Optional local LLM planner (not required): install and start Ollama separately and select a locally installed non-cloud model, then run `python -m ai_workflow.agent 'Analog Devices manufacturing' --local-model MODEL_NAME`. An explicit local model invocation sends only the question to the loopback server and requests a constrained search-keyword JSON plan; no corpus/credentials forwarded, no model-written facts. Invalid/unavailable planners fall back to original keywords. Verify that your Ollama server/model is genuinely local and not forwarding requests. Local model inference was not tested because no Ollama/model was installed. API reference: https://docs.ollama.com/quickstart . MCP SDK: https://github.com/modelcontextprotocol/python-sdk .

## Verified locally on fetched v0.22.0 API snapshot
203 observations, 35 project records, 38 corporate financial observations, 11 resilience exposure records, 109 namespaced source aliases of 92 distinct URLs; zero quarantined in this snapshot. 20 tests passed including all 203 observation field/citation parity, all 35 project record parity, all 11 exposure scenario eligibility checks, invalid input and actual stdio MCP handshake/tool discovery/host orchestration. Not a 100-question gold evaluation or a production security audit. An SDK Pydantic lifespan forward-reference warning was emitted but tests passed. No model invocation, credentials, paid hosting or public deployment.

## Next gates
Review rights and licence metadata, add real document corpus with review workflow, embedding + hybrid relevance benchmark, reviewed news candidate ingestion, expand typed tools and compare/forecast eligibility, grounded LLM synthesis evaluation, authenticated backend and bounded quota, rollback, independent methodology/security/accessibility review. Keep optional copilot disabled on Pages until these gates pass. Existing dashboard remains available. No commercial news subscriptions purchased.
