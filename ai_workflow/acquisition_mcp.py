"""Read-only, separately scoped public-source candidate acquisition tools."""
from mcp.server.fastmcp import FastMCP
from .engine import EvidenceEngine
from . import acquisition
mcp=FastMCP("IRE-INTELLIGENCE source-checked acquisition")
def call(fn,*args):
    e=EvidenceEngine()
    try:return fn(e,*args)
    finally:e.close()
@mcp.tool()
def get_acquisition_plan()->dict:
    """Open-data sources and outstanding evidence acquisition requirements."""
    return call(acquisition.plan)
@mcp.tool()
def get_acquired_candidates(category:str,geography:str)->dict:
    """Exact scope, separately reviewed figures; not canonical RAG evidence."""
    return call(acquisition.candidates,category,geography)
@mcp.tool()
def get_fdi_reconciliation_candidates()->dict:
    """Published vintage and rounding comparison; no preferred record."""
    return call(acquisition.reconciliation)
if __name__=="__main__":mcp.run(transport="stdio")
