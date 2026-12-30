"""Private, bounded evidence-to-answer orchestration over the existing MCP tools.

No external LLM, URL fetching, shell, writes, inferred economic claims, or automatic
release approval. The deterministic planner is deliberately narrow; unrecognised
questions are retrieval candidates only. Each tool result is compared to the
same verified local snapshot before it is allowed to contribute to the answer.
"""
from __future__ import annotations

import argparse
import asyncio
from dataclasses import dataclass
import hashlib
import json
import math
import os
import re
import sys
from typing import Any

from . import analytics
from .engine import EvidenceEngine, check_text, valid_url
from .release_identity import identity

ORCHESTRATION_VERSION = "bounded-evidence-1"
MAX_CALLS = 16
MAX_BRIEF_ITEMS = 3
MAX_CANDIDATES = 5
CALL_TIMEOUT = 5
WORKFLOW_TIMEOUT = 45
PERIOD = r"(?:SILC [0-9]{4}|[0-9]{4}(?: Q[1-4]| Q1–Q3)?)"
GUARD = re.compile(r"\b(?:forecast|predict|prediction|cause|caused|causal|why|prove|guarantee|recommend|will|realised|realized|realise|realize|delivered|created)\b", re.I)


@dataclass(frozen=True)
class Step:
    tool: str
    args: dict


@dataclass(frozen=True)
class Plan:
    route: str
    steps: tuple[Step, ...] = ()
    reason: str = ""


class VerificationError(Exception):
    """No unverified answer may leave the workflow."""


def canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def same(left, right) -> bool:
    # Unlike Python equality, JSON distinguishes booleans from numeric fields.
    return canonical(left) == canonical(right)


def digest(value: Any) -> str:
    return hashlib.sha256(canonical(value)).hexdigest()


def indicator_step(value: str) -> Step:
    parts = [p.strip() for p in value.split("|")]
    if len(parts) not in (1, 2):
        raise ValueError("Invalid indicator request")
    identifier = check_text(parts[0], 160)
    period = parts[1] if len(parts) == 2 else ""
    if len(parts) == 2 and not re.fullmatch(PERIOD, period, re.I):
        raise ValueError("Specify an exact annual, quarterly, YTD or SILC period")
    if period.lower().startswith("silc "):
        period = "SILC " + period[5:]
    else:
        period = period.upper()
    return Step("get_indicator", {"identifier": identifier, "period": period})


def plan_question(engine: EvidenceEngine, question: str) -> Plan:
    """Only deterministic rules produce tool arguments; no executable input."""
    try:
        q = check_text(question)
        if any(ord(c) < 32 or ord(c) == 127 for c in question):
            raise ValueError("Control characters")
        # A guard applies to free-form natural language, not an operator's
        # exact structured lookup of a published metric (e.g. expected jobs).
        lead = re.match(r"^(indicator|compare|brief|search):\s*(.*)$", q, re.I)
        if lead:
            mode, rest = lead[1].lower(), lead[2]
            if mode == "indicator":
                return Plan("exact_indicator", (indicator_step(rest),))
            if mode == "compare":
                parts = [check_text(p.strip(), 160) for p in rest.split("|")]
                if len(parts) != 2 or parts[0] == parts[1]:
                    raise ValueError("Specify two distinct observation IDs")
                return Plan("comparison", (Step("compare_observations",
                            {"earlier_id": parts[0], "later_id": parts[1]}),))
            if mode == "brief":
                parts = rest.split(";")
                if not 2 <= len(parts) <= MAX_BRIEF_ITEMS:
                    raise ValueError("Specify two or three exact observations")
                steps = tuple(indicator_step(p) for p in parts)
                if len({canonical(s.args) for s in steps}) != len(steps):
                    raise ValueError("Duplicate observation requests")
                return Plan("multi_source_brief", steps)
            return Plan("retrieval", (Step("search_evidence", {"query": check_text(rest),
                        "limit": MAX_CANDIDATES, "mode": "hybrid"}),))
        if GUARD.search(q):
            return Plan("abstain", reason="unsupported_interpretation")
        match = re.fullmatch(rf"(?:what (?:was|is)|show|give me) (.+?) in ({PERIOD})\??", q, re.I)
        if match:
            return Plan("exact_indicator", (indicator_step(match[1]+" | "+match[2]),))
        match = re.fullmatch(rf"compare (.+?) (?:between|from) ({PERIOD}) (?:and|to) ({PERIOD})\??", q, re.I)
        if match:
            requests = [indicator_step(match[1]+" | "+match[i]) for i in (2,3)]
            # Resolve only exact single observations. The comparison tool still
            # enforces the explicit same-vintage allowlist and chronology.
            rows = [engine.get_indicator(**s.args)["data"] for s in requests]
            if any(len(r) != 1 for r in rows):
                return Plan("abstain", reason="ambiguous_or_missing_comparison")
            a,b = (r[0]["data"]["id"] for r in rows)
            return Plan("comparison", (Step("compare_observations",
                        {"earlier_id": a,"later_id": b}),))
        return Plan("retrieval", (Step("search_evidence", {"query": q,
                    "limit": MAX_CANDIDATES, "mode": "hybrid"}),))
    except ValueError:
        return Plan("abstain", reason="invalid_request")


