"""Reviewer handoff and independent-label scoring. No automatic release approval."""
from __future__ import annotations
import argparse
from datetime import date
import json
from pathlib import Path
from .engine import EvidenceEngine, normal, check_text
from .benchmark import CASES
from .review import report
from .release_identity import identity

COLLECTIONS={"","observations","projects","financials","exposures","sources"}
MIN_POSITIVE=20
MIN_NEGATIVE=5
MIN_RECALL=.85
MIN_NEGATIVE_ABSTENTION=.8

def bindings(engine):
    return {"snapshot_sha256":engine.snapshot_hash,"runtime_sha256":identity()}

def review_template(engine):
    r=report(engine)["data"]
    def decision(key):
        return {"id":key,"decision":"pending","reviewer":None,"reviewed_on":None,"evidence_reference":None,"notes":None}
    return {"schema":1,**bindings(engine),"hosting_policy":"local_private_until_review_complete",
            "source_rights":[decision(s["url"]) for s in r["rights_queue"]],
            "comparisons":[decision(x["group"]) for x in r["comparison_groups"]],
            "methodology":[decision(k) for k in ("empirical_forecast","allocation","security_privacy","retrieval_quality","evidence_reconciliation","answer_integrity_and_red_team")],
            "operator_authorization":decision("production_promotion")}

def labels_template(engine):
    return {"schema":1,**bindings(engine),"reviewer":None,"reviewed_on":None,
            "independence_declared":False,"provenance":None,"cases":[]}

def _bound(engine,document):
    if not isinstance(document,dict) or document.get("schema")!=1 or any(document.get(k)!=v for k,v in bindings(engine).items()):
        raise ValueError("Submission does not match the exact runtime and snapshot")

def _date(value):
    if not isinstance(value,str):raise ValueError("Missing review date")
    return date.fromisoformat(value).isoformat()

def _decision(row):
    if row.get("decision")!="approved":return False
    try:
        for key in ("reviewer","evidence_reference","notes"):
            check_text(row.get(key),2000)
        _date(row.get("reviewed_on"))
    except (ValueError,TypeError):
        return False
    return True

def evaluate_reviews(engine,document):
    _bound(engine,document)
    expected=review_template(engine)
    sections={}
    for section in ("source_rights","comparisons","methodology"):
        rows=document.get(section)
        if not isinstance(rows,list) or any(not isinstance(x,dict) for x in rows):
            raise ValueError("Malformed review section: "+section)
        ids=[x.get("id") for x in rows]
        expected_ids={x["id"] for x in expected[section]}
        if any(not isinstance(i,str) for i in ids) or len(ids)!=len(set(ids)) or set(ids)!=expected_ids:
            raise ValueError("Missing, duplicate or unexpected review identifiers: "+section)
        sections[section]={"total":len(rows),"recorded_approvals":sum(_decision(x) for x in rows),
                           "pending_or_unapproved":[x["id"] for x in rows if not _decision(x)]}
    authorization=document.get("operator_authorization")
    authorization_recorded=isinstance(authorization,dict) and authorization.get("id")=="production_promotion" and _decision(authorization)
    return {**bindings(engine),"status":"records_complete_unverified" if all(not x["pending_or_unapproved"] for x in sections.values()) else "review_required",
            "sections":sections,"operator_authorization_recorded_unverified":authorization_recorded,
            "production_ready":False,"hosting_policy":"local_private_until_review_complete",
            "limitation":"Presence checks only. Verify reviewer identity, evidence, scope, decision and authority separately; no automated sign-off."}

def score_labels(engine,document):
    _bound(engine,document)
    reviewer=check_text(document.get("reviewer"),160); _date(document.get("reviewed_on"))
    check_text(document.get("provenance"),1000)
    if document.get("independence_declared") is not True:
        raise ValueError("Reviewer independence declaration required")
    cases=document.get("cases")
    if not isinstance(cases,list) or not 1<=len(cases)<=500:
        raise ValueError("Expected 1–500 independently labelled cases")
    from .precision_benchmark import developer_queries
    developer={normal(query) for query in developer_queries()}
    seen=set(); validated=[]
    for row in cases:
        if not isinstance(row,dict) or set(row)!={"query","collection","relevant_ids"}:
            raise ValueError("Invalid case schema")
        query=check_text(row["query"]);key=normal(query)
        coll=row["collection"]
        ids=row["relevant_ids"]
        if not key or key in developer or key in seen:raise ValueError("Duplicate or developer-fixture question")
        seen.add(key)
        if not isinstance(coll,str) or coll not in COLLECTIONS or not isinstance(ids,list) or len(ids)>100:
            raise ValueError("Invalid collection or relevance labels")
        if any(not isinstance(i,str) or i not in engine.records or (coll and engine.records[i]["collection"]!=coll) for i in ids) or len(ids)!=len(set(ids)):
            raise ValueError("Unknown, duplicated or mismatched evidence ID")
        validated.append((query,coll,set(ids)))
    positives=sum(bool(ids) for _,_,ids in validated);negatives=len(validated)-positives
    if positives<MIN_POSITIVE or negatives<MIN_NEGATIVE:
        raise ValueError(f"Need at least {MIN_POSITIVE} positive and {MIN_NEGATIVE} negative questions")
    modes={}
    for mode in ("lexical","semantic","hybrid"):
        recall=[];hits=[];rr=[];negative=[]
        for query,coll,ids in validated:
            retrieved=[r["evidence_id"] for r in engine.search(query,coll,5,mode)["data"]]
            if ids:
                recall.append(len(ids.intersection(retrieved))/len(ids))
                rank=next((i for i,eid in enumerate(retrieved,1) if eid in ids),None)
                hits.append(rank is not None);rr.append(1/rank if rank else 0)
            else:negative.append(not retrieved)
        modes[mode]={"macro_recall_at_5":sum(recall)/positives,"hit_rate_at_5":sum(hits)/positives,
                     "mrr_at_5":sum(rr)/positives,"negative_abstention_rate":sum(negative)/negatives}
    hybrid=modes["hybrid"]
    meets=hybrid["macro_recall_at_5"]>=MIN_RECALL and hybrid["negative_abstention_rate"]>=MIN_NEGATIVE_ABSTENTION
    return {**bindings(engine),"status":"thresholds_met_unverified" if meets else "thresholds_not_met",
            "reviewer":reviewer,"positive_count":positives,"negative_count":negatives,"modes":modes,
            "criteria":{"min_recall_at_5":MIN_RECALL,"min_negative_abstention":MIN_NEGATIVE_ABSTENTION},
            "production_ready":False,"limitation":"Labels supplied by reviewer; independence and coverage are declarations requiring human verification. Exact duplicate checks cannot prove a blinded set. Retrieval only, not answer correctness."}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="action",required=True)
    sub.add_parser("review-template");sub.add_parser("labels-template")
    for action in ("validate-reviews","score-labels"):
        p=sub.add_parser(action);p.add_argument("submission",type=Path)
    a=parser.parse_args();engine=EvidenceEngine()
    try:
        if a.action=="review-template":result=review_template(engine)
        elif a.action=="labels-template":result=labels_template(engine)
        elif a.action=="validate-reviews":result=evaluate_reviews(engine,json.loads(a.submission.read_text()))
        else:result=score_labels(engine,json.loads(a.submission.read_text()))
        print(json.dumps(result,sort_keys=True,indent=2,allow_nan=False))
    finally:engine.close()

if __name__=="__main__":main()
