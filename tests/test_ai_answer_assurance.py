import copy
import unittest
from unittest.mock import patch
from ai_workflow.engine import EvidenceEngine
from ai_workflow.orchestration import plan_question, execute, expected_result, VerificationError
from ai_workflow.answer_assurance import verify_answer, verify_model
from ai_workflow.assistant_models import execute_model, model_plan, ROUTES
from ai_workflow.answer_eval import fixtures


class AnswerAssuranceTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.e=EvidenceEngine()
        self.addCleanup(self.e.close)

    async def invoke(self,question):
        p=plan_question(self.e,question)
        async def call(tool,args):return copy.deepcopy(expected_result(self.e,tool,args))
        return p,await execute(self.e,p,call,transport="test fixture")

    async def test_declared_reported_status_not_actual(self):
        observations=[r["data"] for r in self.e.records.values() if r["collection"]=="observations" and r["data"]["status"]=="Target"]
        p,r=await self.invoke("indicator: "+observations[0]["id"])
        self.assertEqual(r["status"],"grounded")
        self.assertEqual(r["data"]["claims"][0]["observation_status"],"Target")
        a=r["data"]["assurance"]
        self.assertEqual(a["evidence_tier"],"exact_reported_observation")
        self.assertIsNone(a["confidence_probability"])
        self.assertFalse(a["production_ready"])

    async def test_gate_failure_no_partial_answer(self):
        with patch("ai_workflow.answer_assurance.verify_answer",side_effect=VerificationError("fake")):
            _,r=await self.invoke("brief: gni | 2025; jobs | 2026 Q3")
        self.assertEqual(r["status"],"verification_failed")
        self.assertEqual(r["data"]["claims"],[])
        self.assertEqual(r["data"]["assurance"]["claim_count"],0)

    async def test_forged_rendered_answer_rejected(self):
        p,r=await self.invoke("indicator: gni")
        r["data"].pop("assurance")
        r["data"]["answer"]+=" False unsourced claim."
        with self.assertRaises(VerificationError):
            verify_answer(self.e,p,r)

    async def test_candidate_only_tier(self):
        _,r=await self.invoke("search: clean energy fraction")
        self.assertEqual(r["data"]["assurance"]["evidence_tier"],"retrieval_candidates_only")
        self.assertEqual(r["data"]["claims"],[])

    async def test_snapshot_mutated_index_rejected_even_with_parity(self):
        self.e.records["observation:gni"]["data"]=dict(self.e.records["observation:gni"]["data"],value=999)
        _,r=await self.invoke("indicator: gni")
        self.assertEqual(r["status"],"verification_failed")

    async def test_model_summary_and_reference_mutation(self):
        p=model_plan("outlook_scenario",{"scenario":"base","horizon":5})
        tool,func,_=ROUTES[p.route]
        async def call(name,args):
            return copy.deepcopy(func(self.e,**args) if name==tool else expected_result(self.e,name,args))
        r=await execute_model(self.e,p,call,transport="test fixture")
        self.assertEqual(r["status"],"conditional_only")
        self.assertEqual(r["data"]["assurance"]["evidence_tier"],"illustrative_scenario_only")
        r["data"].pop("assurance")
        r["data"]["analytical_summary"]["validated_forecast"]=True
        with self.assertRaises(VerificationError):
            verify_model(self.e,p,r)

    def test_developer_fixture_population(self):
        rows=fixtures(self.e)
        self.assertEqual(len(rows),100)
        self.assertEqual(len({r["name"] for r in rows}),100)
        self.assertEqual(sum(r["status"]=="grounded" for r in rows),60)
        self.assertEqual(sum(r["status"]=="conditional_comparison" for r in rows),17)
