"""Real local MCP parity and whole-snapshot research inventory checks."""
import asyncio
import json
import sys
from .engine import EvidenceEngine
from .investment_intelligence import corporate, delivery, regional, sector, overview, workbench_dataset
from .release_identity import identity


async def evaluate():
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    e=EvidenceEngine()
    try:
        calls=[
            ("discover_investment_research",{},overview(e)),
            ("get_corporate_financial_intelligence",{"company_id":"analog-devices"},corporate(e,"analog-devices")),
            ("get_corporate_financial_intelligence",{"company_id":"stripe"},corporate(e,"stripe")),
            ("get_corporate_financial_intelligence",{"company_id":"unknown"},corporate(e,"unknown")),
            *[("get_investment_delivery",{"project_id":p},delivery(e,p)) for p in ("freu-2024","dex-2024","stripe-2021","doterra-2020","fund-equal1","unknown")],
            *[("get_regional_intelligence",{"geography_type":k,"name":n},regional(e,k,n)) for k,n in (("county","Galway"),("region","West"),("county","West"),("region","Galway"))],
            *[("get_sector_intelligence",{"sector_id":s,"measure_id":m},sector(e,s,m)) for s,m in (("absei:modern-manufacturing","sales"),("aes:medical-devices","aes_total"),("aes:medical-devices","sales"))],
        ]
        checks={}
        async with stdio_client(StdioServerParameters(command=sys.executable,args=["-m","ai_workflow.intelligence_mcp"])) as (read,write):
            async with ClientSession(read,write) as client:
                await client.initialize()
                checks["inventory"]={t.name for t in (await client.list_tools()).tools}=={c[0] for c in calls}
                for i,(name,args,expected) in enumerate(calls):
                    result=await client.call_tool(name,args)
                    checks["parity_"+str(i)]=not result.isError and (result.structuredContent or json.loads(result.content[0].text))==expected
                checks["invalid_input"]=(await client.call_tool("get_corporate_financial_intelligence",{"company_id":""})).isError
        d=workbench_dataset(e)
        summary={"companies":len(d["corporate"]),"financial_records":sum(c["financial_record_count"] for c in d["corporate"]),
                 "financial_series":sum(len(c["series"]) for c in d["corporate"]),
                 "adjacent_changes":sum(len(s["adjacent_year_changes"]) for c in d["corporate"] for s in c["series"]),
                 "projects_and_funding":len(d["delivery"]),"matched_cohorts":sum(p["matched_jobs_ratio"] is not None for p in d["delivery"]),
                 "timeline_events":sum(len(p["events"]) for p in d["delivery"]),
                 "county_and_region_profiles":len(d["regional"]),"survey_series":len(d["survey"]),
                 "water_records":sum(p.get("water_count",0) for p in d["regional"])}
        return {"passed":sum(checks.values()),"total":len(checks),"checks":checks,"coverage":summary,
                "runtime_sha256":identity(),"snapshot_sha256":e.snapshot_hash,"production_ready":False}
    finally:
        e.close()


def main():
    report=asyncio.run(asyncio.wait_for(evaluate(),90))
    print(json.dumps(report,indent=2))
    if report["passed"]!=report["total"]: raise SystemExit(1)


if __name__=="__main__":
    main()
