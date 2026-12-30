"""Private independent-answer label handoff and bounded real-MCP scoring.

Reviewer inputs remain local; no automatic sign-off, no questionnaire generated
as purported independent labels. Exact duplicate exclusion cannot prove blindness.
"""
import argparse
import asyncio
from datetime import date
import json
import math
from pathlib import Path
from .engine import EvidenceEngine, check_text, normal
from .answer_eval import fixtures
from .benchmark import CASES as RETRIEVAL_CASES
from .orchestration_eval import CASES as ORCHESTRATION_CASES
from .assistant_eval import CASES as ASSISTANT_CASES
from .orchestration import plan_question, run_plan, same
from .release_identity import identity

FIELDS=("kind","metric","value","unit","period","observation_status","evidence_ids")
POSITIVE={"grounded","conditional_comparison"}
NEGATIVE={"abstained","retrieved_candidates"}


def template(e):
    return {"schema":1,"snapshot_sha256":e.snapshot_hash,"runtime_sha256":identity(),
            "reviewer":None,"reviewed_on":None,"provenance":None,
            "independence_declared":False,"cases":[]}


def validate(e,doc):
    if not isinstance(doc,dict) or set(doc)!=set(template(e)) or type(doc["schema"]) is not int or doc["schema"]!=1:
        raise ValueError("Invalid answer review schema")
    if doc["snapshot_sha256"]!=e.snapshot_hash or doc["runtime_sha256"]!=identity():
        raise ValueError("Answer labels not bound to exact snapshot/runtime")
    for field in ("reviewer","provenance"):
        check_text(doc[field],1000)
    date.fromisoformat(check_text(doc["reviewed_on"],10))
    if doc["independence_declared"] is not True:
        raise ValueError("Reviewer independence declaration required")
    cases=doc["cases"]
    if not isinstance(cases,list) or not 25<=len(cases)<=60:
        raise ValueError("Expected 25–60 labelled cases")
    developer={normal(c["question"]) for c in fixtures(e)}
    from .precision_benchmark import developer_queries
    developer.update(normal(q) for q in developer_queries())
    developer.update(normal(c[1]) for c in ORCHESTRATION_CASES)
    developer.update(normal(t[0]) for _,turns in ASSISTANT_CASES for t in turns)
    seen=set()
    positives=0
    for case in cases:
        if not isinstance(case,dict) or set(case)!={"question","expected_status","expected_claims"}:
            raise ValueError("Invalid answer case")
        q=normal(check_text(case["question"]))
        if not q or q in seen or q in developer:
            raise ValueError("Duplicate or known developer fixture")
        seen.add(q)
        s,claims=case["expected_status"],case["expected_claims"]
        if not isinstance(s,str) or s not in POSITIVE|NEGATIVE or not isinstance(claims,list) or len(claims)>3:
            raise ValueError("Invalid expected status or claims")
        if s in POSITIVE:
            positives+=1
            if not claims:
                raise ValueError("Positive case requires claims")
        elif claims:
            raise ValueError("Negative case must not expect claims")
        for claim in claims:
            if not isinstance(claim,dict) or set(claim)!=set(FIELDS):
                raise ValueError("Expected exact typed claim fields")
            for field in ("kind","metric","unit","period","observation_status"):
                check_text(claim[field],500)
            ids=claim["evidence_ids"]
            if (claim["kind"] not in ("observation","conditional_comparison") or
                type(claim["value"]) not in (int,float) or not math.isfinite(claim["value"]) or
                not isinstance(ids,list) or len(ids) not in (1,2) or
                any(not isinstance(i,str) or i not in e.records or e.records[i]["collection"]!="observations" for i in ids)
                or len(ids)!=len(set(ids))):
                raise ValueError("Invalid claim evidence or value")
    if positives<20 or len(cases)-positives<5:
        raise ValueError("Need at least 20 positive and 5 negative labels")
    return cases


async def score(e,doc):
    cases=validate(e,doc)
    rows=[]
    for index,c in enumerate(cases,1):
        r=await run_plan(e,plan_question(e,c["question"]))
        d=r["data"]
        # No raw reviewer questions, labels or identities in the score output.
        actual=[{k:claim[k] for k in FIELDS} for claim in d["claims"]]
        match=r["status"]==c["expected_status"] and same(actual,c["expected_claims"])
        verified=d["assurance"]["claim_count"]==len(actual) and d["production_ready"] is False
        rows.append({"case_number":index,"expected_status":c["expected_status"],"actual_status":r["status"],
                     "passed":match and verified})
    pos=[r for r in rows if r["expected_status"] in POSITIVE]
    neg=[r for r in rows if r["expected_status"] in NEGATIVE]
    return {"snapshot_sha256":e.snapshot_hash,"runtime_sha256":identity(),
            "positive":{"passed":sum(r["passed"] for r in pos),"total":len(pos)},
            "negative":{"passed":sum(r["passed"] for r in neg),"total":len(neg)},
            "cases":rows,"production_ready":False,"independent_review":"submission_scored_not_authenticated",
            "scope":"Exact typed-answer regression on reviewer-supplied labels. Independence, correctness and source rights require human verification. No approval."}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    subs=parser.add_subparsers(dest="action",required=True)
    subs.add_parser("template")
    p=subs.add_parser("score");p.add_argument("submission",type=Path)
    a=parser.parse_args(); e=EvidenceEngine()
    try:
        if a.action=="template":
            r=template(e)
        else:
            with a.submission.open("rb") as f:
                raw=f.read(256*1024+1)
            if len(raw)>256*1024:
                raise ValueError("Label submission too large")
            r=asyncio.run(score(e,json.loads(raw)))
        print(json.dumps(r,indent=2,allow_nan=False))
    finally:
        e.close()


if __name__=="__main__":
    main()
