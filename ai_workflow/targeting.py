"""Actionable due-diligence queues, never investment suitability or probability scores."""
from .engine import check_text
from .opportunity_intelligence import opportunity, opportunity_inventory, envelope
from .orchestration import digest

MANDATES=("first_entry_research","expansion_research")
ALL_SECTORS="all"
LIMIT=("Research-task recommendations only, based on the frozen selected lead records. "
       "Queue inclusion is not company qualification, investment intent, Irish absence, or site suitability. No outreach or promotion.")

# Ordered dependency sequence, not a weighted investor scoring model.
ACTIONS=(
 ("entity_registry","Resolve exact legal entity and aliases","Corporate registry evidence, exact entity IDs and dated source"),
 ("ownership","Establish immediate and ultimate group ownership","Group structure and filing evidence, dated source"),
 ("irish_footprint","Verify Irish operational footprint and project status","Dated operating, site or project evidence; absence of a web result is not proof of absence"),
 ("additionality","Test additionality versus other locations and commitments","Documented mandate, existing commitments and alternative locations"),
 ("feasibility","Assess site, regulatory and infrastructure constraints","Site-level permissions, utility capacity and regulatory evidence"),
 ("independent_review","Independent evidence and rights review","Named reviewer, source rights and methodology sign-off"),
)


def inventory(engine):
    leads=opportunity_inventory(engine)["data"]["leads"]
    return envelope(engine,"targeting_inventory",{"mandates":list(MANDATES),
        "sectors":sorted({r["sector"] for r in leads}),"leads":leads,"qualified_count":0,
        "queue_semantics":"Exact operator-selected mandate and sector; eligible for research only; alphabetical display, not priority or fit ranking."},LIMIT)


def action_plan(engine,name,mandate):
    name=check_text(name,100);mandate=check_text(mandate,50)
    if mandate not in MANDATES:raise ValueError("Unsupported research mandate")
    d=opportunity(engine,name)
    if d["status"]!="research_lead_only":return envelope(engine,"insufficient_evidence",None,LIMIT)
    row=d["data"];lead=row["lead"]
    eligible=(mandate=="first_entry_research" and row["track"]=="presence_verification_required") or (mandate=="expansion_research" and row["track"]=="expansion_context_only")
    reason=("Irish presence unknown; verify before any first-entry qualification" if mandate=="first_entry_research"
            else "Existing announced Irish project; investigate expansion context without assuming operation") if eligible else (
            "Announced Irish project excludes first-entry research track" if mandate=="first_entry_research"
            else "No announced Irish project in selected evidence; expansion track not established")
    actions=[]
    if eligible:
        if len(row["gates"])!=len(ACTIONS):raise ValueError("Dossier gate structure changed")
        for i,((key,title,required),gate) in enumerate(zip(ACTIONS,row["gates"])):
            # Action identifiers bind stage, lead, mandate, exact data/runtime; not reviewer signatures.
            actions.append({"action_id":digest([engine.snapshot_hash,d["runtime_sha256"],name,mandate,key]),
                            "step":i+1,"gate":key,"action":title,"evidence_required":required,
                            "recorded_gate_status":gate["status"],"workflow_state":"next_research_task" if i==0 else "blocked_by_prior_review",
                            "reviewer":None,"evidence_reference":None})
    return envelope(engine,"targeting_research_only",{
        "name":name,"sector":lead["sector"],"mandate":mandate,"research_queue_eligible":eligible,
        "decision_reason":reason,"recorded_presence_class":lead["presence_class"],"checked":lead["checked"],
        "signal":lead["signal"],"research_hypothesis":lead["hypothesis"],"constraints":lead["risk"],
        "references":row["references"],"registry_resources":row["registry_resources"],"actions":actions,
        "next_action_id":actions[0]["action_id"] if actions else None,"qualified":False,
        "suitability_score":None,"investment_probability":None,"investment_recommendation":None,
        "outreach_authorized":False},LIMIT)


def queue(engine,mandate,sector):
    mandate=check_text(mandate,50);sector=check_text(sector,100)
    inv=inventory(engine)["data"]
    if mandate not in MANDATES or sector not in [ALL_SECTORS,*inv["sectors"]]:
        raise ValueError("Choose exact mandate and recorded sector or all")
    rows=[]
    for lead in sorted(inv["leads"],key=lambda r:r["name"].casefold()):
        a=action_plan(engine,lead["name"],mandate)["data"]
        # preserve out-of-sector exclusions; never infer sector similarity
        matches=sector==ALL_SECTORS or a["sector"]==sector
        included=matches and a["research_queue_eligible"]
        rows.append({"name":a["name"],"sector":a["sector"],"presence_class":a["recorded_presence_class"],
                     "included":included,"reason":a["decision_reason"] if matches else "Outside explicitly selected sector",
                     "next_research_action":a["actions"][0]["action"] if included else None})
    return envelope(engine,"targeting_queue_candidate",{"mandate":mandate,"sector":sector,"rows":rows,
        "included_count":sum(r["included"] for r in rows),"excluded_count":sum(not r["included"] for r in rows),
        "qualified_count":0,"ranked":False,"recommendation_scope":"next research action only","outreach_authorized":False},LIMIT)


def workbench_dataset(engine):
    inv=inventory(engine)["data"]
    return {"inventory":inv,"queues":[queue(engine,m,s)["data"] for m in MANDATES for s in [ALL_SECTORS,*inv["sectors"]]],
            "plans":[action_plan(engine,r["name"],m)["data"] for r in inv["leads"] for m in MANDATES]}
