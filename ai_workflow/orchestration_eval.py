"""Developer-authored, real-MCP workflow integration evaluation; not independent."""
from __future__ import annotations
import asyncio
import json
from .orchestration import run, MAX_CALLS
from .release_identity import identity
from .engine import EvidenceEngine

# Expected values are exact published snapshot fields or the approved
# comparison tool's deterministic differences. These are regression fixtures,
# not a measurement of general question-answering or forecasting accuracy.
CASES = (
    ("exact_value", "What was Modified GNI* in 2025?", "grounded", [334], 1),
    ("multi_source", "brief: gni | 2025; jobs | 2026 Q3; renewables | 2025", "grounded", [334,2884100,17.3], 3),
    ("same_vintage", "compare: dw2024 | dw2025", "conditional_comparison", [30136,36246,6110], 1),
    ("percentage_points", "compare: renewables24 | renewables", "conditional_comparison", [16.1,17.3,1.2], 1),
    ("natural_comparison", "Compare National employment between 2025 Q3 and 2026 Q3", "conditional_comparison", [2825400,2884100,58700], 1),
    ("search_only", "search: clean energy fraction", "retrieved_candidates", [], None),
    ("unknown_period", "indicator: gni | 1999", "abstained", [], 0),
    ("ambiguous_period", "indicator: New dwellings completed", "abstained", [], 0),
    ("incompatible_vintage", "compare: dw2025 | home26q3", "abstained", [], 0),
    ("no_partial_answer", "brief: gni | 2025; jobs | 1999", "abstained", [], 0),
    ("unsupported_forecast", "Predict Modified GNI* in 2030", "abstained", [], 0),
    ("bounded_input", "brief: gni; jobs; renewables; dw2025", "abstained", [], 0),
)


async def evaluate():
    engine=EvidenceEngine()
    try:
        version=engine.manifest()["workflow_version"]
        snapshot=engine.snapshot_hash
        runtime=identity()
        results=[]
        for name,question,status,values,source_count in CASES:
            result=await run(question)
            d=result["data"]
            actual=[c["value"] for c in d["claims"]]
            # Every emitted claim must trace to at least one resolved citation
            # containing its evidence ID(s). No answer from a search candidate.
            closed=all(all(any(eid in c["evidence_ids"] and c["source_id"] in claim["source_ids"]
                               for c in d["citations"]) for eid in claim["evidence_ids"])
                       for claim in d["claims"])
            passed=(result["status"]==status and actual==values and closed
                    and (source_count is None or len({c["url"] for c in d["citations"]})==source_count)
                    and result["snapshot_sha256"]==snapshot and d["runtime_sha256"]==runtime
                    and d["production_ready"] is False and d["tool_calls"]<=MAX_CALLS
                    and (status!="retrieved_candidates" or bool(d["candidates"])))
            results.append({"case":name,"expected_status":status,"actual_status":result["status"],
                            "claim_count":len(actual),"citation_count":len(d["citations"]),
                            "verified_tool_calls":d["tool_calls"],"closed_citations":closed,"passed":passed})
        return {"workflow_version":version,"runtime_sha256":runtime,"snapshot_sha256":snapshot,
                "passed":sum(r["passed"] for r in results),"total":len(results),"cases":results,
                "independent_review":"pending","production_ready":False,
                "scope":"Developer-authored real local MCP integration fixtures; not independent evaluation or general QA accuracy."}
    finally:
        engine.close()


def main():
    report=asyncio.run(evaluate())
    print(json.dumps(report,indent=2,allow_nan=False))
    if report["passed"]!=report["total"]:
        raise SystemExit(1)


if __name__=="__main__":
    main()
