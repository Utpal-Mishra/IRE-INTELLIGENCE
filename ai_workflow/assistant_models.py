"""Private conditional analytical routes; source metadata is never inferred."""
from __future__ import annotations

import asyncio
import math
from . import models
from .engine import valid_url
from .release_identity import identity
from .orchestration import (
    Plan, Step, MAX_CALLS, CALL_TIMEOUT, VerificationError, canonical, same,
    digest, empty_result, checked_record,
)

ROUTES = {
    "historical_benchmark": ("get_forecast_benchmark", models.forecast_benchmark, {"series_id"}),
    "outlook_scenario": ("run_outlook_scenario", models.outlook_scenario, {"scenario","horizon"}),
    "sector_allocation": ("run_sector_allocation", models.sector_allocation, {"scenario","horizon","growth_pct"}),
    "strategic_allocation": ("run_strategic_allocation", models.strategic_allocation, {"scenario","horizon","growth_pct"}),
}


def model_plan(route, args):
    if route not in ROUTES:
        raise ValueError("Unapproved analytical route")
    tool,_,keys=ROUTES[route]
    if set(args)!=keys:
        raise ValueError("Analytical inputs must be explicit and exact")
    if route=="historical_benchmark":
        if args["series_id"] not in ("housing_completions","ida_projects"):
            raise ValueError("Unsupported benchmark series")
    else:
        if args["scenario"] not in ("base","downside","upside"):
            raise ValueError("Invalid scenario")
        if type(args["horizon"]) is not int or args["horizon"] not in models.HORIZONS:
            raise ValueError("Invalid horizon")
        if "growth_pct" in args:
            value=args["growth_pct"]
            if type(value) not in (int,float) or not math.isfinite(value) or not 0<=value<=200:
                raise ValueError("Invalid growth target")
            args={**args,"growth_pct":float(value)}
    return Plan(route,(Step(tool,dict(args)),))


def validate_model_plan(plan):
    if len(plan.steps)!=1:
        raise VerificationError("Invalid model plan size")
    expected=model_plan(plan.route,plan.steps[0].args)
    if plan.steps[0].tool!=expected.steps[0].tool or not same(plan.steps[0].args,expected.steps[0].args):
        raise VerificationError("Unapproved model plan")


def references(engine,route,data):
    refs={}
    def add(url,role,period=None):
        if not valid_url(url):
            raise VerificationError("Invalid recorded model reference")
        item=refs.setdefault(url,{"url":url,"roles":[],"periods":[]})
        if role not in item["roles"]:
            item["roles"].append(role)
        if period is not None and str(period) not in item["periods"]:
            item["periods"].append(str(period))
    if route=="historical_benchmark":
        for row in data["observations"]:
            if "evidence" in row:
                record=checked_record(engine,row["evidence"])
                for source in record["sources"]:
                    add(source["url"],"historical_input",row["year"])
            else:
                add(row["source"],"historical_input",row["year"])
    else:
        for row in data["historical_anchors"]:
            add(row["source"],"historical_context_not_calibrated_input",row["period"])
        if "official_targets" in data:
            add(data["official_targets"]["source"],"policy_context_not_model_target",data["official_targets"]["period"])
        if "evidence_context" in data:
            for field in ("absei_source","aes_source"):
                add(data["evidence_context"][field],"survey_context_not_validated_coefficients")
    if not refs:
        raise VerificationError("No recorded model references")
    return list(refs.values())


