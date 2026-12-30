"""Private operator-only, redacted current-review inventory (no write or promotion)."""
from collections import Counter
from .engine import check_limit, normal
from .ingestion_sources import require_active
from .review_history import review_chain

STATES = {"all", "pending", "needs_changes", "reviewed_candidate", "reject"}


def triage(store, state="pending", limit=20, offset=0):
    """Report only current active-grant revisions from a consistent read snapshot.

    Titles, URLs, reviewer identity and grant references are not exported.
    A group warning is a developer rule, not evidence corroboration.
    """
    check_limit(limit)
    if state not in STATES or type(offset) is not int or not 0 <= offset <= 10000:
        raise ValueError("Invalid triage filters")
    if store.db.in_transaction:
        raise ValueError("Triage requires independent read transaction")
    store.db.execute("BEGIN")
    try:
        views = [store._view(r) for r in store._current()]
        titles = Counter(normal(v["title"]) for v in views)
        urls = Counter(v["url"] for v in views)
        group_values = {}
        for v in views:
            event = (v["review"] or {}).get("event")
            if event:
                group_values.setdefault(event["event_key"], set()).add(
                    (event["entity_id"], event["event_type"], event["reported_status"], event["event_date"]))
        counts = Counter()
        rows = []
        for v in views:
            review = v["review"] or {}
            disposition = review.get("disposition", "pending")
            counts[disposition] += 1
            event = review.get("event")
            flags = []
            if titles[normal(v["title"])] > 1 or urls[v["url"]] > 1:
                flags.append("possible_duplicate")
            if event and len(group_values[event["event_key"]]) > 1:
                flags.append("conflicting_event_fields")
            if v["mapping"]["ambiguous"]:
                flags.append("ambiguous_entity")
            if not v["mapping"]["candidate_links"]:
                flags.append("no_candidate_link")
            if state == "all" or disposition == state or (state == "pending" and disposition == "needs_changes"):
                rows.append({"revision_id": v["revision_id"], "source_id": v["source_id"],
                             "disposition": disposition, "review_id": review.get("review_id"),
                             "event_key": event["event_key"] if event else None, "flags": flags})
        # Flagged items first, stable deterministic order within priority.
        rows.sort(key=lambda r: (not bool(r["flags"]), r["revision_id"]))
        source_states = []
        for sid, source in sorted(store.sources.items()):
            try:
                require_active(source)
                status = "operator_attested_active"
            except ValueError:
                status = "unapproved_or_expired"
            source_states.append({"source_id": sid, "rights_status": status})
        return store._envelope("private_review_triage", {
            "active_current": len(views), "counts": dict(counts), "configured_sources": source_states,
            "state": state, "total": len(rows), "offset": offset, "limit": limit,
            "results": rows[offset:offset+limit], "more": offset+limit < len(rows),
            "publication_authorized": False, "independent_corroboration_verified": False,
        })
    finally:
        store.db.rollback()


def inspect_review(store, revision):
    """Redacted, exact latest revision, chain checked at read time."""
    if store.db.in_transaction:
        raise ValueError("Inspection requires independent read transaction")
    store.db.execute("BEGIN")
    try:
        v = store.get(revision)["data"]
        if not v:
            return store._envelope("insufficient_evidence", None)
        history = review_chain(store, revision)["data"]
        return store._envelope("private_review_inspection", {
            "revision_id": v["revision_id"], "source_id": v["source_id"],
            "grant_sha256": v["grant_sha256"], "review_history": history,
            "publication_authorized": False, "claims": []})
    finally:
        store.db.rollback()
