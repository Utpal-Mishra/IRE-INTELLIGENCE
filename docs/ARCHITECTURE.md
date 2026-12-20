# Architecture and governance
Version 0.2 | Proposed

## Logical layers
1. Source catalogue: official APIs, downloadable tables, official news, policy publications and corporate disclosures; verify licences and terms.
2. Ingestion: source-specific adapters, release discovery, retries, rate limits, immutable snapshots, hashes and retrieval timestamps.
3. Canonical evidence: observations, releases, organisations, events, policy targets, geography, relationships, provenance and revisions. Each observation has period, unit, denominator, population, geography version, status and source.
4. Validation: schema, duplicates, missingness, reconciliation, comparability, revisions, statistical disclosure and licence checks. Quarantine failures; retain last good release.
5. Analytics: descriptive trends, peer comparisons, transformation assessments, scenario sensitivity and later causal evaluation and forecast backtests.
6. Delivery: public responsive explorer, professional workbench, accessible downloads and later read-only API; separate restricted tenancy only if independently justified.
7. Operations: GitHub CI/CD, Asana work tracking, change and audit logs, monitoring, cost controls and incident response.

## Implementation
MVP: Python, DuckDB/Parquet, Streamlit/Plotly, curated snapshots, pytest. Future: Next.js, FastAPI, PostgreSQL/PostGIS, object storage, orchestrated jobs and CDN; introduce only after workload evidence. Use secrets management, least privilege and protected review gates.
## Data contract
Never conflate stock and flow, announcements and realised expenditure, gross and net jobs, or fiscal/calendar periods. Use GNI* and modified domestic demand alongside GDP. Unknown is null. Data revisions retain vintage and lineage. Geographic joins require official boundaries and crosswalks. Prevent small-area disclosure and misleading precision.
## AI policy
AI may propose extraction and summaries with exact source evidence; human review for uncertain claims and policy recommendations. Use grounded retrieval, prompt-injection safeguards, abstention, evaluation, monitoring and rollback. No auto-publication of unsupported conclusions, no individual profiling, no automatic investor outreach.
## Release gates
Source rights; reproducible calculations; accessibility (target WCAG 2.2 AA); security/privacy review; data and UI tests; source links; visible freshness and caveats; rollback; correction channel. Assess applicable legal obligations before launch.
## Operational ownership
Asana owns delivery/roles/risks; GitHub owns code, tests, public docs and implementation issues; release manifest links evidence versions to commits. Private operations stay out of public repository. Automation is planned, not active.

## Part 2 AI architecture — proposed 20 December 2026
Preserve current GitHub Pages JavaScript/static JSON architecture and canonical reviewed evidence. An optional backend (FastAPI, typed Python MCP, Postgres full-text + pgvector, existing deterministic analytics) is a new, independently gated deployment, not a replacement for the public UI. Four logical corpora (primary, curated, news, method) share source lineage. Numerical data remains exact and structured; approved inputs only. Read-only public MCP and isolated private ops plane; single orchestrator, injection isolation, claim/evidence validation, citations, release pins, candidate review, no automated public writes. See [governed multi-source AI plan](AI_RAG_MCP_PLAN.md) and [decision log](DASHBOARD_PLAN_PART2_LOG_2026-12-20.md).
