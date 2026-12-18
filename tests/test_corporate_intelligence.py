import json,pathlib,sys,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from build import validate_corporate
class Corporate(unittest.TestCase):
    def setUp(self): self.c=json.loads((ROOT/"data/phase0-snapshot.json").read_text())["corporateIntelligence"]
    def test_valid(self): validate_corporate(self.c)
    def test_no_exact_approximation(self):
        r=next(r for r in self.c["delivery"] if r["id"]=="dex-2024");r["actual"]=500
        with self.assertRaises(ValueError): validate_corporate(self.c)
    def test_no_unverified_parent(self):
        self.c["entities"][0]["direct_parent"]="Unsupported"
        with self.assertRaises(ValueError): validate_corporate(self.c)
    def test_no_potential_closed(self):
        r=next(r for r in self.c["funding"] if r["id"]=="equal1");r["status"]="closed_reported"
        with self.assertRaises(ValueError): validate_corporate(self.c)
    def test_no_duplicate_cohort(self):
        self.c["delivery"].append(self.c["delivery"][0])
        with self.assertRaises(ValueError): validate_corporate(self.c)
