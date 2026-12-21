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
                self.assertEqual({tool.name for tool in tools.tools},{"search_evidence","get_indicator","get_investment_profile","get_source","run_resilience_scenario","get_release_manifest","resolve_entity","find_related_events","get_company_profile","get_sector_projects","get_indicator_series","compare_observations","get_county_profile","get_region_profile","get_survey_series","get_policy_evidence","get_planning_context"})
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
                ]
                for tool,args,status in calls:
                    result=await session.call_tool(tool,args)
                    self.assertFalse(result.isError, tool)
                    payload=result.structuredContent or json.loads(result.content[0].text)
                    self.assertEqual(payload["status"],status,tool)
                invalid=await session.call_tool("run_resilience_scenario",{"exposure_id":"foreign-tax","decline_percent":51})
                self.assertTrue(invalid.isError)

    async def test_host_orchestration(self):
        from ai_workflow.agent import run
        response=await run("What was Modified GNI* in 2025?")
        self.assertEqual(response["status"],"grounded")
        self.assertEqual(response["data"]["trace"][-1]["transport"],"MCP stdio")
        self.assertTrue(response["data"]["trace"][-1]["snapshot_parity"])
        result=await run("Predict Modified GNI* in 2030")
        self.assertEqual(result["status"],"insufficient_evidence")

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
