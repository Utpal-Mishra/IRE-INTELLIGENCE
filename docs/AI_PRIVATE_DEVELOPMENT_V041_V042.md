# v0.41–v0.42 private technical candidate: measured intelligence quality

The public dashboard v0.22.0 and frozen 409-record evidence snapshot remain unchanged. No external acquisitions, automatic evidence promotion, participant enrolment, validated investment recommendation, or persistent host.

## v0.41 — scoped retrieval and coverage intelligence

- Hybrid retrieval now filters explicit year/quarter against recorded structured period, known company and county/peer scope, explicit financial geography; prefers title concepts and title/metadata tokens, with legacy reciprocal-rank fusion as tie-breaker. Lexical and semantic modes retained. Query concepts and exact entity labels are curated, not embeddings or legal-entity resolution. Queries without enough applicable evidence abstain; retrieved records remain candidates only. Hard scope filters can reduce recall on vague or unusual real queries, and are not a full natural-language parser.
- Legacy exact rank reproduction uses the frozen v0.40 algorithm. Compare original 24 developer cases and 32 newly authored scope challenges on the same snapshot at k=5. Original MRR 0.904→1.000, recall 1→1, selected-label precision .480→.925; original negative abstention 4/4→4/4. Challenge MRR .825→1.000, recall .850→1.000, selected-label precision .190→.893, negatives 1/12→12/12. Results are authored during development, not blind independent labels, and selected-label precision is **not exhaustive relevance precision**.
- Company, delivery, county and sector coverage matrix: 5/27 selected companies with financials, 4/27 Irish financial records; actual jobs recorded 1/35 and actual spend 0/35 selected project/funding records. 26 counties, four with selected water rows; 30 survey profiles, 94 series, 1,660 stored survey cells including 109 nulls. Coverage counts are not complete registers or comparable outcomes.
- Source portfolio: exact URL aliases grouped (122 aliases, 92 URLs), explicit CSO label normalization, IDA 37 distinct URLs and CSO 20. Publisher counts may overlap; URL or publisher diversity is not corroboration. Five source diversification proposals reuse stored registry, programme, infrastructure, CSO and policy links; rights and evidence review required. New acquisition count zero. No source was fetched or approved.
- Two candidate FDI metric groups share metric, period, unit, reported status but differ in values; retain both source references and caveats, seek vintage/rounding/scope review. Zero confirmed conflicts or auto-selected preferred values.
- Four optional read-only quality MCP tools, four unified routes; retrieval diagnostic contrasts baseline/current candidate lists and records, not an accepted answer. Existing canonical inventory unchanged.

## v0.42 — measured decision support

Nine predefined developer tasks exercise corporate profit limitations, approximate project delivery, site feasibility, sector scope, investor targeting exclusion, coverage gaps, source concentration, FDI conflict triage and retrieval scope. Actual MCP packets and exact reconstructed payload verification; tasks assess specific deterministic requirements, not human judgment, usability or ROI. Independent operator review handoff bound to exact snapshot/runtime with labelled rubric, reviewer declaration, strict IDs and evidence references. Scoring records never authenticate reviewer or authorize access. Original independent retrieval/answer handoffs now exclude new exact developer query duplicates. No independent review claimed.

Offline workbench adds retrieval evaluation (per-query candidates), coverage intelligence (company/county/survey/source/conflict views) and decision-review checklist with template. CI/installed release verification exercises new real-MCP checks, benchmark non-regression and fail-closed tamper rejection. No live MCP execution by offline file.

## Local commands

```sh
python -m ai_workflow.precision_benchmark
python -m ai_workflow.decision_evaluation evaluate
python -m ai_workflow.decision_evaluation review-template > operator-review.json
python -m ai_workflow.decision_evaluation validate-review operator-review.json
```

Actual independent review, source diversification acquisition, generalisation, user value and production readiness remain open. Obtain authentic review and rights first. Do not commit reviewer identity or records containing private submissions.
