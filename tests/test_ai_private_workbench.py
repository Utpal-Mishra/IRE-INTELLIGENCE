import os
import tempfile
import unittest
from pathlib import Path
from ai_workflow.engine import EvidenceEngine, ROOT
from ai_workflow.private_workbench import dataset, generate, render


class WorkbenchTests(unittest.TestCase):
    def test_snapshot_and_private_render(self):
        e=EvidenceEngine()
        try:
            d=dataset(e)
            self.assertEqual(d["record_count"],409)
            self.assertEqual(len(d["entities"]),84)
            self.assertEqual(d["snapshot_sha256"],e.snapshot_hash)
            self.assertFalse(d["production_ready"])
            self.assertTrue(all(not r["brief"]["claims"] and r["brief"]["validated_forecast"] is None for r in d["entities"]))
            self.assertEqual(len(d["scenarios"]),9)
            self.assertTrue(all(s["status"]=="conditional_only" for s in d["scenarios"]))
            self.assertIn("connect-src 'none'",render(e))
        finally:
            e.close()

    def test_secure_output(self):
        with tempfile.TemporaryDirectory() as root:
            p=Path(root)/"private.html"
            generate(p)
            self.assertEqual(p.stat().st_mode & 0o777,0o600)
            with self.assertRaises(FileExistsError):generate(p)
            link=Path(root)/"symlink.html";link.symlink_to(p)
            with self.assertRaises(FileExistsError):generate(link)
            os.chmod(root,0o755)
            with self.assertRaises(ValueError):generate(Path(root)/"new.html")
        with self.assertRaises(ValueError):generate(ROOT/"workbench.html")
