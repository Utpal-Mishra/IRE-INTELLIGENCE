"""Private candidate reconciliation preview. No publication or canonical writer."""
from .engine import normal
from .review_history import review_chain


def handoff_preview(store, revision):
    """Point-in-time, identifier-only preview, never a durable approval token.

    All ledger reads occur in one SQLite snapshot. Callers must freshly load
    current rights for each invocation; revalidate before any later use.
    """
    if store.db.in_transaction:
        raise ValueError("Handoff requires an independent read transaction")
    store.db.execute("BEGIN")
    try:
        return _preview(store, revision)
    finally:
        store.db.rollback()


def _preview(store, revision):
    withheld = lambda: store._envelope("handoff_withheld", None)
    before = store.get(revision)["data"]
    if not before or not before["review"] or before["review"]["disposition"] != "reviewed_candidate":
        return withheld()
    event = before["review"]["event"]
    group = store.event(event["event_key"])["data"]
    if (not group or group["conflicts"] or group["potential_duplicate_or_syndication"]
            or group["total"] > len(group["records"])
            or not any(r["revision_id"] == revision for r in group["records"])):
        return withheld()
    # Do not ignore a pending or differently linked copy of a group headline.
    titles = {normal(r["title"]) for r in group["records"]}
    urls = {r["url"] for r in group["records"]}
    members = {r["revision_id"] for r in group["records"]}
    for row in store._current():
        if row["revision"] in members:
            continue
        view = store._view(row)
        if normal(view["title"]) in titles or view["url"] in urls:
            return withheld()
    for member in group["records"]:
        history = review_chain(store, member["revision_id"])["data"]
        if not history or history[-1]["review_id"] != member["review"]["review_id"]:
            return withheld()
    return store._envelope("manual_curation_preview_only", {
        "revision_id": revision, "review_id": before["review"]["review_id"],
        "grant_sha256": before["grant_sha256"], "event_key": event["event_key"],
        "entity_id": event["entity_id"], "independent_corroboration_verified": False,
        "publication_authorized": False, "claims": [],
    })
