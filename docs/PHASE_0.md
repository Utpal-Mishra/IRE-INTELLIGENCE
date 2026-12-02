# Phase 0 | v0.1.0
2026-12-02 · Research prototype, not an official government service.

## Implementation
Dependency-free single HTML file, responsive layout, semantic controls and source links. This changes the proposed Streamlit MVP to simplify offline demonstration and later static hosting. No user tracking, personal data, credentials, or external runtime dependencies. Source records are embedded for offline use and mirrored in data/phase0-snapshot.json.

## Working scope
Overview, investment history 2021–2025 and H1 2026, case filters and CSV, four sector profiles, regional employment changes and ecosystem directory, target monitor, two adjustable scenario tools, evidence filters and exports. All scenarios are illustrative. Case selection is non-exhaustive and announced outcomes are not realised.

## Verification
Read-back of committed HTML and JSON, embedded snapshot equality, unique IDs, valid source references, target arithmetic, JS syntax compilation; 18 mock-DOM interaction checks passed in JS runtime. Reproducible smoke script: node tests/smoke.mjs. Not a real browser or screen-reader test. No live URL deployed.

## Known gaps and release gates
Full 2000+ history, county-level data, AES/ABSEI series, automatic CSO API and news adapters, granular realised project outcomes, broader policy and wellbeing metrics, partner relationship verification, independent data reuse/licence review, actual browser/mobile accessibility testing, visual QA, hosting, correction workflow and live refresh remain open. Source date precision preserved. No claim of government affiliation. Strategy jobs comparison is commitments versus target, not achieved jobs. A public repository branch is visible; merge and public deployment require review.
