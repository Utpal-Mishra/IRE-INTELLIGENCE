# Private P1 explorer preview — 24 December 2026

Draft PR #34. Run `python -m ai_workflow.profile_explorer` from a verified local runtime. Commands: `search QUERY`, `select ID`, `profile`, `relationships`, `sources`, `quit`. Four opt-in profile MCP tools are defined. No public dashboard change, external model, HTTP service or candidate ingestion.

Implemented: terminal navigation, bounded search, selected-entity context and source/graph retrieval. Tests written but not executed. Browser profile pages, graphical graph, full assistant orchestration, real MCP parity, packaging, rollback, accessibility and independent acceptance remain pending. Do not mark releases complete.

Successor implementation: [v0.29.0-dev review and workbench](AI_PRIVATE_DEVELOPMENT_V029.md). The offline browser preview extends the original terminal navigation and adds a bounded evidence brief, coverage comparison and conditional outlook.