def expected_result(engine, tool, args):
    methods = {
        "get_release_manifest": engine.manifest,
        "get_indicator": engine.get_indicator,
        "compare_observations": lambda **kw: analytics.compare_observations(engine, **kw),
        "search_evidence": engine.search,
        "get_source": engine.get_source,
    }
    if tool not in methods:
        raise VerificationError("Tool not allowed")
    return methods[tool](**args)


def empty_result(engine, runtime_hash, route, trace, status, reason):
    from .answer_assurance import no_claims_assurance
    return engine.envelope(status, {
        "assurance":no_claims_assurance(), "orchestration_version": ORCHESTRATION_VERSION, "runtime_sha256": runtime_hash,
        "route": route, "reason": reason, "claims": [], "citations": [],
        "candidates": [], "trace": list(trace), "tool_calls": len(trace),
        "answer": {
            "invalid_request": "Specify a valid exact observation, comparison or two-to-three-item brief.",
            "unsupported_interpretation": "This workflow cannot establish causation, forecasts or recommendations.",
            "ambiguous_or_missing_comparison": "Specify exact observation IDs and reporting periods.",
            "ambiguous_observation": "Several observations match. Specify an exact observation ID and period.",
            "missing_observation": "No observation matched the exact request.",
            "unavailable_value": "The selected source does not contain a usable numeric value.",
            "duplicate_observation": "The brief must contain distinct observations.",
            "incompatible_comparison": "The observations are not an approved candidate pair.",
            "no_candidates": "No matching evidence in this local snapshot.",
            "verification_failed": "The workflow could not verify the complete response. No claims were released.",
        }[reason],
        "production_ready": False, "independent_review": "pending",
    })


def checked_record(engine, record):
    if not isinstance(record, dict):
        raise VerificationError("Invalid evidence row")
    eid = record.get("evidence_id")
    if not isinstance(eid, str) or eid not in engine.records or not same(record, engine.records[eid]):
        raise VerificationError("Unknown or altered evidence row")
    sources = record.get("sources")
    if not sources or not isinstance(sources, list):
        raise VerificationError("Evidence lacks sources")
    for source in sources:
        sid = source.get("source_id")
        if not sid or sid not in engine.sources or not same(source, engine.sources[sid]) or not valid_url(source.get("url")):
            raise VerificationError("Invalid evidence source link")
    if record["collection"] == "observations":
        data = record["data"]
        if not any(s["source_id"] == "core:"+data["source_id"] and s["url"] == data["source_url"] for s in sources):
            raise VerificationError("Observation lineage mismatch")
    return record


def observation_claim(record):
    d = record["data"]
    if record["collection"] != "observations" or type(d["value"]) not in (int,float) or not math.isfinite(d["value"]):
        return None
    return {"kind":"observation", "metric":d["metric"], "value":d["value"], "unit":d["unit"],
            "period":d["period"], "observation_status":d["status"], "caveat":d["caveat"],
            "evidence_ids":[record["evidence_id"]], "source_ids":[s["source_id"] for s in record["sources"]]}


def comparison_claim(payload, records):
    a,b = [r["data"] for r in records]
    d = payload["data"]
    if (len(records)!=2 or any(observation_claim(r) is None for r in records)
        or type(d["absolute_change"]) not in (int,float)
        or d["absolute_change"] != round(b["value"]-a["value"],10)
        or d["unit"] != ("percentage points" if a["unit"]=="%" else a["unit"])
        or d["independent_review"] != "pending"):
        raise VerificationError("Comparison calculation mismatch")
    return {"kind":"conditional_comparison","metric":a["metric"],"value":d["absolute_change"],
            "unit":d["unit"],"period":a["period"]+" to "+b["period"],
            "observation_status":"conditional comparison; independent review pending",
            "caveat":payload["caveat"],"evidence_ids":[r["evidence_id"] for r in records],
            "source_ids":list(dict.fromkeys(s["source_id"] for r in records for s in r["sources"]))}


