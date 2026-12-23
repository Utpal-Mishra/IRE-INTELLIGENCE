"""Separate opt-in, read-only local stdio candidate MCP. Never mount on HTTP."""
from __future__ import annotations

import argparse
from mcp.server.fastmcp import FastMCP
from pydantic import StrictInt
from .ingestion import load_registry
from .ingestion_store import CandidateStore


def build_server(directory, registry_path):
    server = FastMCP("IRE-INTELLIGENCE private unverified candidates")
    # Read registry on each call so expired/revoked/changed grants hide discoveries.
    def invoke(method, *args):
        with CandidateStore(directory, load_registry(registry_path)) as store:
            return getattr(store, method)(*args)

    @server.tool()
    def search_candidate_metadata(query: str, limit: StrictInt = 10) -> dict:
        """Retrieve unverified headline metadata only, never factual claims. Separate from canonical RAG."""
        return invoke("search", query, limit)

    @server.tool()
    def get_candidate_revision(revision_id: str) -> dict:
        """Get latest active candidate by exact revision hash. Revoked or stale versions are excluded."""
        return invoke("get", revision_id)

    @server.tool()
    def get_candidate_event(event_key: str) -> dict:
        """Show human-linked candidate event sources and conflicting reported states, not corroborated outcomes."""
        return invoke("event", event_key)

    @server.tool()
    def get_candidate_review_queue(limit: StrictInt = 10) -> dict:
        """List unreviewed candidate metadata and possible duplicates; no write capability."""
        return invoke("queue", limit)

    return server


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--directory", required=True)
    p.add_argument("--registry", required=True)
    a = p.parse_args()
    # No HTTP transport option. The canonical MCP server and assistant are unchanged.
    build_server(a.directory, a.registry).run(transport="stdio")


if __name__ == "__main__":
    main()
