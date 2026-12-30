# v0.29–v0.33 private development candidate: P0 verification

Draft PR #34; not a release. Existing public dashboard and canonical MCP contracts unchanged.

## Local operator commands

Use the existing hash-verified locked runtime procedure after candidate packaging.
- python -m ai_workflow.profile_mcp (separate stdio, two read-only tools)
- python -m ai_workflow.ingestion --directory PRIVATE_LEDGER --registry PRIVATE_REGISTRY review-history REVISION
- python -m ai_workflow.ingestion --directory PRIVATE_LEDGER --registry PRIVATE_REGISTRY handoff-preview REVISION

No network or source grants required for synthetic tests. Never commit actual registry or ledger.

## Required verification before merge

1. Confirm test discovery for tests/test_review_history.py and tests/test_profile_preview.py; execute both and inherited suites.
2. Exercise actual ledger review supersession, grant expiry/withdrawal, stale revisions, conflicts, duplicates and concurrent changes. Preview is not an approval token.
3. Exercise both profile tools through real stdio MCP; compare direct function and transport results, verify source lineage and strict bounds.
4. Verify package includes all new modules and runtime identity covers them; build using existing locked dependencies and validate installed runtime.
5. Roll back to exact merged v0.28 commit f0ebf3cb2b38f2f0060205a1cc79119b704de5d9 and run baseline smoke checks.
6. Verify existing dashboard and canonical 21-tool contracts remain unchanged; record actual results before merge.

Independent source rights, evidence accuracy, methodology and security acceptance remain open. No remote deployment or public AI activation. No tests or package verification claimed by this document.

Successor implementation: [v0.29.0-dev review and workbench](AI_PRIVATE_DEVELOPMENT_V029.md). The dedicated workflow now includes the renamed AI test modules and real ledger/profile transport checks; prior list remains historical.
