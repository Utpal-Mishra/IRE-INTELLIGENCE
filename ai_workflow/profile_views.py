"""Read-only profile and graph views over existing canonical evidence."""
from .engine import check_limit, check_text

CAVEAT = "Selected canonical technical-candidate evidence only; not a complete register or verified forecast. No inferred ownership, realised investment or causal claims."


def profile(engine, identifier, limit=20):
    limit = check_limit(limit)
    identifier = check_text(identifier, 200)
    resolved = engine.graph.resolve(identifier)
    if resolved["status"] != "ok":
        return resolved
    node = resolved["data"][0]
    nid = node["id"]
    kind = node["kind"]
    if kind not in {"company", "project", "sector_label", "location_label"}:
        return engine.envelope("unsupported_profile", None, CAVEAT)
    edges = list(engine.graph.edges.values())
    direct = [e for e in edges if nid in (e["subject"], e["object"])]
    projects = {nid} if kind == "project" else {
        e["object"] if kind == "company" else e["subject"]
        for e in direct
        if (kind == "company" and e["predicate"] == "reported_project" and e["subject"] == nid)
        or (kind in {"sector_label", "location_label"} and e["object"] == nid
            and e["predicate"] in {"editorial_sector", "reported_location"})
    }
    ids = {p for p in projects if p in engine.records}
    if kind == "company":
        prefix = "financial:" + nid.split(":", 1)[1] + ":"
        ids.update(eid for eid in engine.records if eid.startswith(prefix))
    records = [engine.records[eid] for eid in sorted(ids)]
    direct.sort(key=lambda e: e["id"])
    return engine.envelope("profile_candidate", {
        "entity": node, "records": records[:limit], "record_total": len(records),
        "relationships": direct[:limit], "relationship_total": len(direct),
        "truncated": len(records) > limit or len(direct) > limit,
        "forecast": None, "complete_register": False,
    }, CAVEAT)


def graph_neighborhood(engine, identifier, limit=20):
    """One-hop graph with original edge lineage; no transitive inference."""
    limit = check_limit(limit)
    resolved = engine.graph.resolve(identifier)
    if resolved["status"] != "ok":
        return resolved
    nid = resolved["data"][0]["id"]
    edges = sorted((e for e in engine.graph.edges.values()
                    if nid in (e["subject"], e["object"])), key=lambda e: e["id"])
    visible = edges[:limit]
    nodes = {nid}
    for edge in visible:
        nodes.update((edge["subject"], edge["object"]))
    return engine.envelope("graph_candidate", {
        "nodes": [engine.graph.nodes[n] for n in sorted(nodes)],
        "edges": visible, "total_edges": len(edges), "truncated": len(edges) > limit,
    }, CAVEAT)
