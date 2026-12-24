"""Regression cases using the actual canonical snapshot and synthetic handoff data."""
import unittest
from ai_workflow.engine import EvidenceEngine
from ai_workflow.profile_views import profile, graph_neighborhood
from ai_workflow.handoff_preview import handoff_preview
from unittest.mock import patch


class ProfileIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.engine = EvidenceEngine()
        self.addCleanup(self.engine.close)

    def test_all_supported_kinds(self):
        for kind in ("company", "project", "sector_label", "location_label"):
            node = next(n for n in self.engine.graph.nodes.values() if n["kind"] == kind)
            result = profile(self.engine, node["id"], 1)
            self.assertEqual(result["status"], "profile_candidate")
            self.assertEqual(result["data"]["entity"], node)
            self.assertIsNone(result["data"]["forecast"])
            for record in result["data"]["records"]:
                self.assertTrue(record["sources"])

    def test_graph_lineage(self):
        edge = next(iter(self.engine.graph.edges.values()))
        result = graph_neighborhood(self.engine, edge["subject"], 1)["data"]
        ids = {n["id"] for n in result["nodes"]}
        for row in result["edges"]:
            self.assertIn(row["subject"], ids)
            self.assertIn(row["object"], ids)
            self.assertTrue(row["sources"])

    def test_missing_and_invalid_limit(self):
        self.assertEqual(profile(self.engine, "nonexistent:fixture")["status"], "insufficient_evidence")
        with self.assertRaises(ValueError):
            profile(self.engine, "fixture", 21)


class PreviewStore:
    def __init__(self):
        self.row = {"revision_id": "a"*64, "grant_sha256": "b"*64,
                    "review": {"review_id": "c"*64, "disposition": "reviewed_candidate",
                               "event": {"event_key": "fixture-event", "entity_id": "company:fixture"}}}
        self.group = {"conflicts": {}, "potential_duplicate_or_syndication": False,
                      "total": 1, "records": [self.row]}

    def get(self, revision):
        return {"data": self.row}

    def event(self, key):
        return {"data": self.group}

    def _envelope(self, status, data):
        return {"status": status, "data": data, "canonical_promotion": False}


class HandoffTests(unittest.TestCase):
    def test_preview_and_conflicts(self):
        store = PreviewStore()
        with patch("ai_workflow.handoff_preview.review_chain", return_value={"data": [{"review_id": "c"*64}]}):
            result = handoff_preview(store, "a"*64)
            self.assertEqual(result["status"], "manual_curation_preview_only")
            self.assertFalse(result["data"]["publication_authorized"])
            self.assertEqual(result["data"]["claims"], [])
            for field, value in (("conflicts", {"status": ["a", "b"]}), ("potential_duplicate_or_syndication", True), ("total", 21)):
                old = store.group[field]
                store.group[field] = value
                self.assertEqual(handoff_preview(store, "a"*64)["status"], "handoff_withheld")
                store.group[field] = old
            store.row = None
            self.assertEqual(handoff_preview(store, "a"*64)["status"], "handoff_withheld")
