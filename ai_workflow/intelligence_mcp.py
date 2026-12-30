"""Opt-in local stdio investment intelligence tools; no network or ledger writes."""
from mcp.server.fastmcp import FastMCP
from .engine import EvidenceEngine
from .investment_intelligence import overview, corporate, delivery, regional, sector

mcp=FastMCP("IRE-INTELLIGENCE private investment research")


def _call(fn,*args):
    e=EvidenceEngine()
    try:
        return fn(e,*args)
    finally:
        e.close()


@mcp.tool()
def discover_investment_research() -> dict:
    """Exact identifiers for selected companies, cohorts, regional and survey research."""
    return _call(overview)


@mcp.tool()
def get_corporate_financial_intelligence(company_id: str) -> dict:
    """Issuer-defined same-series figures and changes; global figures are not Irish results."""
    return _call(corporate,company_id)


@mcp.tool()
def get_investment_delivery(project_id: str) -> dict:
    """Exact cohort milestones, reported plan, actual and approximate evidence held separately."""
    return _call(delivery,project_id)


@mcp.tool()
def get_regional_intelligence(geography_type: str, name: str) -> dict:
    """Explicit county or region, economic context, selected project links and infrastructure gaps."""
    return _call(regional,geography_type,name)


@mcp.tool()
def get_sector_intelligence(sector_id: str, measure_id: str) -> dict:
    """Selected national source-specific survey series; no regional or cross-survey join."""
    return _call(sector,sector_id,measure_id)


if __name__=="__main__":
    mcp.run(transport="stdio")
