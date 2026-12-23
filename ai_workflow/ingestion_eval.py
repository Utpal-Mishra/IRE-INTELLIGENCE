"""Developer-authored synthetic precision and real local MCP ingestion evaluation."""
from __future__ import annotations

import asyncio
import json
import sys
import tempfile
from datetime import timedelta
from pathlib import Path
from xml.sax.saxutils import escape

from .engine import EvidenceEngine, VERSION
from .release_identity import identity
from .ingestion_sources import CATALOG, registry, utcnow
from .ingestion_store import CandidateStore

# These are deliberately invented headlines, NOT news or real publisher content.
def synthetic_registry(*ids):
    today = utcnow().date()
    return {"version": 1, "sources": [
        {"id": sid, "feed_url": "https://" + CATALOG[sid]["hosts"][0] + "/synthetic-fixture-only.xml",
         "rights": {"reviewer": "SYNTHETIC TEST ONLY", "reference": "SYNTHETIC TEST ONLY - no real permission",
                    "reviewed_on": (today - timedelta(days=1)).isoformat(), "expires_on": (today + timedelta(days=1)).isoformat(),
                    "scope": "private_headline_link_dates"}} for sid in ids]}


def synthetic_feed(sid, rows):
    host = CATALOG[sid]["hosts"][0]
    items = "".join("<item><title>" + escape(title) + "</title><link>https://" + host + "/synthetic-fixture-only/" +
                    escape(path) + "</link><pubDate>Mon, 21 Dec 2026 10:00:00 GMT</pubDate>"
                    "<description>SYNTHETIC PRIVATE DESCRIPTION MUST NOT BE RETAINED</description></item>"
                    for path, title in rows)
    return ("<rss version='2.0'><channel>" + items + "</channel></rss>").encode()


def review_event(status="announced", event_date="2026-12-21"):
    return {"reviewer": "SYNTHETIC TEST ONLY", "reference": "SYNTHETIC FIXTURE",
            "disposition": "reviewed_candidate", "event": {"event_key": "synthetic-analog-event",
            "entity_id": "company:analog-devices", "event_type": "investment",
            "reported_status": status, "event_date": event_date}}


# Labelled evidence-linking benchmark over invented titles. No factual claims extracted.
LABELS = (
    ("a", "SYNTHETIC Analog Devices announces investment", ["company:analog-devices"], "investment"),
    ("b", "SYNTHETIC Anthropic plans investment", ["company:anthropic"], "investment"),
    ("c", "SYNTHETIC Dexcom opens facility", ["company:dexcom"], "investment"),
    ("d", "SYNTHETIC Ericsson proposes regulation", ["company:ericsson"], "policy"),
    ("e", "SYNTHETIC Analog Deviceship advice", [], "other"),
    ("f", "SYNTHETIC survey statistics", [], "statistics"),
    ("g", "SYNTHETIC announcement", [], "other"),
    ("h", "SYNTHETIC Astellas Ireland proposes policy", ["company:astellas-ireland"], "policy"),
)


async def mcp_verify(directory, config, revision):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    params = StdioServerParameters(command=sys.executable, args=["-m", "ai_workflow.ingestion_mcp",
        "--directory", str(directory), "--registry", str(config)])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            inventory = {t.name for t in (await session.list_tools()).tools}
            async def call(tool, args):
                result = await session.call_tool(tool, args)
                if result.isError:
                    raise RuntimeError("Candidate MCP error")
                return result.structuredContent or json.loads(result.content[0].text)
            r = await call("search_candidate_metadata", {"query": "Analog Devices"})
            exact = await call("get_candidate_revision", {"revision_id": revision})
            ev = await call("get_candidate_event", {"event_key": "synthetic-analog-event"})
            q = await call("get_candidate_review_queue", {})
            # Explicit, current rights withdrawal; same running server must re-read registry.
            raw = json.loads(config.read_text())
            for s in raw["sources"]:
                s["rights"] = None
            config.write_text(json.dumps(raw))
            revoked = await call("search_candidate_metadata", {"query": "Analog Devices"})
            return {
                "separate_read_only_inventory": inventory == {"search_candidate_metadata", "get_candidate_revision", "get_candidate_event", "get_candidate_review_queue"},
                "candidate_search": r["status"] == "candidate_only" and r["data"]["claims"] == [] and not r["canonical_promotion"],
                "revision_lineage": exact["data"]["event_candidate"]["realised_outcome"] is None and exact["data"]["revision_id"] == revision,
                "conflicts_visible": ev["status"] == "candidate_event_conflict" and not ev["data"]["independent_corroboration_verified"],
                "review_queue_visible": q["data"]["pending"] >= 1,
                "revocation_immediate": revoked["status"] == "insufficient_evidence" and not revoked["data"]["results"],
            }


