# v0.31.0 / v0.32.0-dev — evidence assurance and answer validation

30 December 2026. Private/local candidate built on the verified v0.30 draft. No changes to canonical observations or public v0.22.0 dashboard; no live feeds, external LLM, automatic source promotion or new public MCP tools.

## v0.31.0 P0: reconciliation and evidence completeness
- Independent declaration-to-index inventory from the frozen snapshot, exact record payloads, lineage/source aliases, FTS membership and text, graph endpoint/source checks and all allowlisted temporal comparison pairs. Blocking integrity issues fail CI and withhold the offline workbench.
- 409 declared/indexed FTS records with 409 reconciled lineage records; 122 source aliases / 92 distinct URLs; 208/208 candidate comparison pairs. Zero blocking issues on the frozen snapshot. There are 30 grouped review issues, not 30 established factual errors: project missing fields, selected companies without financial evidence, ambiguous overlaps or unresolved references. Shared URLs are not corroboration. Missing values are not zero.
- Selected project field coverage (35 total): reported amount 19, planned jobs 17, actual jobs 1, actual spend 0, due year 8. Only 5 of 27 selected companies have any indexed financial records. These counts do not establish completeness of a national register or realised investment.
- New offline evidence-quality view with filterable issue inventory and field coverage; retains source/snapshot identity and fail-closed generation. No candidate ledger and no source fetching.

## v0.32.0 P0: answer evaluation and evidence integrity
- Final response boundary recomputes expected claims, exact numeric values/types, status/period/unit/caveat, full citation closure, raw snapshot source metadata, candidate-only retrieval, final rendered text, trace digests and model references/conditional outputs. Fail closed without partial claims if mismatched. Technical assurance tiers deliberately have no confidence probability and no production approval.
- 100 developer fixtures: 60 exact reported observations, 17 allowlisted comparisons, 23 unsupported, ambiguous, malformed or retrieval-only cases. Separate six real-MCP route checks and 13 final-response tampering challenges. These are deterministic developer regression fixtures, not independent evaluation, forecasting accuracy or representative chatbot accuracy. Existing model/orchestration tests retained.
- Independent answer-review template and scorer bound to exact snapshot and runtime. Requires 20+ positive and 5+ negative reviewer-labelled cases, rejects known exact developer prompts and duplicate normalized requests. Reviewer identity, independence, source rights and correctness cannot be authenticated by these checks. No independent review supplied.
- CI runs full quality and answer reports, independent-answer template, existing tests and installed release smoke + rollback. No automatic release approval.

## Private operator commands
From the hash-verified packaged runtime:

```bash
python -m ai_workflow.evidence_quality
python -m ai_workflow.answer_eval
python -m ai_workflow.answer_review template
python -m ai_workflow.answer_review score PRIVATE_INDEPENDENT_ANSWER_LABELS.json
python -m ai_workflow.private_workbench --output PRIVATE_DIRECTORY/workbench.html
```

The score input is local, with schema/runtime/snapshot binding; each case requires question, expected_status and expected_claims (kind, metric, value, unit, period, observation_status and evidence_ids). Keep actual reviewer labels private; CI uploads only developer evaluation and empty template. Review rights, independent methodology, security/accessibility, new data acquisition and formal acceptance separately. Public deployment remains withheld; local activation/rollback is not persistent hosting.
