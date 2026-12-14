# Sector investment allocation lab — 9 Dec 2026

## Objective and scope
Reverse-plan a national capital target: X% additional cumulative IDA client capex over a 3/5/10-year forward baseline (2027–29/31/36). This is constant 2024 EUR, not new FDI flows or project commitments. Existing capex scenarios and sector shares are illustrative, not statistically fitted or observed sector shares.

## Input and weighting
- Choose downside/base/upside; cumulative baseline is the sum of annual scenario capex.
- Additional target = baseline × growth / 100; required total = baseline + target.
- Sector baseline = total × assumed sector share; sector headroom = sector baseline × user capacity assumption.
- Investment score = 100 × sector headroom / maximum headroom; priority = investment score × (1 − return weight) + assumed relative return index × return weight.
- Normalise priorities across positive-capacity sectors; equal weighting if all eligible scores are zero. Zero capacity means excluded.
- Defaults: +20%, 5 years, base, 50% additional headroom per sector, return preference 60%, neutral index 50 for every sector, diversified cap 30% of requested uplift. These are modelling choices, not verified outcomes or official targets.
- Actual comparable sector returns/capacities remain unavailable. Return index is a 0–100 planning preference, never a financial ROI or a predicted monetary return.

## Optimisation
Focused: enumerate all subsets of the seven sectors, find the minimum active sector count meeting the target, then maximise weighted priority among minimum-size feasible subsets, filling highest priorities first. If infeasible, use all available headroom and disclose gap.
Diversified: proportional weighted allocation to all eligible sectors, iteratively redistribute unused amount subject to capacity and max share of requested uplift. Report residual when constraints make target infeasible. Max displayed concentration is a share of delivered uplift and can exceed the input limit if target is unmet.
Annual schedule uses proportional annual baseline shape, not separate annual forecasts or project timing.

## Reproducible example
Base 2027–2031: baseline €67.65252208bn, +20% target €13.530504416bn, required total €81.183026496bn, headroom €33.82626104bn. Focused: pharma €8.45656526bn; semiconductors €5.073939156bn (tie broken by existing sector order). Diversified: €2.613664bn each pharma/chips; AI €2.195478bn, medtech €1.837032bn, engineering €1.717551bn, clean energy €1.538328bn, finance €1.014788bn. Both satisfy the illustrative objective. Neutral return defaults do not imply equal observed returns.

## Evidence improvement
Harmonise sector-by-year actual client capex and direct Irish expenditure, jobs/payroll, R&D, exports, and relevant constraints; define units and denominator for any return metric, preserve missing values and data vintages. Build independently validated capacity estimates; calibrate outcome preference indices with transparent methodology. No policy recommendation until these are defensible. Distinguish investment attraction from client expenditure. Existing historical snapshot/API are unchanged.

## Implementation and testing
Offline index.html embeds scripts/sector-allocation.js and scripts/sector-allocation-view.js so Pages and downloaded HTML remain self-contained. When changing either source file, update embedded copy and check parity. Added 19th view and links from Overview and Investment outlook. Interactive input, reset, JSON export, constraints and annual tables. Local JavaScript parse and mock DOM smoke passed; 162 combinations across horizon/baseline/growth/diversification, plus zero capacity, return preference and zero-score cases. Hosted Chromium/Python validation and deployment must be confirmed separately.

## Navigation refinement
Dedicated Investment Allocation Lab is step 4, after Investment Outlook. The simulator is no longer embedded on the Outlook page. The Outlook-to-Lab action transfers the chosen horizon and scenario; all target/sector assumptions retain existing defaults and are editable. No model or data changes.
