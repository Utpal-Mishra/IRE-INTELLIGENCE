"""Opt-in local stdio opportunity and sensitivity research."""
from mcp.server.fastmcp import FastMCP
from pydantic import StrictInt, StrictFloat
from .engine import EvidenceEngine
from .opportunity_intelligence import opportunity_inventory,opportunity,pathways,holdout

mcp=FastMCP("IRE-INTELLIGENCE private opportunity research")


def call(fn,*args):
    e=EvidenceEngine()
    try:return fn(e,*args)
    finally:e.close()


@mcp.tool()
def discover_opportunity_research()->dict:
    """Selected research leads, not verified first-entry opportunities."""
    return call(opportunity_inventory)


@mcp.tool()
def get_opportunity_dossier(name:str)->dict:
    """Exact selected company name; recorded signals, hypotheses and missing evidence."""
    return call(opportunity,name)


@mcp.tool()
def compare_conditional_pathways(horizon:StrictInt,project_shock_pct:StrictFloat|StrictInt,capex_shock_pct:StrictFloat|StrictInt)->dict:
    """Three stored pathways at a common horizon with explicit independent level shocks."""
    return call(pathways,horizon,project_shock_pct,capex_shock_pct)


@mcp.tool()
def get_retrospective_holdout(series_id:str)->dict:
    """Chronological holdout for two selected annual series, not a validated forecast."""
    return call(holdout,series_id)


if __name__=="__main__":
    mcp.run(transport="stdio")
