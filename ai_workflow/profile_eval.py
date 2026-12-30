"""Real local stdio parity for the separate private entity tool surface."""
import asyncio
import json
import sys
from .engine import EvidenceEngine
from .profile_navigation import discover, contextual_evidence
from .profile_views import profile, graph_neighborhood
from .release_identity import identity
from .profile_comparison import compare_coverage


async def evaluate():
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    e = EvidenceEngine()
    checks = {}
    try:
        identifier = "company:analog-devices"
        second = next(n["id"] for n in e.graph.nodes.values() if n["kind"] == "company" and n["id"] != identifier)
        calls = [
            ("search_entities", {"query": "Analog Devices"}, discover(e, "Analog Devices")),
            ("get_entity_profile", {"identifier": identifier}, profile(e, identifier)),
            ("get_graph_neighborhood", {"identifier": identifier}, graph_neighborhood(e, identifier)),
            ("get_contextual_evidence", {"identifier": identifier, "action": "sources"}, contextual_evidence(e, identifier, "sources")),
            ("get_contextual_evidence", {"identifier": identifier, "action": "brief"}, contextual_evidence(e, identifier, "brief")),
            ("get_entity_profile", {"identifier": "no-such-entity"}, profile(e, "no-such-entity")),
            ("compare_profile_coverage", {"left_id": identifier, "right_id": second}, compare_coverage(e, identifier, second)),
            ("compare_profile_coverage", {"left_id": identifier, "right_id": identifier}, compare_coverage(e, identifier, identifier)),
        ]
        params = StdioServerParameters(command=sys.executable, args=["-m", "ai_workflow.profile_mcp"])
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                checks["inventory"] = {t.name for t in (await session.list_tools()).tools} == {c[0] for c in calls}
                for i, (tool, args, expected) in enumerate(calls):
                    result = await session.call_tool(tool, args)
                    checks[f"parity_{i}"] = not result.isError and (result.structuredContent or json.loads(result.content[0].text)) == expected
                for i, args in enumerate(({"identifier": identifier, "limit": True},
                                          {"identifier": identifier, "limit": 21},
                                          {"identifier": identifier, "limit": "2"})):
                    checks[f"invalid_{i}"] = (await session.call_tool("get_entity_profile", args)).isError
                checks["unsupported_action"] = (await session.call_tool("get_contextual_evidence", {"identifier": identifier, "action": "predict"})).isError
        return {"passed": sum(checks.values()), "total": len(checks), "checks": checks,
                "snapshot_sha256": e.snapshot_hash, "runtime_sha256": identity(),
                "production_ready": False, "candidate_ledger_access": False}
    finally:
        e.close()


def main():
    report = asyncio.run(asyncio.wait_for(evaluate(), 60))
    print(json.dumps(report, indent=2))
    if report["passed"] != report["total"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
