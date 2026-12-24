"""Opt-in local stdio profile tools; no candidate ledger or network access."""
from mcp.server.fastmcp import FastMCP
from pydantic import StrictInt
from .engine import EvidenceEngine
from .profile_views import profile, graph_neighborhood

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


if __name__ == "__main__":
    mcp.run(transport="stdio")
