import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from ai_workflow.engine import EvidenceEngine,DEFAULT_SNAPSHOT
from ai_workflow.monitoring import alerts,queue,item,compare_file,compare_snapshots,PREVIEW_AS_OF,PREVIOUS_SNAPSHOT,publication_date
from ai_workflow.beta_operations import template,record,status,demo,access

class MonitoringOperationsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.e=EvidenceEngine();cls.rows=alerts(cls.e,PREVIEW_AS_OF)
    @classmethod
    def tearDownClass(cls):cls.e.close()
    def test_exact_counts_and_no_risk_claim(self):
        q=queue(self.e,PREVIEW_AS_OF,"all")["data"]
        self.assertEqual(q["category_counts"],{"lead_review":7,"delivery_evidence":35,"source_review":54,"policy_evidence":5})
        self.assertEqual(q["count"],101);self.assertEqual(len({r["id"] for r in self.rows}),101)
        self.assertFalse(q["live_monitoring"]);self.assertFalse(q["risk_assessment"])
        self.assertTrue(all(not r["investment_risk_assessed"] and not r["outreach_authorized"] for r in self.rows))
    def test_exact_date_and_release_bound_id(self):
        for d in ("2026","2026-2-2","2026-02-30",None):
            with self.assertRaises((ValueError,TypeError)):queue(self.e,d,"all")
        with self.assertRaises(ValueError):queue(self.e,PREVIEW_AS_OF,"unknown")
        a=self.rows[0]
        self.assertEqual(item(self.e,PREVIEW_AS_OF,a["id"])["data"],a)
        self.assertEqual(item(self.e,"2026-12-31",a["id"])["status"],"insufficient_evidence")
    def test_cadence_and_source_precision(self):
        future=alerts(self.e,"2027-04-01")
        self.assertEqual(sum(r["reason"]=="review_age_threshold_reached" for r in future),7)
        self.assertIsNone(publication_date("2026"));self.assertIsNone(publication_date("2026 (FY2025)"))
        src=[r for r in self.rows if r["category"]=="source_review"]
        self.assertEqual(len({r["key"] for r in src}),len(src))
    def test_delivery_missing_not_zero_or_delay(self):
        r=[r for r in self.rows if r["category"]=="delivery_evidence"]
        self.assertEqual(len(r),35)
        self.assertTrue(all("actual_spend" in x["details"]["missing_fields"] for x in r))
        self.assertTrue(all(not x["investment_risk_assessed"] for x in r))
    def test_identical_and_hash_mismatch(self):
        q=compare_file(self.e,DEFAULT_SNAPSHOT,PREVIOUS_SNAPSHOT)["data"]
        self.assertTrue(q["identical_bytes"]);self.assertEqual(q["record_changes"],[])
        with self.assertRaises(ValueError):compare_file(self.e,DEFAULT_SNAPSHOT,"0"*64)
    def test_changed_local_fixture_not_real_world_revision(self):
        x=copy.deepcopy(self.e.snapshot);x["observations"][0]["caveat"]+=" Synthetic test fixture only."
        raw=json.dumps(x).encode()
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"synthetic.json";p.write_bytes(raw)
            q=compare_file(self.e,p,hashlib.sha256(raw).hexdigest())["data"]
        self.assertIn("observations",q["changed_sections"]);self.assertFalse(q["real_world_change_verified"])
        self.assertEqual(q["record_changes"][0]["evidence_id"],"observation:"+x["observations"][0]["id"])
        self.assertFalse(q["canonical_promotion"])
    def test_demo_stop_feedback_no_authority(self):
        d=demo(self.e)
        self.assertEqual(d["stop_checkpoint"]["rehearsal_state"],"stop_and_investigate")
        self.assertEqual(d["final_checkpoint"]["open_critical_rehearsal_issues"],0)
        self.assertEqual(sorted(r["state"] for r in d["final_checkpoint"]["rehearsal_issues"]),["closed","open"])
        self.assertFalse(d["final_checkpoint"]["participant_access_enabled"])
        self.assertFalse(d["final_checkpoint"]["real_operational_incidents_assessed"])
    def test_no_unauthenticated_participant_access(self):
        for role in ("participant","admin","operator","developer","reviewer"):
            for action in ("enrol","publish","send_email","activate_release"):
                self.assertEqual(access(role,action)["decision"],"denied")
        self.assertFalse(access("operator","open")["authenticated"])
    def test_role_transitions_and_acknowledgement(self):
        doc=template(self.e)
        with self.assertRaises(ValueError):record(self.e,doc,"operator","open","usability")
        with self.assertRaises(ValueError):record(self.e,doc,"developer","open","usability",acknowledged=True)
        a=record(self.e,doc,"operator","open","access_boundary",acknowledged=True)
        issue=a["events"][0]["issue_id"]
        with self.assertRaises(ValueError):record(self.e,a,"reviewer","verify","access_boundary",issue,True)
        with self.assertRaises(ValueError):record(self.e,a,"operator","triage","source_gap",issue,True)
        self.assertEqual(doc["events"],[])
    def test_tamper_cross_release_and_free_text(self):
        doc=demo(self.e)["journal"]
        for edit in (lambda d:d.update(runtime_sha256="0"*64),lambda d:d["events"][0].update(action="close"),lambda d:d["events"][0].update(text="arbitrary"),lambda d:d["events"].pop(0)):
            x=copy.deepcopy(doc);edit(x)
            with self.assertRaises(ValueError):status(self.e,x)
