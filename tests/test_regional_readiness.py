import copy,json,pathlib,sys,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from regional_readiness import validate_regional
class RegionalReadinessTests(unittest.TestCase):
    def setUp(self): self.d=json.loads((ROOT/'data/phase0-snapshot.json').read_text())
    def test_release(self):
        validate_regional(self.d)
        r=self.d['regionalReadiness']
        self.assertEqual(len(r['counties']),26)
        self.assertEqual(len(r['project_links']),28)
        self.assertEqual(len(r['unassigned_projects']),3)
        self.assertEqual(len(r['water']),19)
    def test_api(self):
        r=json.loads((ROOT/'api/v1/regional-readiness.json').read_text())
        o=json.loads((ROOT/'api/v1/observations.json').read_text())
        self.assertEqual(r,dict(release=self.d['version'],snapshot=self.d['snapshot'],**self.d['regionalReadiness']))
        self.assertEqual(o['regional_readiness'],self.d['regionalReadiness'])
    def test_reject_drift(self):
        self.d['regionalReadiness']['counties'][0]['housing_q3_2026']+=1
        with self.assertRaises(ValueError): validate_regional(self.d)
