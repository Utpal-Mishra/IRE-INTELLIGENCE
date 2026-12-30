"""Private operational rehearsal: structured issue journal, deny-by-default role model.

No actual participant accounts, roles, credentials, personal feedback or release authority.
Journal hashes detect inconsistency, not authenticated authorship. Local developer only.
"""
import argparse
import copy
import json
from pathlib import Path
from .engine import EvidenceEngine
from .beta_control import binding,review_status
from .evidence_quality import report as quality
from .orchestration import digest,same

ISSUES={"evidence_integrity":"critical","access_boundary":"critical","availability":"major","usability":"minor","source_gap":"major"}
TRANSITIONS={"open":("operator",None),"triage":("operator","open"),"mitigate":("developer","triaged"),
             "verify":("reviewer","mitigated"),"close":("operator","verified")}
NEXT={"open":"open","triage":"triaged","mitigate":"mitigated","verify":"verified","close":"closed"}
ROLE_ACTIONS={"operator":("view_status","open","triage","close"),"developer":("view_status","mitigate"),"reviewer":("view_status","verify")}
MAX_EVENTS=100
LIMIT="Local developer rehearsal only. Roles are simulated labels, not authenticated identities. No participant access or production authorization; do not enter real participant information."

def access(role,action):
    allowed=type(role) is str and type(action) is str and role in ROLE_ACTIONS and action in ROLE_ACTIONS[role]
    return {"role":role if type(role) is str and role in ROLE_ACTIONS else "unrecognised",
            "action":action if type(action) is str and action in {a for xs in ROLE_ACTIONS.values() for a in xs} else "unrecognised",
            "decision":"local_rehearsal_only" if allowed else "denied",
            "participant_access_enabled":False,"production_ready":False,"authenticated":False}

def template(e):
    return {"schema":1,**binding(e),"scope":"synthetic_local_operations","events":[]}

def _validate(e,doc):
    base=template(e)
    if type(doc) is not dict or set(doc)!=set(base) or any(not same(doc[k],base[k]) for k in base if k!="events"):
        raise ValueError("Journal must bind exact release and local rehearsal scope")
    events=doc["events"]
    if type(events) is not list or len(events)>MAX_EVENTS:raise ValueError("Invalid event budget")
    state={};prev=digest(base)
    keys={"sequence","issue_id","category","action","role","previous_sha256","event_sha256"}
    for i,ev in enumerate(events,1):
        if type(ev) is not dict or set(ev)!=keys or type(ev["sequence"]) is not int or ev["sequence"]!=i or ev["previous_sha256"]!=prev:raise ValueError("Invalid journal chain")
        a,c,role,issue=ev["action"],ev["category"],ev["role"],ev["issue_id"]
        if any(type(x) is not str for x in (a,c,role,issue)) or c not in ISSUES or a not in TRANSITIONS or access(role,a)["decision"]!="local_rehearsal_only":raise ValueError("Invalid role/action/category")
        if a=="open":
            if issue!=digest([base["snapshot_sha256"],base["runtime_sha256"],i,c])[:24] or issue in state:raise ValueError("Invalid new issue")
            state[issue]={"category":c,"severity":ISSUES[c],"state":"open"}
        else:
            if issue not in state or state[issue]["category"]!=c or state[issue]["state"]!=TRANSITIONS[a][1]:raise ValueError("Invalid issue transition")
            state[issue]["state"]=NEXT[a]
        if ev["event_sha256"]!=digest({k:v for k,v in ev.items() if k!="event_sha256"}):raise ValueError("Journal digest mismatch")
        prev=ev["event_sha256"]
    return state

