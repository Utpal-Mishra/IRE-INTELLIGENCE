import json,pathlib,sys,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from resilience import validate_resilience
class ResilienceTests(unittest.TestCase):
    def setUp(self): self.d=json.loads((ROOT/'data/phase0-snapshot.json').read_text())
    def test_release(self):
        validate_resilience(self.d)
        self.assertEqual(len(self.d['resilience']['exposures']),11)
        self.assertEqual(sum(e['scenario'] for e in self.d['resilience']['exposures']),9)
    def test_api(self):
        a=json.loads((ROOT/'api/v1/resilience.json').read_text())
        o=json.loads((ROOT/'api/v1/observations.json').read_text())
        self.assertEqual(a,dict(release=self.d['version'],snapshot=self.d['snapshot'],**self.d['resilience']))
        self.assertEqual(o['resilience'],self.d['resilience'])
    def test_reject_drift(self):
        self.d['resilience']['exposures'][0]['total']+=1
        with self.assertRaises(ValueError): validate_resilience(self.d)
