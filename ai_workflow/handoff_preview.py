"""Private candidate reconciliation preview. No publication or canonical writer."""
from .review_history import review_chain


def handoff_preview(store, revision):
    """Return identifiers only, never export licensed headline content.

    Human-reviewed candidates remain unverified. Revalidate on every use;
    this preview is not an approval token or a durable export.
    """
    before = store.get(revision)["data"]
    if not before or not before["review"] or before["review"]["disposition"] != "reviewed_candidate":
        return store._envelope("handoff_withheld", None)
    history = review_chain(store, revision)["data"]
    if not history or history[-1]["review_id"] != before["review"]["review_id"]:
        return store._envelope("handoff_withheld", None)
    event = before["review"]["event"]
    group = store.event(event["event_key"])["data"]
    after = store.get(revision)["data"]
    if (not after or after["review"] != before["review"]
            or not group or group["conflicts"]
            or group["potential_duplicate_or_syndication"]
            or group["total"] > len(group["records"])
            or not any(r["revision_id"] == revision for r in group["records"])):
        return store._envelope("handoff_withheld", None)
    return store._envelope("manual_curation_preview_only", {
        "revision_id": revision, "review_id": before["review"]["review_id"],
        "grant_sha256": before["grant_sha256"], "event_key": event["event_key"],
        "entity_id": event["entity_id"], "independent_corroboration_verified": False,
        "publication_authorized": False, "claims": [],
    })
