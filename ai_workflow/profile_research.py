"""Ephemeral selected-entity research session with actual MCP result parity.

No free-form LLM plan, conversation persistence, ingestion, or investment advice.
"""
import argparse
import asyncio
import json
import sys
from .engine import EvidenceEngine, check_text
from .profile_navigation import discover, contextual_evidence, KINDS
from .profile_comparison import compare_coverage
from .release_identity import identity


class ResearchSession:
    def __init__(self, engine):
        self.engine = engine
        self.runtime = identity()
        self.selected = None
        self.turn = 0

    def notice(self, reason):
        self.selected = None
        return self.engine.envelope("clarification_required", {
            "reason": reason, "claims": [], "production_ready": False,
            "runtime_sha256": self.runtime})

    async def turn_request(self, client, request):
        self.turn += 1
        if self.turn > 12 or identity() != self.runtime:
            return self.notice("session_limit_or_runtime_changed")
        try:
            request = check_text(request, 300)
            if any(ord(c) < 32 or ord(c) == 127 for c in request):
                raise ValueError("Invalid request")
            command, _, value = request.partition(" ")
            if command == "search" and value:
                self.selected = None
                tool, args = "search_entities", {"query": value}
                expected = discover(self.engine, value)
            elif command == "select" and value:
                self.selected = None
                if value not in self.engine.graph.nodes or self.engine.graph.nodes[value]["kind"] not in KINDS:
                    return self.notice("exact_entity_id_required")
                tool, args = "get_entity_profile", {"identifier": value}
                expected = contextual_evidence(self.engine, value, "profile")
            elif command in {"profile", "relationships", "sources", "brief"} and not value and self.selected:
                tool, args = "get_contextual_evidence", {"identifier": self.selected, "action": command}
                expected = contextual_evidence(self.engine, self.selected, command)
            elif command == "compare" and value and self.selected:
                tool, args = "compare_profile_coverage", {"left_id": self.selected, "right_id": value}
                expected = compare_coverage(self.engine, self.selected, value)
            else:
                return self.notice("explicit_search_selection_or_supported_action_required")
            result = await asyncio.wait_for(client.call_tool(tool, args), 20)
            payload = None if result.isError else result.structuredContent or json.loads(result.content[0].text)
            if payload != expected or identity() != self.runtime:
                return self.notice("transport_or_runtime_mismatch")
            if expected["status"] == "clarification_required":
                return self.notice("distinct_same_kind_exact_ids_required")
            if command == "select":
                self.selected = value
            return expected | {"research_trace": {"tool": tool, "transport": "local MCP stdio",
                              "snapshot_parity": True, "runtime_sha256": self.runtime,
                              "selected_id": self.selected, "turn": self.turn},
                              "production_ready": False}
        except (ValueError, TypeError, KeyError, TimeoutError):
            return self.notice("invalid_or_timed_out_request")


async def run(requests):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    if len(requests) > 12:
        raise ValueError("At most 12 turns per session")
    engine = EvidenceEngine()
    try:
        session = ResearchSession(engine)
        params = StdioServerParameters(command=sys.executable, args=["-m", "ai_workflow.profile_mcp"])
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as client:
                await client.initialize()
                found = {t.name for t in (await client.list_tools()).tools}
                if found != {"search_entities", "get_entity_profile", "get_graph_neighborhood",
                             "get_contextual_evidence", "compare_profile_coverage"}:
                    raise ValueError("Unexpected profile tool inventory")
                return [await session.turn_request(client, q) for q in requests]
    finally:
        engine.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("requests", nargs="+", help="Explicit search/select/profile/sources/brief/relationships/compare commands")
    args = parser.parse_args()
    print(json.dumps(asyncio.run(asyncio.wait_for(run(args.requests), 120)), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
