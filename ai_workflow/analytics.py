"""Read-only analytical contracts over the existing evidence engine."""
from math import isfinite
from .engine import check_text, check_limit

def company_profile(engine, company_id, limit=20):
    limit = check_limit(limit)
    cid = check_text(company_id, 160)
    clients = engine.snapshot["profile_intelligence"]["clients"]
    client = next((c for c in clients if c["id"] == cid), None)
    if client is None:
        return engine.envelope("insufficient_evidence", None)
    projects = [r for r in engine.records.values()
                if r["collection"] == "projects" and r["data"]["client"] == cid]
    financials = [r for r in engine.records.values()
                  if r["collection"] == "financials" and r["evidence_id"].startswith("financial:"+cid+":")]
    return engine.envelope("ok", {"company_id": cid, "name": client["name"],
        "projects": projects[:limit], "financials": financials[:limit],
        "project_count": len(projects), "financial_count": len(financials),
        "truncated": len(projects)>limit or len(financials)>limit},
        "Selected published records only; no inferred ownership, delivery or consolidated financial totals.")

def sector_projects(engine, sector, limit=20):
    sector = check_text(sector, 160)
    limit = check_limit(limit)
    rows = [r for r in engine.records.values() if r["collection"] == "projects"
            and r["data"]["sector"] == sector]
    return engine.envelope("ok" if rows else "insufficient_evidence",
        {"sector": sector, "total": len(rows), "truncated": len(rows)>limit, "projects": rows[:limit]},
        "Exact editorial sector label; not a statistical industry crosswalk or complete investment register.")

def indicator_series(engine, identifier, limit=20):
    limit = check_limit(limit)
    identifier = check_text(identifier,160)
    matched = engine.records.get("observation:" + identifier)
    result = engine.get_indicator(matched["data"]["metric"] if matched else identifier)
    rows = result["data"]
    return engine.envelope(result["status"], {"total": len(rows), "truncated": len(rows)>limit,
        "observations": rows[:limit]},
        "Raw observations only. No growth, aggregation or comparison inferred across populations, units or vintages.")


# Candidate same-vintage temporal comparisons, explicitly enumerated from
# source-linked snapshot metadata. Independent statistical review remains open.
# IDs, source, and period type are pinned; shared units alone are insufficient.
GROUPS = (
    ("nominal_gni", "C", "annual", ("gni24", "gni")),
    ("annual_dwellings", "T", "annual", tuple(f"dw{y}" for y in range(2015, 2026))),
    ("q3_dwellings", "AE", "q3", ("home25q3", "home26q3")),
    ("q3_employment", "D", "q3", ("jobs25", "jobs")),
    ("poverty_risk", "AD", "silc", ("poverty23", "poverty24", "poverty25")),
    ("renewable_share", "AK", "annual", ("renewables24", "renewables")),
    ("life_satisfaction", "AP", "silc", ("lifeLow24", "lifeLow25")),
    ("ehealth_indicator", "Z", "annual", ("ehealth22", "ehealth25")),
    ("inward_fdi_return", "AV", "annual", tuple(f"inroi{y}" for y in range(2014, 2025))),
    ("outward_fdi_return", "AV", "annual", tuple(f"outroi{y}" for y in range(2014, 2025))),
    ("historical_fdi_transactions", "AU", "annual", tuple(f"fdiflow{y}" for y in range(2017, 2025))),
    ("fdi_stock", "AU", "annual", ("fdistock23", "fdistock24")),
    ("equity_flows", "AU", "annual", ("equity2023", "equity2024")),
    ("reinvested_earnings", "AU", "annual", ("reinvest2023", "reinvest2024")),
    ("other_capital", "AU", "annual", ("other2023", "other2024")),
    ("revised_fdi_transactions", "AW", "annual", ("fdiflowLatest24", "fdiflowLatest25")),
    ("revised_fdi_ytd", "AW", "ytd", ("fdiflowLatest25YTD", "fdiflowLatest26YTD")),
)

def _year(period, kind):
    import re
    patterns = {"annual": r"([0-9]{4})", "q3": r"([0-9]{4}) Q3",
                "silc": r"SILC ([0-9]{4})", "ytd": r"([0-9]{4}) Q1–Q3"}
    match = re.fullmatch(patterns[kind], period)
    return int(match[1]) if match else None

def comparison_inventory():
    return [{"group": name, "source_id": "core:"+source, "period_kind": kind,
             "observation_ids": list(ids), "chronological_pairs": len(ids)*(len(ids)-1)//2,
             "independent_review": "pending"} for name, source, kind, ids in GROUPS]

def compare_observations(engine, earlier_id, later_id):
    earlier_id = check_text(earlier_id,160)
    later_id = check_text(later_id,160)
    rows = [engine.records.get("observation:"+i) for i in (earlier_id,later_id)]
    if any(r is None for r in rows):
        return engine.envelope("insufficient_evidence", None)
    a,b = [r["data"] for r in rows]
    group = next((g for g in GROUPS if earlier_id in g[3] and later_id in g[3]), None)
    ya,yb = (_year(r["period"],group[2]) for r in (a,b)) if group else (None,None)
    if (not group or a["source_id"] != group[1]
        or any(a[k]!=b[k] for k in ("metric","unit","domain","source_id","source_url","status"))
        or any(type(r["value"]) not in (int,float) or not isfinite(r["value"]) for r in (a,b))
        or a["status"]!="Observed" or ya is None or yb is None or ya >= yb):
        return engine.envelope("incompatible_or_unreviewed", {"observations":rows},
            "Comparison requires an allowlisted same-vintage population, unit, period type and chronological pair.")
    return engine.envelope("conditional_comparison", {"observations":rows,
        "group": group[0], "absolute_change":round(b["value"]-a["value"],10),
        "unit":"percentage points" if a["unit"]=="%" else a["unit"],
        "observation_unit":a["unit"], "independent_review":"pending"},
        "Difference between published observations, retaining original scope and caveats; not causal attribution, real growth or project ROI. Independent methodology review pending.")
