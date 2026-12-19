import copy, json, pathlib, sys, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from historical_impact import validate_historical
class HistoricalImpactTests(unittest.TestCase):
    def setUp(self): self.d=json.loads((ROOT/'data/phase0-snapshot.json').read_text())
    def test_complete_reconciled(self): self.assertEqual(validate_historical(self.d),342)
    def test_preserves_vintages(self):
        self.assertEqual(next(r[4] for r in self.d['metrics'] if r[0]=='dw2025'),36246)
        self.assertEqual(self.d['historicalImpact']['housing']['annual'][-1][-1],36215)
        self.assertEqual(self.d['historicalImpact']['housing']['quarterly'][-1][:2],[2026,3])
    def test_rejects_mirror_drift(self):
        d=copy.deepcopy(self.d); d['historicalImpact']['housing']['quarterly'][-1][-1]=0
        with self.assertRaises(ValueError): validate_historical(d)
    def test_api_parity(self):
        o=json.loads((ROOT/'api/v1/observations.json').read_text()); h=json.loads((ROOT/'api/v1/historical-impact.json').read_text())
        self.assertEqual(o['historical_impact'],self.d['historicalImpact'])
        self.assertEqual(h,dict(release=self.d['version'],snapshot=self.d['snapshot'],**self.d['historicalImpact']))
