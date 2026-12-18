import copy,json,pathlib,sys,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from build import validate_enterprise
class Review(unittest.TestCase):
    def setUp(self): self.e=json.loads((ROOT/"data/phase0-snapshot.json").read_text())["enterpriseEvidence"]
    def test_reconciles(self): validate_enterprise(self.e)
    def test_rejects_out_of_vintage(self):
        self.e["tables"][0]["years"].append(2025)
        with self.assertRaises(ValueError): validate_enterprise(self.e)
    def test_rejects_wrong_total(self):
        self.e["tables"][-1]["rows"][0]["values"][-1]+=1
        with self.assertRaises(ValueError): validate_enterprise(self.e)
    def test_suppression_preserved(self):
        self.assertTrue(any(v is None for t in self.e["tables"] for r in t["rows"] for v in r["values"]))
