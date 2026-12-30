"""Actual MCP acquisition parity and developer-only holdout mechanics smoke."""
import asyncio
import copy
import json
import sys
from .engine import EvidenceEngine
from .release_identity import identity
from .orchestration import same
from .unified_research import run,verify_packet
from . import acquisition as a, independent_holdout as h

async def evaluate():
    from mcp import ClientSession,StdioServerParameters
    from mcp.client.stdio import stdio_client
    e=EvidenceEngine();checks={}
    try:
        cases=[("get_acquisition_plan",{},a.plan(e)),("get_acquired_candidates",{"category":"regional","geography":"Dublin"},a.candidates(e,"regional","Dublin")),("get_fdi_reconciliation_candidates",{},a.reconciliation(e))]
        async with stdio_client(StdioServerParameters(command=sys.executable,args=["-m","ai_workflow.acquisition_mcp"])) as (read,write):
            async with ClientSession(read,write) as c:
                await c.initialize();checks["inventory"]={x.name for x in (await c.list_tools()).tools}=={x[0] for x in cases}
                for tool,args,expected in cases:
                    r=await c.call_tool(tool,args);checks[tool]=not r.isError and same(r.structuredContent or json.loads(r.content[0].text),expected)
                checks["invalid_scope_rejected"]=(await c.call_tool("get_acquired_candidates",{"category":" invented","geography":"all"})).isError
        requests=[{"route":"acquisition_plan","args":{}},{"route":"acquired_candidates","args":{"category":"energy","geography":"all"}},{"route":"fdi_reconciliation","args":{}}]
        p=await run(requests)
        checks["packet_parity"]=p["status"]=="research_packet_candidate" and verify_packet(e,requests,p)
        if checks["packet_parity"]:
            changed=copy.deepcopy(p);changed["data"]["sections"][1]["payload"]["data"]["rows"][0]["value"]=999
            try:verify_packet(e,requests,changed);checks["packet_tamper_rejected"]=False
            except ValueError:checks["packet_tamper_rejected"]=True
        else:checks["packet_tamper_rejected"]=False
        d=a.candidates(e)["data"];f=a.reconciliation(e)["data"]
        checks["no_canonical_promotion"]=d["canonical_records"]==409 and d["canonical_promoted"]==0 and all(r["candidate_id"] not in e.records and not r["canonical_promoted"] for r in d["rows"])
        checks["source_attribution"]=all(r["source"]["rights_url"] and r["source"]["attribution"] and r["source"]["locator"] for r in d["rows"])
        checks["vintage_reconciliation"]=f["source_checked_groups"]==2 and f["operator_resolved"]==0 and [x["difference_eur_million"] for x in f["groups"]]==[2.3,-5138.0]
        # Developer samples only; neither a sealed independent dataset nor a user assessment.
        r=await h.predict_case(e,{"id":"dev-retrieval","kind":"retrieval","query":"Medtronic Ireland property plant equipment 2025","collection":"financials"})
        checks["actual_retrieval_prediction"]=r["current"]==["financial:medtronic:6"]
        q=await h.predict_case(e,{"id":"dev-answer","kind":"answer","query":"brief: gni | 2025; jobs | 2026 Q3; renewables | 2025","collection":""})
        checks["actual_answer_prediction"]=q["status"]=="grounded" and q["claim_integrity"] and [c["value"] for c in q["claims"]]==[334,2884100,17.3]
        st=h.status(e)["data"];checks["no_independent_review_claim"]=st["independent_cases_scored"]==0 and not st["participant_access_enabled"] and not st["reviewer_authenticated"]
        checks["no_external_accounts"]=a.plan(e)["data"]["company_accounts_imported"]==0 and a.plan(e)["data"]["matched_project_actuals_imported"]==0
        return {"snapshot_sha256":e.snapshot_hash,"runtime_sha256":identity(),"passed":sum(checks.values()),"total":len(checks),"checks":checks,"candidate_count":d["candidate_total"],
            "source_checked_conflicts":f["source_checked_groups"],"independent_cases_scored":0,"participant_access_enabled":False,"production_ready":False,
            "scope":"Actual local read-only MCP acquisition parity, developer holdout prediction smoke; no actual independent labels, CRO records, matched project actuals or participant review."}
    finally:e.close()

def main():
    r=asyncio.run(asyncio.wait_for(evaluate(),110));print(json.dumps(r,indent=2,allow_nan=False))
    if r["passed"]!=r["total"]:raise SystemExit(1)
if __name__=="__main__":main()
