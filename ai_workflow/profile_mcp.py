"""Opt-in local stdio profile tools; no candidate ledger or network access."""
from mcp.server.fastmcp import FastMCP
from pydantic import StrictInt
from .engine import EvidenceEngine
from .profile_views import profile, graph_neighborhood
from .profile_navigation import discover, contextual_evidence
from .profile_comparison import compare_coverage

mcp = FastMCP("IRE-INTELLIGENCE private profile preview")


def _call(fn, identifier, limit):
    engine = EvidenceEngine()
    try:
        return fn(engine, identifier, limit)
    finally:
        engine.close()


@mcp.tool()
def get_entity_profile(identifier: str, limit: StrictInt = 20) -> dict:
    """Selected company, investment, sector or location profile; no inferred outcomes."""
    return _call(profile, identifier, limit)


@mcp.tool()
def get_graph_neighborhood(identifier: str, limit: StrictInt = 20) -> dict:
    """Bounded one-hop source-linked graph; no inferred relationships."""
    return _call(graph_neighborhood, identifier, limit)


@mcp.tool()
def search_entities(query: str, kind: str = "", limit: StrictInt = 20) -> dict:
    """Discover entity candidates; never automatically select ambiguous matches."""
    engine = EvidenceEngine()
    try:
        return discover(engine, query, kind, limit)
    finally:
        engine.close()


@mcp.tool()
def get_contextual_evidence(identifier: str, action: str, limit: StrictInt = 20) -> dict:
    """Explicit profile, relationships, sources or brief action for a selected entity."""
    engine = EvidenceEngine()
    try:
        return contextual_evidence(engine, identifier, action, limit)
    finally:
        engine.close()


@mcp.tool()
def compare_profile_coverage(left_id: str, right_id: str, limit: StrictInt = 20) -> dict:
    """Compare selected same-kind evidence counts only; no economic rank or intent."""
    engine = EvidenceEngine()
    try:
        return compare_coverage(engine, left_id, right_id, limit)
    finally:
        engine.close()


if __name__ == "__main__":
    mcp.run(transport="stdio")
