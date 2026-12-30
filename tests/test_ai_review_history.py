"""Synthetic unit tests for private review-chain inspection."""
import json
import sqlite3
import unittest

from ai_workflow.ingestion_sources import digest
from ai_workflow.review_history import review_chain


class FakeStore:
    def __init__(self):
        self.db = sqlite3.connect(":memory:")
        self.db.row_factory = sqlite3.Row
        self.db.execute("CREATE TABLE reviews (seq INTEGER PRIMARY KEY, revision, review_id, previous_review_id, payload, reviewed_at)")
        self.revision = "a" * 64
        self.latest = None
        self.visible = True

    def get(self, revision):
        return {"data": {"review": {"review_id": self.latest} if self.latest else None} if self.visible else None}

    def _envelope(self, status, data):
        return {"status": status, "data": data, "canonical_promotion": False}

    def append(self, disposition):
        payload = {"reviewer": "fixture reviewer", "reference": "fixture reference", "disposition": disposition, "event": None}
        rid = digest([self.revision, self.latest, payload])
        self.db.execute("INSERT INTO reviews(revision,review_id,previous_review_id,payload,reviewed_at) VALUES (?,?,?,?,?)", (self.revision, rid, self.latest, json.dumps(payload), "2026-01-01"))
        self.latest = rid


class ReviewHistoryTests(unittest.TestCase):
    def setUp(self):
        self.store = FakeStore()
        self.addCleanup(self.store.db.close)

    def test_empty(self):
        self.assertEqual(review_chain(self.store, self.store.revision)["data"], [])

    def test_history_redacted(self):
        self.store.append("needs_changes")
        self.store.append("reject")
        result = review_chain(self.store, self.store.revision)
        self.assertEqual([x["disposition"] for x in result["data"]], ["needs_changes", "reject"])
        self.assertNotIn("fixture reviewer", json.dumps(result))
        self.assertNotIn("fixture reference", json.dumps(result))
        self.assertFalse(result["canonical_promotion"])

    def test_hidden(self):
        self.store.append("reject")
        self.store.visible = False
        self.assertEqual(review_chain(self.store, self.store.revision)["status"], "insufficient_evidence")

    def test_tampering(self):
        self.store.append("reject")
        self.store.db.execute("UPDATE reviews SET previous_review_id='wrong'")
        with self.assertRaises(ValueError):
            review_chain(self.store, self.store.revision)

    def test_latest_mismatch(self):
        self.store.append("reject")
        self.store.latest = "b" * 64
        with self.assertRaises(ValueError):
            review_chain(self.store, self.store.revision)

    def test_chain_bound_fails_closed(self):
        from ai_workflow.review_history import MAX_REVIEW_CHAIN
        for _ in range(MAX_REVIEW_CHAIN + 1):
            self.store.append("reject")
        with self.assertRaisesRegex(ValueError, "inspection bound"):
            review_chain(self.store, self.store.revision)