def render_claim(claim):
    refs = ", ".join(claim["evidence_ids"])
    return (f'{claim["metric"]}: {claim["value"]} {claim["unit"]} '
            f'({claim["period"]}; {claim["observation_status"]}). '
            f'{claim["caveat"]} [{refs}]')


def validate_execution_plan(plan):
    routes = {
        "exact_indicator": ("get_indicator",1,1,{"identifier","period"}),
        "multi_source_brief": ("get_indicator",2,MAX_BRIEF_ITEMS,{"identifier","period"}),
        "comparison": ("compare_observations",1,1,{"earlier_id","later_id"}),
        "retrieval": ("search_evidence",1,1,{"query","limit","mode"}),
    }
    if plan.route not in routes:
        raise VerificationError("Unknown route")
    tool,minimum,maximum,keys = routes[plan.route]
    if not minimum<=len(plan.steps)<=maximum:
        raise VerificationError("Invalid plan size")
    for step in plan.steps:
        if step.tool!=tool or set(step.args)!=keys:
            raise VerificationError("Invalid planned arguments")
        if tool=="search_evidence":
            check_text(step.args["query"])
            if type(step.args["limit"]) is not int or step.args["limit"]!=MAX_CANDIDATES or step.args["mode"]!="hybrid":
                raise VerificationError("Search bounds exceeded")
        elif tool=="get_indicator":
            value=step.args["identifier"]+(" | "+step.args["period"] if step.args["period"] else "")
            if not same(indicator_step(value).args,step.args):
                raise VerificationError("Invalid indicator fields")
        else:
            for field in ("earlier_id","later_id"):
                check_text(step.args[field],160)


async def execute(engine, plan: Plan, call, *, transport="MCP stdio"):
    """Run a bounded plan against an injected call interface; real MCP in run()."""
    trace = []
    runtime_hash = identity()
    if plan.route == "abstain":
        return empty_result(engine,runtime_hash,plan.route,trace,"abstained",plan.reason)

    async def verified(tool, args):
        if len(trace)>=MAX_CALLS:
            raise VerificationError("Tool budget exceeded")
        expected = expected_result(engine,tool,args)
        result = await asyncio.wait_for(call(tool,args), timeout=CALL_TIMEOUT)
        if not isinstance(result,dict) or len(canonical(result))>1024*1024 or not same(result,expected) or result.get("snapshot_sha256")!=engine.snapshot_hash:
            raise VerificationError("Tool result parity failed")
        trace.append({"tool":tool,"status":result["status"],"result_sha256":digest(result),
                      "snapshot_parity":True,"transport":transport})
        return result

    try:
        validate_execution_plan(plan)
        start = await verified("get_release_manifest",{})
        if start["data"]["runtime_sha256"]!=runtime_hash or start["data"]["public_release"] is not False:
            raise VerificationError("Runtime identity changed")
        claims, records, candidates = [], [], []
        reason = None
        for step in plan.steps:
            payload = await verified(step.tool,step.args)
            if step.tool=="get_indicator":
                rows = payload["data"]
                if len(rows)!=1:
                    reason = "ambiguous_observation" if rows else "missing_observation"
                    break
                record = checked_record(engine,rows[0])
                claim = observation_claim(record)
                if claim is None:
                    reason = "unavailable_value"
                    break
                if any(record["evidence_id"]==r["evidence_id"] for r in records):
                    reason = "duplicate_observation"
                    break
                records.append(record)
                claims.append(claim)
            elif step.tool=="compare_observations":
                if payload["status"]!="conditional_comparison":
                    reason = "incompatible_comparison"
                    break
                records = [checked_record(engine,r) for r in payload["data"]["observations"]]
                claims = [observation_claim(r) for r in records]+[comparison_claim(payload,records)]
            elif step.tool=="search_evidence":
                records = [checked_record(engine,r) for r in payload["data"]]
                if not records:
                    reason = "no_candidates"
                    break
                candidates = [{"evidence_id":r["evidence_id"],"title":r["title"],
                               "collection":r["collection"],"source_ids":[s["source_id"] for s in r["sources"]]}
                              for r in records]
            else:
                raise VerificationError("Unexpected planned tool")
        # No partial claims on an incomplete brief or comparison.
        if reason:
            return empty_result(engine,runtime_hash,plan.route,trace,"abstained",reason)
        citations = []
        source_ids = sorted({s["source_id"] for r in records for s in r["sources"]})
        for sid in source_ids:
            source = await verified("get_source",{"source_id":sid})
            if source["status"]!="ok" or not same(source["data"],engine.sources[sid]):
                raise VerificationError("Citation verification failed")
            citations.append({**source["data"],
                "evidence_ids":[r["evidence_id"] for r in records if any(s["source_id"]==sid for s in r["sources"])]})
        end = await verified("get_release_manifest",{})
        if not same(start,end) or identity()!=runtime_hash:
            raise VerificationError("Runtime changed during execution")
        # Render only canonical typed claims, never user/model-authored prose.
        status = "retrieved_candidates" if candidates else "conditional_comparison" if plan.route=="comparison" else "grounded"
        response=engine.envelope(status,{"orchestration_version":ORCHESTRATION_VERSION,
            "runtime_sha256":runtime_hash,"route":plan.route,"reason":None,
            "claims":claims,"citations":citations,"candidates":candidates,"trace":trace,
            "tool_calls":len(trace),"distinct_source_urls":len({c["url"] for c in citations}),
            "answer":"Related evidence candidates only; not a verified answer." if candidates else "\n".join(render_claim(c) for c in claims),
            "production_ready":False,"independent_review":"pending"})
        from .answer_assurance import verify_answer
        response["data"]["assurance"]=verify_answer(engine,plan,response)
        return response
    except Exception:
        # Never echo exception content, arbitrary tool text, or partial claims.
        return empty_result(engine,runtime_hash,plan.route,trace,"verification_failed","verification_failed")


