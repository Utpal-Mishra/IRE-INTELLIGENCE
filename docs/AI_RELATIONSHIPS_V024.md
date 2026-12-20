# Curated intelligence and evidence relationships — v0.24.0-dev
20 December 2026 | Local technical candidate; existing public dashboard and observation API stay v0.22.0.

## Implementation
- Deterministically derive 124 nodes and 143 one-hop edges from the existing snapshot: 35 reported project links, 35 reported-location labels, 35 editorial-sector labels, 18 filing-listed subsidiary links, 14 reported milestones and six documented partnerships.
- Preserve exact source payload, status, date, missing values and all source aliases. Deduplicate identical URL strings within each edge without claiming that distinct URLs are independent corroboration.
- Resolve exact canonical IDs or normalised full names; two ambiguous aliases require clarification. No fuzzy matching, automatic alias union, transitive ownership, causal edges or invented coordinates.
- Two legacy project references are retained in a candidate queue, not promoted. This is not a comprehensive national graph or verified legal-entity register.
- Accountability sources are included in FTS5 provenance metadata. No external documents, unauthorised article text, private project notes or new model calls.
- New read-only MCP tools: resolve_entity and find_related_events (bounded limit 1–20; enumerated predicates). Explicit host commands use real stdio RPC and compare complete returned payloads against the local deterministic result.

## Try
```sh
python -m ai_workflow manifest
python -m ai_workflow resolve 'Analog Devices'
python -m ai_workflow related 'project:dex-2024' --predicate reported_milestone
python -m ai_workflow.agent 'related: project:dex-2024'
python -m ai_workflow.agent 'resolve: Analog Devices'
python -m unittest discover -s tests -p 'test_ai*.py' -v
```
The milestone result preserves four selected Dexcom records, including the approximate reported hiring update as a null exact value. No matched delivery rate is calculated.

## Release boundary
GitHub Actions validate the local workflow on PR and main; publish a versioned manifest of its checks as a workflow artifact. GitHub Pages continues to publish the separately tested static dashboard. The MCP server is stdio-only and is not exposed on the public site. No paid resources are provisioned. The evaluation is a canonical fixture/internal collision check, not an independently reviewed extraction or entity-resolution benchmark. Hybrid embeddings, reviewed document rights, external-news extraction, human review interface, remote-service controls and formal Alpha are still gated.
