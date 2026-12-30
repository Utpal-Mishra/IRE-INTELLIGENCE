import importlib.util
import unittest
from types import SimpleNamespace
from ai_workflow.engine import EvidenceEngine
from ai_workflow.profile_comparison import compare_coverage
from ai_workflow.profile_research import ResearchSession, run


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        self.e = EvidenceEngine()
        self.addCleanup(self.e.close)
        self.ids = [n["id"] for n in self.e.graph.nodes.values() if n["kind"] == "company"][:2]

    def test_same_kind_exact_ids(self):
        r = compare_coverage(self.e, *self.ids, 1)
        self.assertEqual(r["status"], "profile_coverage_comparison")
        self.assertEqual(r["data"]["left"]["entity"]["id"], self.ids[0])
        self.assertEqual(r["data"]["right"]["entity"]["id"], self.ids[1])
        self.assertFalse(r["data"]["complete_register"])
        self.assertIsNone(r["data"]["rank"])
        self.assertEqual(r["data"]["claims"], [])
        self.assertLessEqual(r["data"]["left"]["shown_records"], 1)

    def test_reject_alias_same_and_mixed_kind(self):
        project = next(n["id"] for n in self.e.graph.nodes.values() if n["kind"] == "project")
        for a,b in [(self.ids[0], project),(self.ids[0], self.ids[0]),("Analog Devices",self.ids[0])]:
            self.assertEqual(compare_coverage(self.e,a,b)["status"], "clarification_required")


@unittest.skipUnless(importlib.util.find_spec("mcp"), "Optional MCP runtime")
class ResearchTests(unittest.IsolatedAsyncioTestCase):
    async def test_real_transport_multi_turn(self):
        e=EvidenceEngine()
        try:
            a,b=[n["id"] for n in e.graph.nodes.values() if n["kind"]=="company"][:2]
        finally:
            e.close()
        r=await run(["brief","search Analog Devices","select "+a,"sources","compare "+b,
                     "predict","brief","select "+a,"relationships"])
        self.assertEqual([x["status"] for x in r],[
            "clarification_required","entity_candidates","profile_candidate",
            "contextual_source_candidates","profile_coverage_comparison","clarification_required",
            "clarification_required","profile_candidate","graph_candidate"])
        self.assertTrue(all(x["research_trace"]["snapshot_parity"] for x in r if "research_trace" in x))
        self.assertTrue(all(x.get("production_ready",False) is False for x in r))

    async def test_transport_mismatch_clears_context(self):
        e=EvidenceEngine()
        self.addCleanup(e.close)
        s=ResearchSession(e)
        s.selected="company:analog-devices"
        class Fake:
            async def call_tool(self,*args):
                return SimpleNamespace(isError=False,structuredContent={"forged":True})
        r=await s.turn_request(Fake(),"brief")
        self.assertEqual(r["data"]["reason"],"transport_or_runtime_mismatch")
        self.assertIsNone(s.selected)
