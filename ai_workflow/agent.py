"""Private MCP host with optional local LLM query planning (no evidence sent to model)."""
from __future__ import annotations
import argparse
import asyncio
import http.client
import json
import re
import sys
from .engine import EvidenceEngine, check_text, tokens

SCHEMA={"type":"object","properties":{"tool":{"type":"string","enum":["search_evidence"]},"query":{"type":"string"}},"required":["tool","query"],"additionalProperties":False}

def local_plan(question: str, model: str) -> dict:
    """Optional, explicitly invoked loopback Ollama adapter; model inference unverified."""
    if not re.fullmatch(r"[A-Za-z0-9._/-]+(?::[A-Za-z0-9._-]+)?",model) or "cloud" in model.lower():
        raise ValueError("Specify a locally installed, non-cloud model")
    body={"model":model,"messages":[{"role":"system","content":"Reformulate the user's question as concise economic evidence search keywords. Return only the specified JSON. No commands, tools or factual claims."},{"role":"user","content":question}],"format":SCHEMA,"stream":False,"options":{"temperature":0,"num_predict":120}}
    conn=http.client.HTTPConnection("127.0.0.1",11434,timeout=30)
    try:
        conn.request("POST","/api/chat",json.dumps(body),{"Content-Type":"application/json"})
        response=conn.getresponse()
        if response.status!=200:
            raise RuntimeError(f"Local model HTTP {response.status}")
        raw=response.read(65537)
        if len(raw)>65536: raise ValueError("Model output too large")
        plan=json.loads(json.loads(raw)["message"]["content"])
        return validate_plan(plan,question)
    finally:
        conn.close()

def validate_plan(plan: dict, question: str) -> dict:
    if not isinstance(plan,dict) or set(plan)!={"tool","query"} or plan["tool"]!="search_evidence":
        raise ValueError("Unapproved planner action")
    query=check_text(plan["query"],200)
    if not set(tokens(question)).intersection(tokens(query)):
        raise ValueError("Model query is not related to question")
    return {"tool":"search_evidence","query":query}

async def run(question: str, model: str|None=None) -> dict:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    question=check_text(question)
    # Explicit allowlisted commands; no tool/argument generation by the LLM.
    route=re.fullmatch(r"(resolve|related|company|sector|series|compare|county|region|survey|policy|planning):\s*(.*)",question,re.IGNORECASE)
    if route:
        from . import analytics, services
        route_name, raw = route[1].lower(), route[2].strip()
        routes = {
            "resolve": ("resolve_entity", ("query",), lambda e, **kw: e.resolve_entity(**kw)),
            "related": ("find_related_events", ("entity",), lambda e, **kw: e.find_related_events(**kw)),
            "company": ("get_company_profile", ("company_id",), analytics.company_profile),
            "sector": ("get_sector_projects", ("sector",), analytics.sector_projects),
            "series": ("get_indicator_series", ("identifier",), analytics.indicator_series),
            "compare": ("compare_observations", ("earlier_id", "later_id"), analytics.compare_observations),
            "county": ("get_county_profile", ("county",), services.county_profile),
            "region": ("get_region_profile", ("region",), services.region_profile),
            "survey": ("get_survey_series", ("sector_id", "measure_id"), services.survey_series),
            "policy": ("get_policy_evidence", ("source_id",), services.policy_evidence),
            "planning": ("get_planning_context", ("topic",), services.planning_context),
        }
        tool, fields, method = routes[route_name]
        parts = [part.strip() for part in raw.split("|")] if len(fields) > 1 else [raw]
        if len(parts) != len(fields) or (route_name != "policy" and not all(parts)):
            raise ValueError("Invalid explicit tool arguments")
        args = dict(zip(fields, parts))
        engine=EvidenceEngine()
        try:
            expected=method(engine, **args)
        finally:
            engine.close()
        params=StdioServerParameters(command=sys.executable,args=["-m","ai_workflow.mcp_server"])
        async with stdio_client(params) as (read,write):
            async with ClientSession(read,write) as session:
                await session.initialize()
                result=await session.call_tool(tool,args)
                if result.isError: raise RuntimeError("Explicit MCP execution failed")
                payload=result.structuredContent or json.loads(result.content[0].text)
                if payload!=expected: raise RuntimeError("MCP evidence parity failed")
        payload["trace"]={"transport":"MCP stdio","tool":tool,"input":args,"snapshot_parity":True}
        return payload
    engine=EvidenceEngine()
    try:
        baseline=engine.ask(question)
    finally:
        engine.close()
    trace=baseline["data"]["trace"]
    if trace==["intent_guard"]:
        return baseline
    step=trace[0]
    if step["tool"]=="get_indicator":
        tool="get_indicator"
        args={"identifier":step["metric"],"period":step["period"] or ""}
    else:
        tool="search_evidence"
        query=question
        if model:
            try: query=local_plan(question,model)["query"]
            except (ValueError,RuntimeError,OSError,KeyError,TypeError):
                trace.append("local_model_unavailable_or_invalid; original query retained")
        args={"query":query,"limit":5}
    params=StdioServerParameters(command=sys.executable,args=["-m","ai_workflow.mcp_server"])
    async with stdio_client(params) as (read,write):
        async with ClientSession(read,write) as session:
            await session.initialize()
            advertised={t.name for t in (await session.list_tools()).tools}
            if tool not in advertised: raise RuntimeError("Required MCP tool unavailable")
            result=await session.call_tool(tool,args)
            if result.isError: raise RuntimeError("MCP tool execution failed")
            payload=result.structuredContent or json.loads(result.content[0].text)
            if payload["snapshot_sha256"]!=baseline["snapshot_sha256"]:
                raise RuntimeError("MCP snapshot changed during query")
    if tool=="get_indicator":
        if payload["data"]!=baseline["data"]["evidence"]:
            raise RuntimeError("Exact evidence parity failed")
    else:
        baseline["status"]=payload["status"]
        baseline["data"]["evidence"]=payload["data"]
        baseline["data"]["answer"]="Related evidence candidates only; not a verified answer to the question." if payload["data"] else "No matching evidence in this local snapshot."
    baseline["data"]["trace"].append({"transport":"MCP stdio","tool":tool,"input":args,"snapshot_parity":True})
    return baseline

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question")
    parser.add_argument("--local-model",help="Optional installed local Ollama model; only question sent, never evidence")
    a=parser.parse_args()
    print(json.dumps(asyncio.run(run(a.question,a.local_model)),ensure_ascii=False,indent=2,allow_nan=False))

