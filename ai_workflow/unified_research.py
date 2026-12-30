"""Bounded multi-surface research packet over actual local MCP stdio tools.

Explicit independent selections only. No generated cross-domain inference, no
arbitrary tool choice, persistent session, live requests or candidate-ledger access.
"""
import argparse
import asyncio
from contextlib import AsyncExitStack
import json
import sys
from .engine import EvidenceEngine, check_text
from . import analytics, models, investment_intelligence as investment, opportunity_intelligence as opportunity, targeting, monitoring, intelligence_quality as iq, acquisition
from .profile_views import profile
from .orchestration import canonical, digest, same
from .release_identity import identity

MAX_SECTIONS=6
MAX_BYTES=2*1024*1024
LIMIT="Independent explicitly selected source-linked sections; co-selection is not a relationship, suitability assessment or recommendation."

INVENTORIES={
 "canonical":("ai_workflow.mcp_server",{"search_evidence","get_indicator","get_investment_profile","get_source","run_resilience_scenario",
    "get_release_manifest","resolve_entity","find_related_events","get_company_profile","get_sector_projects","get_indicator_series",
    "compare_observations","get_county_profile","get_region_profile","get_survey_series","get_policy_evidence","get_planning_context",
    "get_forecast_benchmark","run_outlook_scenario","run_sector_allocation","run_strategic_allocation"}),
 "profile":("ai_workflow.profile_mcp",{"search_entities","get_entity_profile","get_graph_neighborhood","get_contextual_evidence","compare_profile_coverage"}),
 "investment":("ai_workflow.intelligence_mcp",{"discover_investment_research","get_corporate_financial_intelligence","get_investment_delivery","get_regional_intelligence","get_sector_intelligence"}),
 "targeting":("ai_workflow.targeting_mcp",{"discover_targeting_research","get_targeting_research_queue","get_due_diligence_plan"}),
 "monitoring":("ai_workflow.monitoring_mcp",{"discover_monitoring","get_monitoring_queue","get_monitoring_item"}),
 "acquisition":("ai_workflow.acquisition_mcp",{"get_acquisition_plan","get_acquired_candidates","get_fdi_reconciliation_candidates"}),
 "quality":("ai_workflow.quality_mcp",{"get_intelligence_coverage","get_source_review_portfolio","get_evidence_conflict_queue","explain_retrieval"}),
 "opportunity":("ai_workflow.opportunity_mcp",{"discover_opportunity_research","get_opportunity_dossier","compare_conditional_pathways","get_retrospective_holdout"}),
}
# All argument keys explicit. No arbitrary MCP invocation accepted.
ROUTES={
 "indicator":("canonical","get_indicator",lambda e,**a:e.get_indicator(**a),{"identifier","period"},{"ok"}),
 "comparison":("canonical","compare_observations",analytics.compare_observations,{"earlier_id","later_id"},{"conditional_comparison"}),
 "profile":("profile","get_entity_profile",profile,{"identifier"},{"profile_candidate"}),
 "corporate":("investment","get_corporate_financial_intelligence",investment.corporate,{"company_id"},{"corporate_candidate"}),
 "delivery":("investment","get_investment_delivery",investment.delivery,{"project_id"},{"delivery_candidate"}),
 "regional":("investment","get_regional_intelligence",investment.regional,{"geography_type","name"},{"regional_candidate"}),
 "sector":("investment","get_sector_intelligence",investment.sector,{"sector_id","measure_id"},{"survey_candidate"}),
 "opportunity":("opportunity","get_opportunity_dossier",opportunity.opportunity,{"name"},{"research_lead_only"}),
 "target_queue":("targeting","get_targeting_research_queue",targeting.queue,{"mandate","sector"},{"targeting_queue_candidate"}),
 "due_diligence":("targeting","get_due_diligence_plan",targeting.action_plan,{"name","mandate"},{"targeting_research_only"}),
 "monitor_queue":("monitoring","get_monitoring_queue",monitoring.queue,{"as_of","category"},{"monitor_queue_candidate"}),
 "monitor_item":("monitoring","get_monitoring_item",monitoring.item,{"as_of","alert_id"},{"monitor_item_candidate"}),
 "coverage_review":("quality","get_intelligence_coverage",iq.coverage,set(),{"coverage_intelligence_candidate"}),
 "source_portfolio":("quality","get_source_review_portfolio",iq.source_portfolio,set(),{"source_portfolio_candidate"}),
 "conflict_queue":("quality","get_evidence_conflict_queue",iq.conflicts,set(),{"conflict_review_candidate"}),
 "acquisition_plan":("acquisition","get_acquisition_plan",acquisition.plan,set(),{"acquisition_plan_candidate"}),
 "acquired_candidates":("acquisition","get_acquired_candidates",acquisition.candidates,{"category","geography"},{"acquisition_candidates"}),
 "fdi_reconciliation":("acquisition","get_fdi_reconciliation_candidates",acquisition.reconciliation,set(),{"reconciliation_candidates"}),
 "retrieval_explanation":("quality","explain_retrieval",iq.explain,{"query","collection"},{"retrieval_explanation_candidate"}),
 "pathways":("opportunity","compare_conditional_pathways",opportunity.pathways,{"horizon","project_shock_pct","capex_shock_pct"},{"conditional_only"}),
 "holdout":("opportunity","get_retrospective_holdout",opportunity.holdout,{"series_id"},{"retrospective_holdout_only"}),
 "outlook":("canonical","run_outlook_scenario",models.outlook_scenario,{"scenario","horizon"},{"conditional_only"}),
 "strategic":("canonical","run_strategic_allocation",models.strategic_allocation,{"scenario","horizon","growth_pct"},{"conditional_only"}),
}


