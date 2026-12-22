import copy
import json
from pathlib import Path
import tempfile
import unittest
import zipfile
from ai_workflow.engine import EvidenceEngine
from ai_workflow.release_identity import ROOT, identity, sha256
from ai_workflow.release_ops import package,install,activate,rollback,verify_installed,inspect_archive
from ai_workflow.acceptance import review_template,labels_template,evaluate_reviews,score_labels

class ReleaseAcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.engine=EvidenceEngine()
        self.fixture=tempfile.TemporaryDirectory()
        self.root=Path(self.fixture.name)
    def tearDown(self):
        self.engine.close();self.fixture.cleanup()
    def test_release_identity_and_reproducibility(self):
        a,b=self.root/"a.zip",self.root/"b.zip"
        one=package(ROOT,"a"*40,a);two=package(ROOT,"a"*40,b)
        self.assertEqual(one,two);self.assertEqual(a.read_bytes(),b.read_bytes())
        self.assertEqual(one["snapshot_sha256"],self.engine.snapshot_hash)
        self.assertEqual(one["runtime_sha256"],identity())
        self.assertEqual(self.engine.manifest()["data"]["runtime_sha256"],identity())
        with self.assertRaises(ValueError):package(ROOT,"a"*40,a)
        with self.assertRaises(ValueError):inspect_archive(a,"0"*64)
    def test_install_switch_rollback_and_tamper(self):
        a,b=self.root/"a.zip",self.root/"b.zip";local=self.root/"local"
        ma=package(ROOT,"a"*40,a);mb=package(ROOT,"b"*40,b)
        install(a,ma["archive_sha256"],local);install(b,mb["archive_sha256"],local)
        activate(local,"a"*40);activate(local,"b"*40)
        self.assertEqual((local/"current").resolve().name,"b"*40)
        self.assertEqual(rollback(local)["current"],"a"*40)
        self.assertEqual((local/"current").resolve().name,"a"*40)
        with self.assertRaises(ValueError):install(a,ma["archive_sha256"],local)
        candidate=local/"releases"/("b"*40)
        (candidate/"ai_workflow/engine.py").write_text("tampered")
        with self.assertRaises(ValueError):activate(local,"b"*40)
        self.assertEqual((local/"current").resolve().name,"a"*40)
    def test_archive_rejects_traversal_and_member_tampering(self):
        a=self.root/"a.zip";package(ROOT,"a"*40,a)
        with zipfile.ZipFile(a,"a") as z:z.writestr("../escape","bad")
        with self.assertRaises(ValueError):inspect_archive(a,sha256(a.read_bytes()))
        b=self.root/"b.zip";package(ROOT,"b"*40,b)
        with zipfile.ZipFile(b,"a") as z:
            import warnings
            with warnings.catch_warnings():
                warnings.simplefilter("ignore");z.writestr("ai_workflow/engine.py","bad")
        with self.assertRaises(ValueError):inspect_archive(b,sha256(b.read_bytes()))
    def test_review_template_fails_closed(self):
        p=review_template(self.engine);r=evaluate_reviews(self.engine,p)
        self.assertEqual(r["status"],"review_required")
        self.assertFalse(r["production_ready"])
        self.assertEqual(r["sections"]["source_rights"]["total"],157)
        self.assertEqual(r["sections"]["comparisons"]["total"],17)
        self.assertEqual(r["sections"]["methodology"]["total"],4)
        self.assertEqual(r["sections"]["source_rights"]["recorded_approvals"],0)
        p["source_rights"][0]["decision"]="approved"
        self.assertEqual(evaluate_reviews(self.engine,p)["sections"]["source_rights"]["recorded_approvals"],0)
        p["comparisons"].pop()
        with self.assertRaises(ValueError):evaluate_reviews(self.engine,p)
    def test_review_never_auto_promotes(self):
        p=review_template(self.engine)
        # Synthetic records solely exercise schema. Never stored as approvals.
        for row in p["source_rights"]+p["comparisons"]+p["methodology"]+[p["operator_authorization"]]:
            row.update(decision="approved",reviewer="TEST FIXTURE",reviewed_on="2026-12-22",
                       evidence_reference="test-only",notes="synthetic test")
        r=evaluate_reviews(self.engine,p)
        self.assertEqual(r["status"],"records_complete_unverified")
        self.assertFalse(r["production_ready"])
        p["runtime_sha256"]="0"*64
        with self.assertRaises(ValueError):evaluate_reviews(self.engine,p)
    def test_external_label_validation(self):
        p=labels_template(self.engine)
        with self.assertRaises(ValueError):score_labels(self.engine,p)
        p.update(reviewer="TEST FIXTURE",reviewed_on="2026-12-22",independence_declared=True,provenance="synthetic testing only")
        p["cases"]=[{"query":"Modified GNI* 2025","collection":"observations","relevant_ids":["observation:gni"]}]
        with self.assertRaises(ValueError):score_labels(self.engine,p)
        p["cases"]=[{"query":"test synthetic one","collection":"observations","relevant_ids":["nonexistent"]}]
        with self.assertRaises(ValueError):score_labels(self.engine,p)
        # Exercise valid-size synthetic scorer, not evidence of independent quality.
        p["cases"]=[{"query":f"test synthetic income label {i}","collection":"observations","relevant_ids":["observation:gni"]} for i in range(20)]
        p["cases"] += [{"query":f"xyzzyplugh synthetic irrelevant {i}","collection":"observations","relevant_ids":[]} for i in range(5)]
        r=score_labels(self.engine,p)
        self.assertEqual(r["positive_count"],20);self.assertEqual(r["negative_count"],5)
        self.assertFalse(r["production_ready"])
        self.assertIn("hybrid",r["modes"])
