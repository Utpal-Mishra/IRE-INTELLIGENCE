import copy
import unittest
from ai_workflow.engine import EvidenceEngine
from ai_workflow.answer_review import template, validate, FIELDS
from ai_workflow.orchestration import observation_claim


class ReviewLabelsTests(unittest.TestCase):
    def setUp(self):
        self.e=EvidenceEngine()
        self.addCleanup(self.e.close)
        self.doc=template(self.e)
        self.doc.update(reviewer="Synthetic test reviewer",provenance="synthetic validation only",reviewed_on="2026-12-30",independence_declared=True)
        obs=[r for r in self.e.records.values() if r["collection"]=="observations"][:20]
        for n,r in enumerate(obs):
            c=observation_claim(r)
            self.doc["cases"].append({"question":f"synthetic label validation {n}","expected_status":"grounded",
                                      "expected_claims":[{k:c[k] for k in FIELDS}]})
        self.doc["cases"].extend({"question":f"synthetic negative {n}","expected_status":"abstained","expected_claims":[]} for n in range(5))

    def test_validate_shape_only(self):
        self.assertEqual(len(validate(self.e,self.doc)),25)

    def test_reject_stale_identity(self):
        self.doc["runtime_sha256"]="0"*64
        with self.assertRaises(ValueError):validate(self.e,self.doc)

    def test_reject_developer_fixture(self):
        self.doc["cases"][0]["question"]="What was Modified GNI* in 2025?"
        with self.assertRaises(ValueError):validate(self.e,self.doc)

    def test_reject_unverified_or_missing_labels(self):
        for bad in (dict(self.doc,independence_declared=False),dict(self.doc,cases=[])):
            with self.assertRaises(ValueError):validate(self.e,bad)
        bad=copy.deepcopy(self.doc);bad["cases"][0]["expected_claims"][0]["value"]=True
        with self.assertRaises(ValueError):validate(self.e,bad)
