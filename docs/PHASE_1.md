# Phase 1 integration — v0.6.0 public preview candidate
Actual execution date: 2026-12-02. Public Alpha target: 2026-12-13. This is a bounded preview, not certification of the whole Phase 1 roadmap.

## Delivered
- Nine dashboard views including Public explorer and Data status.
- 77 observations / 35 sources, 10 selected announcements, five policy entries, eight regional growth rates, two scenario tools.
- IDA direct employment history 2017–2025, original annual vintages; 2024 reported 302,566 differs from revised comparison underlying 2025 report. Do not derive YoY from mixed vintages.
- Public value: SILC 2025 household income and poverty, Q3 2026 dwelling completions, EI and agency-assisted employment and exports. Agency populations overlap. Reconciled dwelling total 1,527 + 5,163 + 3,464 = 10,154.
- Source links, evidence CSV and user correction route. National data only for public outcomes; regional visuals schematic.
- CSO QLF01 and NDQ01 independent acquisition; immutable content hashes, candidate status and run health summary; candidate data never automatically replaces reviewed snapshot.
- scripts/build.py validates source IDs, statuses, arithmetic, snapshot and HTML parity; creates release-manifest output. Controlled update: review candidate, edit canonical JSON, run python scripts/build.py, review diff, run tests, merge.
- CI and GitHub Pages deployment gated by snapshot checks, mock-DOM tests, Python tests and Chromium. After deployment verify HTTP response.
- 23 mock-DOM interaction checks executed successfully in connector JS runtime. Full browser tests and live CSO requests not confirmed in current environment. No guarantee of accessibility conformance.

## Rights and corrections
CSO statistical information CC BY 4.0 unless otherwise stated: https://www.cso.ie/en/aboutus/whoweare/copyrightpolicy/
IDA PSI reuse: https://www.idaireland.com/corporate-governance ; DETE: https://enterprise.gov.ie/en/re-use-of-public-service-info/ ; licence context: https://data.gov.ie/pages/re-useofpublicsectorinformation .
Contains Irish Public Sector Information licensed under a Creative Commons Attribution 4.0 International (CC BY 4.0) licence where applicable. Short facts and independently authored summaries; no copied publisher graphics or logos. Third-party material not relicensed. Source-specific rights and comprehensive independent audit remain open. Use GitHub Issues for corrections, reproduce issue, identify affected IDs and sources, quarantine inaccurate claims, review correction PR, regenerate and publish only after tests.

## Risk / decision register
R01: original release vintages may differ; do not infer growth from incompatible totals.
R02: raw CSO schema valid does not establish semantic equivalence; hold candidate separate.
R03: regional tiles are schematic and not county-level evidence.
R04: public hosting requires GitHub Pages activation and passing CI; retain offline file.
R05: no formal institutional affiliation; no personal data, private interview context, or investor pipeline.
D01: retain dependency-free dashboard until public feedback supports backend complexity.
D02: preview may be merged to main with deployment gated; v1.0.0 only after release checks.
D03: public-interest KPIs include household outcomes, not just FDI. No causal inference without study design.

## Open deliverables
Confirm workflow execution, source retrieval, browser screenshot review and site URL; full source-by-source audit, automated semantic mapping, multi-source publication, accessible geographic boundary data, county coverage, stakeholder research, advanced models and sustained operations. Long-term programme remains post-alpha.

## Hosted runs — 2026-12-02
- CSO candidate refresh run 46991833445 passed: 4,415 QLF01 and 500 NDQ01 numeric observations; no failures. Artifact 15665845242. Candidate only, not published statistics.
- Build, 23 scripted interaction tests and five Python tests passed in runs 46991833528 and 46991833550. Chromium installation failed on Ubuntu 26.04 because pinned Playwright 1.51.1 did not support it. Ubuntu 24.04 pinned in commit e00a9edd9900d8433a5537b5e84da30575d15413. Browser tests must pass before publishing.
