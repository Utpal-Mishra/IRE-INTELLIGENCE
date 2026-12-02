import unittest,json,importlib.util,pathlib
spec=importlib.util.spec_from_file_location("refresh",pathlib.Path(__file__).resolve().parents[1]/"scripts"/"refresh.py")
refresh=importlib.util.module_from_spec(spec);spec.loader.exec_module(refresh)
def fixture():
    return {"class":"dataset","version":"2.0","id":["time"],"size":[2],"dimension":{"time":{"category":{"index":{"2025Q1":0,"2025Q2":1}}}},"value":[1,None]}
class TestValidation(unittest.TestCase):
    def test_valid(self):
        _,c=refresh.validate(json.dumps(fixture()).encode());self.assertEqual(c["numeric_observations"],1)
    def test_bad_shape(self):
        d=fixture();d["size"]=[3]
        with self.assertRaises(ValueError):refresh.validate(json.dumps(d).encode())
    def test_null(self):
        d=fixture();d["value"]=[None,None]
        with self.assertRaises(ValueError):refresh.validate(json.dumps(d).encode())
    def test_bad_value(self):
        d=fixture();d["value"]=["1",None]
        with self.assertRaises(ValueError):refresh.validate(json.dumps(d).encode())
    def test_sparse(self):
        d=fixture();d["value"]={"1":2};_,c=refresh.validate(json.dumps(d).encode());self.assertEqual(c["numeric_observations"],1)
if __name__=="__main__":unittest.main()
