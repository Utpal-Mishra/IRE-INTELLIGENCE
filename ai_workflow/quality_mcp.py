"""Read-only local evidence quality research tools; no promotion or external acquisition."""
from mcp.server.fastmcp import FastMCP
from .engine import EvidenceEngine
from .intelligence_quality import coverage,source_portfolio,conflicts,explain
mcp=FastMCP("IRE-INTELLIGENCE coverage and retrieval quality")
def call(fn,*args):
    e=EvidenceEngine()
    try:return fn(e,*args)
    finally:e.close()
@mcp.tool()
def get_intelligence_coverage()->dict:
    """Selected coverage counts, missing fields and research actions."""
    return call(coverage)
@mcp.tool()
def get_source_review_portfolio()->dict:
    """Exact URL concentration and stored source verification proposals."""
    return call(source_portfolio)
@mcp.tool()
def get_evidence_conflict_queue()->dict:
    """Unresolved potential scope/vintage/rounding conflicts."""
    return call(conflicts)
@mcp.tool()
def explain_retrieval(query:str,collection:str)->dict:
    """Contrast old and current candidate lists; never an answer or confidence score."""
    return call(explain,query,collection)
if __name__=="__main__":mcp.run(transport="stdio")
