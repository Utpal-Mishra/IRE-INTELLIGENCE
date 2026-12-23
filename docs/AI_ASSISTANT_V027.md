# v0.27.0-dev — private conversational analytical assistant

Technical candidate only. Public Pages remains v0.22.0; the canonical snapshot,
409 indexed records, 208 candidate comparison pairs, 21 read-only MCP tools,
and 29-distribution Linux CPython 3.12 SHA-256 lock are unchanged. No persistent
host, public assistant UI or remote MCP endpoint is introduced.

## Architecture

1. A fixed language grammar and a small explicit metric-alias catalogue resolve
   an exact indicator request. Ambiguous phrases such as "jobs", "investment"
   or "FDI" require clarification rather than silently selecting a series.
   The v0.26 explicit indicator, comparison, brief and candidate-search routes
   remain available.
2. One in-memory session holds only the immediately prior verified observation
   identity/period or typed analytical plan. A source-only context can reverify
   a brief, comparison or benchmark but does not permit guessing a follow-up
   metric. Follow-ups require exact periods (not relative phrases such as
   "last year"), scenario names or explicit parameter values. Up to 12 turns
   per session. A reset, unrelated retrieval, failed turn, runtime identity
   change, or session close clears context. No conversation file or raw
   question history is written by the assistant.
3. The same verified local MCP stdio transport executes typed plans. Each model
   result must exactly match the locally computed result from the canonical
   snapshot; runtime and snapshot manifest checked before and after each
   completed answer. Maximum 16 verified calls per turn, five seconds per
   call and 45 seconds for the MCP session. Result trace includes only
   verified tool/status/digest information, not request arguments.
4. Conditional analytical routes call existing historical benchmark, outlook,
   sector allocation and strategic allocation tools. The operator must select
   the available series or scenario, horizon (3, 5 or 10 years), and growth
   parameter (0–200%) for allocations. Other controls use the existing
   dashboard model defaults, visible in the exact model payload (not empirical
   estimates). Conditional numerical results are exposed separately from
   observed claims. The existing model caveats, null validated forecasts,
   withheld outcomes and policy recommendations remain intact. No allocation
   execution, causal inference or financial recommendation.
5. The model provenance list differentiates exact indexed source metadata
   reverified through MCP from canonical snapshot-only URL references not
   present in the source index. The latter have null metadata and an explicit
   unindexed status. Historical inputs, contextual anchors, survey context
   and policy context are labelled separately. None of these references
   represents live-source validation or reuse permission. A source follow-up
   executes and reverifies the last request and emits references only.
6. Optional local LLM query refinement is disabled by default. An operator can
   explicitly select a locally installed Ollama model by name. The adapter sends
   only the current candidate-search query, not observations, source documents,
   previous context or credentials, to the fixed 127.0.0.1:11434 endpoint.
   It does not follow redirects or honour proxy environment variables.
   Output is a bounded JSON search proposal only; new search terms, omitted
   numeric terms, additional fields, non-search tools, malformed JSON,
   oversized results or timeouts cause deterministic original-query fallback.
   A refinement may never promote a candidate retrieval to a factual claim
   or select a scenario. The operator is responsible for ensuring the local
   Ollama service and model do not forward data. No model is downloaded or run
   by default. CI verifies the adapter using a mocked HTTP response; no live
   model inference or model quality claim is made.

## Local examples

Run from the checksum-verified local candidate with its locked environment.

```bash
python -m ai_workflow assistant 'How many homes were completed in 2025?' 'What about 2024?' 'Compare with 2025' 'Show sources'
python -m ai_workflow assistant 'Show the base outlook for 5 years' 'Same scenario for 10 years' 'Switch to downside'
python -m ai_workflow assistant 'Run sector allocation base for 5 years at 20% growth' 'Change growth target to 30%' 'Show sources'
python -m ai_workflow assistant 'strategic: base | 5 | 20'
python -m ai_workflow assistant 'Run the historical benchmark for housing completions'
python -m ai_workflow assistant 'search: clean energy fraction 2024' --local-model YOUR_INSTALLED_LOCAL_MODEL
```

The sequence of positional arguments forms one ephemeral session, printed as
a JSON array; opening a new command never inherits the prior context. These
are deliberate controlled-language examples rather than a general natural
language chat product. The output includes structured verified claim fields
or conditional model summary and exact model payload, citation/provenance
references, identity, trace, context status and warning flags. Verification
failure exits nonzero; clarification or intentional abstention is a valid
outcome. Do not copy model outputs into public claims without review.

## Verification

- 26 new test cases exercise alias interpretation, context isolation, real MCP
  sessions, typed model arguments, reference-only follow-ups, tampered model
  responses, source mismatch, refusal, session/runtime limits and the mocked
  loopback refinement contract.
- `python -m ai_workflow.assistant_eval` runs five developer-authored sessions
  (23 verified conversational turns) over real MCP. Optional model disabled.
  CI publishes assistant-evaluation.json bound to runtime and snapshot.
- CI continues the v0.26 12-case orchestration evaluation, full dependency
  audit and inherited test suite. The installed v0.27 release must pass a
  five-turn assistant smoke and v0.26 three-source orchestration smoke.
  The rollback baseline is actual v0.26 merge
  a069965eb78fb60f1817b204083044f854760dc4. Ephemeral local processes only,
  using the same tested patched dependency environment.

The predecessor 178 source/methodology review decisions remain pending, as
does independent assistant quality/security evaluation. Technical acceptance
is not an independent forecast, allocation, rights or security certification.
Keep private until reviewed, and obtain an explicit hosting decision before
any persistent remote deployment.
