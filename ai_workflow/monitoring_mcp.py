"""Opt-in local read-only monitoring, no filesystem argument or network."""
from mcp.server.fastmcp import FastMCP
from .engine import EvidenceEngine
from .monitoring import queue,item,CATEGORIES,LEAD_REVIEW_DAYS,SOURCE_REVIEW_DAYS,envelope
mcp=FastMCP("IRE-INTELLIGENCE evidence monitoring")
def call(fn,*args):
    e=EvidenceEngine()
    try:return fn(e,*args)
    finally:e.close()
@mcp.tool()
def discover_monitoring()->dict:
    """Discover exact maintenance categories; no live polling."""
    return call(lambda e:envelope(e,"monitoring_inventory",{"categories":list(CATEGORIES),"lead_review_days":LEAD_REVIEW_DAYS,"publication_age_review_days":SOURCE_REVIEW_DAYS,"live_monitoring":False}))
@mcp.tool()
def get_monitoring_queue(as_of:str,category:str)->dict:
    """Explicit as-of date and exact category; research-maintenance signals only."""
    return call(queue,as_of,category)
@mcp.tool()
def get_monitoring_item(as_of:str,alert_id:str)->dict:
    """Exact release/date-bound alert identifier; source-linked detail."""
    return call(item,as_of,alert_id)
if __name__=="__main__":mcp.run(transport="stdio")
