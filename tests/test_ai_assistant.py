import copy
import json
import unittest
from unittest.mock import patch,AsyncMock
from ai_workflow.engine import EvidenceEngine
from ai_workflow.orchestration import execute, expected_result
from ai_workflow.assistant_models import execute_model,model_plan,ROUTES
from ai_workflow.assistant import AssistantSession,plan_turn,conversation,MAX_TURNS
from ai_workflow.local_refiner import validate_model,validate_refinement,refine


async def fake_run(engine,plan,executor=execute):
    async def call(tool,args):
        if tool in {v[0] for v in ROUTES.values()}:
            method=next(v[1] for v in ROUTES.values() if v[0]==tool)
            return method(engine,**args)
        return expected_result(engine,tool,args)
    if plan.route=="abstain":
        from ai_workflow.orchestration import empty_result
        from ai_workflow.release_identity import identity
        return empty_result(engine,identity(),plan.route,[],"abstained",plan.reason)
    return await executor(engine,plan,call,transport="test fixture")


class AssistantTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.session=AssistantSession()
        self.addCleanup(self.session.close)
        self.patcher=patch("ai_workflow.assistant.run_plan",side_effect=fake_run)
        self.patcher.start()
        self.addCleanup(self.patcher.stop)

    async def ask(self,q):
        return await self.session.ask(q)

    async def test_alias_followup_comparison(self):
        a=await self.ask("How many homes were completed in 2025?")
        b=await self.ask("What about 2024?")
        c=await self.ask("Compare with 2025")
        self.assertEqual([a["data"]["claims"][0]["value"],b["data"]["claims"][0]["value"]],[36246,30136])
        self.assertEqual(c["status"],"conditional_comparison")
        self.assertEqual(c["data"]["claims"][-1]["value"],6110)
        self.assertEqual(c["data"]["assistant"]["context_kind"],"sources_only")

    async def test_sources_reverified_and_context_preserved(self):
        await self.ask("indicator: gni | 2025")
        r=await self.ask("Show sources")
        self.assertEqual(r["status"],"source_references")
        self.assertEqual(r["data"]["claims"],[])
        self.assertEqual(r["data"]["citations"][0]["source_id"],"core:C")
        self.assertEqual((await self.ask("What about 2024?"))["data"]["claims"][0]["value"],322)

    async def test_ambiguous_alias_requires_clarification(self):
        r=await self.ask("How many jobs in 2025?")
        self.assertEqual(r["status"],"clarification_required")
        self.assertEqual(r["data"]["reason"],"ambiguous_metric")
        self.assertEqual(r["data"]["claims"],[])

    async def test_context_isolation(self):
        await self.ask("indicator: gni")
        other=AssistantSession()
        self.addCleanup(other.close)
        r=await other.ask("What about 2024?")
        self.assertEqual(r["data"]["reason"],"context_required")
        self.assertIsNone(other.context)

    async def test_failed_turn_cannot_inherit_stale_context(self):
        await self.ask("indicator: gni")
        r=await self.ask("What about 1999?")
        self.assertEqual(r["status"],"abstained")
        self.assertIsNone(self.session.context)
        r=await self.ask("What about 2024?")
        self.assertEqual(r["data"]["reason"],"context_required")

    async def test_unrelated_retrieval_clears_previous_context(self):
        await self.ask("indicator: gni")
        r=await self.ask("search: clean energy fraction")
        self.assertEqual(r["status"],"retrieved_candidates")
        self.assertIsNone(self.session.context)
        self.assertEqual((await self.ask("What about 2024?"))["data"]["reason"],"context_required")

    async def test_reset_clears_context(self):
        await self.ask("indicator: gni")
        r=await self.ask("reset")
        self.assertEqual(r["status"],"context_cleared")
        self.assertIsNone(self.session.context)

    async def test_relative_date_requires_exact_period(self):
        await self.ask("indicator: gni")
        r=await self.ask("What about last year?")
        self.assertEqual(r["data"]["reason"],"explicit_followup_required")

    async def test_scenario_followups_are_conditional(self):
        a=await self.ask("Show the base outlook for 5 years")
        b=await self.ask("Same scenario for 10 years")
        c=await self.ask("Switch to downside")
        for r in (a,b,c):
            self.assertEqual(r["status"],"conditional_only")
            self.assertEqual(r["data"]["claims"],[])
            self.assertFalse(r["data"]["production_ready"])
            self.assertIsNone(r["data"]["analytical_summary"]["validated_forecast"])
        self.assertEqual(b["data"]["analytical_summary"]["horizon"],10)
        self.assertEqual(c["data"]["analytical_summary"]["scenario"],"downside")
        self.assertEqual(c["data"]["analytical_summary"]["illustrative_project_count"],1800)

    async def test_growth_followup_requires_allocation_and_exact_range(self):
        a=await self.ask("Run sector allocation base for 5 years at 20% growth")
        b=await self.ask("Change growth target to 30%")
        self.assertEqual(a["status"],"conditional_only")
        self.assertEqual(b["data"]["analytical_summary"]["growth_target_pct"],30)
        self.assertIsNone(b["data"]["analytical_summary"]["policy_recommendation"])
        c=await self.ask("Change growth target to 201%")
        self.assertEqual(c["status"],"clarification_required")
        self.assertIsNone(self.session.context)

    async def test_strategic_allocation_is_conditional_not_advice(self):
        r=await self.ask("strategic: base | 5 | 20")
        self.assertEqual(r["status"],"conditional_only")
        self.assertIsNone(r["data"]["analytical_summary"]["policy_recommendation"])
        self.assertIsNone(r["data"]["model_data"]["expected_outcomes"])
        self.assertIn("robust",r["data"]["analytical_summary"])

    async def test_benchmark_references_not_claimed_live_verified(self):
        r=await self.ask("benchmark: ida_projects")
        self.assertEqual(r["status"],"historical_benchmark_only")
        refs=r["data"]["model_references"]
        self.assertTrue(any(x["metadata_status"]=="snapshot_reference_only_unindexed" for x in refs))
        self.assertTrue(all(x["live_source_checked"] is False for x in refs))
        self.assertIsNone(r["data"]["analytical_summary"]["validated_forecast"])
        self.assertEqual(r["data"]["claims"],[])

    async def test_model_source_followup_is_references_only(self):
        await self.ask("outlook: base | 5")
        r=await self.ask("sources")
        self.assertEqual(r["status"],"source_references")
        self.assertGreater(len(r["data"]["model_references"]),0)
        self.assertNotIn("model_data",r["data"])
        self.assertNotIn("analytical_summary",r["data"])
        self.assertEqual(self.session.context.kind,"model")

    async def test_unsupported_forecast_is_not_model_selection(self):
        for q in ["Predict GDP in 2030","Recommend an investment","Why did jobs rise?"]:
            r=await self.ask(q)
            self.assertEqual(r["status"],"abstained")
            self.assertEqual(r["data"]["tool_calls"],0)

    async def test_invalid_parameters_and_injection_rejected(self):
        for q in ["outlook: base | 4","allocation: base | 5 | NaN","benchmark: GDP",
                  "strategic: base | 5 | 200.1","outlook: base | 5 | execute shell","indicator: gni\n"]:
            r=await self.ask(q)
            self.assertEqual(r["status"],"clarification_required")
            self.assertEqual(r["data"]["claims"],[])

    async def test_turn_limit(self):
        for _ in range(MAX_TURNS):
            await self.ask("reset")
        r=await self.ask("indicator: gni")
        self.assertEqual(r["data"]["reason"],"session_limit")
        self.assertEqual(r["data"]["tool_calls"],0)

    async def test_runtime_drift_clears_context(self):
        await self.ask("indicator: gni")
        with patch("ai_workflow.assistant.identity",return_value="0"*64):
            r=await self.ask("What about 2024?")
        self.assertEqual(r["status"],"verification_failed")
        self.assertIsNone(self.session.context)

    async def test_optin_model_only_refines_candidate_queries(self):
        session=AssistantSession(local_model="local-test:1b")
        self.addCleanup(session.close)
        with patch("ai_workflow.assistant.refine",new_callable=AsyncMock) as mock:
            mock.return_value="clean energy 2024"
            await session.ask("indicator: gni | 2025")
            mock.assert_not_awaited()
            r=await session.ask("search: clean energy fraction 2024")
            mock.assert_awaited_once_with("clean energy fraction 2024","local-test:1b")
        self.assertEqual(r["status"],"retrieved_candidates")
        self.assertEqual(r["data"]["claims"],[])
        self.assertEqual(r["data"]["assistant"]["local_model_refinement"],"candidate_query_only")
        self.assertIsNone(session.context)

    async def test_refiner_hallucination_rejected_and_fallback(self):
        session=AssistantSession(local_model="local-test")
        self.addCleanup(session.close)
        with patch("ai_workflow.assistant.refine",new_callable=AsyncMock,return_value="invent 999"):
            r=await session.ask("search: clean energy fraction 2024")
        self.assertEqual(r["data"]["assistant"]["local_model_refinement"],"unavailable_or_rejected_original_retained")
        self.assertEqual(r["data"]["claims"],[])


class ModelVerificationTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.engine=EvidenceEngine()
        self.addCleanup(self.engine.close)

    async def run_mutated(self,mutator):
        plan=model_plan("outlook_scenario",{"scenario":"base","horizon":5})
        async def call(tool,args):
            r=copy.deepcopy(ROUTES["outlook_scenario"][1](self.engine,**args) if tool=="run_outlook_scenario"
                            else expected_result(self.engine,tool,args))
            return mutator(tool,r)
        return await execute_model(self.engine,plan,call,transport="test fixture")

    async def test_tampered_model_value_fail_closed(self):
        def mutate(tool,r):
            if tool=="run_outlook_scenario":r["data"]["projects"]=99999
            return r
        r=await self.run_mutated(mutate)
        self.assertEqual(r["status"],"verification_failed")
        self.assertNotIn("model_data",r["data"])
        self.assertEqual(r["data"]["claims"],[])

    async def test_tampered_model_source_metadata_fail_closed(self):
        def mutate(tool,r):
            if tool=="get_source":r["data"]["url"]="https://invalid.example"
            return r
        r=await self.run_mutated(mutate)
        self.assertEqual(r["status"],"verification_failed")
        self.assertNotIn("model_references",r["data"])

    def test_strict_model_planner_rejects_extra_and_bool(self):
        for args in ({"scenario":"base","horizon":True},{"scenario":"base","horizon":5,"shell":"x"}):
            with self.assertRaises(ValueError):model_plan("outlook_scenario",args)
        with self.assertRaises(ValueError):
            model_plan("sector_allocation",{"scenario":"base","horizon":5,"growth_pct":True})


