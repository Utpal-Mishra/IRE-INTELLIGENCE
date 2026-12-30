import asyncio
import copy
import unittest
from ai_workflow.engine import EvidenceEngine
from ai_workflow.opportunity_intelligence import opportunity,opportunity_inventory,pathways,holdout,workbench_dataset
from ai_workflow.unified_research import plan,execute,verify_packet
from ai_workflow.unified_eval import PACKETS
from ai_workflow.models import outlook_scenario

class OpportunityTests(unittest.TestCase):
    def setUp(self):self.e=EvidenceEngine()
    def tearDown(self):self.e.close()

    def test_inventory(self):
        d=opportunity_inventory(self.e)["data"]
        self.assertEqual(len(d["leads"]),7)
        self.assertEqual(d["presence_counts"],{"unknown":6,"announced_irish_project":1})
        self.assertEqual(d["qualified_count"],0)
        self.assertEqual(d["confirmed_first_entry_count"],0)

    def test_dossier_sources_and_gates(self):
        d=opportunity(self.e,"Form Energy")["data"]
        self.assertEqual(d["track"],"expansion_context_only")
        self.assertFalse(d["first_entry_qualified"])
        self.assertIsNone(d["verified_irish_legal_entity"])
        self.assertIsNone(d["recommendation"])
        self.assertTrue(all(not r["live_checked"] for r in d["references"]))
        self.assertTrue(all(r["role"]=="verification_resource_not_company_evidence" for r in d["registry_resources"]))
        self.assertEqual(len(d["gates"]),6)
        self.assertEqual(opportunity(self.e,"form energy")["status"],"insufficient_evidence")

    def test_invalid_lead_rejected(self):
        self.e.snapshot["outlook_evidence"]["prospects"][0]["qualified"]=True
        with self.assertRaises(ValueError):opportunity_inventory(self.e)

    def test_duplicate_lead_rejected(self):
        p=self.e.snapshot["outlook_evidence"]["prospects"];p.append(p[0])
        with self.assertRaises(ValueError):opportunity_inventory(self.e)

    def test_bad_source_rejected(self):
        self.e.snapshot["outlook_evidence"]["prospects"][0]["evidence"]=["http://example.test"]
        with self.assertRaises(ValueError):opportunity_inventory(self.e)

    def test_zero_shock_matches_existing_paths(self):
        d=pathways(self.e,5,0,0)["data"]
        for p in d["paths"]:
            o=outlook_scenario(self.e,p["scenario"],5)["data"]
            self.assertEqual(p["projects"],o["projects"])
            self.assertEqual(p["capex_eur_bn"],o["capex_eur_bn"])
        self.assertIsNone(d["validated_forecast"])
        self.assertIsNone(d["prediction_interval"])

    def test_separate_shocks_and_zero_boundary(self):
        d=pathways(self.e,3,-100,25)["data"]
        for p in d["paths"]:
            self.assertEqual(p["projects"],0)
            self.assertAlmostEqual(p["capex_eur_bn"],p["baseline_capex_eur_bn"]*1.25)
        d=pathways(self.e,5,25,-100)["data"]
        self.assertTrue(all(p["capex_eur_bn"]==0 and p["projects"]>=p["baseline_projects"] for p in d["paths"]))

    def test_shock_validation(self):
        for args in ((True,0,0),(4,0,0),(3,True,0),(3,101,0),(3,0,float("nan")),(3,0,"0")):
            with self.assertRaises(ValueError):pathways(self.e,*args)

    def test_heldout_year_not_used_for_selection(self):
        b=holdout(self.e,"ida_projects")["data"]
        self.assertEqual(b["holdout_year"],2025)
        self.assertEqual(b["rolling_validation_years"],[2020,2024])
        self.assertTrue(all([r["year"] for r in c["validation_rows"]]==list(range(2020,2025)) for c in b["candidates"]))
        old=self.e.snapshot["outlook_evidence"]["projects"][-1]
        old["value"]+=10000
        a=holdout(self.e,"ida_projects")["data"]
        self.assertEqual(a["selected_model"],b["selected_model"])
        self.assertEqual(a["candidates"],b["candidates"])
        self.assertEqual(a["holdout"]["predicted"],b["holdout"]["predicted"])
        self.assertNotEqual(a["holdout"]["actual"],b["holdout"]["actual"])

    def test_housing_holdout_and_unavailable(self):
        b=holdout(self.e,"housing_completions")["data"]
        self.assertEqual(b["holdout"]["actual"],36246)
        self.assertEqual(b["selected_model"],"last_year")
        self.assertIsNone(b["validated_forecast"])
        self.assertEqual(holdout(self.e,"unavailable")["status"],"insufficient_evidence")

    def test_offline_presets(self):
        d=workbench_dataset(self.e)
        self.assertEqual(len(d["pathways"]),27)
        self.assertEqual(len(d["holdouts"]),2)
        self.assertEqual(len(d["leads"]),7)


class UnifiedTests(unittest.TestCase):
    def setUp(self):self.e=EvidenceEngine()
    def tearDown(self):self.e.close()

    def test_explicit_mixed_surface_plan(self):
        p=plan(self.e,PACKETS[0])
        self.assertEqual(len(p),6)
        self.assertEqual({r[2] for r in p},{"canonical","profile","investment","opportunity"})

    def test_valid_plan_comparison(self):
        self.assertEqual(plan(self.e,PACKETS[1])[0][-1]["status"],"conditional_comparison")

    def test_invalid_plans(self):
        for r in ([],PACKETS[0]+PACKETS[1],[PACKETS[0][0]]*2,[{"route":"send_email","args":{}}],
                  [{"route":"indicator","args":{"identifier":"Modified GNI*","period":"2025"}}],
                  [{"route":"profile","args":{"identifier":"Analog Devices"}}],
                  [{"route":"opportunity","args":{"name":"Unknown"}}],
                  [{"route":"pathways","args":{"horizon":5,"project_shock_pct":True,"capex_shock_pct":0}}]):
            with self.assertRaises(ValueError):plan(self.e,r)

    def test_reconstruct_and_tamper(self):
        p=PACKETS[0]
        expected={(s,t,str(a)):v for _,a,s,t,v in plan(self.e,p)}
        async def mock(surface,tool,args):
            if tool=="get_release_manifest":return self.e.manifest()
            return expected[surface,tool,str(args)]
        result=asyncio.run(execute(self.e,p,mock))
        self.assertTrue(verify_packet(self.e,p,result))
        tampered=copy.deepcopy(result)
        tampered["data"]["sections"][3]["payload"]["data"]["lead"]["qualified"]=True
        with self.assertRaises(ValueError):verify_packet(self.e,p,tampered)

    def test_invalid_transport_withholds_all(self):
        async def mock(surface,tool,args):
            return self.e.manifest() if tool=="get_release_manifest" else {"status":"ok"}
        r=asyncio.run(execute(self.e,PACKETS[0],mock))
        self.assertEqual(r["status"],"research_packet_withheld")
        self.assertEqual(r["data"]["sections"],[])
        self.assertEqual(r["data"]["trace"],[])
