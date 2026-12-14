# Analytical journey — navigation refinement

Six ordered modules: 
1. **Investment Performance** — Understand historical performance. Financial flows, jobs, local expenditure and corporate groups.
2. **Investment Impact Explorer** — Evaluate economic outcomes. Compare annual investment with employment, innovation, growth and other outcomes.
3. **Investment Outlook** — Explore future possibilities. Conditional 3-, 5- and 10-year investment pathways.
4. **Investment Allocation Lab** — Determine the strategy. Set an investment target and compare focused and diversified strategies.
5. **Investor Discovery** — Identify potential companies. Research leads, feasibility and Irish presence screening.
6. **Strategic Transformation Lab** — Support execution and innovation. Assess transformation readiness, employment and opportunity scenarios.

Context views (Overview, Investment, Sectors, Irish startups, Retention & Brexit), national development views and evidence/service views retained. 20 total views. Removed embedded copies of impact and allocation; previous/next links and overview shortcuts connect dedicated pages. Outlook has national project and capex scenario lines, cumulative comparisons, sector share bars, source and benchmark detail. Selected scenario and horizon carry into Allocation Lab via the action or Next. No new forecasts, empirical weights, evidence or APIs; v0.12.0 candidate remains. 84 pre-commit mock-DOM checks passed. Hosted validation required.

## Compact two-level navigation — 14 December 2026
Four permanent category buttons; only one horizontal sub-navigation row visible. Category activation opens its last visited page (default first), keeps focus on category; subpage navigation and journey shortcuts synchronise category and selected view. On narrow screens the two rows scroll horizontally instead of expanding vertically; keyboard buttons and focus indicators retained. All 20 views, six-step order, data, models and exports unchanged. 90 precommit interaction checks; hosted verification required.

## Full-width navigation refinement — 14 December 2026
Both horizontal rows now span the viewport, with equal-width desktop tabs and small edge gutters; labels retain intrinsic minimum widths, so narrow screens scroll instead of clipping. Category memory and journey navigation are unchanged. Added geometry regression covering all four categories and narrow-screen access. No data or model changes.

## Wide-screen balance refinement — 14 December 2026
Supersedes edge-to-edge tab stretching: the navigation shell remains full width, while both rows align to the dashboard's bounded content rail. Four equal primary buttons, readable 15px/14px labels, stronger selected states, compact secondary buttons capped at 250px, and mobile scrolling. The sparse Evidence & Service row no longer stretches three buttons into very wide cells. Added desktop geometry checks at 1905px and 1440px. All routes, data and models preserved.

## Restore original left-aligned two-tier navigation — 14 December 2026
At the user's request, restored the compact, left-aligned layout from commit e035786a6a1eb7809adfb364373a4779c1120824, superseding the full-width and bounded-rail styling experiments. Both rows use natural label widths; four categories and their child tabs, category memory, responsive scrolling and analytical journey remain unchanged. The application HTML is byte-for-byte identical to the original verified two-tier release. Restored the corresponding browser suite; added left-alignment geometry regression.

## Restore immediately preceding navigation design — 14 December 2026
User requested undo of the last left-aligned restoration. Restored index.html and browser test suite exactly from verified commit 0df4fb943f890ab356c7ee812c997e8597366420. Larger 15px/14px labels, dark-green active primary category, dashboard-content alignment and capped child widths are back. All data, application modules and models remain unchanged. Documentation history retained.

## Screenshot-confirmed navigation baseline — 14 December 2026
User supplied reference image showing compact left-aligned category and subcategory rows, pale green selected tabs and natural label widths. Restore original two-tier design exactly, with left-alignment regression test, from cd2f374fd3d2d0686de330ee116a25be64fdbf92 (HTML originally e035786a6a1eb7809adfb364373a4779c1120824). This is the explicitly selected visual baseline. Do not stretch or redesign tabs unless requested. All data, modules and scripts unchanged.

## Production verification hardening — 14 December 2026
User reported that the older centred dark-green navigation still appeared after screenshot-confirmed restoration. Prior workflow succeeded but verified deployed HTML against a deployed manifest only, which did not prove identity with the intended commit. Pages deploy now checks the exact source SHA256 against a cache-busted HTTP response, retries propagation, and checks original compact navigation CSS markers. No HTML/data changes. Browser caching remains a possible explanation, not established until verification. The preferred layout remains the screenshot-confirmed left-aligned two-tier baseline.
