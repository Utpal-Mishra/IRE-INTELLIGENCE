import importlib.util, pathlib, unittest
P=pathlib.Path(__file__).resolve().parents[1]/"scripts"/"acquire_enterprise_surveys.py"
spec=importlib.util.spec_from_file_location("enterprise_acquisition",P)
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
class TestCandidateCSV(unittest.TestCase):
    def test_candidate(self):
        r=mod.inspect_csv(b"sector,2023,2024\nChemicals,12,..\nDevices,4,5\n")
        self.assertEqual(r["nonempty_rows"],3)
        self.assertEqual(r["row_widths"],[3])
        self.assertEqual(r["status"],"candidate_requires_semantic_and_rights_review")
        self.assertEqual(len(r["sha256"]),64)
    def test_invalid(self):
        for raw in (b"",b"<html>not csv</html>",b"\x00bad",b"one value"):
            with self.assertRaises(ValueError): mod.inspect_csv(raw)
