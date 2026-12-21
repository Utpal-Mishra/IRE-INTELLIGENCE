import unittest
from ai_workflow.engine import EvidenceEngine
from ai_workflow.analytics import company_profile, sector_projects, indicator_series

class AnalyticalContracts(unittest.TestCase):
    def setUp(self):
        self.e = EvidenceEngine()
    def tearDown(self):
        self.e.close()
    def test_company(self):
        result = company_profile(self.e, "analog-devices", 1)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["data"]["company_id"], "analog-devices")
        for row in result["data"]["projects"]:
            self.assertEqual(row["data"]["client"], "analog-devices")
            self.assertTrue(row["sources"])
        self.assertEqual(company_profile(self.e, "not-a-company")["status"], "insufficient_evidence")
    def test_sector(self):
        project = next(r for r in self.e.records.values() if r["collection"] == "projects")
        sector = project["data"]["sector"]
        result = sector_projects(self.e, sector, 1)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["data"]["projects"][0]["data"]["sector"], sector)
        self.assertEqual(sector_projects(self.e, "not-a-sector")["status"], "insufficient_evidence")
    def test_indicator(self):
        result = indicator_series(self.e, "gni")
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["data"]["observations"], self.e.get_indicator("Modified GNI*")["data"][:20])
    def test_bounds(self):
        for fn in (company_profile, sector_projects, indicator_series):
            for limit in (0, 21, True):
                with self.assertRaises(ValueError):
                    fn(self.e, "gni", limit)

    def test_comparison(self):
        from ai_workflow.analytics import compare_observations
        result = compare_observations(self.e, "gni24", "gni")
        self.assertEqual(result["data"]["absolute_change"], 12)
        for a,b in (("gni15","gni"),("gni","gni24"),("fdi","gni"),("gni","gni")):
            self.assertEqual(compare_observations(self.e,a,b)["status"],"incompatible_or_unreviewed")
        self.assertEqual(compare_observations(self.e,"missing","gni")["status"],"insufficient_evidence")

