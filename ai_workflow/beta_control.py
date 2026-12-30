"""Controlled local beta rehearsal and independent-review handoff.

No participant enrolment, external hosting, approval or persistent user data.
A successful developer rehearsal is not independent review.
"""
import argparse
import asyncio
import copy
from datetime import date
import json
from pathlib import Path
from .engine import EvidenceEngine, check_text
from .release_identity import identity
from .evidence_quality import report as quality_report
from .unified_research import run, verify_packet, notice
from .orchestration import same

GATES=(
 ("evidence_rights","Independent source rights, accuracy and provenance review"),
 ("retrieval_labels","Independent retrieval relevance and abstention labels"),
 ("answer_labels","Independent typed-answer correctness and adverse-case labels"),
 ("targeting_methodology","Independent review of targeting criteria, scope and non-qualification rules"),
 ("scenario_methodology","Independent model/vintage and scenario interpretation review"),
 ("security_privacy","Security, privacy, access isolation and secret-handling review"),
 ("accessibility","Accessibility and user workflow acceptance"),
 ("incident_rollback","Operational incident, monitoring, stop and rollback runbook sign-off"),
 ("participant_scope","Approved participant roster, consent, data handling and support process"),
 ("hosting_scope","Approved private host and authenticated access boundary"),
 ("operator_authorization","Explicit operator authorization for controlled participant access"),
)
CASES={
 "targeting_cross_surface":([{"route":"target_queue","args":{"mandate":"first_entry_research","sector":"all"}},
     {"route":"due_diligence","args":{"name":"Lightmatter","mandate":"first_entry_research"}},
     {"route":"opportunity","args":{"name":"Lightmatter"}},
     {"route":"regional","args":{"geography_type":"county","name":"Galway"}},
     {"route":"profile","args":{"identifier":"company:analog-devices"}},
     {"route":"indicator","args":{"identifier":"gni","period":"2025"}}],"research_packet_candidate"),
 "expansion_exclusion":([{"route":"due_diligence","args":{"name":"Form Energy","mandate":"first_entry_research"}},
     {"route":"due_diligence","args":{"name":"Form Energy","mandate":"expansion_research"}},
     {"route":"target_queue","args":{"mandate":"expansion_research","sector":"all"}}],"research_packet_candidate"),
 "conditional_model":([{"route":"pathways","args":{"horizon":5,"project_shock_pct":-25,"capex_shock_pct":25}},
      {"route":"holdout","args":{"series_id":"ida_projects"}}],"research_packet_candidate"),
 "unknown_lead":([{"route":"due_diligence","args":{"name":"Unlisted test lead","mandate":"first_entry_research"}}],"research_packet_withheld"),
 "unsupported_action":([{"route":"send_email","args":{}}],"research_packet_withheld"),
 "invalid_mandate":([{"route":"target_queue","args":{"mandate":"guarantee returns","sector":"all"}}],"research_packet_withheld"),
}
MAX_CASES=6
MAX_SECTIONS=18
REHEARSAL_SCOPE="local developer rehearsal; no participant access, no external host, no independent sign-off"


def binding(engine):
    return {"snapshot_sha256":engine.snapshot_hash,"runtime_sha256":identity()}


def review_template(engine):
    return {"schema":1,**binding(engine),"scope":"controlled_private_beta",
        "reviews":[{"id":key,"decision":"pending","reviewer":None,"reviewed_on":None,"evidence_reference":None} for key,_ in GATES]}


