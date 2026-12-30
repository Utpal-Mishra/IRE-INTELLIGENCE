"""Same-kind evidence inventory comparison, never a financial or suitability score."""
from .engine import check_text, check_limit
from .profile_navigation import KINDS
from .profile_views import profile


def coverage_summary(data):
    records = data["records"]
    edges = data["relationships"]
    return {
        "entity": data["entity"], "record_total": data["record_total"],
        "relationship_total": data["relationship_total"],
        "shown_records": len(records), "shown_relationships": len(edges),
        "shown_project_records": sum(r["collection"] == "projects" for r in records),
        "shown_financial_records": sum(r["collection"] == "financials" for r in records),
        "shown_source_ids": sorted({s["source_id"] for r in records + edges for s in r["sources"]}),
        "shown_source_urls": sorted({s["url"] for r in records + edges for s in r["sources"]}),
        "truncated": data["truncated"],
    }


def compare_coverage(engine, left_id, right_id, limit=20):
    limit = check_limit(limit)
    left_id, right_id = check_text(left_id, 200), check_text(right_id, 200)
    left, right = engine.graph.nodes.get(left_id), engine.graph.nodes.get(right_id)
    if (not left or not right or left_id == right_id or left["kind"] not in KINDS
            or left["kind"] != right["kind"]):
        return engine.envelope("clarification_required", {"claims": [], "production_ready": False},
                               "Select two distinct exact canonical IDs of the same supported kind.")
    a = profile(engine, left_id, limit)["data"]
    b = profile(engine, right_id, limit)["data"]
    aa, bb = coverage_summary(a), coverage_summary(b)
    shared = sorted({r["evidence_id"] for r in a["records"]} & {r["evidence_id"] for r in b["records"]})
    return engine.envelope("profile_coverage_comparison", {
        "left": aa, "right": bb, "shared_shown_record_ids": shared,
        "shared_shown_source_urls": sorted(set(aa["shown_source_urls"]) & set(bb["shown_source_urls"])),
        "claims": [], "rank": None, "investment_intent": None, "production_ready": False,
        "complete_register": False,
    }, "Counts represent selected evidence coverage, not investment value or performance. Shared sources are not independent corroboration. Shown counts may be truncated.")
