# Phase 4 — sustainable service foundation (v0.11.0 preview)
Execution date: 2026-12-08. Formal Public Alpha target 2026-12-13. This is an accelerated initial foundation, not completed institutional-grade certification.

## Delivered
Service assurance view; source review inventory (58 source records); coverage of selected corporate actual-spend/revenue/profit fields; previous verified workflow links; proposed service objectives; public correction and accessibility templates; daily read-only service integrity probe (08:45 UTC), validates published HTML SHA-256 against manifest, version/date, source and observation equality, group and regional payload parity; failure artifacts and CI status. No personal data collection, automated institutional outreach, or invented SLA measurements.

## Runbook
- Release: reviewed snapshot, build --check, mock-DOM, Python and browser checks, Pages publish and endpoint verification.
- Daily: CSO candidate acquisition at 07:15 UTC; service probe at 08:45 UTC. Check GitHub Actions for failures. Scheduled execution must be verified; initial push or manual run is not proof of recurrence.
- Failure: inspect workflow logs/artifacts; distinguish network/cache outage, source/schema change, publication mismatch. Keep last validated dataset. Escalate via project issue and Asana task; never auto-promote raw data.
- Recovery: identify last verified commit and release artifact, review revert or forward fix, rerun gated deployment; verify served HTML/API/manifest and record incident. No recovery drill performed.
- Correction: receive observation ID and public source, triage (proposed two working days), assess severity, reproduce and quarantine misleading evidence as necessary, review correction commit and preserve provenance. Do not share confidential or personal records.
- Monthly: review source rights, candidate freshness against publication calendars, coverage, errors, cost and usability; annual methodology and governance review.

## Institutional readiness
Potential collaborators (government/IDA, research institutions, local authorities, enterprises and community organisations) are proposed audiences only. For a pilot: agreed question and scope, accountable owner, lawful data access, accessibility/user research, independent methodology review, data-sharing/security agreement where applicable, measurable task success, correction mechanism, transparent funding and conflicts, exit criteria. No invitations sent, agreements secured, certification or SLA promised.
## Remaining gates
Complete source-by-source rights and numeric audit; independently verify models and methodology; full accessibility assessment; monitored recurring runs and rollback drill; legal entity accounts and historical ABSEI; stakeholder feedback; funding/ownership arrangements. Proposed service objectives are not guaranteed. Public Alpha is not declared until accepted.
