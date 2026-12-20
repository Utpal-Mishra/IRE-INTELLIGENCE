import unittest
from ai_workflow.engine import EvidenceEngine

class RelationshipTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.e=EvidenceEngine()
        cls.g=cls.e.graph
    @classmethod
    def tearDownClass(cls):
        cls.e.close()
    def test_exact_resolution_and_unknown(self):
        self.assertEqual(self.e.resolve_entity("Analog Devices")["data"][0]["id"],"company:analog-devices")
        self.assertEqual(self.e.resolve_entity("company:analog-devices")["status"],"ok")
        self.assertEqual(self.e.resolve_entity("Analog Devic")["status"],"insufficient_evidence")
    def test_ambiguous_names_never_merge(self):
        collisions=[k for k,v in self.g.aliases.items() if len(v)>1]
        self.assertTrue(collisions)
        for key in collisions:
            self.assertEqual(self.e.resolve_entity(key)["status"],"ambiguous_entity")
            self.assertEqual(self.e.find_related_events(key)["status"],"ambiguous_entity")
    def test_project_parity_and_no_inference(self):
        rows=[r for r in self.g.edges.values() if r["predicate"]=="reported_project"]
        self.assertEqual({r["evidence"]["id"]:r["evidence"] for r in rows},{p["id"]:p for p in self.e.snapshot["profile_intelligence"]["projects"]})
    def test_event_parity_and_missing_values(self):
        rows=[r for r in self.g.edges.values() if r["predicate"]=="reported_milestone"]
        self.assertEqual({r["evidence"]["id"]:r["evidence"] for r in rows},{p["id"]:p for p in self.e.snapshot["accountability"]["events"]})
        data=self.e.find_related_events("project:dex-2024","reported_milestone")["data"]
        self.assertEqual(data["total"],4)
        self.assertIsNone(next(r["evidence"]["value"] for r in data["relationships"] if r["evidence"]["id"]=="dex-open"))
    def test_lineage_and_source_dedup(self):
        for r in self.g.edges.values():
            self.assertTrue(r["sources"])
            self.assertIn(r["subject"],self.g.nodes)
            self.assertIn(r["object"],self.g.nodes)
            self.assertEqual(r["distinct_source_urls"],sorted({s["url"] for s in r["sources"]}))
            for s in r["sources"]:
                self.assertEqual(s,self.e.sources[s["source_id"]])
    def test_unresolved_references_stay_candidates(self):
        self.assertEqual(len(self.g.candidates),2)
        self.assertTrue(all("not promoted" in r["reason"] for r in self.g.candidates))
    def test_bounded_filters(self):
        for invalid in (0,21,True):
            with self.assertRaises(ValueError): self.e.find_related_events("Dexcom",limit=invalid)
        with self.assertRaises(ValueError): self.e.find_related_events("Dexcom","caused")
        data=self.e.find_related_events("project:dex-2024",limit=1)["data"]
        self.assertTrue(data["truncated"])
        self.assertEqual(len(data["relationships"]),1)
    def test_graph_reproducibility(self):
        other=EvidenceEngine()
        try:
            self.assertEqual(self.g.edges,other.graph.edges)
            self.assertEqual(self.g.nodes,other.graph.nodes)
        finally: other.close()
