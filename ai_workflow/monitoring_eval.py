"""Actual monitoring MCP transport, packet parity and operational safeguards."""
import asyncio
import copy
import json
import sys
from .engine import EvidenceEngine,DEFAULT_SNAPSHOT
from .release_identity import identity
from .monitoring import queue,item,compare_file,PREVIEW_AS_OF,PREVIOUS_SNAPSHOT,CATEGORIES
from .unified_research import run,verify_packet
from .orchestration import same
from .beta_operations import access,status,demo,record,template

async def evaluate():
    from mcp import ClientSession,StdioServerParameters
    from mcp.client.stdio import stdio_client
    e=EvidenceEngine();checks={}
    try:
        q=queue(e,PREVIEW_AS_OF,"all");a=q["data"]["rows"][0]["id"];i=item(e,PREVIEW_AS_OF,a)
        async with stdio_client(StdioServerParameters(command=sys.executable,args=["-m","ai_workflow.monitoring_mcp"])) as (read,write):
            async with ClientSession(read,write) as c:
                await c.initialize()
                checks["inventory"]={t.name for t in (await c.list_tools()).tools}=={"discover_monitoring","get_monitoring_queue","get_monitoring_item"}
                d=await c.call_tool("discover_monitoring",{});checks["discovery"]=not d.isError and (d.structuredContent or json.loads(d.content[0].text))["data"]["categories"]==list(CATEGORIES)
                for tool,args,expected in [("get_monitoring_queue",{"as_of":PREVIEW_AS_OF,"category":"all"},q),("get_monitoring_item",{"as_of":PREVIEW_AS_OF,"alert_id":a},i)]:
                    r=await c.call_tool(tool,args);checks[tool]=not r.isError and same(r.structuredContent or json.loads(r.content[0].text),expected)
                checks["invalid_date"]=(await c.call_tool("get_monitoring_queue",{"as_of":"2026","category":"all"})).isError
                checks["invalid_category"]=(await c.call_tool("get_monitoring_queue",{"as_of":PREVIEW_AS_OF,"category":"rank"})).isError
        req=[{"route":"monitor_queue","args":{"as_of":PREVIEW_AS_OF,"category":"lead_review"}},{"route":"monitor_item","args":{"as_of":PREVIEW_AS_OF,"alert_id":a}},{"route":"target_queue","args":{"mandate":"first_entry_research","sector":"all"}}]
        result=await run(req);checks["cross_surface_packet"]=result["status"]=="research_packet_candidate" and verify_packet(e,req,result)
        if checks["cross_surface_packet"]:
            result["data"]["sections"][1]["payload"]["data"]["investment_risk_assessed"]=True
            try:verify_packet(e,req,result);checks["tamper_rejected"]=False
            except ValueError:checks["tamper_rejected"]=True
        unknown=await run([{"route":"monitor_item","args":{"as_of":PREVIEW_AS_OF,"alert_id":"0"*24}}]);checks["unknown_alert_withheld"]=unknown["status"]=="research_packet_withheld"
        denied=await run([{"route":"enrol_participant","args":{}}]);checks["participant_route_withheld"]=denied["status"]=="research_packet_withheld"
        b=compare_file(e,DEFAULT_SNAPSHOT,PREVIOUS_SNAPSHOT)["data"];checks["unchanged_frozen_snapshot"]=b["identical_bytes"] and not b["record_changes"] and not b["changed_sections"]
        checks["no_risk_or_external_alerts"]=not q["data"]["risk_assessment"] and not q["data"]["external_alerts"]
        d=demo(e);checks["incident_stop"]=d["stop_checkpoint"]["rehearsal_state"]=="stop_and_investigate"
        checks["closure_not_authorization"]=d["final_checkpoint"]["open_critical_rehearsal_issues"]==0 and not d["final_checkpoint"]["participant_access_enabled"]
        checks["feedback_open"]=any(r["category"]=="usability" and r["state"]=="open" for r in d["final_checkpoint"]["rehearsal_issues"])
        checks["role_denied"]=all(access(role,"enrol")["decision"]=="denied" for role in ("operator","developer","reviewer","participant","admin"))
        for k,mut in enumerate((lambda x:x.update(runtime_sha256="0"*64),lambda x:x["events"][0].update(role="reviewer"),lambda x:x["events"][0].update(text="arbitrary"))):
            doc=copy.deepcopy(d["journal"]);mut(doc)
            try:status(e,doc);checks["journal_reject_"+str(k)]=False
            except ValueError:checks["journal_reject_"+str(k)]=True
        try:record(e,template(e),"operator","open","usability");checks["ack_required"]=False
        except ValueError:checks["ack_required"]=True
        return {"passed":sum(checks.values()),"total":len(checks),"checks":checks,"snapshot_sha256":e.snapshot_hash,"runtime_sha256":identity(),
                "monitoring_counts":q["data"]["category_counts"],"participant_access_enabled":False,"production_ready":False}
    finally:e.close()

def main():
    r=asyncio.run(asyncio.wait_for(evaluate(),110));print(json.dumps(r,indent=2,allow_nan=False))
    if r["passed"]!=r["total"]:raise SystemExit(1)
if __name__=="__main__":main()
