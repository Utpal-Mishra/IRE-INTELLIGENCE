import json,pathlib,sys,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from profile_intelligence import build_profiles
class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.d=json.loads((ROOT/"data/phase0-snapshot.json").read_text())
        self.p=build_profiles(self.d)
    def test_build(self):
        self.assertEqual(self.p,self.d["profileIntelligence"])
        self.assertEqual(self.p["coverage"]["profile_records"],35)
        self.assertIsNone(self.p["coverage"]["universe_total"])
    def test_links_and_no_duplicate(self):
        rows=self.p["projects"]; ids={r["id"] for r in rows}
        self.assertEqual(len(ids),len(rows))
        self.assertEqual(sorted(r for c in self.p["clients"] for r in c["projects"]),sorted(ids))
        self.assertEqual(sorted(r for c in self.p["themes"] for r in c["projects"]),sorted(ids))
        self.assertNotIn("case-analog-devices-2023-05-15",ids)
        self.assertEqual(sum(r["id"]=="adi-2023" for r in rows),1)
        self.assertEqual(sum(r["id"]=="qcom-2026" for r in rows),1)
    def test_evidence_and_outcomes(self):
        for r in self.p["projects"]:
            self.assertIn(r["source"],self.p["sources"])
            self.assertIn(r["latest_source"],self.p["sources"])
            self.assertIsNone(r["actual_spend"])
            if r["actual_jobs"] is not None:self.assertEqual((r["actual_jobs"],r["planned_jobs"]),(250,250))
        self.assertEqual(self.p["coverage"]["exact_job_delivery"],1)
        self.assertEqual(self.p["coverage"]["approximate_delivery"],1)
        manna=next(r for r in self.p["projects"] if r["id"]=="fund-manna")
        self.assertEqual(manna["geography"],"Ireland and US")
        self.assertIsNone(manna["planned_jobs"])
    def test_finance_and_scope(self):
        adi=next(c for c in self.p["clients"] if c["id"]=="analog-devices")
        self.assertEqual(len(adi["financials"]),9)
        self.assertTrue(all(x["metric"]=="Property, plant and equipment" for x in adi["financials"] if x["geography"]=="Ireland"))
        lly=next(c for c in self.p["clients"] if c["id"]=="eli-lilly-and-company")
        tax=next(x for x in lly["financials"] if x["geography"]=="Ireland")
        self.assertEqual(tax["value"],6600);self.assertIn("prior-year",tax["note"])
    def test_published_grain(self):
        self.assertEqual(len(self.p["surveySectors"]),30)
        agriculture=[r for r in self.p["surveySectors"] if r["name"].startswith("Agriculture")]
        self.assertEqual(len(agriculture),2)
        self.assertTrue(all(len(r["measures"])==1 for r in agriculture))
        for r in self.p["surveySectors"]:
            self.assertNotIn("projects",r)
            for x in r["measures"]:
                t=next(t for t in self.d["enterpriseEvidence"]["tables"] if t["id"]==x["id"])
                self.assertEqual(x["values"],next(y["values"] for y in t["rows"] if y["sector"]==r["name"]))
