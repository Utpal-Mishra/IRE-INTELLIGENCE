# v0.39–v0.40 private candidate: proactive evidence maintenance and beta operations

The existing public v0.22.0 dashboard, 409-record evidence snapshot and independent-review obligations are unchanged. This is a private/local technical candidate; not an enrolled beta, production monitoring system or new investment-risk model.

## v0.39 — Evidence monitoring

- Deterministic company/lead, delivery, publication-age and policy evidence review signals, with source references, precise reasons and next research actions. Fixed review thresholds (90 days for lead review, 365 days for dated source publication) are **operator research heuristics**, not empirically calibrated stale-data or investor-risk thresholds. Explicit as-of date; the offline preview uses 30 December 2026, not a reconstruction of historical vintages.
- No missing observation is treated as zero or as evidence that the project failed. A recorded planned year elapsed with outcomes missing only triggers evidence review. Unknown Irish presence and announced projects remain unqualified. Exact source URLs group aliases; inconsistent or non-day-precise dates receive metadata review.
- Explicit local baseline comparison: verify bounded local snapshot bytes against operator-supplied SHA-256, reconcile both snapshots, compare exact stable record identifiers and hashes and top-level section changes. Financial rows are compared at collection level because their indexed identifiers are positional. Changes mean a changed stored record, not a confirmed real-world event. No automatic ingestion, promotion or external notice.
- Baseline v0.38 snapshot unchanged; no new verified data. Three opt-in local MCP tools for discovery, queue and detailed item; two integrated read-only routes (16 total). Offline workbench has filterable review signals, source links and explicit packet sections.

## v0.40 — Operational control preparation

- Actual snapshot reconciliation and pending independent review status displayed in the offline operations view. No fabricated uptime, participant count or operating incident metrics.
- Structured local developer issue-journal rehearsal with fixed categories, severity, state transitions and explicit acknowledgement. Event chain binds exact snapshot and runtime. Role labels are simulation only, not authenticated identities; deny by default for participant actions, release activation, sending, or unknown actions. Critical open issues cause a rehearsal stop-and-investigate state; closure does not open participant access. No real user info or free-text participant feedback collected.
- Operational runbook: stop rehearsal on critical issue, triage, mitigate, independently verify (simulated role in this version), close; validate exact release and repeat tests. Actual rollback is separately demonstrated by release smoke; operator must verify real incident resolution and authorization before any future service resume.
- Local status, journal template, explicit record transitions and developer demo available via CLI. CI and installed-release assurance require actual monitoring MCP parity, packet integrity, baseline equality, and access/issue-journal tests.
- A real private beta still requires independent methodology, source rights, security/accessibility and participant consent review, approved authenticated hosting, retention protocol and actual role enforcement independently tested. No participant intake or persistent remote service.

## Reproducible local commands
```sh
python -m ai_workflow.monitoring queue 2026-12-30 all
python -m ai_workflow.monitoring compare api/v1/observations.json 15f320506942f8ad28613eb3d5963697aceb30e1068524e5d4a4bad098683576
python -m ai_workflow.monitoring_eval
python -m ai_workflow.beta_operations status
python -m ai_workflow.beta_operations demo --acknowledge-local-drill
python -m ai_workflow.beta_operations template > local-rehearsal.json
python -m ai_workflow.beta_operations record local-rehearsal.json operator open usability --acknowledge-local-drill > local-rehearsal-next.json
```

Use a new private path for each journal output. Never overwrite an input with shell redirection; keep real participant and credential data out. A hash chain is consistency checking, not tamper-proof storage or an authenticated review. No periodic fetch or alert delivery configured. Do not start a participant-facing service from these developer commands.
