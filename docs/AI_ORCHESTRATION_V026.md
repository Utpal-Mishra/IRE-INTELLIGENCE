# v0.26.0-dev — governed local AI orchestration

**Technical candidate only.** The public dashboard remains v0.22.0.
The snapshot, existing 21 MCP tools, 409 indexed records, and 208 candidate
comparison pairs are unchanged. The v0.25 dependency lock and private
loopback deployment policy remain in effect. No external documents,
inference API, payment, persistent remote host, or public AI endpoint
are introduced.

## Architecture and controls

1. A fixed rule-based planner selects an exact indicator, an allowlisted
   comparison, a two-to-three-observation brief or a hybrid retrieval.
   Only those routes and five predefined read-only MCP tools (including
   source and manifest verification) are allowed. The previous explicit
   MCP agent remains available for other analytical tools.
2. Launch one local MCP stdio process; verify its runtime and snapshot
   manifest. A bounded plan contains no arbitrary tool names, URLs,
   SQL, shell commands or model-authored arguments. Maximum 16 tool
   calls, five retrieval candidates, five-second per-call timeout and
   45-second overall session timeout.
3. Compare every tool result to the corresponding result computed from
   the locally loaded canonical snapshot. All emitted observation rows
   must match their exact evidence record. Each source ID is looked up
   through MCP, matched to canonical metadata and attached to its
   evidence IDs. Source URLs are recorded references, not live page
   validation or approval of storage/reuse.
4. Compose answers from typed canonical fields only: value, units,
   reporting period, observed/target/etc. status, caveat and evidence
   identifiers. Conditional comparisons retain both original numbers
   and their caveats, independently check the displayed difference,
   correctly use percentage points for percent units, and retain the
   pending review label. No cross-source economic inference or invented
   aggregate is performed.
5. Verify the manifest again before releasing a complete answer. The
   trace records verified tool names, response hashes, status and
   snapshot parity, without raw request args, user query or credentials.
   No query or trace is persisted by the orchestrator; the CLI prints
   the result to the operator. SDK stderr is discarded. Local environment
   and OS security are still operator responsibilities.

An incompatible comparison, ambiguous period, missing value, malformed
request, unsupported forecast/causal/recommendation request, missing
citation, runtime drift, timeout, malformed tool result or parity failure
must not release partial claims. The search route returns **candidates only**,
not a verified factual answer. An explicit observation can have a target
or projection status; the renderer never silently calls it an observed fact.

## Local examples

From the verified release directory and the Linux CPython 3.12 environment
using the committed hash-locked dependencies:

```bash
python -m ai_workflow orchestrate 'What was Modified GNI* in 2025?'
python -m ai_workflow orchestrate 'indicator: jobs | 2026 Q3'
python -m ai_workflow orchestrate 'Compare New dwellings completed between 2024 and 2025'
python -m ai_workflow orchestrate 'compare: renewables24 | renewables'
python -m ai_workflow orchestrate 'brief: gni | 2025; jobs | 2026 Q3; renewables | 2025'
python -m ai_workflow orchestrate 'search: clean energy fraction'
python -m ai_workflow orchestrate 'Predict Modified GNI* in 2030'
```

The brief route combines two or three distinct exact observations, each with
its own reporting period and source. It does not claim that different metrics
are comparable or that one causes another. The natural-language grammar is
deliberately narrow; arbitrary questions fall back to candidate retrieval.
This is not a general-purpose generative AI assistant. The existing
`ai_workflow.agent` optional loopback query-reformulation adapter is unchanged
and is not used by the new workflow.

Structured output includes route, status, typed claims, linked citations,
candidate IDs, verified tool trace, snapshot/runtime SHA-256, independent
review status, and a deterministic human-readable answer. A verification
failure returns a safe message and exit code 1. An intentional abstention
has no claims or citations; it is a valid outcome.

## Verification and release

- `python -m unittest discover -s tests -p 'test_ai_orchestration.py' -v`
  exercises real MCP calls plus controlled injected failures.
- `python -m ai_workflow.orchestration_eval` runs 12 developer-authored
  end-to-end integration fixtures. CI publishes orchestration-evaluation.json
  with exact runtime and snapshot identity; these results do not imply
  independent retrieval quality or broad factual accuracy.
- Dedicated CI repeats the committed-wheel verification, isolated install,
  full advisory scan, pre-existing tests, review artifacts, release packaging
  and real local smoke drill. The rollback baseline is the actual v0.25.0-dev
  merge 8d9a6a7661279ef5f7d0c606ae767b10eeedd7d4 and both runtimes must
  report the expected runtime identity. The installed v0.26 candidate also
  executes a real three-source MCP brief before rolling back. The tested
  patched candidate environment is reused for the application rollback;
  this is not a historical dependency restore.

The current 178 evidence/methodology decisions remain pending; new
orchestration quality must additionally receive independent evaluation
before production. No persistent deployment or public MCP access is
authorised. See AI_TECHNICAL_ASSURANCE_V025.md for dependency guidance and
AI_LOCAL_ACCEPTANCE_V025.md for the previous release handoff procedure.
