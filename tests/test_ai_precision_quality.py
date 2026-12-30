import copy
import unittest
from ai_workflow.engine import EvidenceEngine
from ai_workflow.precision_benchmark import evaluate
from ai_workflow.intelligence_quality import coverage,source_portfolio,conflicts,explain
from ai_workflow.decision_evaluation import template,validate_review

class IntelligenceQualityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.e=EvidenceEngine()
    @classmethod
    def tearDownClass(cls):cls.e.close()
    def test_benchmark_nonregression_and_scope_cases(self):
        r=evaluate(self.e)
        for group in ("original","scope_challenge"):
            old,new=[x for x in r["rows"] if x["group"]==group]
            for k in ("mrr_at_5","macro_recall_at_5","macro_label_precision_at_5","negative_abstention_rate"):self.assertGreaterEqual(new[k],old[k])
            self.assertEqual(new["macro_recall_at_5"],1)
            self.assertEqual(new["negative_abstention_rate"],1)
    def test_scope_and_geography(self):
        for q,coll,ids in [("Medtronic Ireland property plant equipment 2025","financials",["financial:medtronic:6"]),("Galway City housing completions 2026 Q3","observations",["observation:la6"]),("Dexcom revenue Ireland 2025","financials",[]),("IDA client employment 2025 Q4","observations",[])]:
            self.assertEqual([x["evidence_id"] for x in self.e.search(q,coll)["data"]],ids)
    def test_retrieval_cannot_make_claim(self):
        d=explain(self.e,"Medtronic Ireland property plant equipment 2025","financials")["data"]
        self.assertFalse(d["answer_supported"]);self.assertEqual(d["claims"],[]);self.assertIsNone(d["confidence_probability"])
        self.assertTrue(d["dropped_from_legacy_top5"])
        with self.assertRaises(ValueError):explain(self.e,"FDI","unknown")
    def test_coverage_denominators(self):
        d=coverage(self.e)["data"];s=d["summary"]
        self.assertEqual((s["selected_companies"],s["companies_with_financials"],s["companies_with_irish_financials"]),(27,5,4))
        self.assertEqual((s["counties"],s["counties_with_selected_water_rows"]),(26,4))
        self.assertEqual((s["survey_profiles"],s["survey_series"],s["survey_cells"],s["survey_missing_cells"]),(30,94,1660,109))
        self.assertEqual(s["project_fields"]["actual_spend"]["missing"],35)
        self.assertTrue(all(not r["site_feasibility_verified"] for r in d["counties"]))
    def test_source_aliases_and_proposals(self):
        d=source_portfolio(self.e)["data"]
        self.assertEqual((d["canonical_source_aliases"],d["distinct_canonical_urls"]),(122,92))
        self.assertEqual(d["publisher_groups"][0]["distinct_urls"],37)
        self.assertEqual(d["new_sources_ingested"],0)
        self.assertTrue(all(not r["acquisition_authorized"] for r in d["proposals"]))
    def test_conflict_retains_alternatives(self):
        d=conflicts(self.e)["data"];self.assertEqual(len(d["groups"]),2);self.assertEqual(d["confirmed_conflicts"],0)
        self.assertTrue(all(g["preferred_record"] is None and len(g["records"])==2 and all(r["sources"] for r in g["records"]) for g in d["groups"]))
    def test_operator_review_never_authorizes_access(self):
        d=template(self.e);self.assertEqual(validate_review(self.e,d)["recorded_usable"],0)
        d.update(reviewer="Synthetic test fixture",reviewed_on="2026-12-30",independence_declared=True)
        for r in d["tasks"]:r.update(decision="usable",evidence_reference="Synthetic test fixture only")
        s=validate_review(self.e,d);self.assertEqual(s["recorded_usable"],9);self.assertFalse(s["participant_access_enabled"])
        for edit in (lambda x:x.update(snapshot_sha256="0"*64),lambda x:x["tasks"].pop(),lambda x:x["tasks"][0].update(criterion="changed")):
            x=copy.deepcopy(d);edit(x)
            with self.assertRaises(ValueError):validate_review(self.e,x)
