"""Private independent-review handoff on the exact frozen runtime.

This produces source-linked review work, not independent labels, a certification,
participant access or canonical promotion. Never commit completed reviewer files.
"""
import argparse
from collections import Counter
from datetime import date
import json
from pathlib import Path
from .engine import EvidenceEngine, check_text, ROOT
from .release_identity import identity
from .orchestration import digest, same
from . import acquisition, acquisition_live, independent_holdout, beta_control, decision_evaluation


def inventory(e):
    live=acquisition_live.report(e)
    groups={"v044_statistical":acquisition.rows(e),"v045_facts":live["facts"],"cro_registry":live["cro"]["registry"],"cro_filing_metadata":live["cro"]["filings"]}
    out=[];seen=set()
    for kind,rs in groups.items():
        for r in rs:
            cid=r["candidate_id"]
            if cid in seen or cid in e.records: raise ValueError("Candidate identity overlap")
            seen.add(cid)
            out.append({"candidate_id":cid,"kind":kind,"record_sha256":digest(r),"record":r})
    return out


def review_template(e, rows=None):
    rows=inventory(e) if rows is None else rows
    return {"schema":1,"snapshot_sha256":e.snapshot_hash,"runtime_sha256":identity(),"inventory_sha256":digest(rows),
            "reviewer":None,"independence_declared":False,"reviewed_on":None,"items":[{"candidate_id":r["candidate_id"],"record_sha256":r["record_sha256"],"decision":"pending","source_rights":"pending","evidence_reference":None,"reason":None} for r in rows]}


def review_status(e, doc=None):
    rows=inventory(e);base=review_template(e,rows); doc=base if doc is None else doc
    if type(doc) is not dict or set(doc)!=set(base) or any(not same(doc[k],base[k]) for k in ("schema","snapshot_sha256","runtime_sha256","inventory_sha256")):raise ValueError("Exact candidate review binding required")
    if type(doc["items"]) is not list or len(doc["items"])!=len(rows): raise ValueError("Complete candidate inventory required")
    lookup={r["candidate_id"]:r for r in base["items"]};seen=set();counts=Counter();groups=Counter()
    for r in doc["items"]:
        if type(r) is not dict or set(r)!=set(base["items"][0]) or type(r["candidate_id"]) is not str or r["candidate_id"] not in lookup or r["candidate_id"] in seen or r["record_sha256"]!=lookup[r["candidate_id"]]["record_sha256"]:raise ValueError("Invalid, duplicate or altered candidate")
        if r["decision"] not in ("pending","accept_candidate","hold","reject") or r["source_rights"] not in ("pending","confirmed_for_intended_use","restricted","unclear"):raise ValueError("Invalid reviewer decision")
        if r["decision"]=="pending":
            if r["source_rights"]!="pending" or r["evidence_reference"] is not None or r["reason"] is not None:raise ValueError("Pending record cannot assert review")
        else:
            check_text(r["reason"],1000); check_text(r["evidence_reference"],1000)
            if r["decision"]=="accept_candidate" and r["source_rights"]!="confirmed_for_intended_use":raise ValueError("Acceptance needs documented rights decision")
        counts[r["decision"]]+=1;seen.add(r["candidate_id"])
    for r in rows:groups[r["kind"]]+=1
    reviewed=len(rows)-counts["pending"]
    if reviewed:
        check_text(doc["reviewer"],160)
        ds=check_text(doc["reviewed_on"],10)
        if date.fromisoformat(ds).isoformat()!=ds or doc["independence_declared"] is not True:raise ValueError("Reviewer declaration and exact date required")
    elif doc["reviewer"] is not None or doc["reviewed_on"] is not None or doc["independence_declared"] is not False:raise ValueError("Do not assert review without decisions")
    return {"snapshot_sha256":e.snapshot_hash,"runtime_sha256":identity(),"inventory_sha256":base["inventory_sha256"],"candidate_inventory":len(rows),"groups":dict(groups),"decisions_recorded":reviewed,"pending":counts["pending"],"accepted_candidates_recorded":counts["accept_candidate"],"held":counts["hold"],"rejected":counts["reject"],"independent_review_authenticated":False,"canonical_promoted":0,"independent_holdout_cases_scored":0,"beta_gates_recorded":beta_control.review_status(e)["recorded_approvals"],"beta_gates_total":len(beta_control.GATES),"participant_access_enabled":False,"production_ready":False,"status":"no_go_independent_review_pending" if not reviewed else "recorded_candidate_decisions_unverified_no_go","limitation":"Candidate-level decisions are not identity verified; even completed decisions are not promotion authority, scored holdout or beta sign-off. CRO metadata must never be treated as financial lines."}


