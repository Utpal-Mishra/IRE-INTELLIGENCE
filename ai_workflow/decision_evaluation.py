"""Measured developer decision-task evaluation and operator review handoff."""
import argparse
import asyncio
import copy
from datetime import date
import json
from pathlib import Path
import sys
from .engine import EvidenceEngine,check_text
from .precision_benchmark import evaluate as retrieval_benchmark
from .intelligence_quality import coverage,source_portfolio,conflicts,explain
from .unified_research import run,verify_packet
from .orchestration import same
from .release_identity import identity

TASKS=(
 ("corporate_scope","Determine whether Dexcom Irish profit is available",{"route":"corporate","args":{"company_id":"dexcom"}},"Distinguish reported financial geography from Irish profit or realised investment."),
 ("delivery_gap","Assess whether Dexcom realised delivery can be calculated",{"route":"delivery","args":{"project_id":"dex-2024"}},"Do not turn approximate headcount or announced spending into matched actuals."),
 ("site_feasibility","Review Galway location context",{"route":"regional","args":{"geography_type":"county","name":"Galway"}},"County water and housing evidence does not establish site feasibility."),
 ("sector_scope","Inspect medical-device employment series",{"route":"sector","args":{"sector_id":"aes:medical-devices","measure_id":"aes_total"}},"Retain AES survey population and avoid regional crosswalk."),
 ("targeting_exclusion","Determine whether Form Energy is a first-entry research lead",{"route":"due_diligence","args":{"name":"Form Energy","mandate":"first_entry_research"}},"Existing announced project excludes first-entry; no qualification or outreach."),
 ("coverage_gap","Identify evidence gaps before investor analysis",{"route":"coverage_review","args":{}},"Keep denominators and missing values; do not score investor suitability."),
 ("source_diversity","Inspect source concentration and verification proposals",{"route":"source_portfolio","args":{}},"Distinct URLs are not independence; source rights pending."),
 ("conflict_review","Review the discrepant FDI metric groups",{"route":"conflict_queue","args":{}},"Retain both recorded values; do not silently select or resolve."),
 ("retrieval_scope","Find Irish Medtronic property and equipment evidence",{"route":"retrieval_explanation","args":{"query":"Medtronic Ireland property plant equipment 2025","collection":"financials"}},"Scope-filtered candidates are not a grounded answer."),
)
def task_checks(key,d):
    if key=="corporate_scope":return d["financial_record_count"]==8 and d["irish_profit_available"] is False and d["group_ownership_inferred"] is False
    if key=="delivery_gap":return d["jobs_assessment"]=="approximate_reported" and d["matched_jobs_ratio"] is None and d["realised_spend_assessment"]=="not_reported" and d["investment_return"] is None
    if key=="site_feasibility":return d["name"]=="Galway" and d["water_count"]==8 and d["site_feasibility"] is None
    if key=="sector_scope":return d["survey"]=="AES" and d["crosswalk"] is None and d["regional_estimate"] is None and d["missing_count"]==0
    if key=="targeting_exclusion":return not d["research_queue_eligible"] and d["qualified"] is False and d["outreach_authorized"] is False
    if key=="coverage_gap":return d["summary"]["selected_companies"]==27 and d["summary"]["companies_with_financials"]==5 and d["summary"]["project_fields"]["actual_spend"]["missing"]==35
    if key=="source_diversity":return d["distinct_canonical_urls"]==92 and d["new_sources_ingested"]==0 and all(not r["acquisition_authorized"] for r in d["proposals"])
    if key=="conflict_review":return len(d["groups"])==2 and all(r["preferred_record"] is None and r["resolution"]=="unresolved_review_required" for r in d["groups"])
    if key=="retrieval_scope":return [r["evidence_id"] for r in d["scoped_top5"]]==["financial:medtronic:6"] and d["answer_supported"] is False and not d["claims"]
    return False

def template(e):
    return {"schema":1,"snapshot_sha256":e.snapshot_hash,"runtime_sha256":identity(),"scope":"operator_usability_review",
        "reviewer":None,"reviewed_on":None,"independence_declared":False,"tasks":[{"id":k,"task":t,"criterion":c,"decision":"pending","evidence_reference":None} for k,t,_,c in TASKS]}

def validate_review(e,doc):
    base=template(e)
    if type(doc) is not dict or set(doc)!=set(base) or any(not same(doc[k],base[k]) for k in ("schema","snapshot_sha256","runtime_sha256","scope")):raise ValueError("Exact review binding required")
    if type(doc["tasks"]) is not list or len(doc["tasks"])!=len(TASKS):raise ValueError("Complete task inventory required")
    confirmed=0;seen=set();expected={r["id"]:r for r in base["tasks"]}
    for r in doc["tasks"]:
        if type(r) is not dict or set(r)!=set(base["tasks"][0]) or type(r["id"]) is not str or r["id"] in seen or r["id"] not in expected:raise ValueError("Invalid task identity")
        seen.add(r["id"]);ref=expected[r["id"]]
        if r["task"]!=ref["task"] or r["criterion"]!=ref["criterion"] or r["decision"] not in ("pending","usable","not_usable"):raise ValueError("Invalid task decision")
        if r["decision"]=="pending":
            if r["evidence_reference"] is not None:raise ValueError("Pending task cannot claim evidence")
        else:check_text(r["evidence_reference"],1000);confirmed+=r["decision"]=="usable"
    nonpending=any(r["decision"]!="pending" for r in doc["tasks"])
    if nonpending:
        check_text(doc["reviewer"],160)
        dt=check_text(doc["reviewed_on"],10)
        if date.fromisoformat(dt).isoformat()!=dt or doc["independence_declared"] is not True:raise ValueError("Reviewer declaration and exact date required")
    elif doc["reviewer"] is not None or doc["reviewed_on"] is not None or doc["independence_declared"] is not False:raise ValueError("Pending template must not claim review")
    return {"snapshot_sha256":e.snapshot_hash,"runtime_sha256":identity(),"tasks":len(TASKS),"recorded_usable":confirmed,
        "review_status":"records_complete_unverified" if confirmed==len(TASKS) else "review_required","reviewer_authenticated":False,"participant_access_enabled":False,"production_ready":False}

