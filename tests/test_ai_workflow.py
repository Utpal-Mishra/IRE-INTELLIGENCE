import json
import unittest
from ai_workflow.engine import EvidenceEngine, DEFAULT_SNAPSHOT

class WorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = EvidenceEngine()
        cls.original = json.loads(DEFAULT_SNAPSHOT.read_text())
    @classmethod
    def tearDownClass(cls):
        cls.engine.close()
    def test_numeric_parity_every_observation(self):
        for row in self.original["observations"]:
            with self.subTest(id=row["id"]):
                result=self.engine.get_indicator(row["id"])
                self.assertEqual(result["status"],"ok")
                self.assertEqual(result["data"][0]["data"],row)
                self.assertEqual(result["data"][0]["sources"][0]["url"],row["source_url"])
    def test_project_parity(self):
        for row in self.original["profile_intelligence"]["projects"]:
            self.assertEqual(self.engine.get_project(row["id"])["data"]["data"],row)
    def test_manifest(self):
        result=self.engine.manifest()["data"]
        self.assertEqual(result["quarantined"],[])
        self.assertEqual(result["collections"]["observations"],len(self.original["observations"]))
        self.assertFalse(result["external_model_calls"])
        self.assertFalse(result["public_release"])
        self.assertLessEqual(result["distinct_source_urls"],result["source_aliases"])
    def test_grounded(self):
        result=self.engine.ask("What was Modified GNI* in 2025?")
        self.assertEqual(result["status"],"grounded")
        self.assertEqual(result["data"]["evidence"][0]["data"]["id"],"gni")
        self.assertIn("[observation:gni]",result["data"]["answer"])
    def test_missing_period(self):
        self.assertEqual(self.engine.ask("What was Modified GNI* in 2099?")["status"],"insufficient_evidence")
    def test_ambiguous_period(self):
        self.assertEqual(self.engine.ask("What was Modified GNI*?")["status"],"clarify_period")
    def test_multiple_periods(self):
        self.assertEqual(self.engine.ask("Modified GNI* in 2024 and 2025")["status"],"insufficient_evidence")
    def test_unsupported_forecast(self):
        self.assertEqual(self.engine.ask("Predict Modified GNI* in 2030")["status"],"insufficient_evidence")
    def test_unsupported_causal(self):
        self.assertEqual(self.engine.ask("Why did FDI cause job growth?")["status"],"insufficient_evidence")
    def test_retrieval_clearly_labelled(self):
        result=self.engine.ask("Analog Devices manufacturing")
        self.assertEqual(result["status"],"retrieved_candidates")
        self.assertTrue(result["data"]["evidence"])
        self.assertIn("candidates only",result["data"]["answer"])
    def test_no_match(self):
        self.assertEqual(self.engine.search("xyzzyplugh")["status"],"insufficient_evidence")
    def test_filter(self):
        rows=self.engine.search("Analog Devices","projects")["data"]
        self.assertTrue(rows)
        self.assertTrue(all(r["collection"]=="projects" for r in rows))
    def test_invalid_queries(self):
        for query in ("", "x"*501):
            with self.assertRaises(ValueError): self.engine.search(query)
        for limit in (0,21,True):
            with self.assertRaises(ValueError): self.engine.search("FDI",limit=limit)
        with self.assertRaises(ValueError): self.engine.search("FDI","private")
    def test_sql_injection(self):
        self.engine.search('"; DROP TABLE evidence; --')
        self.assertEqual(self.engine.get_indicator("gni")["status"],"ok")
    def test_all_scenarios(self):
        for row in self.original["resilience"]["exposures"]:
            result=self.engine.scenario(row["id"],10)
            if row["scenario"]:
                self.assertEqual(result["status"],"conditional_only")
                self.assertAlmostEqual(result["data"]["isolated_reduction"],row["base"]*.1)
                self.assertAlmostEqual(result["data"]["residual_total"],row["total"]-row["base"]*.1)
            else:
                self.assertEqual(result["status"],"unsupported_scenario")
    def test_scenario_bounds(self):
        for bad in (-1,51,float("nan"),float("inf"),True):
            with self.assertRaises(ValueError): self.engine.scenario("foreign-tax",bad)
    def test_citations_and_rights(self):
        for record in self.engine.records.values():
            self.assertTrue(record["sources"])
            for source in record["sources"]:
                self.assertTrue(source["url"].startswith("https://"))
                self.assertEqual(source["rights_status"],"source-specific review pending")

if __name__=="__main__": unittest.main()
