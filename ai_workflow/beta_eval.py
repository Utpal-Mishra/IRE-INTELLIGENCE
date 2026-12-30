"""Real local beta rehearsal, targeting MCP and fail-closed acceptance tests."""
import asyncio
import copy
import json
import sys
from .engine import EvidenceEngine
from .release_identity import identity
from .targeting import inventory,queue,action_plan
from .beta_control import CASES,controlled_drill,review_template,review_status
from .unified_research import run,verify_packet
from .orchestration import same

async def evaluate():
    from mcp import ClientSession,StdioServerParameters
    from mcp.client.stdio import stdio_client
    e=EvidenceEngine();checks={}
    try:
        report=await controlled_drill(e,list(CASES),True)
        checks["all_rehearsal_cases"]=report["status"]=="rehearsal_passed_review_required" and report["passed"]==report["total"]==len(CASES)
        checks["redacted_report"]=all(set(r)=={"case_id","outcome"} for r in report["results"]) and report["participant_access_enabled"] is False
        # Direct tool parity, including the discovery endpoint.
        calls=[
            ("discover_targeting_research",{},inventory(e)),
            ("get_targeting_research_queue",{"mandate":"first_entry_research","sector":"all"},queue(e,"first_entry_research","all")),
            ("get_due_diligence_plan",{"name":"Form Energy","mandate":"first_entry_research"},action_plan(e,"Form Energy","first_entry_research")),
            ("get_due_diligence_plan",{"name":"Form Energy","mandate":"expansion_research"},action_plan(e,"Form Energy","expansion_research")),
        ]
        async with stdio_client(StdioServerParameters(command=sys.executable,args=["-m","ai_workflow.targeting_mcp"])) as (read,write):
            async with ClientSession(read,write) as c:
                await c.initialize()
                checks["inventory"]={t.name for t in (await c.list_tools()).tools}=={t[0] for t in calls}
                for i,(tool,args,expected) in enumerate(calls):
                    result=await c.call_tool(tool,args)
                    checks["targeting_parity_"+str(i)]=not result.isError and same(result.structuredContent or json.loads(result.content[0].text),expected)
                checks["invalid_tool_input"]=(await c.call_tool("get_targeting_research_queue",{"mandate":"recommend investment","sector":"all"})).isError
        checks["first_entry_exclusion"]=not action_plan(e,"Form Energy","first_entry_research")["data"]["research_queue_eligible"]
        status=review_status(e);checks["pending_review_blocks"]=status["recorded_approvals"]==0 and not status["participant_access_enabled"]
        approved=review_template(e)
        for row in approved["reviews"]:row.update(decision="approved",reviewer="Synthetic test fixture",reviewed_on="2026-12-30",evidence_reference="Synthetic fixture; not real approval")
        status=review_status(e,approved);checks["recorded_approval_not_authorization"]=status["status"]=="records_complete_unverified" and not status["participant_access_enabled"] and not status["production_ready"]
        for i,p in enumerate((lambda x:x.update(runtime_sha256="0"*64),lambda x:x["reviews"].pop(),lambda x:x["reviews"].append(x["reviews"][0]))):
            doc=copy.deepcopy(approved);p(doc)
            try:review_status(e,doc);checks["review_rejected_"+str(i)]=False
            except ValueError:checks["review_rejected_"+str(i)]=True
        invoked=[]
        async def broken(requests):
            invoked.append(1)
            return {"status":"unexpected"}
        stopped=await controlled_drill(e,list(CASES),True,broken)
        checks["fail_stop"]=len(invoked)==1 and stopped["status"]=="rehearsal_failed_stopped" and all(r["outcome"]=="skipped_after_failure" for r in stopped["results"][1:])
        try:await controlled_drill(e,list(CASES),False,broken);checks["acknowledgement_required"]=False
        except ValueError:checks["acknowledgement_required"]=len(invoked)==1
        req=CASES["expansion_exclusion"][0];result=await run(req)
        checks["targeting_packet_verified"]=result["status"]=="research_packet_candidate" and verify_packet(e,req,result)
        if checks["targeting_packet_verified"]:
            result["data"]["sections"][0]["payload"]["data"]["qualified"]=True
            try:verify_packet(e,req,result);checks["qualification_tamper_rejected"]=False
            except ValueError:checks["qualification_tamper_rejected"]=True
        return {"passed":sum(checks.values()),"total":len(checks),"checks":checks,"rehearsal":report,
                "snapshot_sha256":e.snapshot_hash,"runtime_sha256":identity(),"production_ready":False,"participant_access_enabled":False}
    finally:e.close()

def main():
    r=asyncio.run(asyncio.wait_for(evaluate(),180))
    print(json.dumps(r,indent=2,allow_nan=False))
    if r["passed"]!=r["total"]:raise SystemExit(1)

if __name__=="__main__":main()
