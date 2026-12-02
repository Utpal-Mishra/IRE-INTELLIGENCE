# IRE INTELLIGENCE
Ireland's Economic, Innovation & National Development Intelligence Platform

An independent public-interest initiative to connect Ireland's economic performance, investment, innovation, infrastructure, environmental sustainability and societal well-being with transparent, reproducible evidence.

**Status:** Public Alpha candidate (v0.4.0); target 13 December 2026. Browser QA, deployment and first refresh execution pending. This is not an official Irish Government, IDA Ireland or other agency product. No endorsement, partnership or confidential access is implied.

## Mission
Help residents, policymakers, enterprises, researchers and prospective investors understand Ireland's past, present and possible futures, and assess development opportunities and trade-offs.

## Product
- Public Explorer: national and regional indicators, local development, investment, jobs, housing, infrastructure, health access, climate and well-being.
- Investment & Innovation: FDI, indigenous enterprise, RD&I, sector and partner ecosystems, technology transformation.
- Policy Observatory: versioned national and EU targets, spending, milestones, outcomes and evaluation.
- Strategy Lab: explainable opportunity assessments and conditional scenarios, not automatic decisions.
- Open Evidence: source URLs, dates, methods, revisions, reusable licensed data and corrections.

## Principles
Official data first; distinguish actuals, announcements, commitments, targets and scenarios. No causal claims without a defensible design. Never invent investor intent or confidential project pipelines. Publish only licensed data, preserve statistical disclosure controls, use accessible interfaces, and disclose uncertainty and limitations. Public access should not require an account for basic research.

## Roadmap
- December 2026: focused evidence-backed prototype.
- Q1 2027: reproducible data pipelines, public alpha, accessibility and stakeholder discovery.
- Q2 2027: regional and societal intelligence, policy observatory, public beta.
- H2 2027: validated scenarios, partner discovery, research API and pilot evaluation.
- 2028 onward: institutional collaboration and service maturity, subject to funding, feedback and independent review.

See [product charter](docs/PRODUCT_CHARTER.md), [architecture and governance](docs/ARCHITECTURE.md), [roadmap](docs/ROADMAP.md), [source register](docs/SOURCES.md).

## Development
Open `index.html` directly in any modern browser after downloading it; no installation, API credentials, server, or internet connection required for dashboard interactions. Internet access is needed for original source links. Alternatively run `python -m http.server 8000` from the repository root and open `http://localhost:8000/`.

Current candidate includes seven views, 55 observations, ten selected public announcements, eight regional growth rates, 29 source records, five policy entries, a strategy target monitor and two illustrative scenario tools. All data are curated as of 2026-12-02. `data/phase0-snapshot.json` is the reviewable snapshot embedded in the HTML; edits must update both and pass reconciliation checks. Run `node tests/smoke.mjs` for source checks and mock-DOM interaction tests. CSO QLF01 candidate ingestion and GitHub Actions workflows are implemented but not yet verified running. Candidate data must pass semantic review before publication. No verified live deployment yet. Licensing of software and each dataset remains subject to review. See [Phase 0 release notes](docs/PHASE_0.md).

## Accelerated release deadline — 13 December 2026
See [release plan](docs/ALPHA_RELEASE.md). Public Alpha is a gated delivery milestone, not a claim that all subsequent national-development features are complete.
