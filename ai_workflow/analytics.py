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


# Explicit fixture-level comparability only: same ANA release, nominal GNI*.
# No inference from shared units or similar metric labels.
REVIEWED_PAIRS = {frozenset(("gni24", "gni"))}

def compare_observations(engine, earlier_id, later_id):
    earlier_id = check_text(earlier_id,160)
    later_id = check_text(later_id,160)
    rows = [engine.records.get("observation:"+i) for i in (earlier_id,later_id)]
    if any(r is None for r in rows):
        return engine.envelope("insufficient_evidence", None)
    a,b = [r["data"] for r in rows]
    if (frozenset((earlier_id,later_id)) not in REVIEWED_PAIRS
        or any(a[k]!=b[k] for k in ("metric","unit","domain","source_id","source_url","status"))
        or any(type(r["value"]) not in (int,float) or not isfinite(r["value"]) for r in (a,b))
        or a["status"]!="Observed" or not (a["period"].isdigit() and b["period"].isdigit())
        or int(a["period"])>=int(b["period"])):
        return engine.envelope("incompatible_or_unreviewed", {"observations":rows},
            "Comparison requires an explicitly approved population, price basis, vintage and chronological pair.")
    return engine.envelope("conditional_comparison", {"observations":rows,
        "absolute_change":round(b["value"]-a["value"],10),"unit":a["unit"]},
        "Nominal change in published rounded levels; not real economic growth or causal attribution.")