async def evaluate():
    checks = {}
    predicted = expected = tp = 0
    with tempfile.TemporaryDirectory(prefix="ire-synthetic-ingestion-") as work:
        root = Path(work)
        directory, config = root / "ledger", root / "registry.json"
        raw = synthetic_registry("ida", "dete")
        config.write_text(json.dumps(raw))
        config.chmod(0o600)
        sources = registry(raw)
        with CandidateStore(directory, sources, write=True, create=True) as db:
            first = db.ingest("ida", synthetic_feed("ida", [(p, title) for p, title, _, _ in LABELS]))
            checks["metadata_intake"] = first["data"]["new"] == len(LABELS)
            second = db.ingest("ida", synthetic_feed("ida", [(p, title) for p, title, _, _ in LABELS]))
            checks["idempotency"] = second["data"]["unchanged_or_replayed"] == len(LABELS)
            rows = {r["url"].rsplit("/", 1)[-1]: r for r in db.queue()["data"]["results"]}
            for path, _, labels, tag in LABELS:
                r = rows[path]
                found = {n["id"] for n in r["mapping"]["candidate_links"] if n["kind"] == "company"}
                target = set(labels)
                tp += len(found & target); predicted += len(found); expected += len(target)
                checks["label_" + path] = found == target and tag in r["event_candidate"]["topic_candidates"] and r["event_candidate"]["event_status"] == "unverified"
            revision = rows["a"]["revision_id"]
            db.review(revision, review_event())
            db.ingest("dete", synthetic_feed("dete", [("a", "SYNTHETIC Analog Devices completes facility")]))
            rev2 = next(r["revision_id"] for r in db.queue()["data"]["results"] if r["source_id"] == "dete")
            db.review(rev2, review_event("reported_completed", "2026-12-22"))
            event = db.event("synthetic-analog-event")["data"]
            checks["conflicting_reported_status_date"] = set(event["conflicts"]) == {"event_date", "reported_status"} and len(event["publisher_groups"]) == 2
            checks["no_automatic_corroboration"] = event["claims"] == [] and not event["independent_corroboration_verified"]
            checks["no_full_body_retention"] = b"SYNTHETIC PRIVATE DESCRIPTION" not in (directory / "candidates.sqlite3").read_bytes()
            # Canonical search never sees synthetic candidates.
            e = EvidenceEngine()
            try:
                checks["canonical_separation"] = not any("SYNTHETIC" in r["title"] for r in e.records.values()) and len(e.records) == 409
                snapshot = e.snapshot_hash
            finally:
                e.close()
        checks.update(await asyncio.wait_for(mcp_verify(directory, config, revision), timeout=30))
    return {"workflow_version": VERSION, "runtime_sha256": identity(), "snapshot_sha256": snapshot,
            "passed": sum(checks.values()), "total": len(checks), "checks": checks,
            "entity_link_labels": {"cases": len(LABELS), "true_positive": tp, "predicted": predicted, "expected": expected,
                                   "precision": tp / predicted if predicted else None, "recall": tp / expected if expected else None},
            "live_feed_requests": 0, "source_rights_approved": 0, "production_ready": False,
            "scope": "Synthetic developer-authored metadata, actual local stdio MCP. No live rights or factual accuracy validation."}


def main():
    report = asyncio.run(evaluate())
    print(json.dumps(report, indent=2, allow_nan=False))
    if report["passed"] != report["total"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
