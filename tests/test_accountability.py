import copy,json,pathlib,sys,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from accountability import validate_accountability
class AccountabilityTests(unittest.TestCase):
    def setUp(self): self.d=json.loads((ROOT/'data/phase0-snapshot.json').read_text())
    def test_release(self):
        validate_accountability(self.d)
        self.assertEqual(self.d['profileIntelligence']['coverage']['profile_records'],35)
        self.assertEqual(self.d['profileIntelligence']['coverage']['financial_observations'],38)
    def test_abstention(self):
        a=self.d['accountability']
        self.assertTrue(all(r['actual_jobs'] is None and r['actual_spend'] is None for r in a['projects']))
        self.assertEqual(self.d['profileIntelligence']['coverage']['exact_job_delivery'],1)
        self.assertEqual(next(r for r in a['events'] if r['id']=='stripe-stock')['basis'],'more than')
        self.assertEqual(next(r for r in a['events'] if r['id']=='doterra-open')['kind'],'opening')
    def test_fiscal(self):
        f=self.d['accountability']['fiscal']
        self.assertEqual(sum(r[1] for r in f['ownership_2025']),32942)
        self.assertEqual(f['concentration'][-1],[2025,18603,56,19526,59])
    def test_api(self):
        a=json.loads((ROOT/'api/v1/accountability.json').read_text())
        o=json.loads((ROOT/'api/v1/observations.json').read_text())
        self.assertEqual(a,dict(release=self.d['version'],snapshot=self.d['snapshot'],**self.d['accountability']))
        self.assertEqual(o['accountability'],self.d['accountability'])
    def test_reject_tampering(self):
        d=copy.deepcopy(self.d);d['accountability']['projects'][0]['actual_jobs']=1000
        with self.assertRaises(ValueError):validate_accountability(d)