def record(e,doc,role,action,category,issue_id=None,acknowledged=False):
    if acknowledged is not True:raise ValueError("Explicit local rehearsal acknowledgement required")
    state=_validate(e,doc)
    if len(doc["events"])>=MAX_EVENTS or access(role,action)["decision"]!="local_rehearsal_only" or action not in TRANSITIONS or type(category) is not str or category not in ISSUES:raise ValueError("Invalid event")
    if action=="open":
        if issue_id is not None:raise ValueError("New issue ID is derived")
        issue_id=digest([doc["snapshot_sha256"],doc["runtime_sha256"],len(doc["events"])+1,category])[:24]
    elif type(issue_id) is not str or issue_id not in state:raise ValueError("Unknown issue")
    ev={"sequence":len(doc["events"])+1,"issue_id":issue_id,"category":category,"action":action,"role":role,
        "previous_sha256":doc["events"][-1]["event_sha256"] if doc["events"] else digest(template(e))}
    ev["event_sha256"]=digest(ev);result=copy.deepcopy(doc);result["events"].append(ev)
    _validate(e,result)
    return result

def status(e,document=None):
    state=_validate(e,template(e) if document is None else document)
    q=quality(e);review=review_status(e)
    critical=sum(x["severity"]=="critical" and x["state"]!="closed" for x in state.values())
    blocked=q["status"]!="reconciled_review_required" or q["data"]["issue_counts"]["blocking"]>0
    return {**binding(e),"scope":LIMIT,"quality_status":q["status"],"blocking_integrity_issues":q["data"]["issue_counts"]["blocking"],
        "records_reconciled":q["data"]["reconciled_lineage_records"],"review_gates":review["total_gates"],"recorded_approvals":review["recorded_approvals"],
        "journal_present":document is not None,"rehearsal_issues":[{"issue_id":k,**v} for k,v in sorted(state.items())],
        "open_critical_rehearsal_issues":critical,"rehearsal_state":"stop_and_investigate" if blocked or critical else "local_rehearsal_review_required",
        "role_matrix":{k:list(v) for k,v in ROLE_ACTIONS.items()},"issue_categories":ISSUES,
        "real_operational_incidents_assessed":False,"participant_access_enabled":False,"production_ready":False,
        "persistent_host_authorized":False,"external_notifications":False}

def demo(e):
    doc=record(e,template(e),"operator","open","evidence_integrity",acknowledged=True)
    issue=doc["events"][0]["issue_id"];stopped=status(e,doc)
    for role,action in (("operator","triage"),("developer","mitigate"),("reviewer","verify"),("operator","close")):
        doc=record(e,doc,role,action,"evidence_integrity",issue,True)
    # A separate structured usability feedback issue remains open for later triage.
    doc=record(e,doc,"operator","open","usability",acknowledged=True)
    return {"stop_checkpoint":stopped,"final_checkpoint":status(e,doc),"journal":doc}

def load(path):
    with Path(path).open("rb") as f:raw=f.read(131073)
    if len(raw)>131072:raise ValueError("Journal too large")
    def unique(pairs):
        d={}
        for k,v in pairs:
            if k in d:raise ValueError("Duplicate JSON key")
            d[k]=v
        return d
    return json.loads(raw,object_pairs_hook=unique)

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="action",required=True)
    sub.add_parser("template");s=sub.add_parser("status");s.add_argument("journal",nargs="?",type=Path)
    d=sub.add_parser("demo");d.add_argument("--acknowledge-local-drill",action="store_true")
    r=sub.add_parser("record");r.add_argument("journal",type=Path);r.add_argument("role");r.add_argument("event");r.add_argument("category");r.add_argument("--issue-id");r.add_argument("--acknowledge-local-drill",action="store_true")
    a=p.parse_args();e=EvidenceEngine()
    try:
        if a.action=="template":result=template(e)
        elif a.action=="status":result=status(e,load(a.journal) if a.journal else None)
        elif a.action=="demo":
            if not a.acknowledge_local_drill:raise ValueError("Explicit local rehearsal acknowledgement required")
            result=demo(e)
        else:result=record(e,load(a.journal),a.role,a.event,a.category,a.issue_id,a.acknowledge_local_drill)
        print(json.dumps(result,indent=2,allow_nan=False))
    finally:e.close()
if __name__=="__main__":main()
