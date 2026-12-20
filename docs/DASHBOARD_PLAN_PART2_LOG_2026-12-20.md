# Dashboard Plan Part 2 — Development reconciliation and decision log
2026-12-20 | Documentation only; no application, data, API or production release changes.
## Verified baseline
GitHub main head fd13ced32b41f3765c751097fa5cbb1fb957ecfe; PR #20; Asana current release status records v0.22.0 exact live HTML SHA256 8c8c92a9d99b4ab64825ed51fddd48f2bf6360bbba41b607bab298db35c0448a, resilience API parity, 56 Python and 37 browser tests, smoke and deterministic build; three workflows passed. See https://github.com/Utpal-Mishra/IRE-INTELLIGENCE/actions/runs/50668189106 . Recorded deployment evidence, not a fresh production test in this planning turn.
Asana at reconciliation: 88 tasks, 22 completed, 66 open. Existing acceptance/completion status remains unchanged. Formal v1.0.0 Public Alpha 13 Dec deadline passed; no new deadline asserted. 
## Development ledger
| Release | Delivered/documented scope | Remaining boundary |
|---|---|---|
| v0.12.0 | Integrated count benchmark, transformation and investor worksheet, outlook/impact | Formal alpha, independent review, qualified pipeline and monetary models |
| v0.13.0 | AES/ABSEI subset and evidence completeness | Source/sector mapping completeness |
| v0.14.0 | Lifecycle/corporate cohorts, filing-listed entities/startup milestones | Complete verified ownership/delivery |
| v0.15.0 | 104 survey series historical horizon screening | Only experimental benchmarks; failed series withheld |
| v0.16.0 | Conditional multi-objective allocation | No calibrated realised causal weights |
| v0.17.0 | Project/client/sector evidence profiles | Selected records, not national register or confirmed client list |
| v0.17.1–2 | Institutional UI, adaptive plots, comparison, regional layers | Accessibility and independent usability |
| v0.18.0 | Historical impact context, 342 published measure-period cells | Separate vintages, not causal evidence |
| v0.19.0 | Delivery/accountability, supplemental project and company profiles, issuer finance, fiscal context | No matched actual hiring or spending inferred |
| v0.20.0 | NUTS3/county readiness, housing and water indicators | Not verified site suitability |
| v0.21.0 | Domestic/foreign ownership & public value, socioeconomic evidence | No causal attribution |
| v0.22.0 | Trade/exposure/resilience with nine conditional stress cases | Preliminary goods and services discrepancy; overlaps not additive |
Source: README and per-release linked docs, Asana release records. All remain technical candidate releases. UI discussions: keep compact left-aligned category/navigation, six-step analytical journey, source-linked logos and charts, units, responsive layouts; later UI refresh is documented; no additional UI change was made during this planning update.
## Decisions (proposed unless stated)
- D-021 User endorsed governed multi-source RAG with MCP-enabled analytical tools (20 Dec). Preserve existing source-first principle, canon and static UI; add optional AI plane.
- D-022 One hybrid database + separate logical evidence collections; structured numbers queried deterministically, no duplicate embeddings as independent evidence.
- D-023 One public read-only MCP server; admin Asana/GitHub separate, approval for modifications; no private ops in public corpus.
- D-024 Official sources first; candidate news pipeline before promotion, no production free NewsAPI; verify rights.
- D-025 Feature flag private beta; release acceptance via tests, evidence, methodology, security/privacy/licence/accessibility review; avoid new version claim until implementation.
## Open risks and mitigations
- Stale/vintage-mixed facts: release metadata, comparability checker, last-good snapshots.
- Copyright/licence incompatibility: document rights gate, minimal permitted metadata, no full-content indexing without permission.
- Prompt injection/privilege escalation: trusted routing, untrusted text, read-only tools, tool schema and output validation, admin isolation.
- Wrong numerical answers: deterministic typed tools, source-cell verification, fixture parity.
- Misleading implied causation/realised investment: status separation, abstention, conservative scenarios.
- Costs and latency: one service, model/provider adapter, caching, quotas and kill switch.
- Source/entity duplication: canonical URLs, hashes and source IDs, review ambiguous relationships.
- Project management drift: Asana acceptance independent from PR/CI, idempotent reconciliation; no automatic closure.
- Public alpha overdue: retain open review and acceptance gates; no false institutional status.
See [AI architecture plan](AI_RAG_MCP_PLAN.md), [roadmap](ROADMAP.md), [architecture](ARCHITECTURE.md).