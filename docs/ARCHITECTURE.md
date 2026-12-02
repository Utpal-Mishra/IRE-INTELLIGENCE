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