def plan(engine,requests):
    if type(requests) is not list or not 1<=len(requests)<=MAX_SECTIONS or len(canonical(requests))>8192:
        raise ValueError("Select one to six explicit research sections")
    planned=[]
    seen=set()
    for r in requests:
        if type(r) is not dict or set(r)!={"route","args"} or type(r["route"]) is not str or r["route"] not in ROUTES or type(r["args"]) is not dict:
            raise ValueError("Unsupported research section")
        route,args=r["route"],dict(r["args"])
        surface,tool,fn,keys,statuses=ROUTES[route]
        if set(args)!=keys:raise ValueError("Exact argument set required")
        for key,v in args.items():
            if key not in {"horizon","project_shock_pct","capex_shock_pct","growth_pct"}:
                if check_text(v,200)!=v or any(ord(c)<32 or ord(c)==127 for c in v):raise ValueError("Invalid text argument")
        for k in ("project_shock_pct","capex_shock_pct","growth_pct"):
            if k in args:
                if type(args[k]) not in (int,float):raise ValueError("Numeric assumption required")
                args[k]=float(args[k])
        if route=="profile" and args["identifier"] not in engine.graph.nodes:raise ValueError("Exact profile ID required")
        if route=="indicator" and "observation:"+args["identifier"] not in engine.records:raise ValueError("Exact observation ID required")
        key=digest({"route":route,"args":args})
        if key in seen:raise ValueError("Duplicate section")
        seen.add(key)
        expected=fn(engine,**args)
        if expected["status"] not in statuses or expected["data"] is None:raise ValueError("Missing or unsupported evidence")
        if route=="indicator" and len(expected["data"])!=1:raise ValueError("Exact observation required")
        planned.append((route,args,surface,tool,expected))
    if sum(len(canonical(p[-1])) for p in planned)>MAX_BYTES:raise ValueError("Packet too large")
    return planned


def notice(engine,reason):
    return engine.envelope("research_packet_withheld",{"reason":reason,"sections":[],"trace":[],"claims":[],
                            "production_ready":False,"runtime_sha256":identity()},LIMIT)


