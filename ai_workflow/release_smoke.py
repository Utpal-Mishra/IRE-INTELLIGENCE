"""Authenticated local-only release smoke and real process rollback drill."""
from __future__ import annotations
import argparse
import asyncio
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import tempfile
from .release_ops import package,install,activate,rollback,verify_installed
from .private_http import read_token

TOOLS={"search_evidence","get_indicator","get_investment_profile","get_source",
       "run_resilience_scenario","get_release_manifest","resolve_entity","find_related_events",
       "get_company_profile","get_sector_projects","get_indicator_series","compare_observations",
       "get_county_profile","get_region_profile","get_survey_series","get_policy_evidence",
       "get_planning_context","get_forecast_benchmark","run_outlook_scenario","run_sector_allocation",
       "run_strategic_allocation"}

def require(condition,message):
    if not condition:raise RuntimeError(message)

async def smoke(port,token,expected,legacy=False):
    import httpx
    from mcp import ClientSession
    from mcp.client.streamable_http import streamable_http_client
    read_token(token)
    if type(port) is not int or not 1024<=port<=65535:raise ValueError("Invalid local port")
    url=f"http://127.0.0.1:{port}/mcp"
    headers={"Authorization":"Bearer "+token}
    async with httpx.AsyncClient(trust_env=False,timeout=10) as c:
        unauthorized=await c.post(url)
        require(unauthorized.status_code==401,"Unauthenticated request not rejected")
        require(unauthorized.headers.get("cache-control")=="no-store","Missing no-store")
        require((await c.post(url,headers={**headers,"Origin":"https://invalid.example"})).status_code==403,"Origin not rejected")
        require((await c.post(url,headers=headers,content=b"X"*16385)).status_code==413,"Body limit not enforced")
    async with httpx.AsyncClient(headers=headers,trust_env=False,timeout=10) as c:
        async with streamable_http_client(url,http_client=c,terminate_on_close=False) as (read,write,_):
            async with ClientSession(read,write) as session:
                await session.initialize()
                found={t.name for t in (await session.list_tools()).tools}
                require(found==TOOLS,"Unexpected MCP tool inventory")
                async def call(tool,args):
                    result=await session.call_tool(tool,args)
                    require(not result.isError,"MCP tool failure: "+tool)
                    return result.structuredContent or json.loads(result.content[0].text)
                manifest=await call("get_release_manifest",{})
                require(manifest["snapshot_sha256"]==expected["snapshot_sha256"],"Live snapshot mismatch")
                if not legacy:
                    require(manifest["data"]["runtime_sha256"]==expected["runtime_sha256"],"Live runtime mismatch")
                result=await call("search_evidence",{"query":"clean energy fraction","collection":"observations","mode":"hybrid"})
                require(result["data"][0]["evidence_id"]=="observation:renewables","Retrieval contract mismatch")
                result=await call("compare_observations",{"earlier_id":"dw2024","later_id":"dw2025"})
                require(result["data"]["absolute_change"]==6110,"Comparison contract mismatch")
                result=await call("get_forecast_benchmark",{"series_id":"ida_projects"})
                require(result["status"]=="historical_benchmark_only","Benchmark contract mismatch")
                require(manifest["data"]["public_release"] is False,"Unexpected release promotion")
    return {"status":"passed","snapshot_sha256":manifest["snapshot_sha256"],
            "runtime_sha256":manifest["data"].get("runtime_sha256"),"tool_count":len(found),
            "checks":["authentication","origin","request_limit","tool_inventory","snapshot","hybrid_retrieval","comparison","historical_benchmark","no_public_release"],
            "legacy_runtime_identity_unavailable":legacy}

