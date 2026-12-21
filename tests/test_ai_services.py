import unittest
from ai_workflow.engine import EvidenceEngine
from ai_workflow.services import county_profile, region_profile, survey_series, policy_evidence, planning_context


class ServicesTests(unittest.TestCase):
    def setUp(self):
        self.e = EvidenceEngine()

    def tearDown(self):
        self.e.close()

    def test_counties_and_regions(self):
        data = self.e.snapshot["regional_readiness"]
        for county in data["counties"]:
            r = county_profile(self.e, county["county"])["data"]
            self.assertTrue(r["housing"]["reconciled"])
            self.assertEqual(r["housing"]["total"], county["housing_q3_2026"])
            self.assertTrue(r["income"]["source"]["url"].startswith("https://"))
            self.assertEqual(self.e.get_source("regional:income")["data"],r["income"]["source"])
            for project in r["projects"]:
                self.assertIn({"project": project["data"]["id"], "county": county["county"]}, data["project_links"])
                self.assertTrue(project["sources"])
            for water in r["water"]:
                self.assertEqual(water["data"]["county"], county["county"])
                self.assertTrue(water["source"]["url"].startswith("https://"))
        for region in data["regions"]:
            r = region_profile(self.e, region)["data"]
            self.assertTrue(all(c["region"] == region for c in r["counties"]))
        self.assertEqual(region_profile(self.e, "Cork")["status"], "insufficient_evidence")
        self.assertEqual(county_profile(self.e, "West")["status"], "insufficient_evidence")
        self.assertTrue(region_profile(self.e, "West",1)["data"]["truncated"])
        self.assertEqual(county_profile(self.e, "CORK")["data"]["county"], "Cork")

    def test_housing_mismatch_abstains(self):
        del self.e.records["observation:la17"]
        r = county_profile(self.e, "Cork")["data"]
        self.assertFalse(r["housing"]["reconciled"])
        self.assertIsNone(r["housing"]["total"])

    def test_survey_preserves_nulls_and_vintage(self):
        for sector in self.e.snapshot["profile_intelligence"]["surveySectors"]:
            for measure in sector["measures"]:
                r = survey_series(self.e, sector["id"], measure["id"], limit=20)["data"]
                second = survey_series(self.e, sector["id"], measure["id"], offset=20)["data"]
                expected = sorted(zip(measure["years"], measure["values"]), reverse=True)
                self.assertEqual([(i["year"],i["value"]) for i in r["observations"] + second["observations"]], expected)
                self.assertEqual(r["unit"], measure["unit"])
                self.assertEqual(r["survey"], sector["survey"])
                self.assertTrue(r["source"]["url"].startswith("https://"))
        self.assertEqual(survey_series(self.e, "unknown", "sales")["status"], "insufficient_evidence")
        for offset in (-1, True, 1001):
            with self.assertRaises(ValueError):
                survey_series(self.e, "unknown", "sales", offset=offset)

    def test_policy_targets_are_not_actuals(self):
        r = policy_evidence(self.e, "core:Y")["data"]
        self.assertEqual(r["total"], 2)
        self.assertTrue(all(x["data"]["status"] == "Target" for x in r["observations"]))
        self.assertTrue(policy_evidence(self.e, limit=1)["data"]["truncated"])
        self.assertEqual(policy_evidence(self.e, "core:C")["status"], "insufficient_evidence")
        self.assertEqual(policy_evidence(self.e, "core:N")["data"]["observations"], [])

    def test_planning_abstention(self):
        outlook = planning_context(self.e, "outlook")
        self.assertEqual(outlook["status"], "conditional_only")
        self.assertIsNone(outlook["data"]["validated_forecast"])
        allocation = planning_context(self.e, "allocation")
        self.assertIsNone(allocation["data"]["policy_recommendation"])
        self.assertIsNone(allocation["data"]["expected_outcomes"])
        self.assertIsNone(allocation["data"]["validated_weights"])
        with self.assertRaises(ValueError):
            planning_context(self.e, "predict")
