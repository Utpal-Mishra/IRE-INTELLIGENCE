"""Actual MCP stdio transport handshake and tool calls; requires optional mcp package."""
import json
import sys
import unittest
try:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    AVAILABLE=True
except ImportError:
    AVAILABLE=False

@unittest.skipUnless(AVAILABLE,"Install requirements-ai.txt for MCP transport test")
class MCPProtocolTests(unittest.IsolatedAsyncioTestCase):
    async def test_real_stdio(self):
        params=StdioServerParameters(command=sys.executable,args=["-m","ai_workflow.mcp_server"])
        async with stdio_client(params) as (read,write):
            async with ClientSession(read,write) as session:
                await session.initialize()
                tools=await session.list_tools()
                self.assertEqual({tool.name for tool in tools.tools},{"search_evidence","get_indicator","get_investment_profile","get_source","run_resilience_scenario","get_release_manifest","resolve_entity","find_related_events","get_company_profile","get_sector_projects","get_indicator_series","compare_observations","get_county_profile","get_region_profile","get_survey_series","get_policy_evidence","get_planning_context","get_forecast_benchmark","run_outlook_scenario","run_sector_allocation","run_strategic_allocation"})
                result=await session.call_tool("get_indicator",{"identifier":"gni","period":"2025"})
                self.assertFalse(result.isError)
                payload=result.structuredContent or json.loads(result.content[0].text)
                self.assertEqual(payload["data"][0]["data"]["value"],334)
                self.assertEqual(payload["data"][0]["data"]["unit"],"€bn")
                result=await session.call_tool("run_resilience_scenario",{"exposure_id":"foreign-tax","decline_percent":10})
                self.assertFalse(result.isError)
                payload=result.structuredContent or json.loads(result.content[0].text)
                self.assertEqual(payload["status"],"conditional_only")
                related=await session.call_tool("find_related_events",{"entity":"project:dex-2024","predicate":"reported_milestone"})
                self.assertFalse(related.isError)
                payload=related.structuredContent or json.loads(related.content[0].text)
                self.assertEqual(payload["data"]["total"],4)
                calls = [
                    ("get_county_profile", {"county":"Cork"}, "ok"),
                    ("get_region_profile", {"region":"West"}, "ok"),
                    ("get_survey_series", {"sector_id":"absei:food-drink-primary-production","measure_id":"employment","offset":20}, "ok"),
                    ("get_policy_evidence", {"source_id":"core:Y"}, "ok"),
                    ("get_planning_context", {"topic":"allocation"}, "conditional_only"),
                    ("compare_observations", {"earlier_id":"gni24","later_id":"gni"}, "conditional_comparison"),
                    ("get_forecast_benchmark", {"series_id":"housing_completions"}, "historical_benchmark_only"),
                    ("get_forecast_benchmark", {"series_id":"ida_projects"}, "historical_benchmark_only"),
                    ("get_forecast_benchmark", {"series_id":"GDP"}, "insufficient_evidence"),
                    ("run_outlook_scenario", {"scenario":"upside","horizon":10}, "conditional_only"),
                    ("run_sector_allocation", {"scenario":"downside","horizon":3,"growth_pct":50,"headroom_pct":[10]*7}, "conditional_only"),
                    ("run_strategic_allocation", {"scenario":"base","horizon":5,"growth_pct":20,"weights":[40,30,20,10],"stress_pct":100}, "conditional_only"),
                ]
                for tool,args,status in calls:
                    result=await session.call_tool(tool,args)
                    self.assertFalse(result.isError, tool)
                    payload=result.structuredContent or json.loads(result.content[0].text)
                    self.assertEqual(payload["status"],status,tool)
                invalid=await session.call_tool("run_resilience_scenario",{"exposure_id":"foreign-tax","decline_percent":51})
                self.assertTrue(invalid.isError)
                invalid_calls = [
                    ("run_outlook_scenario", {"horizon":True}),
                    ("run_outlook_scenario", {"horizon":"5"}),
                    ("run_sector_allocation", {"growth_pct":True}),
                    ("run_sector_allocation", {"headroom_pct":[50]*6}),
                    ("run_strategic_allocation", {"weights":[0]*4}),
                    ("run_strategic_allocation", {"preferences":[[50]*3]*7}),
                    ("run_strategic_allocation", {"concentration_pct":14}),
                ]
                for tool,args in invalid_calls:
                    bad=await session.call_tool(tool,args)
                    self.assertTrue(bad.isError,(tool,args))

    async def test_host_orchestration(self):
        from ai_workflow.agent import run
        response=await run("What was Modified GNI* in 2025?")
        self.assertEqual(response["status"],"grounded")
        self.assertEqual(response["data"]["trace"][-1]["transport"],"MCP stdio")
        self.assertTrue(response["data"]["trace"][-1]["snapshot_parity"])
        result=await run("Predict Modified GNI* in 2030")
        self.assertEqual(result["status"],"insufficient_evidence")

    async def test_hybrid_host_orchestration(self):
        from ai_workflow.agent import run
        from ai_workflow.engine import EvidenceEngine
        question="clean energy fraction 2024"
        result=await run(question)
        self.assertEqual(result["status"],"retrieved_candidates")
        e=EvidenceEngine()
        try:
            self.assertEqual(result["data"]["evidence"],e.search(question)["data"])
        finally:e.close()
        self.assertEqual(result["data"]["trace"][-1]["input"]["mode"],"hybrid")

    async def test_relationship_host_orchestration(self):
        from ai_workflow.agent import run
        result=await run("related: project:dex-2024")
        self.assertEqual(result["status"],"ok")
        self.assertTrue(result["trace"]["snapshot_parity"])
        result=await run("resolve: nonexistent entity")
        self.assertEqual(result["status"],"insufficient_evidence")

    async def test_planner_allowlist(self):
        from ai_workflow.agent import validate_plan
        self.assertEqual(validate_plan({"tool":"search_evidence","query":"Analog Devices"},"Analog Devices Cork")["query"],"Analog Devices")
        for plan in ({"tool":"delete","query":"Analog Devices"},{"tool":"search_evidence","query":"unrelatedxyz"},{"tool":"search_evidence","query":"Analog","args":{}}):
            with self.assertRaises(ValueError): validate_plan(plan,"Analog Devices")


    async def test_analytical_host_orchestration(self):
        from ai_workflow.agent import run
        for question, tool in (
            ("company: analog-devices", "get_company_profile"),
            ("compare: gni24 | gni", "compare_observations"),
            ("county: Cork", "get_county_profile"),
            ("region: Dublin", "get_region_profile"),
            ("survey: absei:food-drink-primary-production | employment", "get_survey_series"),
            ("policy:", "get_policy_evidence"),
            ("planning: outlook", "get_planning_context"),
        ):
            result = await run(question)
            self.assertEqual(result["trace"]["tool"],tool)
            self.assertTrue(result["trace"]["snapshot_parity"])
        with self.assertRaises(ValueError):
            await run("compare: gni24")

    async def test_model_host_orchestration(self):
        from ai_workflow.agent import run
        for question, tool in (
            ("benchmark: housing_completions", "get_forecast_benchmark"),
            ("benchmark: ida_projects", "get_forecast_benchmark"),
            ("outlook: upside | 10", "run_outlook_scenario"),
            ("allocation: downside | 3 | 50", "run_sector_allocation"),
            ("strategic: base | 5 | 20.25", "run_strategic_allocation"),
        ):
            result=await run(question)
            self.assertEqual(result["trace"]["tool"],tool)
            self.assertTrue(result["trace"]["snapshot_parity"])
        for question in ("outlook: base | 4", "allocation: base | 5 | 201",
                         "strategic: base | 10 | NaN", "allocation: base | 5",
                         "outlook: base | 5.0"):
            with self.assertRaises(ValueError):
                await run(question)