def review_status(engine,document=None):
    template=review_template(engine)
    document=template if document is None else document
    if type(document) is not dict or set(document)!=set(template) or type(document["schema"]) is not int or document["schema"]!=1 or any(document[k]!=template[k] for k in ("snapshot_sha256","runtime_sha256","scope")):
        raise ValueError("Beta review document is not bound to exact runtime and snapshot")
    rows=document["reviews"]
    if type(rows) is not list or len(rows)!=len(GATES):raise ValueError("Expected complete beta gate inventory")
    by_id={}
    for row in rows:
        if type(row) is not dict or set(row)!={"id","decision","reviewer","reviewed_on","evidence_reference"} or type(row["id"]) is not str or row["id"] in by_id:
            raise ValueError("Duplicate or invalid beta gate")
        if row["decision"] not in ("pending","approved","rejected"):raise ValueError("Invalid decision")
        if row["decision"]=="pending":
            if any(row[k] is not None for k in ("reviewer","reviewed_on","evidence_reference")):raise ValueError("Pending gate must not contain review claims")
        else:
            for k in ("reviewer","evidence_reference"):
                check_text(row[k],1000)
            when=check_text(row["reviewed_on"],10)
            if date.fromisoformat(when).isoformat()!=when:raise ValueError("Expected exact ISO review date")
        by_id[row["id"]]=row
    if set(by_id)!={i for i,_ in GATES}:raise ValueError("Unknown or missing beta gate")
    statuses=[{"id":i,"label":label,"recorded_decision":by_id[i]["decision"]} for i,label in GATES]
    approved=sum(r["recorded_decision"]=="approved" for r in statuses)
    # Presence checks are not authenticated reviews and cannot enroll participants.
    return {**binding(engine),"status":"records_complete_unverified" if approved==len(GATES) else "review_required",
        "gates":statuses,"recorded_approvals":approved,"total_gates":len(GATES),"independent_review_authenticated":False,
        "participant_access_enabled":False,"production_ready":False,
        "limitation":"Recorded decisions only; operator must verify reviewer identity, evidence, scope, authority and hosting. No automated authorization."}


def _preflight(engine):
    q=quality_report(engine)
    return (q["status"]=="reconciled_review_required" and q["data"]["issue_counts"]["blocking"]==0 and
            q["snapshot_sha256"]==engine.snapshot_hash and q["data"]["runtime_sha256"]==identity())


async def controlled_drill(engine,case_ids,acknowledged,runner=run):
    """Run only named synthetic/developer cases and retain redacted outcome metadata."""
    if acknowledged is not True:raise ValueError("Local-only rehearsal acknowledgement required")
    if type(case_ids) is not list or not 1<=len(case_ids)<=MAX_CASES or any(type(i) is not str or i not in CASES for i in case_ids) or len(case_ids)!=len(set(case_ids)):
        raise ValueError("Select distinct named rehearsal cases")
    if sum(len(CASES[i][0]) for i in case_ids)>MAX_SECTIONS:raise ValueError("Section budget exceeded")
    bind=binding(engine)
    if not _preflight(engine):
        return {**bind,"status":"preflight_blocked","scope":REHEARSAL_SCOPE,"results":[],"passed":0,"total":len(case_ids),
                "participant_access_enabled":False,"production_ready":False}
    results=[]
    stopped=False
    for case_id in case_ids:
        if stopped:
            results.append({"case_id":case_id,"outcome":"skipped_after_failure"})
            continue
        requests,expected=CASES[case_id]
        try:
            actual=await asyncio.wait_for(runner(copy.deepcopy(requests)),45)
            valid=actual.get("status")==expected and binding(engine)==bind
            if valid:
                if expected=="research_packet_candidate":valid=verify_packet(engine,requests,actual)
                else:valid=same(actual,notice(engine,"invalid_selection_or_missing_evidence"))
        except Exception:
            valid=False
        results.append({"case_id":case_id,"outcome":"passed" if valid else "failed"})
        stopped=not valid
    count=sum(r["outcome"]=="passed" for r in results)
    return {**bind,"status":"rehearsal_passed_review_required" if count==len(case_ids) else "rehearsal_failed_stopped",
        "scope":REHEARSAL_SCOPE,"results":results,"passed":count,"total":len(case_ids),
        "participant_access_enabled":False,"production_ready":False,
        "retention":"Redacted case IDs and outcomes only; no request payloads, response bodies, personal information or credentials retained by this report."}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="action",required=True)
    sub.add_parser("review-template");sub.add_parser("status")
    r=sub.add_parser("validate-review");r.add_argument("submission",type=Path)
    d=sub.add_parser("drill");d.add_argument("--acknowledge-local-drill",action="store_true");d.add_argument("case_ids",nargs="*",choices=None)
    a=parser.parse_args();e=EvidenceEngine()
    try:
        if a.action=="review-template":result=review_template(e)
        elif a.action=="status":result=review_status(e)
        elif a.action=="validate-review":
            with a.submission.open("rb") as f:raw=f.read(65537)
            if len(raw)>65536:raise ValueError("Submission too large")
            result=review_status(e,json.loads(raw))
        else:result=asyncio.run(asyncio.wait_for(controlled_drill(e,a.case_ids or list(CASES),a.acknowledge_local_drill),300))
        print(json.dumps(result,indent=2,allow_nan=False))
        if a.action=="drill" and result["status"]!="rehearsal_passed_review_required":raise SystemExit(1)
    finally:e.close()

if __name__=="__main__":main()