def _process_smoke(root, expected, legacy=False):
    import httpx
    token=secrets.token_urlsafe(32)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0));port=sock.getsockname()[1]
    env={**os.environ,"IRE_MCP_TOKEN":token}
    env.pop("PYTHONPATH",None)
    proc=subprocess.Popen([sys.executable,"-m","ai_workflow.private_http","--port",str(port)],
                          cwd=root,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    async def verify():
        async with httpx.AsyncClient(trust_env=False,timeout=1) as c:
            for _ in range(100):
                require(proc.poll() is None,"Local service exited")
                try:
                    if (await c.post(f"http://127.0.0.1:{port}/mcp")).status_code==401:break
                except httpx.TransportError:pass
                await asyncio.sleep(.05)
            else:raise RuntimeError("Local service did not start")
        return await smoke(port,token,expected,legacy)
    try:
        # Legacy P1 release did not advertise runtime identity. Verify its
        # exact on-disk bundle independently before starting the process.
        require(verify_installed(root)==expected,"Installed release mismatch")
        result=asyncio.run(verify())
    finally:
        proc.terminate()
        try:out,err=proc.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill();out,err=proc.communicate()
        require(token.encode() not in out+err,"Credential leak in process logs")
        require(b"clean energy fraction" not in out+err,"Query leak in process logs")
    return result

def _orchestration_smoke(root, expected):
    env={**os.environ}
    env.pop("PYTHONPATH",None)
    env.pop("IRE_MCP_TOKEN",None)
    result=subprocess.run([sys.executable,"-m","ai_workflow","orchestrate",
                          "brief: gni | 2025; jobs | 2026 Q3; renewables | 2025"],
                          cwd=root,env=env,capture_output=True,timeout=60,check=True)
    r=json.loads(result.stdout);d=r["data"]
    require(r["status"]=="grounded","Installed orchestration did not produce grounded brief")
    require(r["snapshot_sha256"]==expected["snapshot_sha256"] and d["runtime_sha256"]==expected["runtime_sha256"],
            "Installed orchestration identity mismatch")
    require([c["value"] for c in d["claims"]]==[334,2884100,17.3] and d["distinct_source_urls"]==3,
            "Installed orchestration brief mismatch")
    require(d["production_ready"] is False and d["tool_calls"]==8,"Orchestration gate mismatch")
    return {"status":"passed","claims":3,"distinct_source_urls":3,"verified_tool_calls":8,
            "snapshot_sha256":r["snapshot_sha256"],"runtime_sha256":d["runtime_sha256"]}


def _assistant_smoke(root, expected):
    env={**os.environ}
    env.pop("PYTHONPATH",None)
    env.pop("IRE_MCP_TOKEN",None)
    result=subprocess.run([sys.executable,"-m","ai_workflow","assistant",
                           "How many homes were completed in 2025?",
                           "What about 2024?", "Compare with 2025",
                           "Show the downside outlook for 10 years", "Show sources"],
                          cwd=root,env=env,capture_output=True,timeout=90,check=True)
    turns=json.loads(result.stdout)
    require([r["status"] for r in turns]==["grounded","grounded","conditional_comparison","conditional_only","source_references"],
            "Installed conversational workflow mismatch")
    for r in turns:
        require(r["snapshot_sha256"]==expected["snapshot_sha256"] and r["data"]["runtime_sha256"]==expected["runtime_sha256"],
                "Installed assistant identity mismatch")
        require(r["data"]["production_ready"] is False,"Unexpected assistant promotion")
    require(turns[2]["data"]["claims"][-1]["value"]==6110,"Installed assistant comparison mismatch")
    require(turns[3]["data"]["analytical_summary"]["illustrative_client_capex_eur_bn"]==100 and not turns[3]["data"]["claims"],
            "Installed conditional model mismatch")
    require(bool(turns[4]["data"]["model_references"]) and "model_data" not in turns[4]["data"],
            "Installed source followup mismatch")
    return {"status":"passed","turns":len(turns),"comparison_delta":6110,"conditional_model":"downside_10_years",
            "snapshot_sha256":expected["snapshot_sha256"],"runtime_sha256":expected["runtime_sha256"]}


def _ingestion_smoke(root, expected):
    env={**os.environ}
    env.pop("PYTHONPATH",None)
    env.pop("IRE_MCP_TOKEN",None)
    result=subprocess.run([sys.executable,"-m","ai_workflow.ingestion_eval"], cwd=root,env=env,
                          capture_output=True,timeout=60,check=True)
    report=json.loads(result.stdout)
    require(report["passed"]==report["total"] and report["total"]==20,"Installed ingestion evaluation mismatch")
    require(report["runtime_sha256"]==expected["runtime_sha256"] and report["snapshot_sha256"]==expected["snapshot_sha256"],
            "Installed ingestion identity mismatch")
    require(report["live_feed_requests"]==0 and report["source_rights_approved"]==0 and report["production_ready"] is False,
            "Unexpected live ingestion or promotion")
    return {"status":"passed","checks":report["total"],"runtime_sha256":report["runtime_sha256"],
            "snapshot_sha256":report["snapshot_sha256"],"live_feed_requests":0}

def _profile_smoke(root, expected):
    env = {**os.environ}
    env.pop("PYTHONPATH", None)
    env.pop("IRE_MCP_TOKEN", None)
    result = subprocess.run([sys.executable, "-m", "ai_workflow.profile_eval"],
                            cwd=root, env=env, capture_output=True, timeout=90, check=True)
    report = json.loads(result.stdout)
    require(report["passed"] == report["total"] == 13, "Installed profile MCP parity failed")
    require(report["snapshot_sha256"] == expected["snapshot_sha256"]
            and report["runtime_sha256"] == expected["runtime_sha256"], "Profile identity mismatch")
    with tempfile.TemporaryDirectory(prefix="ire-private-workbench-") as directory:
        page = Path(directory) / "workbench.html"
        subprocess.run([sys.executable, "-m", "ai_workflow.private_workbench", "--output", str(page)],
                       cwd=root, env=env, capture_output=True, timeout=60, check=True)
        require(page.is_file() and page.stat().st_mode & 0o777 == 0o600, "Private workbench permissions")
        require(expected["snapshot_sha256"] in page.read_text(), "Workbench snapshot mismatch")
    session = subprocess.run([sys.executable, "-m", "ai_workflow.profile_research",
                              "select company:analog-devices", "brief", "sources", "predict", "brief"],
                             cwd=root, env=env, capture_output=True, timeout=120, check=True)
    turns = json.loads(session.stdout)
    require([t["status"] for t in turns] == ["profile_candidate", "contextual_brief_candidate",
            "contextual_source_candidates", "clarification_required", "clarification_required"],
            "Installed contextual research mismatch")
    require(all(t["research_trace"]["runtime_sha256"] == expected["runtime_sha256"]
                and t["research_trace"]["snapshot_parity"] for t in turns[:3]), "Research transport mismatch")
    return report | {"offline_workbench_generated": True, "contextual_research_turns": len(turns)}


def _assurance_smoke(root, expected):
    env={**os.environ}
    env.pop("PYTHONPATH",None)
    env.pop("IRE_MCP_TOKEN",None)
    def run(module,args=()):
        p=subprocess.run([sys.executable,"-m",module,*args],cwd=root,env=env,
                         capture_output=True,timeout=120,check=True)
        return json.loads(p.stdout)
    q=run("ai_workflow.evidence_quality")
    require(q["status"]=="reconciled_review_required" and q["data"]["issue_counts"]["blocking"]==0,
            "Installed evidence reconciliation failed")
    require(q["data"]["runtime_sha256"]==expected["runtime_sha256"]
            and q["snapshot_sha256"]==expected["snapshot_sha256"],"Installed quality identity mismatch")
    r=run("ai_workflow.answer_eval",("--smoke",))
    require(r["runtime_sha256"]==expected["runtime_sha256"] and r["snapshot_sha256"]==expected["snapshot_sha256"],
            "Installed answer evaluation identity mismatch")
    require(all(r[k][field]==r[k]["total"] for k,field in (
        ("developer_cases","passed"),("real_mcp_sample","passed"),("response_tampering","rejected"))),
        "Installed answer assurance checks failed")
    i=run("ai_workflow.intelligence_eval")
    require(i["passed"]==i["total"] and i["runtime_sha256"]==expected["runtime_sha256"]
            and i["snapshot_sha256"]==expected["snapshot_sha256"],"Installed intelligence parity failed")
    u=run("ai_workflow.unified_eval")
    require(u["passed"]==u["total"] and u["runtime_sha256"]==expected["runtime_sha256"]
            and u["snapshot_sha256"]==expected["snapshot_sha256"],"Installed unified research parity failed")
    b=run("ai_workflow.beta_eval")
    require(b["passed"]==b["total"] and b["runtime_sha256"]==expected["runtime_sha256"] and b["snapshot_sha256"]==expected["snapshot_sha256"] and b["participant_access_enabled"] is False and b["production_ready"] is False,"Installed controlled-beta assurance failed")
    review=run("ai_workflow.beta_control",("status",))
    require(review["runtime_sha256"]==expected["runtime_sha256"] and review["snapshot_sha256"]==expected["snapshot_sha256"] and review["recorded_approvals"]==0 and review["participant_access_enabled"] is False,"Installed beta review gate failed")
    m=run("ai_workflow.monitoring_eval")
    require(m["passed"]==m["total"] and m["runtime_sha256"]==expected["runtime_sha256"] and m["snapshot_sha256"]==expected["snapshot_sha256"] and m["participant_access_enabled"] is False and m["production_ready"] is False,"Installed monitoring and operations assurance failed")
    d=run("ai_workflow.decision_evaluation",("evaluate",))
    require(d["passed"]==d["total"] and d["task_passed"]==d["task_total"] and d["runtime_sha256"]==expected["runtime_sha256"] and d["snapshot_sha256"]==expected["snapshot_sha256"] and d["participant_access_enabled"] is False,"Installed decision support assurance failed")
    acq=run("ai_workflow.acquisition_eval")
    require(acq["passed"]==acq["total"] and acq["runtime_sha256"]==expected["runtime_sha256"] and acq["snapshot_sha256"]==expected["snapshot_sha256"] and acq["independent_cases_scored"]==0 and acq["participant_access_enabled"] is False,"Installed candidate acquisition/holdout assurance failed")
    return {"acquisition_evaluation":acq,"decision_evaluation":d,"monitoring_operations":m,"controlled_beta":b,"beta_review":review,"unified_research":u,"intelligence":i,"quality_status":q["status"],"issue_counts":q["data"]["issue_counts"],
            "reconciled_records":q["data"]["reconciled_lineage_records"],
            "answer_evaluation":{k:{field:r[k][field],"total":r[k]["total"]} for k,field in (
                ("developer_cases","passed"),("real_mcp_sample","passed"),("response_tampering","rejected"))}}

def drill(candidate_root,candidate_commit,baseline_root,baseline_commit,baseline_legacy=False):
    with tempfile.TemporaryDirectory(prefix="ire-release-drill-") as work:
        work=Path(work);local=work/"local"
        bundle_a=work/"previous.zip";bundle_b=work/"candidate.zip"
        a=package(baseline_root,baseline_commit,bundle_a)
        b=package(candidate_root,candidate_commit,bundle_b)
        require(a["runtime_sha256"]!=b["runtime_sha256"],"Candidate and prior runtime identical; rollback not meaningful")
        base=install(bundle_a,a["archive_sha256"],local)
        current=install(bundle_b,b["archive_sha256"],local)
        path=lambda: (local/"current").resolve()
        activate(local,baseline_commit)
        old=_process_smoke(path(),base,legacy=baseline_legacy)
        activate(local,candidate_commit)
        new=_process_smoke(path(),current)
        orchestration=_orchestration_smoke(path(),current)
        assistant=_assistant_smoke(path(),current)
        ingestion=_ingestion_smoke(path(),current)
        profiles=_profile_smoke(path(),current)
        assurance=_assurance_smoke(path(),current)
        rollback(local)
        require(path().name==baseline_commit,"Rollback pointer not restored")
        restored=_process_smoke(path(),base,legacy=baseline_legacy)
        require(restored==old,"Rollback smoke differs from original")
        return {"status":"passed","scope":"ephemeral local-only processes; no persistent host",
                "baseline_commit":baseline_commit,"candidate_commit":candidate_commit,
                "baseline_runtime_sha256":base["runtime_sha256"],"candidate_runtime_sha256":current["runtime_sha256"],
                "baseline":old,"candidate":new,"rollback":restored,"orchestration":orchestration,"assistant":assistant,"ingestion":ingestion,"profiles":profiles,"assurance":assurance}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="action",required=True)
    p=sub.add_parser("smoke");p.add_argument("--port",type=int,default=8765);p.add_argument("--manifest",type=Path,required=True)
    p=sub.add_parser("drill");p.add_argument("--candidate-root",type=Path,default=Path.cwd());p.add_argument("--candidate-commit",required=True);p.add_argument("--baseline-root",type=Path,required=True);p.add_argument("--baseline-commit",required=True);p.add_argument("--legacy-baseline",action="store_true")
    a=parser.parse_args()
    if a.action=="smoke":
        result=asyncio.run(smoke(a.port,os.environ.get("IRE_MCP_TOKEN"),json.loads(a.manifest.read_text())))
    else:result=drill(a.candidate_root,a.candidate_commit,a.baseline_root,a.baseline_commit,a.legacy_baseline)
    print(json.dumps(result,sort_keys=True,indent=2))

if __name__=="__main__":main()
