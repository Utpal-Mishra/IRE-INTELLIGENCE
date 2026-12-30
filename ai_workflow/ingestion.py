"""Private operator CLI for governed candidate ingestion. No automatic publication."""
from __future__ import annotations

import argparse
import json
import os
import stat
from pathlib import Path

from .ingestion_sources import DISCOVERY, registry, fetch_feed, MAX_FEED
from .ingestion_store import CandidateStore


def read_limited(path, limit):
    with Path(path).open("rb") as f:
        data = f.read(limit + 1)
    if len(data) > limit:
        raise ValueError("Input file exceeds limit")
    return data


def load_registry(path):
    path = Path(path).expanduser().absolute()
    from .release_identity import ROOT
    if any(p.is_symlink() for p in (path, *path.parents)) or ROOT in path.resolve().parents:
        raise ValueError("Registry must be outside runtime and not use symlinks")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as f:
        info = os.fstat(f.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
            raise ValueError("Registry must be an owner-only regular file (0600)")
        raw = f.read(64 * 1024 + 1)
    if len(raw) > 64 * 1024:
        raise ValueError("Registry exceeds byte limit")
    return registry(json.loads(raw))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", help="Existing owner-only private ledger directory, outside repository")
    parser.add_argument("--registry", help="Local source registry JSON; never commit rights attestations")
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("source-template")
    sub.add_parser("init")
    for action in ("ingest-file", "fetch"):
        p = sub.add_parser(action)
        p.add_argument("source")
        if action == "ingest-file":
            p.add_argument("feed_file")
        else:
            p.add_argument("--allow-network", action="store_true", required=True)
    p = sub.add_parser("search")
    p.add_argument("query")
    p.add_argument("--limit", type=int, default=20)
    p = sub.add_parser("queue")
    p.add_argument("--limit", type=int, default=20)
    p = sub.add_parser("triage")
    p.add_argument("--state", default="pending")
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--offset", type=int, default=0)
    p = sub.add_parser("inspect-review")
    p.add_argument("revision")
    p = sub.add_parser("get")
    p.add_argument("revision")
    p = sub.add_parser("history")
    p.add_argument("revision")
    p = sub.add_parser("handoff-preview")
    p.add_argument("revision")
    p = sub.add_parser("review-history")
    p.add_argument("revision")
    p = sub.add_parser("event")
    p.add_argument("event_key")
    p = sub.add_parser("purge-source")
    p.add_argument("source")
    p.add_argument("--confirm-source", required=True)
    p = sub.add_parser("review")
    p.add_argument("revision")
    p.add_argument("review_file")
    p.add_argument("--previous-review-id")
    a = parser.parse_args()
    if a.action == "source-template":
        # Deliberately disabled: page must never be treated as a verified feed endpoint.
        result = {"version": 1, "sources": [{"id": s["id"], "feed_url": None, "rights": None} for s in DISCOVERY]}
    else:
        if not a.directory or not a.registry:
            parser.error("--directory and --registry are required")
        sources = load_registry(a.registry)
        with CandidateStore(a.directory, sources, write=a.action in {"init", "ingest-file", "fetch", "review", "purge-source"}, create=a.action == "init") as db:
            if a.action == "init":
                result = db.queue()
            elif a.action in {"ingest-file", "fetch"}:
                if a.source not in sources:
                    parser.error("Unknown source")
                from .ingestion_sources import require_active
                require_active(sources[a.source])
                raw = read_limited(a.feed_file, MAX_FEED) if a.action == "ingest-file" else fetch_feed(sources[a.source])
                result = db.ingest(a.source, raw)
            elif a.action == "purge-source":
                result = db.purge_source(a.source, a.confirm_source)
            elif a.action == "review":
                result = db.review(a.revision, json.loads(read_limited(a.review_file, 16 * 1024)), a.previous_review_id)
            elif a.action == "search":
                result = db.search(a.query, a.limit)
            elif a.action == "queue":
                result = db.queue(a.limit)
            elif a.action == "triage":
                from .review_centre import triage
                result = triage(db, a.state, a.limit, a.offset)
            elif a.action == "inspect-review":
                from .review_centre import inspect_review
                result = inspect_review(db, a.revision)
            elif a.action == "get":
                result = db.get(a.revision)
            elif a.action == "history":
                result = db.history(a.revision)
            elif a.action == "handoff-preview":
                from .handoff_preview import handoff_preview
                result = handoff_preview(db, a.revision)
            elif a.action == "review-history":
                from .review_history import review_chain
                result = review_chain(db, a.revision)
            else:
                result = db.event(a.event_key)
    print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
