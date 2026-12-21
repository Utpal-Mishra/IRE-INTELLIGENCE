"""Read-only analytical contracts over the existing evidence engine."""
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
    result = engine.get_indicator(check_text(identifier,160))
    rows = result["data"]
    return engine.envelope(result["status"], {"total": len(rows), "truncated": len(rows)>limit,
        "observations": rows[:limit]},
        "Raw observations only. No growth, aggregation or comparison inferred across populations, units or vintages.")
