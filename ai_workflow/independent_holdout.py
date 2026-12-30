"""Two-phase reviewer-authored sealed holdout; no independent labels included.

Sealing is a SHA-256 commitment, not encryption, timestamp, identity or signature.
Run before granting access to the labels; scoring replays actual local evaluation.
"""
import argparse
import asyncio
from collections import Counter
import json
import math
import os
from pathlib import Path
import re
import stat
from datetime import date
from .engine import EvidenceEngine, check_text, normal
from .release_identity import ROOT, identity
from .orchestration import digest, same, plan_question, run_plan
from .precision_retrieval import baseline_rank
from .answer_review import FIELDS, POSITIVE, NEGATIVE
from .precision_benchmark import developer_queries

COLLECTIONS={"","observations","projects","financials","exposures","sources"}
FACETS=("period","entity_scope","geography","metric_scope","unsupported")
CRITERIA={"retrieval_recall":.85,"retrieval_label_precision":.65,"retrieval_negative_abstention":.90,
          "answer_positive_exact":.90,"answer_negative_no_claims":1.0,"answer_citation_precision":1.0,"answer_false_abstention_max":.10}
MIN_POSITIVE=20
MIN_NEGATIVE=5
MAX_CASES=100

def bindings(e):return {"snapshot_sha256":e.snapshot_hash,"runtime_sha256":identity()}
def template(e):
    return {"schema":1,**bindings(e),"reviewer":None,"reviewed_on":None,"provenance":None,"independence_declared":False,
            "complete_relevance_labels_declared":False,"salt":None,"cases":[]}
def status(e):
    return e.envelope("independent_holdout_pending",{**bindings(e),"protocol":"sealed-label-commitment-1","phase":"awaiting_independent_reviewer",
        "minimum_per_workstream":{"positive":MIN_POSITIVE,"negative":MIN_NEGATIVE},"minimum_total":2*(MIN_POSITIVE+MIN_NEGATIVE),
        "maximum_total":MAX_CASES,"facets":list(FACETS),"criteria":CRITERIA,"independent_cases_scored":0,"independent_utility_reviews":0,
        "reviewer_authenticated":False,"participant_access_enabled":False,"production_ready":False,
        "instructions":["Independent reviewer prepares questions, complete relevance labels and typed answer claims, with a random 64-hex salt; keep labels and identity private.",
                        "Seal into question-only packet before a separate operator runs predictions without labels; preserve commitment and output out of band.",
                        "Reveal labels only after predictions recorded; scorer checks commitment and replays local execution. Any runtime or snapshot change invalidates the run.",
                        "Human verify reviewer independence, label correctness, source rights and decision usefulness; no score authorizes access."]},
        "No independent participant or reviewer has supplied labels. Developer tests exercise protocol only.")
def developer_keys(e):
    from .answer_eval import fixtures
    from .orchestration_eval import CASES as OC
    from .assistant_eval import CASES as AC
    return {normal(q) for q in developer_queries()}|{normal(c["question"]) for c in fixtures(e)}|{normal(c[1]) for c in OC}|{normal(t[0]) for _,turns in AC for t in turns}

def _validate_questions(e,qs):
    if type(qs) is not list or not 50<=len(qs)<=MAX_CASES:raise ValueError("Expected 50–100 reviewer questions")
    seen=set();ids=set();dev=developer_keys(e);facets=Counter();kinds=Counter()
    for r in qs:
        if type(r) is not dict or set(r)!={"id","kind","facet","query","collection"}:raise ValueError("Invalid question schema")
        if type(r["id"]) is not str or not re.fullmatch(r"[a-zA-Z0-9_-]{1,32}",r["id"]) or r["id"] in ids:raise ValueError("Invalid duplicate case identifier")
        ids.add(r["id"])
        q=normal(check_text(r["query"],200))
        if not q or q in seen or q in dev:raise ValueError("Duplicate or known developer question")
        seen.add(q)
        if r["kind"] not in ("retrieval","answer") or r["facet"] not in FACETS or r["collection"] not in COLLECTIONS or (r["kind"]=="answer" and r["collection"]!=""):raise ValueError("Invalid evaluation scope")
        kinds[r["kind"]]+=1;facets[r["facet"]]+=1
    if any(kinds[k]<MIN_POSITIVE+MIN_NEGATIVE for k in ("retrieval","answer")) or any(facets[k]<2 for k in FACETS):raise ValueError("Insufficient workstream or facet coverage")
    return qs

def _validate_claim(e,claim):
    if type(claim) is not dict or set(claim)!=set(FIELDS):raise ValueError("Exact typed claims required")
    if claim["kind"] not in ("observation","conditional_comparison") or type(claim["value"]) not in (int,float) or not math.isfinite(claim["value"]):raise ValueError("Invalid typed claim")
    for f in ("metric","unit","period","observation_status"):check_text(claim[f],500)
    ids=claim["evidence_ids"]
    if type(ids) is not list or not 1<=len(ids)<=2 or any(type(i) is not str or i not in e.records or e.records[i]["collection"]!="observations" for i in ids) or len(set(ids))!=len(ids):raise ValueError("Invalid claim evidence")