def summary(route, args, data):
    """Select exact, typed model outputs, with explicit limitations."""
    if route=="historical_benchmark":
        evaluation=data["evaluation"]
        if data["validated_forecast"] is not None:
            raise VerificationError("Unexpected validated forecast")
        return {"series_id":args["series_id"],"selected_model":evaluation["selected"],
                "mechanical_benchmark_year":evaluation["benchmarkYear"],
                "mechanical_benchmark":evaluation["benchmark"],
                "unit":"dwellings" if args["series_id"]=="housing_completions" else "IDA secured project count",
                "notes":evaluation["notes"],"validated_forecast":None}
    if route=="outlook_scenario":
        if data["validated_forecast"] is not None:
            raise VerificationError("Unexpected validated forecast")
        return {"scenario":data["scenario"],"horizon":args["horizon"],
                "illustrative_project_count":data["projects"],
                "illustrative_client_capex_eur_bn":data["capex_eur_bn"],
                "constant_price_year":data["price_base_year"],"assumptions":data["assumptions"],
                "validated_forecast":None}
    r=data["result"]
    if any(data[k] is not None for k in ("policy_recommendation","expected_outcomes","validated_weights")):
        raise VerificationError("Unexpected policy/outcome claim")
    out={"scenario":args["scenario"],"horizon":args["horizon"],"growth_target_pct":args["growth_pct"],
         "measure":r["measure"],"conditional_target":r["target"],"policy_recommendation":None}
    for path in ("focused","diversified") if route=="sector_allocation" else ("normal","robust","fixed"):
        out[path]={"conditional_allocation":r[path]["delivered"],"unallocated_gap":r[path]["gap"]}
    return out


async def execute_model(engine,plan,call,*,transport="MCP stdio"):
    trace=[]
    runtime_hash=identity()
    async def verified(tool,args,expected):
        if len(trace)>=MAX_CALLS:
            raise VerificationError("Tool budget exceeded")
        result=await asyncio.wait_for(call(tool,args),timeout=CALL_TIMEOUT)
        if (not isinstance(result,dict) or len(canonical(result))>1024*1024
            or not same(result,expected) or result.get("snapshot_sha256")!=engine.snapshot_hash):
            raise VerificationError("Model tool parity failed")
        trace.append({"tool":tool,"status":result["status"],"result_sha256":digest(result),
                      "snapshot_parity":True,"transport":transport})
        return result
    try:
        validate_model_plan(plan)
        start=await verified("get_release_manifest",{},engine.manifest())
        if start["data"]["runtime_sha256"]!=runtime_hash or start["data"]["public_release"] is not False:
            raise VerificationError("Runtime identity changed")
        step=plan.steps[0]
        _,method,_=ROUTES[plan.route]
        payload=await verified(step.tool,step.args,method(engine,**step.args))
        status="historical_benchmark_only" if plan.route=="historical_benchmark" else "conditional_only"
        if payload["status"]!=status:
            return empty_result(engine,runtime_hash,plan.route,trace,"abstained","missing_observation")
        data=payload["data"]
        refs=references(engine,plan.route,data)
        for ref in refs:
            # One exact canonical source alias per URL where indexed. Unknown
            # metadata must never be invented; URL parity alone is not rights approval.
            sids=sorted(sid for sid,source in engine.sources.items() if source["url"]==ref["url"])
            ref.update(source_id=None,source_metadata=None,
                       metadata_status="snapshot_reference_only_unindexed",live_source_checked=False)
            if sids:
                sid=sids[0]
                actual=await verified("get_source",{"source_id":sid},engine.get_source(sid))
                if actual["status"]!="ok" or actual["data"]["url"]!=ref["url"]:
                    raise VerificationError("Model source metadata mismatch")
                ref.update(source_id=sid,source_metadata=actual["data"],metadata_status="canonical_metadata_verified")
        end=await verified("get_release_manifest",{},engine.manifest())
        if not same(start,end) or identity()!=runtime_hash:
            raise VerificationError("Runtime changed during execution")
        selected=summary(plan.route,step.args,data)
        response=engine.envelope(status,{"runtime_sha256":runtime_hash,"route":plan.route,
            "reason":None,"claims":[],"citations":[],"candidates":[],"trace":trace,"tool_calls":len(trace),
            "analytical_summary":selected,"model_data":data,"model_references":refs,
            "distinct_source_urls":len(refs),"answer":payload["caveat"],
            "production_ready":False,"independent_review":"pending"})
        from .answer_assurance import verify_model
        response["data"]["assurance"]=verify_model(engine,plan,response)
        return response
    except Exception:
        return empty_result(engine,runtime_hash,plan.route,trace,"verification_failed","verification_failed")
