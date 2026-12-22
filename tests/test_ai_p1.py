import itertools
import unittest
from ai_workflow.engine import EvidenceEngine
from ai_workflow.analytics import GROUPS, compare_observations
from ai_workflow.benchmark import evaluate
from ai_workflow.review import report

class P1Tests(unittest.TestCase):
    def setUp(self):
        self.e=EvidenceEngine()
    def tearDown(self):
        self.e.close()
    def test_retrieval_benchmark(self):
        result=evaluate(self.e)["data"]
        modes={m["mode"]:m for m in result["modes"]}
        self.assertEqual(len(modes["hybrid"]["cases"]),24)
        self.assertGreaterEqual(modes["hybrid"]["hit_rate_at_k"],.9)
        self.assertGreaterEqual(modes["hybrid"]["mrr_at_k"],modes["lexical"]["mrr_at_k"])
        self.assertEqual(modes["hybrid"]["negative_abstention_rate"],1)
        self.assertEqual(evaluate(self.e),evaluate(self.e))
    def test_semantic_modes_and_citations(self):
        for mode in ("lexical","semantic","hybrid"):
            for r in self.e.search("clean energy fraction","observations",5,mode)["data"]:
                self.assertEqual(r,self.e.records[r["evidence_id"]])
                self.assertTrue(r["sources"])
        self.assertEqual(self.e.search("clean energy fraction","observations",mode="semantic")["data"][0]["evidence_id"],"observation:renewables")
        with self.assertRaises(ValueError):self.e.search("jobs",mode="unknown")
        self.assertEqual(self.e.ask("Predict homes built in 2030")["status"],"insufficient_evidence")
    def test_all_comparison_pairs(self):
        n=0
        for group,source,kind,ids in GROUPS:
            for a,b in itertools.combinations(ids,2):
                result=compare_observations(self.e,a,b)
                self.assertEqual(result["status"],"conditional_comparison",(a,b))
                self.assertEqual(result["data"]["group"],group)
                aa,bb=[r["data"] for r in result["data"]["observations"]]
                self.assertAlmostEqual(result["data"]["absolute_change"],bb["value"]-aa["value"])
                self.assertEqual(compare_observations(self.e,b,a)["status"],"incompatible_or_unreviewed")
                n+=1
        self.assertEqual(n,208)
        self.assertEqual(compare_observations(self.e,"poverty24","poverty25")["data"]["unit"],"percentage points")
    def test_denials(self):
        for a,b in (("dw2025","home26q3"),("fdiflow2024","fdiflowLatest25"),
                    ("fdiflowLatest25","fdiflowLatest26YTD"),("inroi2024","outroi2024"),
                    ("invest25","invest26"),("ida24","idaemp"),("rdi24","rdi"),
                    ("ghgReduction","ghgTarget"),("aiIE","aiEU"),("gni15","gni")):
            self.assertEqual(compare_observations(self.e,a,b)["status"],"incompatible_or_unreviewed",(a,b))
        row=self.e.records["observation:dw2025"]["data"]
        row["period"]="2025 Q3"
        self.assertEqual(compare_observations(self.e,"dw2024","dw2025")["status"],"incompatible_or_unreviewed")
        row["period"]="2025";row["value"]=float("nan")
        self.assertEqual(compare_observations(self.e,"dw2024","dw2025")["status"],"incompatible_or_unreviewed")
    def test_review_report_never_approves(self):
        review=report(self.e)
        self.assertEqual(review["status"],"review_required")
        data=review["data"]
        self.assertTrue(all(g["status"]=="pending" for g in data["release_gates"].values()))
        self.assertTrue(all(s["rights_decision"]=="pending" and s["reviewer"] is None and not s["document_accessed"] for s in data["rights_queue"]))
        urls={s["url"] for s in data["rights_queue"]}
        self.assertTrue(all(s["url"] in urls for s in self.e.sources.values()))
        self.assertEqual(len(urls),len(data["rights_queue"]))
        self.assertEqual(sum(r["chronological_pairs"] for r in data["comparison_groups"]),208)
