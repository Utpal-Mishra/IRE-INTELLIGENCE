"""Actual private SQLite ledger, synthetic metadata only."""
import tempfile
import unittest
from pathlib import Path
from datetime import timedelta
from ai_workflow.ingestion_eval import synthetic_registry, synthetic_feed, review_event
from ai_workflow.ingestion_sources import registry, utcnow
from ai_workflow.ingestion_store import CandidateStore
from ai_workflow.handoff_preview import handoff_preview
from ai_workflow.review_history import review_chain


class LedgerReviewTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name) / "ledger"
        self.raw = synthetic_registry("ida", "dete")
        self.sources = registry(self.raw)
        self.store = CandidateStore(self.directory, self.sources, write=True, create=True)
        self.addCleanup(self.store.close)
        self.rev = self.ingest("ida", "one", "SYNTHETIC Analog Devices announces investment")

    def ingest(self, sid, path, title):
        self.store.ingest(sid, synthetic_feed(sid, [(path, title)]))
        return next(r["revision_id"] for r in self.store.queue()["data"]["results"]
                    if r["source_id"] == sid and r["url"].endswith("/" + path))

    def approve(self, revision=None, previous=None, status="announced"):
        return self.store.review(revision or self.rev, review_event(status), previous)["data"]["review_id"]

    def withheld(self):
        self.assertEqual(handoff_preview(self.store, self.rev)["status"], "handoff_withheld")

    def test_real_supersession_and_redaction(self):
        first = self.store.review(self.rev, {"reviewer":"PRIVATE PERSON","reference":"PRIVATE REF","disposition":"needs_changes","event":None})["data"]["review_id"]
        with self.assertRaises(ValueError):
            self.approve()
        second = self.approve(previous=first)
        with CandidateStore(self.directory, self.sources) as reader:
            chain = review_chain(reader, self.rev)["data"]
            self.assertEqual([x["review_id"] for x in chain], [first, second])
            self.assertNotIn("PRIVATE PERSON", str(chain))
            r = handoff_preview(reader, self.rev)
            self.assertEqual(r["status"], "manual_curation_preview_only")
            self.assertFalse(r["data"]["publication_authorized"])
            self.assertEqual(r["data"]["claims"], [])
        self.store.review(self.rev, {"reviewer":"fixture","reference":"fixture","disposition":"reject","event":None}, second)
        self.withheld()

    def test_conflict(self):
        self.approve()
        rev2 = self.ingest("dete", "two", "SYNTHETIC Analog Devices completes facility")
        self.approve(rev2, status="reported_completed")
        self.withheld()

    def test_unreviewed_duplicate_and_reviewed_duplicate(self):
        self.approve()
        rev2 = self.ingest("dete", "two", "SYNTHETIC Analog Devices announces investment")
        self.withheld()
        self.approve(rev2)
        self.withheld()

    def test_stale_revision(self):
        self.approve()
        self.ingest("ida", "one", "SYNTHETIC Analog Devices revises investment")
        self.withheld()
        self.assertEqual(review_chain(self.store, self.rev)["status"], "insufficient_evidence")

    def test_withdrawal(self):
        self.approve()
        self.raw["sources"][0]["rights"] = None
        with CandidateStore(self.directory, registry(self.raw)) as reader:
            self.assertEqual(handoff_preview(reader, self.rev)["status"], "handoff_withheld")

    def test_expired_rights(self):
        self.approve()
        rights = self.raw["sources"][0]["rights"]
        rights["reviewed_on"] = (utcnow().date() - timedelta(days=3)).isoformat()
        rights["expires_on"] = (utcnow().date() - timedelta(days=1)).isoformat()
        with CandidateStore(self.directory, registry(self.raw)) as reader:
            self.assertEqual(handoff_preview(reader, self.rev)["status"], "handoff_withheld")

    def test_other_group_member_tampering(self):
        self.approve()
        rev2=self.ingest("dete","two","SYNTHETIC Analog Devices reports investment")
        self.approve(rev2)
        self.store.db.execute("UPDATE reviews SET previous_review_id='bad' WHERE revision=?", (rev2,))
        self.store.db.commit()
        with self.assertRaises(ValueError):
            handoff_preview(self.store,self.rev)
        self.assertFalse(self.store.db.in_transaction)

    def test_in_progress_transaction_rejected(self):
        self.approve()
        self.store.db.execute("BEGIN")
        try:
            with self.assertRaises(ValueError):
                handoff_preview(self.store, self.rev)
        finally:
            self.store.db.rollback()

    def test_truncated_event_withheld(self):
        self.approve()
        entries = [(f"fixture-{i}", f"SYNTHETIC Analog Devices investment fixture {i}") for i in range(20)]
        self.store.ingest("dete", synthetic_feed("dete", entries))
        for r in self.store.queue()["data"]["results"]:
            self.approve(r["revision_id"])
        self.assertEqual(self.store.event("synthetic-analog-event")["data"]["total"],21)
        self.withheld()

    def test_triage_redaction_pagination_and_revocation(self):
        from ai_workflow.review_centre import triage, inspect_review
        self.approve()
        second = self.ingest("dete", "two", "SYNTHETIC Analog Devices announces investment")
        r = triage(self.store, "all", 1)
        self.assertEqual(r["data"]["active_current"], 2)
        self.assertEqual(r["data"]["counts"], {"pending": 1, "reviewed_candidate": 1})
        self.assertTrue(r["data"]["more"])
        self.assertIn("possible_duplicate", r["data"]["results"][0]["flags"])
        self.assertNotIn("SYNTHETIC", str(r))
        self.assertNotIn("https://", str(r))
        self.assertFalse(r["data"]["publication_authorized"])
        self.assertEqual(triage(self.store, "pending")["data"]["results"][0]["revision_id"], second)
        self.assertEqual(len(inspect_review(self.store, self.rev)["data"]["review_history"]), 1)
        self.raw["sources"][0]["rights"] = None
        with CandidateStore(self.directory, registry(self.raw)) as reader:
            r = triage(reader, "all")["data"]
            self.assertEqual(r["active_current"], 1)
            self.assertNotIn(self.rev, str(r))
            self.assertIsNone(inspect_review(reader, self.rev)["data"])
        for args in [("bad", 10, 0), ("all", 0, 0), ("all", 20, True)]:
            with self.assertRaises(ValueError):
                triage(self.store, *args)

    def test_triage_conflict_flag(self):
        from ai_workflow.review_centre import triage
        self.approve()
        second = self.ingest("dete", "two", "SYNTHETIC Analog Devices completes facility")
        self.approve(second, status="reported_completed")
        rows = triage(self.store, "reviewed_candidate")["data"]["results"]
        self.assertEqual(len(rows), 2)
        self.assertTrue(all("conflicting_event_fields" in r["flags"] for r in rows))
