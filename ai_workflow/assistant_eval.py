"""Real-MCP developer-authored conversational and analytical regression cases."""
from __future__ import annotations

import asyncio
import json
from .assistant import conversation
from .orchestration import MAX_CALLS
from .engine import EvidenceEngine
from .release_identity import identity

# (question, status, expected observation values, selected summary fields)
CASES=(
    ("housing_followups",(
        ("How many homes were completed in 2025?","grounded",[36246],{}),
        ("What about 2024?","grounded",[30136],{}),
        ("Compare with 2025","conditional_comparison",[30136,36246,6110],{}),
        ("Show sources","source_references",[],{}),
        ("What about 2023?","clarification_required",[],{}),
    )),
    ("conditional_outlook",(
        ("Show the base outlook for 5 years","conditional_only",[],{"scenario":"base","horizon":5,"illustrative_project_count":1288}),
        ("Same scenario for 10 years","conditional_only",[],{"scenario":"base","horizon":10,"illustrative_project_count":2675}),
        ("Switch to downside","conditional_only",[],{"scenario":"downside","horizon":10,"illustrative_client_capex_eur_bn":100}),
        ("Show sources","source_references",[],{}),
    )),
    ("allocation_parameters",(
        ("Run sector allocation base for 5 years at 20% growth","conditional_only",[],{"conditional_target":13.530504416,"policy_recommendation":None}),
        ("Change growth target to 30%","conditional_only",[],{"conditional_target":20.295756624,"growth_target_pct":30}),
        ("Change growth target to 201%","clarification_required",[],{}),
        ("Same scenario for 10 years","clarification_required",[],{}),
    )),
    ("historical_benchmarks",(
        ("Run the historical benchmark for housing completions","historical_benchmark_only",[],{"series_id":"housing_completions","mechanical_benchmark":38457,"validated_forecast":None}),
        ("benchmark: ida_projects","historical_benchmark_only",[],{"series_id":"ida_projects","validated_forecast":None}),
        ("Predict investment in 2030","abstained",[],{}),
    )),
    ("isolation_and_fallback",(
        ("What about 2024?","clarification_required",[],{}),
        ("How many jobs in 2025?","clarification_required",[],{}),
        ("indicator: gni | 2025","grounded",[334],{}),
        ("What about 1999?","abstained",[],{}),
        ("What about 2024?","clarification_required",[],{}),
        ("search: clean energy fraction","retrieved_candidates",[],{}),
        ("reset","context_cleared",[],{}),
    )),
)


async def evaluate():
    engine=EvidenceEngine()
    try:
        version=engine.manifest()["workflow_version"]
        snapshot=engine.snapshot_hash;runtime=identity()
        rows=[]
        for name,turns in CASES:
            results=await conversation([t[0] for t in turns])
            for i,(expected,result) in enumerate(zip(turns,results),1):
                _,status,values,fields=expected
                d=result["data"]
                summary=d.get("analytical_summary",{})
                provenance=all(ref.get("live_source_checked") is False and ref["metadata_status"] in
                               ("canonical_metadata_verified","snapshot_reference_only_unindexed")
                               for ref in d.get("model_references",[]))
                closed=all(all(any(eid in c["evidence_ids"] and c["source_id"] in claim["source_ids"]
                                   for c in d["citations"]) for eid in claim["evidence_ids"]) for claim in d["claims"])
                passed=(result["status"]==status and [c["value"] for c in d["claims"]]==values
                        and all(k in summary and summary[k]==v for k,v in fields.items())
                        and provenance and closed and d["production_ready"] is False
                        and d["runtime_sha256"]==runtime and result["snapshot_sha256"]==snapshot
                        and d["tool_calls"]<=MAX_CALLS and d["assistant"]["turn"]==i
                        and (status!="source_references" or bool(d["citations"] or d.get("model_references")))
                        and (status not in ("conditional_only","historical_benchmark_only") or bool(d.get("model_references"))))
                rows.append({"case":name,"turn":i,"expected_status":status,"actual_status":result["status"],
                             "claim_count":len(d["claims"]),"verified_tool_calls":d["tool_calls"],
                             "model_reference_count":len(d.get("model_references",[])),
                             "context_kind":d["assistant"]["context_kind"],"passed":passed})
        return {"workflow_version":version,"runtime_sha256":runtime,"snapshot_sha256":snapshot,
                "sessions":len(CASES),"passed":sum(r["passed"] for r in rows),"total":len(rows),
                "cases":rows,"production_ready":False,"independent_review":"pending",
                "scope":"Developer-authored real local MCP multi-turn integration tests; not independent model or answer-quality evaluation. Optional LLM disabled."}
    finally:
        engine.close()


def main():
    report=asyncio.run(evaluate())
    print(json.dumps(report,indent=2,allow_nan=False))
    if report["passed"]!=report["total"]:
        raise SystemExit(1)


if __name__=="__main__":
    main()