def seal(e,doc):
    base=template(e)
    if type(doc) is not dict or set(doc)!=set(base) or any(not same(doc[k],base[k]) for k in ("schema","snapshot_sha256","runtime_sha256")):raise ValueError("Exact label binding required")
    for k in ("reviewer","provenance"):check_text(doc[k],1000)
    d=check_text(doc["reviewed_on"],10)
    if date.fromisoformat(d).isoformat()!=d or doc["independence_declared"] is not True or doc["complete_relevance_labels_declared"] is not True or type(doc["salt"]) is not str or not re.fullmatch(r"[0-9a-f]{64}",doc["salt"]):raise ValueError("Exact date, explicit reviewer declarations and 64-hex salt required")
    if type(doc["cases"]) is not list:raise ValueError("Cases list required")
    qs=[];counts=Counter()
    for r in doc["cases"]:
        if type(r) is not dict or set(r)!={"id","kind","facet","query","collection","relevant_ids","expected_status","expected_claims"}:raise ValueError("Invalid label case schema")
        qs.append({k:r[k] for k in ("id","kind","facet","query","collection")})
    _validate_questions(e,qs)
    for r in doc["cases"]:
        ids,claims,s=r["relevant_ids"],r["expected_claims"],r["expected_status"]
        if r["kind"]=="retrieval":
            if s is not None or claims!=[] or type(ids) is not list or len(ids)>100 or any(type(i) is not str or i not in e.records or (r["collection"] and e.records[i]["collection"]!=r["collection"]) for i in ids) or len(ids)!=len(set(ids)):raise ValueError("Exact relevant IDs required")
            counts[("retrieval",bool(ids))]+=1
        else:
            if ids!=[] or s not in POSITIVE|NEGATIVE or type(claims) is not list or len(claims)>3 or bool(claims)!=(s in POSITIVE):raise ValueError("Invalid answer labels")
            for claim in claims:_validate_claim(e,claim)
            counts[("answer",s in POSITIVE)]+=1
    if any(counts[(k,True)]<MIN_POSITIVE or counts[(k,False)]<MIN_NEGATIVE for k in ("retrieval","answer")):raise ValueError("Each workstream requires 20 positive and 5 negative labels")
    return {"schema":1,**bindings(e),"label_commitment_sha256":digest(doc),"questions":qs}
def validate_packet(e,packet):
    if type(packet) is not dict or set(packet)!={"schema",*bindings(e),"label_commitment_sha256","questions"} or not same(packet["schema"],1) or any(packet[k]!=v for k,v in bindings(e).items()) or type(packet["label_commitment_sha256"]) is not str or not re.fullmatch(r"[a-f0-9]{64}",packet["label_commitment_sha256"]):raise ValueError("Invalid sealed question packet")
    return _validate_questions(e,packet["questions"])
async def predict_case(e,q):
    if q["kind"]=="retrieval":
        legacy=baseline_rank(e,q["query"],q["collection"])[:5]
        current=[r["evidence_id"] for r in e.search(q["query"],q["collection"],5)["data"]]
        return {"id":q["id"],"legacy":legacy,"current":current}
    response=await run_plan(e,plan_question(e,q["query"]));d=response["data"]
    claims=[{k:c[k] for k in FIELDS} for c in d["claims"]]
    return {"id":q["id"],"status":response["status"],"claims":claims,
        "claim_integrity":d["assurance"]["claim_count"]==len(claims) and d["production_ready"] is False}
async def predict(e,packet):
    qs=validate_packet(e,packet)
    out=[await predict_case(e,q) for q in qs]
    if bindings(e)!={k:packet[k] for k in bindings(e)}:raise ValueError("Runtime changed during evaluation")
    return {"schema":1,**bindings(e),"packet_sha256":digest(packet),"label_commitment_sha256":packet["label_commitment_sha256"],"predictions":out}