async def _session(engine,plan,params,errlog,stdio_client,ClientSession,executor=execute):
    async with stdio_client(params,errlog=errlog) as (read,write):
        async with ClientSession(read,write) as session:
            await session.initialize()
            tools = {t.name for t in (await session.list_tools()).tools}
            required = {s.tool for s in plan.steps}|{"get_release_manifest","get_source"}
            if not required.issubset(tools):
                raise VerificationError("Required tools missing")
            async def call(tool,args):
                result=await session.call_tool(tool,args)
                if result.isError:
                    raise VerificationError("MCP error")
                if result.structuredContent is not None:
                    return result.structuredContent
                # Some MCP SDK versions deliver a single JSON text
                # block instead of structuredContent. No other
                # protocol content is interpreted as evidence.
                if len(result.content)!=1 or result.content[0].type!="text":
                    raise VerificationError("Unexpected MCP content")
                raw=result.content[0].text
                if not isinstance(raw,str) or len(raw)>1024*1024:
                    raise VerificationError("MCP result too large")
                def unique(pairs):
                    result={}
                    for key,value in pairs:
                        if key in result:
                            raise VerificationError("Duplicate JSON key")
                        result[key]=value
                    return result
                return json.loads(raw,object_pairs_hook=unique)
            return await executor(engine,plan,call)

async def run_plan(engine,plan,executor=execute):
    """Run a prevalidated internal plan over the same bounded stdio transport."""
    if plan.route=="abstain":
        return empty_result(engine,identity(),plan.route,[],"abstained",plan.reason)
    try:
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
        async with asyncio.timeout(WORKFLOW_TIMEOUT):
            params = StdioServerParameters(command=sys.executable,args=["-m","ai_workflow.mcp_server"])
            with open(os.devnull,"w") as errlog:
                return await _session(engine,plan,params,errlog,stdio_client,ClientSession,executor)
    except Exception:
        return empty_result(engine,identity(),plan.route,[],"verification_failed","verification_failed")


async def run(question: str):
    engine = EvidenceEngine()
    try:
        return await run_plan(engine,plan_question(engine,question))
    finally:
        engine.close()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question")
    args=parser.parse_args()
    response=asyncio.run(run(args.question))
    print(json.dumps(response,ensure_ascii=False,indent=2,allow_nan=False))
    if response["status"]=="verification_failed":
        raise SystemExit(1)


if __name__=="__main__":
    main()
