"""Local evidence retrieval and deterministic analytical tools; no network calls."""
from __future__ import annotations

import hashlib
import json
import math
import re
import sqlite3
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SNAPSHOT = ROOT / "api/v1/observations.json"
VERSION = "0.46.0-dev"
STOP = set("a an and are as at be by can could do does for from give how i in is it me of on or please show tell that the this to was were what when where which who will with would ireland irish latest current explain about".split())
LIMIT = "Local technical candidate; source-specific rights and independent methodology review remain open. No external documents or private records indexed."


def tokens(text: str) -> list[str]:
    return list(dict.fromkeys(t for t in re.findall(r"[^\W_]+", text.casefold()) if t not in STOP))[:24]


def normal(text: str) -> str:
    return " ".join(re.findall(r"[^\W_]+", text.casefold()))


def valid_url(url: Any) -> bool:
    return isinstance(url, str) and urlparse(url).scheme == "https" and bool(urlparse(url).netloc)


def check_text(value: Any, maximum: int = 500) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > maximum:
        raise ValueError(f"Expected nonempty text of at most {maximum} characters")
    return value.strip()


def check_limit(n: int) -> int:
    if type(n) is not int or not 1 <= n <= 20:
        raise ValueError("limit must be an integer from 1 to 20")
    return n


