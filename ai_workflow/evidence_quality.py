"""Read-only snapshot/index reconciliation and coverage diagnostics.

Technical integrity is not factual accuracy, source rights, or independent approval.
Nulls are missing, not zero. Possible duplicate/conflict groups are review leads.
"""
from collections import Counter, defaultdict
from itertools import combinations
import json
import math
from .engine import EvidenceEngine, valid_url
from .analytics import GROUPS, compare_observations
from .release_identity import identity
from .orchestration import same, digest
from .relationships import PREDICATES


def expected_inventory(snapshot):
    """Derive the declared record/source inventory independently of index output."""
    sources = {}
    for namespace, docs in (
        ("core", snapshot["sources"]),
        ("profile", snapshot["profile_intelligence"]["sources"]),
        ("resilience", snapshot["resilience"]["sources"]),
        ("accountability", snapshot["accountability"]["sources"]),
    ):
        for key, doc in docs.items():
            publisher, title, published, url = (doc[:4] if isinstance(doc, list) else (
                doc.get("publisher"), doc.get("title") or doc.get("publication") or doc.get("release"),
                doc.get("date") or doc.get("period"), doc.get("url")))
            sid = namespace + ":" + key
            sources[sid] = {"source_id":sid, "publisher":publisher, "title":title,
                "published":published, "url":url, "rights_status":"source-specific review pending"}
    rows = []
    def add(eid, collection, data, sids):
        rows.append((eid, collection, data, list(dict.fromkeys(sids))))
    for row in snapshot["observations"]:
        add("observation:"+row["id"], "observations", row, ["core:"+row["source_id"]])
    for row in snapshot["profile_intelligence"]["projects"]:
        ids = ["profile:"+row["source"]]
        if row.get("latest_source"):
            ids.append("profile:"+row["latest_source"])
        add("project:"+row["id"], "projects", row, ids)
    for client in snapshot["profile_intelligence"]["clients"]:
        for index, row in enumerate(client["financials"]):
            add(f'financial:{client["id"]}:{index}', "financials", row, ["profile:"+row["source"]])
    for row in snapshot["resilience"]["exposures"]:
        add("exposure:"+row["id"], "exposures", row, ["resilience:"+row["source"]])
    for sid, source in sources.items():
        add("source:"+sid, "sources", source, [sid])
    return rows, sources


def _finite(value):
    return type(value) in (float, int) and math.isfinite(value)


