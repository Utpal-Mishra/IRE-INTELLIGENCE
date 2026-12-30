# v0.30.0-dev — review-centre operations and contextual research
Date: 30 December 2026. Draft PR #34; code candidate only.

## P0: governance and release assurance
- Prior local v0.29 candidate (53534c78ae331d93b3021efa3c6f3ee5daa30ee7): 237 full Python tests passed in hash-locked Python 3.12/MCP 1.30.0; private Chromium interaction check passed; package/install/local HTTP and stdio smoke and rollback to exact merged v0.28 passed. These results refer to that commit, not independent review.
- Read-only operator triage: active current revisions, dispositions, source-attestation status, duplicate/ambiguous/unlinked/conflict flags, bounded filtering/pagination; no headlines, URLs, reviewer identity or rights-reference exports in inventory. Exact revision inspection verifies redacted chain. Use existing explicit review and supersession command for writes; no approval or promotion from triage.
- Review inspection and append limit 200 entries per revision, fail closed for manual audit. One SQLite read snapshot for the new triage and inspection commands, freshly loaded private source registry per CLI invocation.
- Installed release smoke extended to actual contextual research transport, including unsupported action abstention. Previous merged release remains rollback target.

## P1: contextual research and evidence coverage
- Fifth opt-in private profile MCP tool compares two distinct exact IDs of the same kind; returns bounded coverage, shared evidence IDs and source URLs; not ranking, investment intent or forecasting. Existing public canonical 21-tool and candidate ingestion 4-tool inventories unchanged.
- Offline workbench adds same-kind explicit comparison, visible truncation and shared-source links, and remains local file-only with no outbound requests except intentional link navigation.
- Ephemeral 12-turn contextual research CLI explicitly searches, selects exact ID, follows profile/relationships/sources/brief, compares with another exact ID. Checks each real MCP response against direct evidence and runtime identity; clears selection on invalid, unsupported, mismatched or timed-out requests. No external model, natural-language target scoring or conversation persistence.

## Local operator workflows
Using the verified private runtime with owner-only ledger and registry:
```bash
python -m ai_workflow.ingestion --directory PRIVATE_LEDGER --registry PRIVATE_REGISTRY triage --state pending --limit 20 --offset 0
python -m ai_workflow.ingestion --directory PRIVATE_LEDGER --registry PRIVATE_REGISTRY inspect-review REVISION_SHA256
python -m ai_workflow.profile_research "search Analog Devices" "select company:analog-devices" "brief" "sources"
```
For the offline workbench, use the generation instructions in [v0.29](AI_PRIVATE_DEVELOPMENT_V029.md); choose a new private output filename.

## Gate boundaries
Source rights attestations are not legal determinations; review hashes verify chain consistency, not identity, timestamp authenticity, completeness or independent validation. No real candidate ledger or rights registry is in the repo. No automatic canonical promotion, source ingestion, remote host or public deployment. Coverage is not a comprehensive national or regional register. Priorities requiring independent rights, methodology, security/accessibility, new data acquisition/validation or product acceptance remain open. No public dashboard or canonical evidence changes.
