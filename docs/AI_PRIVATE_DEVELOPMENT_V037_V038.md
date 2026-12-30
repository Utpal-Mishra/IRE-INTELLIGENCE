# v0.37–v0.38 private development

**Status: technical candidate; participant access withheld.** Frozen public v0.22 snapshot and independent-review requirements remain unchanged. No new source content, new external service, outbound communication, investor qualification, model-derived probability, or public deployment.

## v0.37 — Actionable investor research

- Explicit first-entry *verification* and expansion research mandates; exact sector selection.
- Seven existing leads: six with unknown Irish presence and one announced project. Neither unknown presence nor announcement is proof of operational status. Alphabetical research queue with auditable exclusions, not a weighted ranking.
- Six dependency-ordered evidence tasks per eligible plan: legal entity, ownership, Irish footprint, additionality, feasibility, independent evidence and rights review. Only the initial research task is ready; downstream steps are blocked by prior review. IDs bind snapshot, runtime, lead, mandate and gate. No task completion or outreach is implied.
- Optional local stdio targeting service provides discovery, queue and plan. Unified research adds explicit `target_queue` / `due_diligence` routes; existing read-only service boundaries remain intact.
- Offline workbench adds targeting filters, plans, source links and explicit packet request selection.

## v0.38 — Controlled private-beta preparation

- Eleven documented human gates covering source rights, retrieval/answer labels, targeting/scenario methodology, security/privacy, accessibility, incident/rollback, participant consent/scope, hosting and operator authorization.
- Review template binds exact runtime and snapshot. Schema, gate completeness and decision metadata are checked; reviewer identity, evidence validity, authority and independence are **not authenticated**. Even all recorded approvals do not enable access.
- Fixed local rehearsal cases exercise real MCP packet generation, exclusions, scenario boundaries, invalid inputs, and prohibited routes. Explicit acknowledgement, bounded case and section budgets, quality preflight, exact response verification, fail-stop and redacted outcome-only report. No arbitrary participant prompts or retention.
- Browser view previews pending gates and read-only template; it does not execute MCP or enroll users.
- CI and installed release rollback smoke include beta evaluation. No persistent host or participant access mechanism is enabled.

## Operator commands (isolated installed runtime)

```sh
python -m ai_workflow.beta_eval
python -m ai_workflow.beta_control status
python -m ai_workflow.beta_control review-template > beta-review.json
python -m ai_workflow.beta_control drill --acknowledge-local-drill
python -m ai_workflow.beta_control validate-review beta-review.json
python -m ai_workflow.private_workbench --output /private/path/workbench.html
```

Store actual review submissions privately; do not commit personal reviewer/participant data. Never promote based solely on a successful developer rehearsal. For any actual participant trial, separately approve the host, access controls, retention and incident procedure, obtain authentic independent evidence and methodology review, and verify consent and operator approval for the exact release.
