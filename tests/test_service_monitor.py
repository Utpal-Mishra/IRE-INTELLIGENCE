import unittest, hashlib, json, importlib.util, pathlib
spec=importlib.util.spec_from_file_location("monitor",pathlib.Path(__file__).resolve().parents[1]/"scripts/service_monitor.py")
monitor=importlib.util.module_from_spec(spec);spec.loader.exec_module(monitor)
class MonitorTests(unittest.TestCase):
    def fixture(self):
        d={"version":"test","snapshot":"2026-12-08","metrics":[["x","Metric","Domain","2025",1,"count","Observed","A","note"]],"sources":{"A":["Pub","Release","2026","https://example.org"]}}
        html=('<script id="dataset" type="application/json">'+json.dumps(d)+'</script>').encode()
        manifest={"version":"test","snapshot":d["snapshot"],"html_sha256":hashlib.sha256(html).hexdigest(),"observations":1,"sources":1}
        api={"release":"test","snapshot":d["snapshot"],"sources":d["sources"],"observations":[dict(id="x",metric="Metric",domain="Domain",period="2025",value=1,unit="count",status="Observed",source_id="A",source_url="https://example.org",caveat="note")]}
        return html,manifest,api
    def test_match(self):
        self.assertEqual(monitor.validate(*self.fixture())["observations"],1)
    def test_bad_hash(self):
        h,m,a=self.fixture()
        with self.assertRaises(ValueError):monitor.validate(h+b"x",m,a)
    def test_release_mismatch(self):
        h,m,a=self.fixture();a["release"]="other"
        with self.assertRaises(ValueError):monitor.validate(h,m,a)
    def test_data_mismatch(self):
        h,m,a=self.fixture();a["observations"][0]["value"]=2
        with self.assertRaises(ValueError):monitor.validate(h,m,a)
