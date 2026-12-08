import importlib.util
import json
import pathlib
import unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("outlook",ROOT/"scripts/investment_outlook_seed.py")
outlook=importlib.util.module_from_spec(spec);spec.loader.exec_module(outlook)
class OutlookSeedTests(unittest.TestCase):
    def setUp(self):
        self.seed=json.loads((ROOT/"data/planning/investment_outlook_seed.json").read_text())
    def test_horizons(self):
        r=outlook.calculate(self.seed)["scenarios"]
        self.assertEqual([x["horizons"]["5"]["projects"] for x in r],[900,1288,1699])
        self.assertEqual([x["horizons"]["10"]["projects"] for x in r],[1800,2675,3669])
    def test_reconciliation(self):
        for r in outlook.calculate(self.seed)["scenarios"]:
            for n in (5,10):
                h=r["horizons"][str(n)]
                self.assertAlmostEqual(sum(x["capex_eur_bn"] for x in h["sector_capex"]),h["capex_eur_bn"])
                self.assertAlmostEqual(sum(x["capex_eur_bn"] for x in r["annual"][:n]),h["capex_eur_bn"])
    def test_bad_share(self):
        self.seed["sectors"][0]["share_pct"]+=1
        with self.assertRaises(ValueError):outlook.calculate(self.seed)
    def test_not_forecast(self):
        self.seed["status"]="official_forecast"
        with self.assertRaises(ValueError):outlook.calculate(self.seed)
