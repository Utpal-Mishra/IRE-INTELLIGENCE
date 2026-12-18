import json,pathlib,sys,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from predictive_intelligence import build_predictive,experiment,tail
class Predictive(unittest.TestCase):
    def setUp(self): self.d=json.loads((ROOT/"data/phase0-snapshot.json").read_text())
    def test_exact_reproduction(self): self.assertEqual(self.d["predictiveIntelligence"],build_predictive(self.d))
    def test_no_selection_holdout_leakage(self):
        for r in self.d["predictiveIntelligence"]["series"]:
            for x in r["results"]:
                if x["holdout"]: self.assertLessEqual(x["selection_target_years"][1],x["holdout_origin"])
    def test_missing_and_negative_tail(self):
        self.assertEqual(tail([2020,2021,2022,2023],[1,None,3,4],2020),[(2022,3),(2023,4)])
        self.assertEqual(tail([2020,2021],[1,-1],2020),[])
    def test_withhold_large_holdout_error(self):
        x=experiment(list(range(2000,2025)),[100]*24+[1000],1,8,.15)
        self.assertEqual(x["reason"],"holdout_error_exceeds_gate")
        self.assertIsNone(x["point"])
    def test_no_long_horizon(self):
        for r in self.d["predictiveIntelligence"]["series"]:
            x=r["results"][-1]
            self.assertEqual(x["horizon"],10);self.assertIsNone(x["point"])
    def test_eligible_range(self):
        for r in self.d["predictiveIntelligence"]["series"]:
            for x in r["results"]:
                if x["status"]=="screened_benchmark":
                    self.assertLessEqual(x["error_range"][0],x["point"]); self.assertGreaterEqual(x["error_range"][1],x["point"])
                else: self.assertIsNone(x["point"]);self.assertIsNone(x["error_range"])
    def test_holdout_value_cannot_change_selection(self):
        a=experiment(list(range(2000,2025)),list(range(100,125)),5,8,.25)
        b=experiment(list(range(2000,2025)),list(range(100,124))+[1000],5,8,.25)
        self.assertEqual(a["models"],b["models"]);self.assertEqual(a["selected"],b["selected"])
