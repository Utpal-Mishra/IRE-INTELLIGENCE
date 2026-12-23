# v0.25.0-dev P1 integration and private staging

This is a technical candidate. The public GitHub Pages dashboard remains v0.22.0;
it contains no Python service, credentials, proxy or remote AI endpoint.

## Hybrid retrieval and evaluation

The existing 409 evidence records are indexed from the existing snapshot only.
Default `search_evidence` uses FTS5 BM25 plus cosine-like curated economic concept
vectors with equal-weight reciprocal-rank fusion (rank constant 20). Explicit
`lexical`, `semantic`, and `hybrid` modes enable comparisons. No learned dense
embedding model, vector database, external inference or external documents
are required; concept-only similarity is limited by the fixed vocabulary.
The lexical mode is unchanged. Semantic title features deliberately avoid
negated context/caveats. Results are candidates, not answer claims; exact
observation, source, status, unit, period, and all caveats remain unchanged.
The existing deterministic answer guard continues to abstain on forecast,
causal or unsupported interpretation; optional local query planning is
restricted to search and cannot author analytical inputs.

Run:
```bash
python -m ai_workflow search "clean energy fraction 2024" --mode hybrid
python -m ai_workflow.benchmark > retrieval-benchmark.json
python -m ai_workflow.review > review-queue.json
```

Developer-labelled regression fixture: 20 positive and 4 negative queries;
evaluated top-five hit rate, MRR, macro recall and negative abstention.
This is not a blinded or independent test. It includes vocabulary-aligned
paraphrases, exact company queries, and negative collection filters. Compare
on additional real user questions, irrelevant near-neighbours and independent
labels before approving production; a learned embedding lane is optional
future work when a reviewed local model/rights policy is available.

## Comparable observations

17 candidate groups, 208 chronological pairs. Only exact IDs in the groups,
same source vintage, metric, status, domain, unit, correct annual/Q3/SILC/YTD
period structure and increasing year are accepted. Percentage inputs report
percentage-point differences; signed net flows report absolute signed change.
Cross-vintage, targets, quarter/year, stock/flow, inward/outward and reverse
chronology comparisons abstain. Same-vintage checks are technical conditions,
not independent statistical approval. Source definitions must be reviewed.

## Private HTTP MCP staging

The same 21 tools work via stdio and authenticated stateless streamable HTTP.
The HTTP listener **always binds 127.0.0.1**; no public network binding, CORS,
browser calls, proxy-forwarded trust or unauthenticated endpoints. Single
worker, URL-safe random bearer secret, constant-time comparison, per-process
rolling authenticated request and failed-auth limits, max concurrent requests,
16 KiB request body cap (including chunked requests), 5-second body deadline,
host/origin checks, no-store responses, suppressed request/access logs.
No OAuth or multi-tenant identity, distributed limit, TLS termination, or
external monitoring is claimed. Rates reset at restart; this is a single
trusted operator staging service, not a public API.

Prerequisites: local/private Linux x86_64 with Python 3.12. Remote hosting is
not authorised before review. Checkout the reviewed exact commit; use a fresh
virtualenv and follow the [hash-verified dependency installation and advisory
gate](AI_TECHNICAL_ASSURANCE_V025.md). Generate a random secret
via a trusted local password manager or `secrets.token_urlsafe(32)`; inject
`IRE_MCP_TOKEN` from the host secret manager (never CLI argument, repository,
chat, logs or static site). One token per private staging instance; rotation
requires restart. Restrict host account, permissions, inbound firewall and
SSH access. Run from repository root:

```bash
python -m ai_workflow.private_http --port 8765
```

From authorised client, open an SSH local-forward to port 8765 on the host
and connect to `http://127.0.0.1:8765/mcp` with the bearer header provided
out of band. Do not bind the SSH forward to a public interface. Do not make
the service internet-facing. Verify the exact deployed snapshot hash, 21
tools, authenticated retrieval and model call, missing/invalid token 401,
oversized body 413, rate cap 429, and no secret in logs. The automated test
`python -m unittest discover -s tests -p test_ai_private_http.py -v` launches a
real ephemeral server and uses a real MCP client; it tests authentication,
host/origin, size, rate, actual tool calls, manifest parity and no plaintext
secret/query logging. It does **not** prove a persistent remote deployment.

Rollback: stop service; revoke old credential; restore last verified git
commit (P0 baseline 7e1bbe529a08469a2c0cb5c3018262afb8e7039b) in a separate
virtualenv with a verified non-vulnerable dependency set; do not restore MCP
1.29.0. Verify stdio manifest and tests, or leave service stopped. The public Pages rollback is
independent. If remote HTTP fails, keep private service stopped and retain
stdio-only access. No public release promotion.

## Independent review packet

`ai_workflow.review` produces machine-readable queue of all snapshot HTTPS
references, alias mappings, benchmark/model output, candidate groups and
review gates. No rights determination inferred from URLs. A reviewer must
record permitted storage/reuse, attribution, evidence, approver and date.
Statistical reviewers must check original sources, analytical scope, revised
vintage, uncertainty, temporal holdout, sector capacity and hypothetical
objective weights. No validated forecast, causal model, policy recommendation
or measured economic return is implied. Rights/empirical review remains open.

### 22 Dec 2026 — local/private decision

The operator chose local/private operation until review completes. See
[local release and independent acceptance handoff](AI_LOCAL_ACCEPTANCE_V025.md)
for checksum-bound artifacts, review templates, actual local process rollback
drill and independent-label scoring. Persistent hosting is intentionally deferred,
not a completed deployment. No credentials or external endpoint.