class EvidenceEngine:
    def __init__(self, path: Path = DEFAULT_SNAPSHOT):
        raw = path.read_bytes()
        self.snapshot_hash = hashlib.sha256(raw).hexdigest()
        self.snapshot = json.loads(raw)
        if self.snapshot["schema_version"] != "1.0":
            raise ValueError("Unsupported snapshot schema")
        self.records: dict[str, dict] = {}
        self.sources: dict[str, dict] = {}
        self.quarantined: list[str] = []
        self.db = sqlite3.connect(":memory:")
        self.db.execute("CREATE VIRTUAL TABLE evidence USING fts5(evidence_id UNINDEXED, title, context, tokenize='unicode61')")
        self._build()
        from .relationships import RelationshipIndex
        self.graph = RelationshipIndex(self)

    def _source(self, namespace: str, key: str, doc: Any) -> str:
        sid = namespace + ":" + key
        if isinstance(doc, list):
            publisher, title, date, url = doc[:4]
        else:
            publisher, title, date, url = (doc.get("publisher"), doc.get("title") or doc.get("publication") or doc.get("release"), doc.get("date") or doc.get("period"), doc.get("url"))
        if not valid_url(url):
            raise ValueError(f"Invalid source URL: {sid}")
        self.sources[sid] = {"source_id":sid,"publisher":publisher,"title":title,"published":date,"url":url,"rights_status":"source-specific review pending"}
        return sid

    def _add(self, eid: str, title: str, context: str, source_ids: list[str], data: dict, collection: str) -> None:
        if eid in self.records:
            raise ValueError(f"Duplicate evidence ID: {eid}")
        if not source_ids or any(s not in self.sources for s in source_ids):
            self.quarantined.append(eid)
            return
        self.records[eid] = {"evidence_id":eid,"collection":collection,"title":title,"context":context,"data":data,"sources":[self.sources[s] for s in dict.fromkeys(source_ids)],"review_status":"published technical candidate; independent review pending"}
        self.db.execute("INSERT INTO evidence VALUES (?,?,?)", (eid,title,context))

    def _build(self) -> None:
        for key, doc in self.snapshot["sources"].items():
            self._source("core",key,doc)
        for o in self.snapshot["observations"]:
            sid = "core:" + o["source_id"]
            if sid not in self.sources or o["source_url"] != self.sources[sid]["url"]:
                self.quarantined.append("observation:" + o["id"])
                continue
            self._add("observation:"+o["id"], o["metric"], f'{o["domain"]} {o["period"]} {o["status"]} {o["caveat"]}', [sid], o, "observations")
        p = self.snapshot["profile_intelligence"]
        for key, doc in p["sources"].items():
            self._source("profile",key,doc)
        client_names = {c["id"]:c["name"] for c in p["clients"]}
        for proj in p["projects"]:
            title = client_names.get(proj["client"],proj["client"]) + " — " + proj["sector"]
            self._add("project:"+proj["id"],title,f'{proj["location"]} {proj["period"]} {proj["stage"]} {proj.get("note","")}',["profile:"+proj["source"],"profile:"+proj["latest_source"]] if proj.get("latest_source") else ["profile:"+proj["source"]],proj,"projects")
        for client in p["clients"]:
            for index, row in enumerate(client["financials"]):
                self._add(f'financial:{client["id"]}:{index}',f'{client["name"]} {row["metric"]}',f'{row["geography"]} {row["year"]} {row["status"]} {row["note"]}',["profile:"+row["source"]],row,"financials")
        r = self.snapshot["resilience"]
        for key, doc in r["sources"].items():
            self._source("resilience",key,doc)
        for exp in r["exposures"]:
            self._add("exposure:"+exp["id"],exp["label"],f'{exp["year"]} {exp["scope"]}',["resilience:"+exp["source"]],exp,"exposures")
        for key, doc in self.snapshot["accountability"]["sources"].items():
            self._source("accountability",key,doc)
        for sid, source in self.sources.items():
            self._add("source:"+sid,source["title"] or sid,f'{source["publisher"]} {source["published"]}',[sid],source,"sources")
        self.db.commit()

    def envelope(self, status: str, data: Any, caveat: str = LIMIT) -> dict:
        return {"status":status,"workflow_version":VERSION,"dashboard_release":self.snapshot["release"],"snapshot_sha256":self.snapshot_hash,"core_snapshot_date":self.snapshot["snapshot"],"caveat":caveat,"data":data}

    def manifest(self) -> dict:
        counts = {}
        for record in self.records.values():
            k = record["collection"]
            counts[k] = counts.get(k, 0) + 1
        distinct = {s["url"] for s in self.sources.values()}
        from .models import MODEL_VERSION
        from .release_identity import identity
        from .analytics import comparison_inventory
        comparison_groups = comparison_inventory()
        model_execution = {"version": MODEL_VERSION, "historical_benchmarks": ["housing_completions","ida_projects"],
                           "conditional_tools": ["run_outlook_scenario","run_sector_allocation","run_strategic_allocation"],
                           "validated_forecast": False, "policy_recommendation": False}
        return self.envelope("technical_candidate",{"runtime_sha256":identity(),"model_execution":model_execution,"comparison_groups":len(comparison_groups),"comparison_pairs":sum(g["chronological_pairs"] for g in comparison_groups),"private_transport":"loopback staging; remote hosting pending","collections":counts,"source_aliases":len(self.sources),"distinct_source_urls":len(distinct),"quarantined":self.quarantined,"retrieval":"Scope-filtered SQLite FTS5 + curated concept-vector rank fusion (not learned embeddings)","retrieval_version":"scope-fusion-2","orchestration":{"version":"bounded-evidence-1","modes":["exact_indicator","comparison","multi_source_brief","retrieval"],"external_model_calls":False,"production_ready":False},"assistant":{"version":"bounded-conversation-1","context":"ephemeral_runtime_bound","model_routes":["historical_benchmark","outlook_scenario","sector_allocation","strategic_allocation"],"optional_local_refinement":"retrieval_candidates_only","production_ready":False},"evidence_assurance":{"quality_version":"snapshot-reconciliation-1","answer_integrity":"answer-integrity-1","production_ready":False,"independent_review":"pending"},"investment_intelligence":{"version":"corporate-regional-1","separate_stdio_tools":5,"production_ready":False,"canonical_promotion":False},"opportunity_intelligence":{"version":"opportunity-pathways-1","separate_stdio_tools":4,"production_ready":False},"targeting_research":{"version":"mandate-action-plan-1","separate_stdio_tools":3,"qualified_count":0,"outreach_authorized":False,"production_ready":False},"controlled_beta":{"version":"local-rehearsal-1","participant_access_enabled":False,"independent_review":"pending","production_ready":False},"monitoring":{"version":"evidence-maintenance-1","separate_stdio_tools":3,"live_monitoring":False,"external_alerts":False,"production_ready":False},"beta_operations":{"version":"local-incident-rehearsal-1","participant_access_enabled":False,"production_ready":False},"intelligence_quality":{"version":"coverage-source-conflict-1","separate_stdio_tools":4,"production_ready":False,"independent_review":"pending"},"acquisition":{"version":"source-checked-candidates-2","separate_stdio_tools":3,"canonical_promotion":False,"network_ingestion":False},"independent_holdout":{"version":"sealed-label-commitment-1","independent_review":"pending","participant_access_enabled":False},"unified_research":{"version":"explicit-packet-5","max_sections":6,"read_only":True,"production_ready":False},"candidate_ingestion":{"version":"metadata-ledger-1","separate_stdio_tools":4,"canonical_promotion":False,"default_network":False,"live_rights_review":"pending"},"external_model_calls":False,"public_release":False,"relationships":self.graph.manifest()})

    def resolve_entity(self, query: str) -> dict:
        return self.graph.resolve(query)

    def find_related_events(self, entity: str, predicate: str = "", limit: int = 20) -> dict:
        return self.graph.related(entity,predicate,limit)

    def get_indicator(self, identifier: str, period: str = "") -> dict:
        identifier = check_text(identifier,160)
        if not isinstance(period,str) or len(period)>40:
            raise ValueError("Invalid period")
        rows = [r for r in self.records.values() if r["collection"]=="observations" and (r["data"]["id"]==identifier or normal(r["title"])==normal(identifier)) and (not period or r["data"]["period"]==period)]
        return self.envelope("ok" if rows else "insufficient_evidence", rows)

    def get_project(self, project_id: str) -> dict:
        r = self.records.get("project:"+check_text(project_id,160))
        return self.envelope("ok" if r else "insufficient_evidence",r)

    def get_source(self, source_id: str) -> dict:
        source_id = check_text(source_id,160)
        s = self.sources.get(source_id)
        if s is None and source_id.startswith("regional:"):
            from .services import _regional_source
            s = _regional_source(self, source_id.split(":",1)[1])
        return self.envelope("ok" if s else "insufficient_evidence",s)

    def search(self, query: str, collection: str = "", limit: int = 5, mode: str = "hybrid") -> dict:
        query = check_text(query)
        limit = check_limit(limit)
        if collection not in {"","observations","projects","financials","exposures","sources"}:
            raise ValueError("Unsupported collection")
        if mode not in {"lexical", "hybrid", "semantic"}:
            raise ValueError("Unsupported retrieval mode")
        terms = tokens(query)
        if not terms:
            return self.envelope("insufficient_evidence",[])
        # Tokens are alphanumeric, quoted and parameterised: not executable SQL.
        match = " OR ".join('"'+term+'"' for term in terms)
        hits = self.db.execute("SELECT evidence_id, bm25(evidence, 0.0, 5.0, 1.0) AS score FROM evidence WHERE evidence MATCH ? ORDER BY score, evidence_id",(match,)).fetchall()
        lexical = [eid for eid,_ in hits if not collection or self.records[eid]["collection"]==collection]
        from .retrieval import semantic_rank, fuse
        semantic = semantic_rank(self.records, query, collection) if mode != "lexical" else []
        from .precision_retrieval import scoped_rank
        ids = lexical if mode == "lexical" else semantic if mode == "semantic" else scoped_rank(self,query,collection)
        found = [self.records[eid] for eid in ids[:limit]]
        return self.envelope("retrieved_candidates" if found else "insufficient_evidence",found)

    def scenario(self, exposure_id: str, decline_percent: float) -> dict:
        r = self.records.get("exposure:"+check_text(exposure_id,100))
        if type(decline_percent) not in (int,float) or not math.isfinite(decline_percent) or not 0 <= decline_percent <= 50:
            raise ValueError("Decline must be finite and between 0 and 50 percent")
        if not r or not r["data"]["scenario"]:
            return self.envelope("unsupported_scenario",None)
        e = r["data"]
        loss = e["base"]*decline_percent/100
        return self.envelope("conditional_only",{"evidence":r,"input_decline_percent":decline_percent,"isolated_reduction":loss,"residual_total":e["total"]-loss,"unit":e["unit"],"disclaimer":"Mechanical sensitivity with other components fixed, not a forecast. Exposures overlap and must not be added."})

    def ask(self, question: str) -> dict:
        question = check_text(question)
        q = normal(question)
        trace = []
        # Explicitly refuse forecasting/causal/delivery interpretation rather than use lexical matches as an answer.
        if re.search(r"\b(forecast|predict|prediction|cause|caused|causal|why|prove|guarantee|recommend|will|realised|realized|realise|realize|delivered|created)\b",q):
            return self.envelope("insufficient_evidence",{"answer":"The prototype cannot establish this requested interpretation. Use reviewed source evidence and the appropriate validated model.","trace":["intent_guard"],"evidence":[]})
        # Exact observation metric name or explicit ID, and explicit year if present.
        metrics = sorted({r["title"] for r in self.records.values() if r["collection"]=="observations"},key=lambda x:(-len(normal(x)),x))
        matches = [m for m in metrics if re.search(r"(?<!\w)"+re.escape(normal(m))+r"(?!\w)",q)]
        if len(matches)==1:
            years = re.findall(r"\b(?:19|20)\d{2}\b",q)
            quarter = re.search(r"\b(?:19|20)\d{2} q[1-4]\b",q)
            if len(set(years))>1:
                return self.envelope("insufficient_evidence",{"answer":"Multiple periods require explicit comparison; no inferred comparison.","trace":["intent_guard"],"evidence":[]})
            period = quarter.group().upper() if quarter else years[0] if years else ""
            result = self.get_indicator(matches[0],period)
            trace.append({"tool":"get_indicator","metric":matches[0],"period":period or None})
            if result["status"]!="ok":
                return self.envelope("insufficient_evidence",{"answer":"No matching observation for that exact period.","trace":trace,"evidence":[]})
            rows=result["data"]
            if not period and len(rows)>1:
                return self.envelope("clarify_period",{"answer":"Several reporting periods are available; specify the desired period.","trace":trace,"evidence":rows})
            claims=[f'{r["data"]["metric"]}: {r["data"]["value"]} {r["data"]["unit"]} ({r["data"]["period"]}; {r["data"]["status"]}). {r["data"]["caveat"]} [{r["evidence_id"]}]' for r in rows]
            return self.envelope("grounded",{"answer":"\n".join(claims),"trace":trace+["render_exact_source_fields"],"evidence":rows})
        result=self.search(question)
        trace.append({"tool":"search_evidence","mode":"hybrid"})
        return self.envelope(result["status"],{"answer":"Related evidence candidates only; not a verified answer to the question." if result["data"] else "No matching evidence in this local snapshot.","trace":trace,"evidence":result["data"]})

    def close(self):
        self.db.close()

