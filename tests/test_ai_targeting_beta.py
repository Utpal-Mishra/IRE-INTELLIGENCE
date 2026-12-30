import asyncio
import copy
import unittest
from ai_workflow.engine import EvidenceEngine
from ai_workflow.targeting import action_plan, queue, inventory, workbench_dataset
from ai_workflow.beta_control import CASES, controlled_drill, review_status, review_template
from ai_workflow.unified_research import notice

class TargetingBetaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.e=EvidenceEngine()
    @classmethod
    def tearDownClass(cls): cls.e.close()
    def test_exact_mandates(self):
        f=queue(self.e,"first_entry_research","all")["data"]
        x=queue(self.e,"expansion_research","all")["data"]
        self.assertEqual(f["included_count"],6)
        self.assertEqual([r["name"] for r in x["rows"] if r["included"]],["Form Energy"])
        self.assertEqual(f["qualified_count"],0)
        self.assertFalse(f["ranked"])
        self.assertFalse(f["outreach_authorized"])
        self.assertEqual([r["name"] for r in f["rows"]], sorted([r["name"] for r in f["rows"]],key=str.casefold))
    def test_sector_excludes_other_leads(self):
        for sector in inventory(self.e)["data"]["sectors"]:
            rows=queue(self.e,"first_entry_research",sector)["data"]["rows"]
            self.assertTrue(all(not r["included"] for r in rows if r["sector"]!=sector))
        for m,s in [("guaranteed","all"),("first_entry_research","invented")]:
            with self.assertRaises(ValueError): queue(self.e,m,s)
    def test_plans_dependency_and_nonqualification(self):
        for p in workbench_dataset(self.e)["plans"]:
            self.assertFalse(p["qualified"])
            for key in ("suitability_score","investment_probability","investment_recommendation"):
                self.assertIsNone(p[key])
            if p["research_queue_eligible"]:
                self.assertEqual(len(p["actions"]),6)
                self.assertEqual(p["actions"][0]["workflow_state"],"next_research_task")
                self.assertTrue(all(a["workflow_state"]=="blocked_by_prior_review" for a in p["actions"][1:]))
                self.assertEqual(p["next_action_id"],p["actions"][0]["action_id"])
                self.assertEqual(len(set(a["action_id"] for a in p["actions"])),6)
            else:
                self.assertEqual(p["actions"],[])
                self.assertIsNone(p["next_action_id"])
    def test_action_identity_and_unknown(self):
        a=action_plan(self.e,"Lightmatter","first_entry_research")
        self.assertEqual(a,action_plan(self.e,"Lightmatter","first_entry_research"))
        self.assertEqual(action_plan(self.e,"unlisted test company","first_entry_research")["status"],"insufficient_evidence")
    def test_pending_and_unverified_approvals(self):
        d=review_template(self.e); z=review_status(self.e,d)
        self.assertEqual(z["recorded_approvals"],0)
        self.assertEqual(z["total_gates"],11)
        for r in d["reviews"]:
            r.update(decision="approved",reviewer="Synthetic test fixture",reviewed_on="2026-12-30",evidence_reference="Not actual review")
        z=review_status(self.e,d)
        self.assertEqual(z["status"],"records_complete_unverified")
        self.assertFalse(z["participant_access_enabled"])
        self.assertFalse(z["independent_review_authenticated"])
    def test_reject_review_tampering(self):
        for edit in (lambda d:d.update(snapshot_sha256="0"*64),lambda d:d.update(runtime_sha256="0"*64),lambda d:d["reviews"].pop(),lambda d:d["reviews"][0].update(reviewer="invented"),lambda d:d["reviews"][1].update(id=d["reviews"][0]["id"])):
            d=review_template(self.e);edit(d)
            with self.assertRaises(ValueError): review_status(self.e,d)
    def test_drill_scope_stop_and_redaction(self):
        calls=[]
        async def fake(req):
            calls.append(1)
            return {"status":"wrong"}
        z=asyncio.run(controlled_drill(self.e,list(CASES),True,fake))
        self.assertEqual(len(calls),1)
        self.assertEqual(z["status"],"rehearsal_failed_stopped")
        self.assertTrue(all(r["outcome"]=="skipped_after_failure" for r in z["results"][1:]))
        self.assertTrue(all(set(r)=={"case_id","outcome"} for r in z["results"]))
        for cases,ack in [(list(CASES),False),(["unknown"],True),(["unknown_lead","unknown_lead"],True),([],True)]:
            with self.assertRaises(ValueError): asyncio.run(controlled_drill(self.e,cases,ack,fake))
        self.assertEqual(len(calls),1)
    def test_negative_rehearsal_verifies_exact_notice(self):
        async def fake(req): return notice(self.e,"invalid_selection_or_missing_evidence")
        z=asyncio.run(controlled_drill(self.e,["unknown_lead"],True,fake))
        self.assertEqual(z["status"],"rehearsal_passed_review_required")
        self.assertFalse(z["participant_access_enabled"])
