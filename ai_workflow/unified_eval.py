"""Actual multi-surface MCP parity, strict plan rejection and reconstructed packet checks."""
import asyncio
import copy
import json
from .engine import EvidenceEngine
from .release_identity import identity
from .opportunity_intelligence import workbench_dataset, opportunity_inventory
from .unified_research import run, verify_packet, execute, plan

PACKETS=[
 [{"route":"indicator","args":{"identifier":"gni","period":"2025"}},
  {"route":"profile","args":{"identifier":"company:analog-devices"}},
  {"route":"corporate","args":{"company_id":"analog-devices"}},
  {"route":"opportunity","args":{"name":"Lightmatter"}},
  {"route":"pathways","args":{"horizon":5,"project_shock_pct":-25,"capex_shock_pct":0}},
  {"route":"regional","args":{"geography_type":"county","name":"Galway"}}],
 [{"route":"comparison","args":{"earlier_id":"dw2024","later_id":"dw2025"}},
  {"route":"delivery","args":{"project_id":"freu-2024"}},
  {"route":"sector","args":{"sector_id":"aes:medical-devices","measure_id":"aes_total"}},
  {"route":"opportunity","args":{"name":"Form Energy"}},
  {"route":"holdout","args":{"series_id":"housing_completions"}},
  {"route":"strategic","args":{"scenario":"base","horizon":5,"growth_pct":20}}],
 [{"route":"holdout","args":{"series_id":"ida_projects"}},
  {"route":"outlook","args":{"scenario":"base","horizon":10}}]
]


async def evaluate():
    e=EvidenceEngine()
    checks={}
    try:
        for i,requests in enumerate(PACKETS):
            result=await run(requests)
            checks["packet_"+str(i)]=result["status"]=="research_packet_candidate" and verify_packet(e,requests,result)
            if i==0 and checks["packet_0"]:
                for k,mutate in enumerate((
                        lambda r:r["data"]["sections"][0]["payload"]["data"][0]["data"].update(value=0),
                        lambda r:r["data"]["trace"][1].update(result_sha256="0"*64),
                        lambda r:r["data"].update(recommendation="invest"),
                        lambda r:r["data"]["sections"][3]["payload"]["data"]["lead"].update(qualified=True))):
                    tampered=copy.deepcopy(result);mutate(tampered)
                    try:verify_packet(e,requests,tampered);checks["tamper_"+str(k)]=False
                    except ValueError:checks["tamper_"+str(k)]=True
        for i,r in enumerate(([{"route":"send_email","args":{}}],[{"route":"opportunity","args":{"name":"Unknown"}}],
                              [{"route":"pathways","args":{"horizon":True,"project_shock_pct":0,"capex_shock_pct":0}}],
                              PACKETS[0]+PACKETS[0], [PACKETS[0][0],PACKETS[0][0]])):
            result=await run(r);checks["abstain_"+str(i)]=result["status"]=="research_packet_withheld" and not result["data"]["sections"]
        async def wrong(surface,tool,args):
            if tool=="get_release_manifest":return e.manifest()
            return {"status":"ok","data":{},"snapshot_sha256":e.snapshot_hash}
        failed=await execute(e,PACKETS[0],wrong)
        checks["failed_transport_withheld"]=failed["status"]=="research_packet_withheld" and not failed["data"]["trace"]
        from mcp import ClientSession,StdioServerParameters
        from mcp.client.stdio import stdio_client
        from .orchestration import same
        import sys
        async with stdio_client(StdioServerParameters(command=sys.executable,args=["-m","ai_workflow.opportunity_mcp"])) as (read,write):
            async with ClientSession(read,write) as client:
                await client.initialize()
                result=await client.call_tool("discover_opportunity_research",{})
                checks["opportunity_discovery_parity"]=not result.isError and same(result.structuredContent or json.loads(result.content[0].text),opportunity_inventory(e))
                bad=await client.call_tool("compare_conditional_pathways",{"horizon":True,"project_shock_pct":0,"capex_shock_pct":0})
                checks["invalid_mcp_input"]=bad.isError
        d=workbench_dataset(e)
        return {"passed":sum(checks.values()),"total":len(checks),"checks":checks,"actual_packets":len(PACKETS),
               "actual_sections":sum(map(len,PACKETS)),"lead_count":len(d["leads"]),"scenario_configurations":len(d["pathways"]),
               "holdouts":len(d["holdouts"]),"runtime_sha256":identity(),"snapshot_sha256":e.snapshot_hash,"production_ready":False}
    finally:e.close()


def main():
    report=asyncio.run(asyncio.wait_for(evaluate(),120))
    print(json.dumps(report,indent=2))
    if report["passed"]!=report["total"]:raise SystemExit(1)


if __name__=="__main__":main()
