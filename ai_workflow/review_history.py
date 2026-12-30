"""Private operator review-chain inspection; no canonical writes or promotion."""
from __future__ import annotations

import json

from .ingestion_store import _identifier
from .ingestion_sources import digest

MAX_REVIEW_CHAIN = 200


def review_chain(store, revision):
    """Return redacted disposition history for an active, current revision.

    Hash consistency is not authentication or independent evidence approval.
    Caller must use the private CandidateStore with a freshly loaded registry.
    """
    revision = _identifier(revision)
    if store.get(revision)["data"] is None:
        return store._envelope("insufficient_evidence", [])
    rows = store.db.execute(
        "SELECT review_id, previous_review_id, payload, reviewed_at "
        "FROM reviews WHERE revision=? ORDER BY seq LIMIT ?", (revision, MAX_REVIEW_CHAIN + 1)
    ).fetchall()
    if len(rows) > MAX_REVIEW_CHAIN:
        raise ValueError("Review chain exceeds inspection bound; manual audit required")
    previous = None
    history = []
    for row in rows:
        payload = json.loads(row["payload"])
        if row["previous_review_id"] != previous or digest(
            [revision, previous, payload]
        ) != row["review_id"]:
            raise ValueError("Review chain consistency failure")
        history.append({
            "review_id": row["review_id"],
            "previous_review_id": previous,
            "reviewed_at": row["reviewed_at"],
            "disposition": payload["disposition"],
            "event": payload["event"],
        })
        previous = row["review_id"]
    # Recheck current visibility and latest review before returning.
    current = store.get(revision)["data"]
    if current is None or (current["review"] or {}).get("review_id") != previous:
        raise ValueError("Revision or review changed during inspection")
    return store._envelope("private_review_history", history)
