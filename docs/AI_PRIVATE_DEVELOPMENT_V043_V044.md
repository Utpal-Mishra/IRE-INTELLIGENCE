# v0.43–v0.44 private technical candidate — evidence acquisition and sealed evaluation

30 December 2026. Public dashboard v0.22.0 and frozen 409-record evidence remain unchanged. No participant access or claim of independent evaluation.

## v0.43: source-checked evidence and acquisition backlog

47 candidate statistical figures (33 regional, 9 R&D, 4 energy, 1 FDI) isolated from canonical search/index and accepted claims. Sources were checked through the named public release pages and the selected figures manually transcribed; no automated external API calls or original documents downloaded by the runtime. Each has an exact period, unit, source locator, date, attribution and publisher reuse policy, and is independently unreviewed. Selected records may overlap existing evidence (especially Ireland renewables). These are not 47 verified new independent or promoted records.

- [CSO statistical reuse policy](https://www.cso.ie/en/aboutus/whoweare/copyrightpolicy/) identifies statistical information as CC BY 4.0, subject to exceptions. [County income](https://www.cso.ie/en/releasesandpublications/ep/p-cirgdp/countyincomesandgdp2024/disposableincomebycounty/), Figure 1.3, contains social transfers as a share of disposable income for all 26 counties; seven rounded per-capita income figures from accompanying commentary. No estimate of actual invested value, site feasibility, or wages. [SDG9 innovation](https://www.cso.ie/en/releasesandpublications/ep/p-sdg9/irelandsunsdgs-goal9industryinnovationandinfrastructure2026/innovation/), Table 6.2: three national GERD metrics for 2023–2025 with 2025 estimates, source attribution to CSO and DFHERIS.
- Eurostat [2024 release](https://ec.europa.eu/eurostat/en/web/products-eurostat-news/w/ddn-20251218-2) and [2025 release](https://ec.europa.eu/eurostat/en/web/products-eurostat-news/w/ddn-20261221-1), dataset nrg_ind_ren, Ireland/EU gross final energy consumption share. [Reuse notice](https://ec.europa.eu/eurostat/help/copyright-notice) requires attribution and has exceptions; no third-party graphics reproduced. Publication vintages retained; not automatically spliced into a canonical series.
- FDI: [Annual 2024](https://www.cso.ie/en/releasesandpublications/ep/p-fdia/foreigndirectinvestmentannual2024/) reports 1089.152bn; [June 2026 introduction chart](https://www.cso.ie/en/releasesandpublications/ep/p-fdi/foreigndirectinvestmentinireland2024/intro/) reports 1089.1497bn, both round to 1089bn (2.3m precise vintage difference). Annual 2024 -34.305bn vs [Q3 2026 Table 1.4](https://www.cso.ie/en/releasesandpublications/ep/p-ia/internationalaccountsq32026/balanceofinternationalpayments/) -39.443bn for 2024 (-5.138bn later-minus-earlier). These are source-checked documented explanations, not independent review or determination of revision cause; retain originals, no preferred record.
- [CRO company registry](https://data.gov.ie/dataset/companies) and [CRO Financial Statements](https://opendata.cro.ie/en_GB/dataset/financial-statements) declare CC BY 4.0. CRO portal lists 2022–24 resources, but summary copy says 2022. [2024 resource](https://opendata.cro.ie/en_GB/dataset/financial-statements/resource/4dc79788-845b-4373-aaf9-77be6feb049b) metadata updated 12 October 2026. Direct API content not obtained; no CRO row or matched actual project outcomes imported. Source catalogue and 22 missing-company worklist. Operator-local normalized extract validator checks exact schema, selected company ID, candidate name basis, registration number format, period, metric, currency, finite value, references and duplicate key; no personal addresses; cannot verify underlying filing, legal ownership or number/name match. New proposed entities remain candidates. Actual acquisitions require review.
- Three read-only optional acquisition MCP tools plus three unified explicit routes; 23 total routes across eight local namespaces; canonical inventory unchanged.

## v0.44: genuine independent evaluation protocol

Independent reviewer supplies 50–100 cases, at least 20 positive and 5 negative retrieval cases, and 20 positive and 5 negative answer cases. Cover period, entity scope, geography, metric scope and unsupported prompts; exact known developer question exclusion (does not prove blindness). Reviewer prepares complete relevance labels and typed claims, private 64-hex random salt, separate question-only packet bound to exact snapshot/runtime. Preserve commitment and predictions externally before labels revealed; SHA-256 is not encryption, trusted timestamp, signature or authentication. Actual local prediction uses legacy/current retrieval and verified MCP answer pipeline. Score replays predictions and rejects changes, reports retrieval recall/label precision/MRR/negative abstention, answer exact match/citation-ID precision/no unsupported negative claims/false abstention, facet counts and case-level result without raw questions/identity. Proposed thresholds: recall 85%, selected-label precision 65%, negative retrieval abstention 90%, positive answer exact 90%, negative answers without claims 100%, citation-ID precision 100%, false abstention at most 10%, answer integrity mandatory. Reviewer judgement and utility remain separate. These are engineering proposals, not validated acceptance standards.

The protocol is exercised with synthetic developer fixtures in unit tests and actual MCP developer sample predictions in the integration evaluation. **No independent review or labels have been obtained.** Do not commit reviewer identity, private submissions, account extracts or predictions. Keep private files outside runtime, owner-only 0600. A reviewer/operator should exchange the question packet, not labels, before prediction and record the hash out of band.

Commands (inside exact local runtime, output files outside repo):
```sh
python -m ai_workflow.acquisition plan
python -m ai_workflow.acquisition candidates
python -m ai_workflow.acquisition reconcile
python -m ai_workflow.acquisition cro-template
python -m ai_workflow.acquisition validate-cro /private/local-normalized-extract.json
python -m ai_workflow.independent_holdout status
python -m ai_workflow.independent_holdout template
# Reviewer fills local 0600 label file and independently generated random salt.
python -m ai_workflow.independent_holdout seal /private/labels.json
# Operator saves question-only packet 0600; never reads labels before prediction recorded.
python -m ai_workflow.independent_holdout predict /private/packet.json
# Reviewer reveals labels; preserve predictions 0600.
python -m ai_workflow.independent_holdout score /private/labels.json /private/packet.json /private/predictions.json
python -m ai_workflow.acquisition_eval
```
Review status remains pending; scoring cannot confer approval. Workbench shows candidate evidence, FDI reconciliation, acquisition source and gaps, holdout protocol and blank templates. No persistent host or participant enrolment.