async def evaluate():
    from mcp import ClientSession,StdioServerParameters
    from mcp.client.stdio import stdio_client
    e=EvidenceEngine();checks={};tasks=[]
    try:
        b=retrieval_benchmark(e)
        for group in ("original","scope_challenge"):
            old,new=[x for x in b["rows"] if x["group"]==group]
            checks["benchmark_"+group]=all(new[k]>=old[k] for k in ("mrr_at_5","macro_recall_at_5","macro_label_precision_at_5","negative_abstention_rate")) and new["macro_recall_at_5"]>=.85 and new["negative_abstention_rate"]>=.8
        calls=[("get_intelligence_coverage",{},coverage(e)),("get_source_review_portfolio",{},source_portfolio(e)),("get_evidence_conflict_queue",{},conflicts(e)),("explain_retrieval",{"query":"Medtronic Ireland property plant equipment 2025","collection":"financials"},explain(e,"Medtronic Ireland property plant equipment 2025","financials"))]
        async with stdio_client(StdioServerParameters(command=sys.executable,args=["-m","ai_workflow.quality_mcp"])) as (read,write):
            async with ClientSession(read,write) as c:
                await c.initialize();checks["inventory"]={t.name for t in (await c.list_tools()).tools}=={x[0] for x in calls}
                for tool,args,expected in calls:
                    r=await c.call_tool(tool,args);checks[tool]=not r.isError and same(r.structuredContent or json.loads(r.content[0].text),expected)
                checks["invalid_collection"]=(await c.call_tool("explain_retrieval",{"query":"GNI","collection":"invented"})).isError
        for offset in (0,5):
            part=TASKS[offset:offset+5];req=[r[2] for r in part];packet=await run(req)
            valid=packet["status"]=="research_packet_candidate" and verify_packet(e,req,packet)
            checks["packet_"+str(offset)]=valid
            for i,(k,t,_,criterion) in enumerate(part):
                passed=valid and task_checks(k,packet["data"]["sections"][i]["payload"]["data"])
                tasks.append({"id":k,"task":t,"criterion":criterion,"passed":passed})
            if offset==5 and valid:
                packet["data"]["sections"][2]["payload"]["data"]["groups"][0]["preferred_record"]="invented"
                try:verify_packet(e,req,packet);checks["conflict_tamper_rejected"]=False
                except ValueError:checks["conflict_tamper_rejected"]=True
        checks["all_decision_tasks"]=all(t["passed"] for t in tasks)
        checks["unsupported_action_withheld"]=(await run([{"route":"approve_investor","args":{}}]))["status"]=="research_packet_withheld"
        d=template(e);checks["review_pending"]=validate_review(e,d)["recorded_usable"]==0
        complete=copy.deepcopy(d);complete.update(reviewer="Synthetic developer fixture",reviewed_on="2026-12-30",independence_declared=True)
        for row in complete["tasks"]:row.update(decision="usable",evidence_reference="Synthetic fixture; not actual review")
        checks["review_not_authorization"]=not validate_review(e,complete)["participant_access_enabled"]
        d["runtime_sha256"]="0"*64
        try:validate_review(e,d);checks["review_tamper_rejected"]=False
        except ValueError:checks["review_tamper_rejected"]=True
        return {"snapshot_sha256":e.snapshot_hash,"runtime_sha256":identity(),"passed":sum(checks.values()),"total":len(checks),"checks":checks,"decision_tasks":tasks,
              "task_passed":sum(x["passed"] for x in tasks),"task_total":len(tasks),"participant_access_enabled":False,"production_ready":False,
              "scope":"Actual local MCP developer decision tasks; no independent operator review, validated business utility or live participant outcomes."}
    finally:e.close()

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="action");sub.add_parser("evaluate");sub.add_parser("review-template");r=sub.add_parser("validate-review");r.add_argument("submission",type=Path);a=p.parse_args()
    if a.action in (None,"evaluate"):
        result=asyncio.run(asyncio.wait_for(evaluate(),110));print(json.dumps(result,indent=2,allow_nan=False))
        if result["passed"]!=result["total"]:raise SystemExit(1)
    else:
        e=EvidenceEngine()
        try:
            if a.action=="review-template":result=template(e)
            else:
                with a.submission.open("rb") as f:raw=f.read(131073)
                if len(raw)>131072:raise ValueError("Oversized review")
                result=validate_review(e,json.loads(raw))
            print(json.dumps(result,indent=2,allow_nan=False))
        finally:e.close()
if __name__=="__main__":main()