def report(engine):
    raw, expected_sources = expected_inventory(engine.snapshot)
    issues = []
    def issue(severity, code, identifiers, field=None):
        row = {"severity":severity,"code":code,"ids":sorted(set(identifiers)),"field":field}
        issues.append({"issue_id":digest(row)[:20],**row})

    counts = Counter(eid for eid,_,_,_ in raw)
    for eid,n in counts.items():
        if n != 1:
            issue("blocking","duplicate_declared_id",[eid])
    declared = {eid:(coll,data,sids) for eid,coll,data,sids in raw}
    for eid in sorted(set(declared)-engine.records.keys()):
        issue("blocking","declared_record_not_indexed",[eid])
    for eid in sorted(engine.records.keys()-set(declared)):
        issue("blocking","undeclared_index_record",[eid])
    for sid in sorted(set(expected_sources)|set(engine.sources)):
        actual, expected = engine.sources.get(sid), expected_sources.get(sid)
        if expected is None or actual is None or not same(actual,expected) or not valid_url(expected["url"]):
            issue("blocking","source_registry_mismatch",[sid])
        elif not all(expected[k] for k in ("publisher","title","published")):
            issue("review","source_metadata_gap",[sid])

    linked = 0
    by_collection = Counter()
    for eid,(coll,data,sids) in sorted(declared.items()):
        r = engine.records.get(eid)
        if r is None:
            continue
        by_collection[coll] += 1
        if r.get("collection") != coll or r.get("evidence_id") != eid or not same(data,r.get("data")):
            issue("blocking","record_payload_mismatch",[eid])
        expected = [expected_sources.get(sid) for sid in sids]
        if not sids or any(s is None for s in expected) or not same(expected,r.get("sources")):
            issue("blocking","record_lineage_mismatch",[eid])
        else:
            linked += 1
        if coll == "observations":
            if data.get("source_url") != expected_sources.get(sids[0],{}).get("url"):
                issue("blocking","observation_url_mismatch",[eid])
            if not _finite(data.get("value")) or any(not data.get(k) for k in ("metric","period","domain","unit","status","caveat")):
                issue("blocking","invalid_observation_fields",[eid])
        if coll == "financials" and (not _finite(data.get("value")) or any(not data.get(k) for k in ("metric","geography","year","period","unit","status","note"))):
            issue("blocking","invalid_financial_fields",[eid])

    fts = list(engine.db.execute("SELECT evidence_id,title,context FROM evidence"))
    fts_ids = Counter(row[0] for row in fts)
    for eid in sorted(set(fts_ids)|engine.records.keys()):
        if fts_ids[eid] != 1 or eid not in engine.records:
            issue("blocking","fts_inventory_mismatch",[eid])
    for eid,title,context in fts:
        r = engine.records.get(eid)
        if r and (title != r["title"] or context != r["context"]):
            issue("blocking","fts_text_mismatch",[eid])
    for eid in engine.quarantined:
        issue("blocking","quarantined_declared_record",[eid])

    # Same reported key is not enough to establish shared definitions or vintage.
    groups = defaultdict(list)
    for eid,(coll,d,_) in declared.items():
        if coll == "observations":
            key = tuple(d.get(k) for k in ("metric","domain","period","unit","status"))
            groups[key].append((eid,d))
    possible_groups = 0
    for group in groups.values():
        if len(group) > 1:
            possible_groups += 1
            differing = len({json.dumps(d["value"],allow_nan=False) for _,d in group}) > 1
            issue("review","possible_scope_or_vintage_difference" if differing else "possible_overlap",
                  [eid for eid,_ in group])

    pairs = 0
    for name,_,_,ids in GROUPS:
        for a,b in combinations(ids,2):
            r = compare_observations(engine,a,b)
            if r["status"] == "conditional_comparison":
                pairs += 1
            else:
                issue("blocking","allowlisted_pair_not_reconciled",[a,b],name)
    edges = engine.graph.edges
    for eid,edge in sorted(edges.items()):
        if (edge["subject"] not in engine.graph.nodes or edge["object"] not in engine.graph.nodes
                or edge["predicate"] not in PREDICATES or not edge["sources"]
                or any(not same(s,expected_sources.get(s["source_id"])) for s in edge["sources"])
                or sorted(set(s["url"] for s in edge["sources"]))!=edge["distinct_source_urls"]):
            issue("blocking","relationship_lineage_mismatch",[eid])
    for row in engine.graph.candidates:
        issue("review","unresolved_relationship_candidate",[row["record_id"]])

    projects = [(eid,d) for eid,(coll,d,_) in declared.items() if coll == "projects"]
    fields = {}
    for field in ("amount","planned_jobs","actual_jobs","actual_spend","due_year"):
        missing = [eid for eid,d in projects if d.get(field) is None or d.get(field)==""]
        fields[field] = {"reported":len(projects)-len(missing),"missing":len(missing),
                         "denominator":len(projects)}
        if missing:
            issue("review","project_field_not_recorded",missing,field)
    profiles = engine.snapshot["profile_intelligence"]["clients"]
    financial_coverage = Counter()
    for c in profiles:
        if c["financials"]:
            financial_coverage["with_any_financial_record"] += 1
        else:
            issue("review","client_no_financial_records",["company:"+c["id"]])
    by_url = defaultdict(list)
    for sid,s in expected_sources.items():
        by_url[s["url"]].append(sid)
    aliased = [sorted(ids) for ids in by_url.values() if len(ids)>1]
    issues.sort(key=lambda i:(i["severity"]!="blocking",i["code"],i["issue_id"]))
    severity = Counter(i["severity"] for i in issues)
    data = {"runtime_sha256":identity(),"declared_records":len(raw),"indexed_records":len(engine.records),
        "reconciled_lineage_records":linked,"fts_rows":len(fts),"collections":dict(sorted(by_collection.items())),
        "source_aliases":len(expected_sources),"distinct_source_urls":len(by_url),
        "shared_url_alias_groups":sorted(aliased),"possible_overlap_groups":possible_groups,
        "graph":{"nodes":len(engine.graph.nodes),"edges":len(edges),"unresolved":len(engine.graph.candidates)},
        "comparison_pairs":{"expected":sum(len(ids)*(len(ids)-1)//2 for _,_,_,ids in GROUPS),"reconciled":pairs},
        "project_fields":fields,"company_financial_coverage":{"total_companies":len(profiles),**financial_coverage},
        "issue_counts":{"blocking":severity["blocking"],"review":severity["review"]},
        "issues":issues,"independent_review":"pending","production_ready":False,
        "scope":"Selected frozen snapshot only. No completeness of national register, external source accuracy, rights or recency implied. No automatic corrections or promotion."}
    return engine.envelope("integrity_failed" if severity["blocking"] else "reconciled_review_required",data)


def main():
    e=EvidenceEngine()
    try:
        result=report(e)
        print(json.dumps(result,sort_keys=True,indent=2,allow_nan=False))
        if result["status"]=="integrity_failed":
            raise SystemExit(1)
    finally:
        e.close()


if __name__=="__main__":
    main()
