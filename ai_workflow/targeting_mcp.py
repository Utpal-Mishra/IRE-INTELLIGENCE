"""Opt-in local stdio research-prioritisation tools, no write or outreach."""
from mcp.server.fastmcp import FastMCP
from .engine import EvidenceEngine
from .targeting import inventory,queue,action_plan

mcp=FastMCP("IRE-INTELLIGENCE targeting research")

def call(fn,*args):
    e=EvidenceEngine()
    try:return fn(e,*args)
    finally:e.close()

@mcp.tool()
def discover_targeting_research()->dict:
    """Discover exact research mandates and selected sector filters."""
    return call(inventory)

@mcp.tool()
def get_targeting_research_queue(mandate:str,sector:str)->dict:
    """Exact mandate and sector filters; no investor ranking or suitability."""
    return call(queue,mandate,sector)

@mcp.tool()
def get_due_diligence_plan(name:str,mandate:str)->dict:
    """Next research action and evidence requirements; not authority to outreach."""
    return call(action_plan,name,mandate)

if __name__=="__main__":
    mcp.run(transport="stdio")