async def execute(engine,requests,call):
    runtime=identity()
    try:
        steps=plan(engine,requests)
    except (ValueError,TypeError,KeyError,OverflowError):
        return notice(engine,"invalid_selection_or_missing_evidence")
    trace=[]
    async def verify(surface,tool,args,expected):
        result=await asyncio.wait_for(call(surface,tool,args),15)
        if not isinstance(result,dict) or len(canonical(result))>MAX_BYTES or not same(result,expected) or result["snapshot_sha256"]!=engine.snapshot_hash or identity()!=runtime:
            raise ValueError("MCP parity failed")
        trace.append({"surface":surface,"tool":tool,"args":args,"result_sha256":digest(result),"snapshot_parity":True})
        return result
    try:
        manifest=engine.manifest()
        await verify("canonical","get_release_manifest",{},manifest)
        sections=[]
        for route,args,surface,tool,expected in steps:
            result=await verify(surface,tool,args,expected)
            sections.append({"route":route,"args":args,"payload":result})
        await verify("canonical","get_release_manifest",{},manifest)
        if identity()!=runtime:raise ValueError("Runtime changed")
        packet=engine.envelope("research_packet_candidate",{"runtime_sha256":runtime,"sections":sections,"trace":trace,
             "claims":[],"production_ready":False,"independent_review":"pending","transport":"local MCP stdio",
             "inferred_relationships":False,"recommendation":None},LIMIT)
        verify_packet(engine,requests,packet)
        return packet
    except Exception:
        return notice(engine,"tool_transport_or_integrity_failed")


def verify_packet(engine,requests,packet):
    """Reconstruct complete packet and provenance; do not treat a digest as a signature."""
    planned=plan(engine,requests)
    runtime=identity()
    expected_sections=[{"route":r,"args":a,"payload":p} for r,a,_,_,p in planned]
    manifest=engine.manifest()
    calls=[("canonical","get_release_manifest",{},manifest)]+[(s,t,a,p) for _,a,s,t,p in planned]+[("canonical","get_release_manifest",{},manifest)]
    trace=[{"surface":s,"tool":t,"args":a,"result_sha256":digest(p),"snapshot_parity":True} for s,t,a,p in calls]
    expected=engine.envelope("research_packet_candidate",{"runtime_sha256":runtime,"sections":expected_sections,"trace":trace,
        "claims":[],"production_ready":False,"independent_review":"pending","transport":"local MCP stdio",
        "inferred_relationships":False,"recommendation":None},LIMIT)
    if not same(packet,expected):raise ValueError("Research packet does not match reconstructed evidence")
    return True


async def run(requests):
    from mcp import ClientSession,StdioServerParameters
    from mcp.client.stdio import stdio_client
    e=EvidenceEngine()
    try:
        try:steps=plan(e,requests)
        except (ValueError,TypeError,KeyError,OverflowError):return notice(e,"invalid_selection_or_missing_evidence")
        clients={}
        try:
            async with AsyncExitStack() as stack:
                for surface in sorted({"canonical",*(p[2] for p in steps)}):
                    module,expected=INVENTORIES[surface]
                    read,write=await stack.enter_async_context(stdio_client(StdioServerParameters(command=sys.executable,args=["-m",module])))
                    c=await stack.enter_async_context(ClientSession(read,write))
                    await asyncio.wait_for(c.initialize(),15)
                    if {t.name for t in (await c.list_tools()).tools}!=expected:raise ValueError("Unexpected MCP inventory")
                    clients[surface]=c
                async def call(surface,tool,args):
                    r=await clients[surface].call_tool(tool,args)
                    if r.isError:return None
                    return r.structuredContent or json.loads(r.content[0].text)
                return await execute(e,requests,call)
        except Exception:return notice(e,"tool_transport_or_integrity_failed")
    finally:e.close()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("requests",help="JSON array of explicit route/args objects")
    raw=parser.parse_args().requests
    if len(raw)>8192:parser.error("Request too long")
    print(json.dumps(asyncio.run(asyncio.wait_for(run(json.loads(raw)),120)),indent=2,allow_nan=False))


if __name__=="__main__":main()