def _metrics(doc,pred):
    rows=[];byid={r["id"]:r for r in pred["predictions"]}
    for c in doc["cases"]:
        r=byid[c["id"]];item={"id":c["id"],"kind":c["kind"],"facet":c["facet"]}
        if c["kind"]=="retrieval":
            rel=set(c["relevant_ids"]);item["positive"]=bool(rel)
            for mode in ("legacy","current"):
                ids=r[mode];hits=len(rel.intersection(ids))
                item[mode]={"recall":hits/len(rel) if rel else None,"label_precision":hits/len(ids) if ids and rel else (0.0 if rel else None),
                    "rr":next((1/i for i,k in enumerate(ids,1) if k in rel),0.0) if rel else None,"abstained":not ids}
        else:
            pos=c["expected_status"] in POSITIVE;expected=c["expected_claims"];actual=r["claims"];item["positive"]=pos
            expected_ids={i for claim in expected for i in claim["evidence_ids"]}
            actual_ids={i for claim in actual for i in claim["evidence_ids"]}
            item.update(exact=r["status"]==c["expected_status"] and same(actual,expected) and r["claim_integrity"],
                        no_claims=r["status"] in NEGATIVE and not actual and r["claim_integrity"],
                        false_abstention=pos and not actual,expected_ids=len(expected_ids),actual_ids=len(actual_ids),
                        matching_ids=len(expected_ids&actual_ids),claim_integrity=r["claim_integrity"])
        rows.append(item)
    p=[r for r in rows if r["kind"]=="retrieval" and r["positive"]];n=[r for r in rows if r["kind"]=="retrieval" and not r["positive"]]
    modes={mode:{"recall":sum(r[mode]["recall"] for r in p)/len(p),"label_precision":sum(r[mode]["label_precision"] for r in p)/len(p),
                 "mrr":sum(r[mode]["rr"] for r in p)/len(p),"negative_abstention":sum(r[mode]["abstained"] for r in n)/len(n)} for mode in ("legacy","current")}
    pos=[r for r in rows if r["kind"]=="answer" and r["positive"]];neg=[r for r in rows if r["kind"]=="answer" and not r["positive"]]
    cited=sum(r["actual_ids"] for r in pos+neg);a={"positive_exact":sum(r["exact"] for r in pos)/len(pos),"negative_no_claims":sum(r["no_claims"] for r in neg)/len(neg),
        "citation_precision":sum(r["matching_ids"] for r in pos+neg)/cited if cited else None,"false_abstention":sum(r["false_abstention"] for r in pos)/len(pos),
        "negative_exact":sum(r["exact"] for r in neg)/len(neg),"integrity":all(r["claim_integrity"] for r in pos+neg)}
    checks={"retrieval_recall":modes["current"]["recall"]>=CRITERIA["retrieval_recall"],"retrieval_label_precision":modes["current"]["label_precision"]>=CRITERIA["retrieval_label_precision"],
            "retrieval_negative_abstention":modes["current"]["negative_abstention"]>=CRITERIA["retrieval_negative_abstention"],
            "answer_positive_exact":a["positive_exact"]>=CRITERIA["answer_positive_exact"],"answer_negative_no_claims":a["negative_no_claims"]==1,
            "answer_citation_precision":a["citation_precision"]==1,"answer_false_abstention":a["false_abstention"]<=CRITERIA["answer_false_abstention_max"],
            "answer_integrity":a["integrity"]}
    return {"retrieval":{"positive":len(p),"negative":len(n),"modes":modes},"answer":{"positive":len(pos),"negative":len(neg),**a},"checks":checks,"rows":rows,
            "facet_counts":dict(Counter(r["facet"] for r in rows))}
async def score(e,doc,packet,predictions):
    if not same(seal(e,doc),packet):raise ValueError("Label commitment or question packet mismatch")
    # Replay to detect changed predictions even if a contributor recomputes a hash.
    expected=await predict(e,packet)
    if not same(predictions,expected):raise ValueError("Prediction replay mismatch")
    r=_metrics(doc,predictions)
    return {**bindings(e),"label_commitment_sha256":packet["label_commitment_sha256"],"prediction_sha256":digest(predictions),**r,
        "status":"thresholds_met_unverified" if all(r["checks"].values()) else "thresholds_not_met","replay_verified":True,
        "reviewer_authenticated":False,"independent_review_verified":False,"participant_access_enabled":False,"production_ready":False,
        "limitation":"Hash commitment is not a trusted timestamp, encrypted seal or signature. Verify the reviewer's identity, pre-commitment chronology, independence and completeness/correctness of labels outside this tool. No user utility or promotion certified."}

def load_private(path):
    path=Path(path).expanduser().absolute()
    if any(p.is_symlink() for p in (path,*path.parents)) or path.resolve()==ROOT or ROOT in path.resolve().parents:raise ValueError("Private input must be outside runtime and not use symlinks")
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
    with os.fdopen(fd,"rb") as f:
        info=os.fstat(f.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_uid!=os.getuid() or info.st_mode&0o077:raise ValueError("Private input needs owner-only regular file")
        raw=f.read(512*1024+1)
    if len(raw)>512*1024:raise ValueError("Private input too large")
    def pairs(xs):
        d={}
        for k,v in xs:
            if k in d:raise ValueError("Duplicate JSON key")
            d[k]=v
        return d
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError("Nonfinite JSON")))
def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="action",required=True)
    for k in ("status","template"):sub.add_parser(k)
    for k in ("seal","predict"):
        q=sub.add_parser(k);q.add_argument("submission")
    q=sub.add_parser("score");q.add_argument("labels");q.add_argument("packet");q.add_argument("predictions")
    a=p.parse_args();e=EvidenceEngine()
    try:
        if a.action=="status":r=status(e)
        elif a.action=="template":r=template(e)
        elif a.action=="seal":r=seal(e,load_private(a.submission))
        elif a.action=="predict":r=asyncio.run(asyncio.wait_for(predict(e,load_private(a.submission)),900))
        else:r=asyncio.run(asyncio.wait_for(score(e,load_private(a.labels),load_private(a.packet),load_private(a.predictions)),900))
        print(json.dumps(r,ensure_ascii=False,indent=2,allow_nan=False))
    finally:e.close()
if __name__=="__main__":main()
