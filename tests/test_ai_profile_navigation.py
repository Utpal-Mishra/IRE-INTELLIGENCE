import unittest
from ai_workflow.engine import EvidenceEngine
from ai_workflow.profile_navigation import discover, contextual_evidence


class NavigationTests(unittest.TestCase):
    def setUp(self):
        self.engine = EvidenceEngine()
        self.addCleanup(self.engine.close)

    def test_search_and_context(self):
        node = next(n for n in self.engine.graph.nodes.values() if n["kind"] == "company")
        result = discover(self.engine, node["id"], "company")
        self.assertIn(node, result["data"]["results"])
        self.assertFalse(result["data"]["automatic_selection"])
        for action in ("profile", "relationships", "sources"):
            result = contextual_evidence(self.engine, node["id"], action)
            self.assertEqual(result["snapshot_sha256"], self.engine.snapshot_hash)
        self.assertEqual(result["data"]["claims"], [])

    def test_invalid_actions(self):
        with self.assertRaises(ValueError):
            contextual_evidence(self.engine, "fixture", "publish")
        with self.assertRaises(ValueError):
            discover(self.engine, "fixture", "unknown")
