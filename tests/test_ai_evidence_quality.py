import copy
import unittest
from ai_workflow.engine import EvidenceEngine
from ai_workflow.evidence_quality import report, expected_inventory
from ai_workflow.private_workbench import dataset


class EvidenceQualityTests(unittest.TestCase):
    def setUp(self):
        self.engine=EvidenceEngine()
        self.addCleanup(self.engine.close)

    def test_exact_snapshot_reconciliation(self):
        r=report(self.engine)
        d=r["data"]
        self.assertEqual(r["status"],"reconciled_review_required")
        self.assertEqual((d["declared_records"],d["indexed_records"],d["reconciled_lineage_records"],d["fts_rows"]),(409,409,409,409))
        self.assertEqual(d["comparison_pairs"],{"expected":208,"reconciled":208})
        self.assertEqual(d["issue_counts"],{"blocking":0,"review":30})
        self.assertEqual((d["source_aliases"],d["distinct_source_urls"]),(122,92))
        self.assertFalse(d["production_ready"])
        self.assertEqual(d["project_fields"]["actual_spend"],{"reported":0,"missing":35,"denominator":35})
        self.assertEqual(d["project_fields"]["actual_jobs"]["missing"],34)
        self.assertEqual(d["company_financial_coverage"]["with_any_financial_record"],5)

    def test_missing_index_record_fails(self):
        self.engine.records.pop("observation:gni")
        r=report(self.engine)
        self.assertEqual(r["status"],"integrity_failed")
        self.assertIn("declared_record_not_indexed",{i["code"] for i in r["data"]["issues"]})
        with self.assertRaisesRegex(ValueError,"reconciliation failed"):
            dataset(self.engine)

    def test_altered_payload_and_lineage_fail(self):
        r=self.engine.records["observation:gni"]
        r["data"]=copy.deepcopy(r["data"])
        r["data"]["value"]=999
        r["sources"]=[]
        d=report(self.engine)["data"]
        self.assertTrue({"record_payload_mismatch","record_lineage_mismatch"}.issubset({i["code"] for i in d["issues"]}))

    def test_unknown_fts_row_and_missing_index(self):
        self.engine.db.execute("DELETE FROM evidence WHERE evidence_id='observation:gni'")
        self.engine.db.execute("INSERT INTO evidence VALUES('undeclared','fake','fake')")
        d=report(self.engine)["data"]
        self.assertEqual(sum(i["code"]=="fts_inventory_mismatch" for i in d["issues"]),2)

    def test_linked_source_mutation_is_not_approval(self):
        self.engine.sources["core:C"]["rights_status"]="approved"
        r=report(self.engine)
        self.assertEqual(r["status"],"integrity_failed")
        self.assertIn("source_registry_mismatch",{i["code"] for i in r["data"]["issues"]})

    def test_null_not_zero(self):
        raw=copy.deepcopy(self.engine.snapshot)
        raw["profile_intelligence"]["projects"][0]["actual_spend"]=0
        expected,_=expected_inventory(raw)
        row=next(d for eid,_,d,_ in expected if eid=="project:case-ge-healthcare-2025")
        self.assertEqual(row["actual_spend"],0)

    def test_graph_source_and_edge_integrity(self):
        edge=next(iter(self.engine.graph.edges.values()))
        edge["object"]="unknown:missing"
        r=report(self.engine)
        self.assertEqual(r["status"],"integrity_failed")
        self.assertIn("relationship_lineage_mismatch",{i["code"] for i in r["data"]["issues"]})
