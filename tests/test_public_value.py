import json,pathlib,sys,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from public_value import validate_public_value
class PublicValueTests(unittest.TestCase):
    def setUp(self): self.d=json.loads((ROOT/'data/phase0-snapshot.json').read_text())
    def test_release(self):
        validate_public_value(self.d)
        v=self.d['publicValue']
        self.assertEqual(len(v['sector_rows']),8)
        self.assertEqual(len(v['nationality_rows']),2)
        self.assertTrue(all(g['status']=='Not assessed' for g in v['gates'][2:]))
    def test_api(self):
        a=json.loads((ROOT/'api/v1/public-value.json').read_text())
        o=json.loads((ROOT/'api/v1/observations.json').read_text())
        self.assertEqual(a,dict(release=self.d['version'],snapshot=self.d['snapshot'],**self.d['publicValue']))
        self.assertEqual(o['public_value'],self.d['publicValue'])
    def test_reject_drift(self):
        self.d['publicValue']['sector_rows'][0]['values'][0][1]+=1
        with self.assertRaises(ValueError): validate_public_value(self.d)
