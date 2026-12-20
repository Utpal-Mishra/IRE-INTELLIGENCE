"""Conservative one-hop relationship index over the published snapshot only."""
from collections import defaultdict
import hashlib
import json
from .engine import check_text, check_limit, normal

PREDICATES = {"reported_project", "reported_location", "editorial_sector", "listed_subsidiary", "reported_milestone", "documented_partnership"}
CAVEAT = "Selected linked records, not a complete register. Labels are not legal identities or geocoded sites; milestones retain original scope, status and missing values. No transitive ownership or causal inference."

class RelationshipIndex:
    def __init__(self, engine):
        self.engine = engine
        self.nodes = {}
        self.edges = {}
        self.aliases = defaultdict(set)
        self.candidates = []
        p = engine.snapshot["profile_intelligence"]
        a = engine.snapshot["accountability"]
        for c in p["clients"]:
            cid = self.node("company", c["id"], c["name"])
            for entity in c["listedEntities"]:
                sid = "profile:" + entity["source"]
                eid = self.node("listed_entity", entity["id"], entity["name"])
                self.edge(cid, "listed_subsidiary", eid, [sid], entity)
        for proj in p["projects"]:
            pid = self.node("project", proj["id"], proj["id"])
            cid = "company:" + proj["client"]
            record = engine.records.get(pid)
            if not record or cid not in self.nodes:
                self.candidates.append({"record_id":pid,"reason":"unresolved project/company evidence"})
                continue
            self.nodes[pid]["label"] = record["title"] + " — " + proj["period"]
            sources = [x["source_id"] for x in record["sources"]]
            self.edge(cid,"reported_project",pid,sources,proj)
            for field, kind, rel in (("location","location_label","reported_location"),("sector","sector_label","editorial_sector")):
                label = proj[field]
                label_id = hashlib.sha256(label.encode()).hexdigest()[:20]
                obj = self.node(kind,label_id,label)
                self.edge(pid,rel,obj,sources,{"project_id":proj["id"],field:label,"period":proj["period"],"stage":proj["stage"]})
            for ref in proj.get("related_records",[]):
                self.candidates.append({"record_id":pid,"reference":ref,"reason":"legacy reference not resolved to a canonical ID; not promoted"})
        for event in a["events"]:
            pid = "project:" + event["cohort"]
            if pid not in self.nodes:
                self.candidates.append({"record_id":event["id"],"reason":"unresolved cohort"})
                continue
            eid = self.node("event",event["id"],event["metric"]+" — "+event["date"])
            self.edge(pid,"reported_milestone",eid,["accountability:"+event["source"]],event)
        for subject,obj,sector,description,sid,status in engine.snapshot["relationships"]:
            # Named participants remain scoped to this source register. No fuzzy company merge.
            left,right = [self.node("participant",hashlib.sha256(x.encode()).hexdigest()[:20],x) for x in (subject,obj)]
            self.edge(left,"documented_partnership",right,["core:"+sid],{"sector":sector,"description":description,"status":status})
        for nid,node in self.nodes.items():
            for value in (nid,node["label"],nid.split(":",1)[1]):
                self.aliases[normal(value)].add(nid)
        self.candidates.sort(key=lambda x:(x["record_id"],x.get("reference","")))

    def node(self, kind, identifier, label):
        nid = f"{kind}:{identifier}"
        record = {"id":nid,"kind":kind,"label":label}
        if nid in self.nodes and self.nodes[nid]!=record:
            raise ValueError("Conflicting canonical node: "+nid)
        self.nodes[nid] = record
        return nid

    def edge(self, subject, predicate, obj, sources, evidence):
        if subject not in self.nodes or obj not in self.nodes or predicate not in PREDICATES:
            raise ValueError("Invalid relation")
        docs = [self.engine.sources[s] for s in sorted(set(sources))]
        if not docs: raise ValueError("Missing relationship lineage")
        key = json.dumps([subject,predicate,obj,evidence],sort_keys=True,ensure_ascii=False)
        eid = "relation:"+hashlib.sha256(key.encode()).hexdigest()[:24]
        if eid in self.edges: raise ValueError("Duplicate relation: "+eid)
        self.edges[eid] = {"id":eid,"subject":subject,"predicate":predicate,"object":obj,"evidence":evidence,"sources":docs,"distinct_source_urls":sorted({s["url"] for s in docs}),"review_status":"canonical technical candidate; independent review pending"}

    def resolve(self, query):
        q = check_text(query,200)
        ids = sorted(self.aliases.get(normal(q),set()))
        # Direct fully qualified canonical IDs take precedence over aliases.
        if q in self.nodes: ids=[q]
        return self.engine.envelope("ok" if len(ids)==1 else "ambiguous_entity" if ids else "insufficient_evidence", [self.nodes[i] for i in ids], CAVEAT)

    def related(self, entity, predicate="", limit=20):
        limit=check_limit(limit)
        if predicate and predicate not in PREDICATES: raise ValueError("Unsupported predicate")
        match=self.resolve(entity)
        if match["status"]!="ok": return match
        nid=match["data"][0]["id"]
        rows=[e for e in self.edges.values() if nid in (e["subject"],e["object"]) and (not predicate or e["predicate"]==predicate)]
        rows.sort(key=lambda e:(e["predicate"],e["subject"],e["object"],e["id"]))
        return self.engine.envelope("ok" if rows else "insufficient_evidence",{"entity":self.nodes[nid],"total":len(rows),"truncated":len(rows)>limit,"relationships":[dict(e,subject_node=self.nodes[e["subject"]],object_node=self.nodes[e["object"]]) for e in rows[:limit]]}, CAVEAT)

    def manifest(self):
        return {"nodes":len(self.nodes),"edges":len(self.edges),"by_predicate":{p:sum(e["predicate"]==p for e in self.edges.values()) for p in sorted(PREDICATES)},"ambiguous_aliases":sum(len(v)>1 for v in self.aliases.values()),"unresolved_candidates":self.candidates,"external_content_ingested":False,"caveat":CAVEAT}
