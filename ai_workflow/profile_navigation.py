"""Private unified entity discovery and contextual evidence navigation."""
from .engine import check_text, check_limit, normal
from .profile_views import profile, graph_neighborhood

KINDS = {"company", "project", "sector_label", "location_label"}


def discover(engine, query, kind="", limit=20):
    limit = check_limit(limit)
    q = normal(check_text(query, 200))
    if not q or (kind and kind not in KINDS):
        raise ValueError("Invalid discovery filter")
    matches = []
    for node in engine.graph.nodes.values():
        if node["kind"] not in KINDS or (kind and node["kind"] != kind):
            continue
        label = normal(node["label"])
        identifier = normal(node["id"])
        rank = 0 if q in (label, identifier) else 1 if label.startswith(q) else 2 if q in label else None
        if rank is not None:
            matches.append((rank, node["id"], node))
    matches.sort(key=lambda row: row[:2])
    return engine.envelope("entity_candidates", {"results": [r[2] for r in matches[:limit]],
                           "total": len(matches), "truncated": len(matches)>limit,
                           "automatic_selection": False})


def contextual_evidence(engine, identifier, action, limit=20):
    """Explicit selected entity and allowlisted action; no generated factual claims."""
    if action == "profile":
        return profile(engine, identifier, limit)
    if action == "relationships":
        return graph_neighborhood(engine, identifier, limit)
    if action in {"sources", "brief"}:
        result = profile(engine, identifier, limit)
        if result["status"] != "profile_candidate":
            return result
        data = result["data"]
        sources = {s["source_id"]: s for row in data["records"] + data["relationships"]
                   for s in row["sources"]}
        if action == "brief":
            return engine.envelope("contextual_brief_candidate", {
                "entity": data["entity"], "records": data["records"],
                "record_total": data["record_total"],
                "relationship_total": data["relationship_total"],
                "sources": [sources[k] for k in sorted(sources)],
                "truncated": data["truncated"], "claims": [],
                "validated_forecast": None, "investment_intent": None,
                "production_ready": False,
            }, result["caveat"])
        return engine.envelope("contextual_source_candidates", {
            "entity": data["entity"], "sources": [sources[k] for k in sorted(sources)],
            "profile_truncated": data["truncated"], "claims": []})
    raise ValueError("Unsupported contextual action")
