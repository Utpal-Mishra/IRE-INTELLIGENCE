import importlib.util
import unittest
from ai_workflow.profile_eval import evaluate


@unittest.skipUnless(importlib.util.find_spec("mcp"), "Optional MCP runtime")
class ProfileTransportTests(unittest.IsolatedAsyncioTestCase):
    async def test_real_transport(self):
        report = await evaluate()
        self.assertEqual(report["passed"], report["total"], report)
        self.assertEqual(report["total"], 13)
        self.assertFalse(report["production_ready"])
