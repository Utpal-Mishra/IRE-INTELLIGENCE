# v0.29.0-dev — private review and evidence research workbench

Development candidate in draft PR #34. Public dashboard remains v0.22.0; canonical observations and existing 21-tool MCP inventory are unchanged. No persistent host, public activation, live ingestion or automatic candidate promotion.

## P0
- Include all review and profile regression tests in the dedicated AI workflow; verify the exact Linux/Python 3.12 runtime wheel hashes.
- Exercise real SQLite review supersession, stale revisions, source grant withdrawal/expiry, conflicting reports, both pending and reviewed duplicates, truncated groups, tampered group member chains, and transaction boundaries. Handoff reads one consistent database snapshot, not an authorisation token. Registry must be freshly loaded by the operator.
- Four opt-in profile MCP tools use exact direct/stdio payload parity; strict integer bounds, missing evidence and unsupported actions checked. Canonical and ingestion MCP surfaces remain isolated.
- Package and installed smoke verify the profile transport and offline generator; rollback checkout is the exact merged v0.28 commit `f0ebf3cb2b38f2f0060205a1cc79119b704de5d9`.

## P1
- Private offline entity explorer across selected company, project, editorial sector and location labels. Search and filter; no automatic selection.
- Bounded one-hop relationship graph and detailed evidence/lineage, no inferred corporate ownership.
- Contextual evidence brief through the existing profile MCP tool (explicit `brief` action) and terminal explorer; print browser brief locally. No LLM-generated facts.
- Evidence coverage comparison by sector and location (counts, not economic size or investment propensity). Conditional national scenarios and historical benchmarks remain distinct; no validated forecasts or recommendations about companies.

## Run locally
From a hash-verified packaged runtime, use an owner-only output directory OUTSIDE the git or installation root:
```bash
mkdir -m 700 "$HOME/ire-private-workbench"
python -m ai_workflow.private_workbench --output "$HOME/ire-private-workbench/workbench.html"
python -m ai_workflow.profile_eval
python -m ai_workflow.profile_explorer
```
Open the HTML file locally, not through a public web server. The output is mode 0600, refuses overwrite and cannot import candidate-ledger data. Source links navigate externally only if deliberately opened. Browser print may create a separate PDF; retain privately. The file is a snapshot, not a live dashboard. Regenerate in a new file from a verified runtime to refresh.

## Acceptance boundaries
The graphical workbench is an offline technical preview, not a replacement for the public UI. Coverage inventory does not include every investor or geography; published data has scope and source-specific limitations. Browser visual/accessibility testing, dependency vulnerability scan, exact-head CI and independent evidence/rights/methodology/security review are distinct gates; do not merge or publish solely because developer tests pass. No verified company-level predictive intelligence, investment targeting or independent source approvals.
