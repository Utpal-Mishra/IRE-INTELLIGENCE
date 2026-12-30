import asyncio
import copy
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from ai_workflow.engine import EvidenceEngine
from ai_workflow import acquisition as a, independent_holdout as h
from ai_workflow.orchestration import digest

# Deliberately artificial developer protocol fixtures, not independent evidence.
def fixture(e):
    d=h.template(e);d.update(reviewer="Synthetic protocol fixture",reviewed_on="2026-12-30",provenance="Developer fixture only; not independent labels",independence_declared=True,complete_relevance_labels_declared=True,salt="a"*64)
    claim={"kind":"observation","metric":"Fixture only","value":1,"unit":"fixture","period":"2025","observation_status":"Observed","evidence_ids":["observation:gni"]}
    for kind in ("retrieval","answer"):
        for i in range(25):
            d["cases"].append({"id":f"{kind}-{i}","kind":kind,"facet":h.FACETS[i%5],"query":f"synthetic protocol fixture {kind} case {i}","collection":"observations" if kind=="retrieval" else "",
            "relevant_ids":["observation:gni"] if kind=="retrieval" and i<20 else [],"expected_status":("grounded" if i<20 else "abstained") if kind=="answer" else None,
            "expected_claims":[claim.copy()] if kind=="answer" and i<20 else []})
    return d

class AcquisitionHoldoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.e=EvidenceEngine()
    @classmethod
    def tearDownClass(cls):cls.e.close()
    def test_candidate_coverage_and_no_promotion(self):
        r=a.candidates(self.e)["data"];self.assertEqual((r["candidate_total"],r["canonical_records"],r["source_pages"]),(47,409,5))
        self.assertEqual(len([x for x in r["rows"] if x["category"]=="regional"]),33)
        self.assertEqual(len({x["geography"] for x in r["rows"] if x["category"]=="regional"}),26)
        self.assertTrue(all(x["source"]["rights_url"].startswith("https://") and not x["canonical_promoted"] and x["candidate_id"] not in self.e.records for x in r["rows"]))
        self.assertEqual(len(a.candidates(self.e,"energy","Ireland")["data"]["rows"]),2)
        with self.assertRaises(ValueError):a.candidates(self.e,"fake","all")
    def test_reconciliation_separates_vintages(self):
        d=a.reconciliation(self.e)["data"];self.assertEqual(d["source_checked_groups"],2)
        self.assertEqual([x["difference_eur_million"] for x in d["groups"]],[2.3,-5138.0])
        self.assertTrue(all(x["preferred_record"] is None and not x["canonical_changed"] for x in d["groups"]))
    def test_source_discovery_no_account_import(self):
        p=a.plan(self.e)["data"];self.assertEqual(len(p["companies_missing_financials"]),22)
        self.assertEqual(p["company_accounts_imported"],0);self.assertEqual(p["matched_project_actuals_imported"],0)
        self.assertTrue(p["no_network_ingestion"])
    def test_cro_payload_owner_only_scope(self):
        d=a.cro_template(self.e);d.update(reviewer="Synthetic fixture",reviewed_on="2026-12-30",attribution="Synthetic fixture")
        r={"company_id":"analog-devices","legal_entity":"Analog Devices International Unlimited Company","cro_number":"999999","fiscal_period_end":"2024-12-31","metric":"Revenue","value":123,"currency":"EUR","filing_reference":"synthetic","register_reference":"synthetic","entity_match_basis":"previously_listed_name","entity_match_reference":"synthetic"}
        d["rows"]=[r]
        self.assertEqual(a.validate_cro(self.e,d)["status"],"structure_valid_unverified")
        self.assertEqual(a.validate_cro(self.e,d)["canonical_promoted"],0)
        new=copy.deepcopy(d);new["rows"][0].update(company_id="stripe",legal_entity="Synthetic proposed name",entity_match_basis="operator_candidate_new_entity")
        self.assertEqual(a.validate_cro(self.e,new)["new_entity_candidate_rows"],1)
        self.assertFalse(a.validate_cro(self.e,new)["ownership_verified"])
        for modify in (lambda x:x["rows"][0].update(legal_entity="Unmatched"),lambda x:x["rows"][0].update(value=True),lambda x:x["rows"][0].update(address="not allowed"),lambda x:x["rows"].append(copy.deepcopy(x["rows"][0])),lambda x:x["rows"].append({**x["rows"][0],"metric":"Total assets","cro_number":"999998"})):
            v=copy.deepcopy(d);modify(v)
            with self.assertRaises(ValueError):a.validate_cro(self.e,v)
    def test_seal_hides_expected_and_identity(self):
        d=fixture(self.e);p=h.seal(self.e,d);self.assertEqual(len(p["questions"]),50)
        self.assertEqual(p["label_commitment_sha256"],digest(d));self.assertNotIn("reviewer",p);self.assertNotIn("salt",p)
        self.assertTrue(all(set(r)=={"id","kind","facet","query","collection"} for r in p["questions"]))
        self.assertEqual(h.validate_packet(self.e,p),p["questions"])
        d["cases"][0]["relevant_ids"]=["observation:dw2025"];self.assertNotEqual(h.seal(self.e,d)["label_commitment_sha256"],p["label_commitment_sha256"])
    def test_seal_rejects_bad_schema_and_insufficient(self):
        for modify in (lambda d:d.update(runtime_sha256="0"*64),lambda d:d.update(independence_declared=False),lambda d:d["cases"].pop(),lambda d:d["cases"][1].update(query=d["cases"][0]["query"]),lambda d:d["cases"][0].update(query=h.developer_queries()[0]),lambda d:d["cases"][0].update(relevant_ids=["invented"])):
            d=fixture(self.e);modify(d)
            with self.assertRaises(ValueError):h.seal(self.e,d)
    def test_synthetic_scoring_and_replay_rejection(self):
        d=fixture(self.e);p=h.seal(self.e,d)
        rows=[({"id":r["id"],"legacy":[],"current":r["relevant_ids"]} if r["kind"]=="retrieval" else {"id":r["id"],"status":r["expected_status"],"claims":r["expected_claims"],"claim_integrity":True}) for r in d["cases"]]
        pred={"schema":1,**h.bindings(self.e),"packet_sha256":digest(p),"label_commitment_sha256":p["label_commitment_sha256"],"predictions":rows}
        # Synthetic predicted fixtures test the scorer; never presented as actual output.
        with patch.object(h,"predict",return_value=pred):
            result=asyncio.run(h.score(self.e,d,p,pred));self.assertTrue(all(result["checks"].values()));self.assertFalse(result["participant_access_enabled"]);self.assertFalse(result["independent_review_verified"])
            tampered=copy.deepcopy(pred);tampered["predictions"][0]["current"]=[]
            with self.assertRaises(ValueError):asyncio.run(h.score(self.e,d,p,tampered))
            tampered=copy.deepcopy(d);tampered["provenance"]="changed"
            with self.assertRaises(ValueError):asyncio.run(h.score(self.e,tampered,p,pred))
        bad=copy.deepcopy(pred);bad["predictions"][0]["current"]=[];bad["predictions"][-1].update(status="grounded",claims=d["cases"][25]["expected_claims"])
        result=h._metrics(d,bad);self.assertFalse(result["checks"]["answer_negative_no_claims"]);self.assertLess(result["answer"]["citation_precision"],1)
    def test_private_input_modes_and_duplicates(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"input.json";p.write_text('{"x":1}');p.chmod(0o600);self.assertEqual(h.load_private(p),{"x":1})
            p.chmod(0o644)
            with self.assertRaises(ValueError):h.load_private(p)
            p.chmod(0o600);p.write_text('{"x":1,"x":2}')
            with self.assertRaises(ValueError):h.load_private(p)
            q=Path(d)/"link";q.symlink_to(p)
            with self.assertRaises(ValueError):h.load_private(q)
        self.assertFalse(h.status(self.e)["data"]["participant_access_enabled"])