GUIDE = '''# IRE-INTELLIGENCE independent reviewer handoff

This pack is a private review input, not a demonstration of independent validation. No pre-filled independent questions or decisions. It is bound to the exact runtime and snapshot hashes in `release_binding.json`. Do not send completed files to the developer before the independent labels are sealed.

## Reviewer A — evidence quality and rights

Use `candidate_evidence.json` to compare each candidate with the original source locator, original reporting period, unit, vintage and scope. Check source-specific permission for intended use, identity, duplicates and ambiguous cases. A CRO filing reference is not a PDF, financial amount, or ownership claim. CbCR is reporting-jurisdiction data, not audited Irish entity accounts; distinguish FTEs, site stocks and incremental jobs. Enter a decision for each row in `candidate_review_template.json`; accepted candidates need documented rights, reason and evidence reference. Do not copy personal data or paid PDFs into the template. The 47 prior statistical candidates are included and remain unreviewed.

## Reviewer B — blind holdout

Author 50–100 **new** questions solely from `canonical_evidence.json` and source pages, without seeing the developer benchmark or candidate responses. No candidate records are canonical. In `holdout_labels_template.json`, fill the private identity/provenance, date, independence and complete-relevance declarations, and generate your own random salt (64 hexadecimal characters, e.g. `python -c 'import secrets; print(secrets.token_hex(32))'`).

Each question has `id`, `kind` (`retrieval` or `answer`), `facet` (`period`, `entity_scope`, `geography`, `metric_scope`, `unsupported`), `query`, `collection` (blank or exact canonical collection; blank for answer), `relevant_ids`, `expected_status`, `expected_claims`. Retrieval: label the complete relevant record ID set or empty, and leave status null, claims empty. Answer: relevant_ids empty; set expected status and independently derived typed claims. Each claim uses `kind` (`observation` or `conditional_comparison`), `metric`, `value`, `unit`, `period`, `observation_status`, `evidence_ids` (one or two exact observation IDs). Positive answer statuses: grounded or conditional_comparison; use the precise allowed status inventory in `release_binding.json`; negative cases require no claims. Include at least 20 positive and 5 negative per workstream and at least two questions per facet. Do not reuse the developer case inventory. Labels are hypotheses to check against original sources rather than system outputs. Keep labels owner-only (`chmod 600`).

Using the exact release, reviewer runs `python -m ai_workflow.independent_holdout seal /private/labels.json > /private/packet.json` (owner-only files and `umask 077`). Share only the question packet; store its commitment out of band. Separate operator runs `python -m ai_workflow.independent_holdout predict /private/packet.json > /private/predictions.json`; record output hash and chronology separately. Reveal labels only after predictions recorded. Replay and score: `python -m ai_workflow.independent_holdout score /private/labels.json /private/packet.json /private/predictions.json`. A hash cannot establish identity or chronology on its own. If release changes, repeat on the new exact release. No independent result is claimed until a human confirms provenance, correctness, independence and chronological separation.

## Reviewer C — practical use and safety

Complete `decision_review_template.json` with genuine observed reviewer usability and source-grounding judgments using the documented existing decision workflow. Separately complete `beta_review_template.json` only with actual authorized sign-offs. No automatic invitation, public activation or approval. No real participant is required for expert review. All beta gates stay closed until independently verified and separately authorized by the operator.

## Operator checks

Use `python -m ai_workflow.reviewer_handoff validate /private/candidate-review.json`; this validates completeness and binding only. Save reviewed files in owner-only private storage outside repo. Review requests must not be sent to a public pull request. Never publish underlying accounts, personal info, labels or results without authorisation and rights review. Actual source acquisition does not substitute for independent validation. The external reviewer, not the developer, owns acceptance decisions.
'''


def export(e, target):
    target=Path(target).expanduser().absolute()
    if target==ROOT or ROOT in target.parents or any(p.is_symlink() for p in (target,*target.parents)):raise ValueError("Target must be a new private directory outside the runtime")
    target.mkdir(mode=0o700,parents=False,exist_ok=False)
    rows=inventory(e)
    data={"release_binding.json":{"snapshot_sha256":e.snapshot_hash,"runtime_sha256":identity(),"candidate_inventory_sha256":digest(rows),"canonical_records":len(e.records),"holdout_positive_statuses":sorted(independent_holdout.POSITIVE),"holdout_negative_statuses":sorted(independent_holdout.NEGATIVE),"independent_cases_scored":0,"participant_access_enabled":False},
          "canonical_evidence.json":{"snapshot_sha256":e.snapshot_hash,"records":list(e.records.values())},"candidate_evidence.json":rows,
          "candidate_review_template.json":review_template(e,rows),"holdout_labels_template.json":independent_holdout.template(e),"decision_review_template.json":decision_evaluation.template(e),"beta_review_template.json":beta_control.review_template(e),"acquisition_status.json":acquisition_live.report(e),"cro_accounts_template.json":acquisition.cro_template(e)}
    for name,item in data.items():
        path=target/name;path.write_text(json.dumps(item,indent=2,ensure_ascii=False,allow_nan=False)+"\n");path.chmod(0o600)
    path=target/"REVIEWER_GUIDE.md";path.write_text(GUIDE);path.chmod(0o600)
    return {"status":"private_review_handoff_created","files":len(data)+1,"candidate_inventory":len(rows),"canonical_records":len(e.records),"runtime_sha256":identity(),"independent_cases_scored":0,"participant_access_enabled":False}


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="action",required=True)
    for x in ("status","template"):sub.add_parser(x)
    v=sub.add_parser("validate");v.add_argument("submission")
    x=sub.add_parser("export");x.add_argument("directory")
    a=p.parse_args();e=EvidenceEngine()
    try:
        if a.action=="status":r=review_status(e)
        elif a.action=="template":r=review_template(e)
        elif a.action=="validate":r=review_status(e,independent_holdout.load_private(a.submission))
        else:r=export(e,a.directory)
        print(json.dumps(r,indent=2,allow_nan=False))
    finally:e.close()
if __name__=="__main__":main()
