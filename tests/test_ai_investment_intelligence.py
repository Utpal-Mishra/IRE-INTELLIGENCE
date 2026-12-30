import unittest
from ai_workflow.engine import EvidenceEngine
from ai_workflow.investment_intelligence import (corporate, delivery, regional, regional_inventory,
                                                sector, overview, workbench_dataset)


class InvestmentIntelligenceTests(unittest.TestCase):
    def setUp(self):
        self.e=EvidenceEngine()

    def tearDown(self):
        self.e.close()

    def test_inventory_reconciles(self):
        d=workbench_dataset(self.e)
        self.assertEqual(len(d["corporate"]),27)
        self.assertEqual(sum(r["financial_record_count"] for r in d["corporate"]),38)
        self.assertEqual(sum(len(r["series"]) for r in d["corporate"]),14)
        self.assertEqual(sum(len(s["adjacent_year_changes"]) for r in d["corporate"] for s in r["series"]),24)
        self.assertEqual(len(d["delivery"]),35)
        self.assertEqual(sum(len(r["events"]) for r in d["delivery"]),14)
        self.assertEqual(len(d["regional"]),34)
        self.assertEqual(sum(r.get("water_count",0) for r in d["regional"]),19)
        self.assertEqual(len(d["survey"]),94)
        self.assertFalse(overview(self.e)["production_ready"])

    def test_financial_scope_and_arithmetic(self):
        d=corporate(self.e,"analog-devices")["data"]
        groups={(s["geography"],s["metric"]):s for s in d["series"]}
        self.assertEqual(set(groups),{("Global","Revenue"),("Europe","Revenue"),("Ireland","Property, plant and equipment")})
        irish=groups["Ireland","Property, plant and equipment"]
        self.assertEqual(irish["observations"][-1]["data"]["value"],651.33)
        self.assertEqual(irish["adjacent_year_changes"][-1]["absolute_change"],25.672)
        self.assertIn("not annual capex",irish["definition"])
        self.assertFalse(d["irish_profit_available"])
        self.assertFalse(d["group_ownership_inferred"])

    def test_financial_unknown_and_issuer_definitions(self):
        self.assertTrue(corporate(self.e,"stripe")["data"]["no_financial_records"])
        self.assertEqual(corporate(self.e,"Analog Devices")["status"],"insufficient_evidence")
        d=corporate(self.e,"medtronic")["data"]
        irish=next(s for s in d["series"] if s["geography"]=="Ireland" and s["metric"]=="Net sales")
        self.assertIn("customer location",irish["definition"])

    def test_financial_vintage_mismatch_and_duplicate_rejected(self):
        c=self.e.snapshot["profile_intelligence"]["clients"][0]
        c["financials"][1]["year"]=c["financials"][0]["year"]
        with self.assertRaises(ValueError):corporate(self.e,c["id"])

    def test_exact_delivery_approximation_stock_and_funding(self):
        f=delivery(self.e,"freu-2024")["data"]
        self.assertEqual(f["matched_jobs_ratio"]["percent"],100)
        self.assertEqual(len(f["events"]),2)
        for id in ("freu-2026","dex-2024","stripe-2021","doterra-2020","oas-2026","fund-equal1"):
            d=delivery(self.e,id)["data"]
            self.assertIsNone(d["matched_jobs_ratio"])
            self.assertIsNone(d["investment_return"])
        self.assertEqual(delivery(self.e,"dex-2024")["data"]["jobs_assessment"],"approximate_reported")
        self.assertEqual(delivery(self.e,"fund-equal1")["data"]["jobs_assessment"],"not_a_project")
        self.assertEqual(delivery(self.e,"freu-2026")["data"]["events"],[])

    def test_delivery_source_mismatch_fails(self):
        c=self.e.snapshot["corporate_intelligence"]["delivery"][0]
        c["actual"]=251
        with self.assertRaises(ValueError):delivery(self.e,c["id"])

    def test_no_ratio_without_matching_exact_event(self):
        for event in self.e.snapshot["accountability"]["events"]:
            if event["id"]=="freu-filled":event["basis"]="reported stock"
        self.assertIsNone(delivery(self.e,"freu-2024")["data"]["matched_jobs_ratio"])

    def test_region_county_grain(self):
        inv=regional_inventory(self.e)
        self.assertEqual(inv["mapped_projects"],28)
        self.assertEqual(len(inv["unmapped"]),7)
        self.assertEqual(inv["authority_count"],31)
        self.assertEqual(regional(self.e,"county","West")["status"],"insufficient_evidence")
        self.assertEqual(regional(self.e,"region","Galway")["status"],"insufficient_evidence")
        d=regional(self.e,"region","West")["data"]
        self.assertEqual(len(d["series"]),2)
        self.assertTrue(all(len(s["observations"])==9 for s in d["series"]))
        self.assertIsNone(d["site_feasibility"])
        c=regional(self.e,"county","Galway")["data"]
        self.assertTrue(c["housing"]["reconciled"])
        self.assertTrue(all(r["site_capacity"] is None for r in c["infrastructure_registers"]))

    def test_bad_county_link_fails(self):
        self.e.snapshot["regional_readiness"]["project_links"][0]["county"]="Dublin"
        with self.assertRaises(ValueError):regional_inventory(self.e)

    def test_duplicate_authority_fails(self):
        self.e.snapshot["regional_readiness"]["counties"][0]["authority_ids"].append("la20")
        with self.assertRaises(ValueError):regional_inventory(self.e)

    def test_county_total_drift_fails(self):
        self.e.snapshot["regional_readiness"]["counties"][0]["housing_q3_2026"]+=1
        with self.assertRaises(ValueError):regional(self.e,"county","Dublin")

    def test_survey_scope_and_null(self):
        a=sector(self.e,"absei:modern-manufacturing","sales")["data"]
        self.assertEqual(a["observations"][-1]["year"],2024)
        b=sector(self.e,"aes:medical-devices","aes_total")["data"]
        self.assertEqual(b["observations"][-1]["year"],2025)
        self.assertIsNone(b["crosswalk"])
        self.assertIsNone(a["regional_estimate"])
        self.assertEqual(sector(self.e,"aes:medical-devices","sales")["status"],"insufficient_evidence")
        n=sector(self.e,"absei:food-drink-primary-production","employment")["data"]
        self.assertGreater(n["missing_count"],0)
        self.assertTrue(any(x["value"] is None for x in n["observations"]))

    def test_survey_duplicate_year_fails(self):
        m=self.e.snapshot["profile_intelligence"]["surveySectors"][0]["measures"][0]
        m["years"][1]=m["years"][0]
        with self.assertRaises(ValueError):sector(self.e,"absei:food-drink-primary-production","sales")
