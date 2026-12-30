"""Regression cases using the actual canonical snapshot."""
import unittest
from ai_workflow.engine import EvidenceEngine
from ai_workflow.profile_views import profile, graph_neighborhood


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
