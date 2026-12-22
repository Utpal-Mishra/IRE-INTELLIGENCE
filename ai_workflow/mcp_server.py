"""Local read-only MCP tool contracts; stdio default, secured loopback staging optional."""
from mcp.server.fastmcp import FastMCP
from pydantic import StrictFloat, StrictInt, Field
from typing import Annotated
from .engine import EvidenceEngine

mcp = FastMCP("IRE-INTELLIGENCE local evidence")
# Per-invocation connections avoid cross-thread use of in-memory SQLite.
def invoke(method, *args):
    engine = EvidenceEngine()
    try:
        return getattr(engine, method)(*args)
    finally:
        engine.close()

@mcp.tool()
def search_evidence(query: str, collection: str = "", limit: StrictInt = 5, mode: str = "hybrid") -> dict:
    """Search local evidence using hybrid curated-concept and lexical retrieval, or explicitly lexical/semantic mode. Candidates only; rights review pending."""
    return invoke("search",query,collection,limit,mode)

@mcp.tool()
def get_indicator(identifier: str, period: str = "") -> dict:
    """Fetch exact existing observation ID or metric name and optional exact reporting period."""
    return invoke("get_indicator",identifier,period)

@mcp.tool()
def get_investment_profile(project_id: str) -> dict:
    """Retrieve a selected source-linked investment project, not proof of actual delivery."""
    return invoke("get_project",project_id)

@mcp.tool()
def get_source(source_id: str) -> dict:
    """Retrieve source metadata and pending rights status without downloading content."""
    return invoke("get_source",source_id)

@mcp.tool()
def run_resilience_scenario(exposure_id: str, decline_percent: float) -> dict:
    """Bounded isolated mechanical sensitivity; not a forecast or investment recommendation."""
    return invoke("scenario",exposure_id,decline_percent)

@mcp.tool()
def get_release_manifest() -> dict:
    """Return snapshot hash, release, index coverage and limitations."""
    return invoke("manifest")

@mcp.tool()
def resolve_entity(query: str) -> dict:
    """Resolve exact canonical IDs or names; ambiguous aliases require clarification."""
    return invoke("resolve_entity",query)

@mcp.tool()
def find_related_events(entity: str, predicate: str = "", limit: int = 20) -> dict:
    """Retrieve one-hop evidence-linked relationships, not inferred ownership or causality."""
    return invoke("find_related_events",entity,predicate,limit)

from . import analytics, services, models

def analytical_call(method, *args):
    engine = EvidenceEngine()
    try:
        return method(engine, *args)
    finally:
        engine.close()

@mcp.tool()
def get_company_profile(company_id: str, limit: int = 20) -> dict:
    """Selected company projects and financial disclosures by exact canonical ID."""
    return analytical_call(analytics.company_profile, company_id, limit)

@mcp.tool()
def get_sector_projects(sector: str, limit: int = 20) -> dict:
    """Selected projects by exact editorial sector label, not official industry totals."""
    return analytical_call(analytics.sector_projects, sector, limit)

@mcp.tool()
def get_indicator_series(identifier: str, limit: int = 20) -> dict:
    """Raw source-linked observations, without inferred cross-period comparability."""
    return analytical_call(analytics.indicator_series, identifier, limit)

@mcp.tool()
def compare_observations(earlier_id: str, later_id: str) -> dict:
    """Compare only allowlisted same-vintage observation pairs; independent review pending."""
    return analytical_call(analytics.compare_observations, earlier_id, later_id)

@mcp.tool()
def get_county_profile(county: str, limit: int = 20) -> dict:
    """Selected county income, housing, explicit project links and water evidence."""
    return analytical_call(services.county_profile, county, limit)

@mcp.tool()
def get_region_profile(region: str, limit: int = 20) -> dict:
    """Exact NUTS3 region's county evidence, with no inferred regional aggregates."""
    return analytical_call(services.region_profile, region, limit)

@mcp.tool()
def get_survey_series(sector_id: str, measure_id: str, limit: int = 20, offset: int = 0) -> dict:
    """Exact survey sector and measure; preserve source, units, years and nulls."""
    return analytical_call(services.survey_series, sector_id, measure_id, limit, offset)

@mcp.tool()
def get_policy_evidence(source_id: str = "", limit: int = 20) -> dict:
    """List selected policy sources or retrieve one source's linked observations."""
    return analytical_call(services.policy_evidence, source_id, limit)

@mcp.tool()
def get_planning_context(topic: str) -> dict:
    """Read existing outlook or allocation assumptions and evidence gates; not a forecast."""
    return analytical_call(services.planning_context, topic)

# Numeric types are strict at transport and model boundaries; vectors use
# the exact seven-sector/four-objective order returned by planning context.
SectorVector = Annotated[list[StrictFloat], Field(min_length=7, max_length=7)]
ObjectiveVector = Annotated[list[StrictFloat], Field(min_length=4, max_length=4)]
PreferenceMatrix = Annotated[list[ObjectiveVector], Field(min_length=7, max_length=7)]

@mcp.tool()
def get_forecast_benchmark(series_id: str) -> dict:
    """Execute historical housing_completions or ida_projects benchmark/backtest; not a validated forecast."""
    return analytical_call(models.forecast_benchmark, series_id)

@mcp.tool()
def run_outlook_scenario(scenario: str = "base", horizon: StrictInt = 5) -> dict:
    """Illustrative downside/base/upside pathway for 3, 5 or 10 years, not a forecast."""
    return analytical_call(models.outlook_scenario, scenario, horizon)

@mcp.tool()
def run_sector_allocation(scenario: str = "base", horizon: StrictInt = 5,
                          growth_pct: StrictFloat = 20, headroom_pct: SectorVector | None = None,
                          return_indices: SectorVector | None = None, return_weight: StrictFloat = 60,
                          diversification_cap_pct: StrictFloat = 30) -> dict:
    """Focused and diversified conditional allocation with hypothetical inputs; not measured returns."""
    return analytical_call(models.sector_allocation, scenario, horizon, growth_pct, headroom_pct,
                           return_indices, return_weight, diversification_cap_pct)

@mcp.tool()
def run_strategic_allocation(scenario: str = "base", horizon: StrictInt = 5,
                             growth_pct: StrictFloat = 20, headroom_pct: SectorVector | None = None,
                             preferences: PreferenceMatrix | None = None, weights: ObjectiveVector | None = None,
                             concentration_pct: StrictFloat = 30, stress_pct: StrictFloat = 25) -> dict:
    """Conditional strategic optimisation, base/fixed/reoptimised stress and objective alternatives."""
    return analytical_call(models.strategic_allocation, scenario, horizon, growth_pct, headroom_pct,
                           preferences, weights, concentration_pct, stress_pct)

if __name__ == "__main__":
    mcp.run(transport="stdio")