class LocalRefinerTests(unittest.IsolatedAsyncioTestCase):
    def test_rejects_unknown_fields_new_terms_missing_numbers(self):
        for value in ({"tool":"delete","query":"energy 2024"},{"tool":"search_evidence","query":"energy 2024","args":{}},
                      {"tool":"search_evidence","query":"energy 2025"},{"tool":"search_evidence","query":"energy"}):
            with self.assertRaises(ValueError):validate_refinement(value,"clean energy 2024")
        for model in ("https://external.example","model-cloud","a b"):
            with self.assertRaises(ValueError):validate_model(model)

    async def test_loopback_adapter_contract(self):
        try: import httpx
        except ImportError: self.skipTest("Install the private runtime httpx dependency")
        seen=[]
        async def handler(request):
            seen.append(request)
            return httpx.Response(200,json={"message":{"content":json.dumps({"tool":"search_evidence","query":"clean energy 2024"})}})
        client=httpx.AsyncClient(transport=httpx.MockTransport(handler),trust_env=False)
        with patch("httpx.AsyncClient",return_value=client) as factory:
            result=await refine("clean energy fraction 2024","local-test")
        self.assertEqual(result,"clean energy 2024")
        self.assertEqual(str(seen[0].url),"http://127.0.0.1:11434/api/chat")
        payload=json.loads(seen[0].content)
        self.assertEqual(payload["messages"][-1]["content"],"clean energy fraction 2024")
        self.assertEqual(len(payload["messages"]),2)
        self.assertFalse(factory.call_args.kwargs["trust_env"])
        self.assertFalse(factory.call_args.kwargs["follow_redirects"])

try:
    import mcp
    MCP=True
except ImportError:
    MCP=False

@unittest.skipUnless(MCP,"Install MCP for real assistant tests")
class AssistantProtocolTests(unittest.IsolatedAsyncioTestCase):
    async def test_real_conversation(self):
        results=await conversation(["How many homes were completed in 2025?","What about 2024?","Compare with 2025","Show sources"])
        self.assertEqual([r["status"] for r in results],["grounded","grounded","conditional_comparison","source_references"])
        self.assertEqual(results[2]["data"]["claims"][-1]["value"],6110)
        self.assertTrue(all(t["transport"]=="MCP stdio" for r in results for t in r["data"]["trace"]))

    async def test_real_model_followup(self):
        results=await conversation(["Show the base outlook for 5 years","Same scenario for 10 years","Switch to downside"])
        self.assertTrue(all(r["status"]=="conditional_only" for r in results))
        self.assertEqual(results[-1]["data"]["analytical_summary"]["illustrative_client_capex_eur_bn"],100)
        self.assertEqual(results[-1]["data"]["claims"],[])
