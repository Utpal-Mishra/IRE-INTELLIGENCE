import copy
import json
from pathlib import Path
import tempfile
import unittest
from ai_workflow.engine import EvidenceEngine
from ai_workflow import acquisition_live as a, reviewer_handoff as h, acquisition
from ai_workflow.acquisition_live_data import CRO_EXTRACT
from ai_workflow.orchestration import digest

class ActualAcquisitionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.e=EvidenceEngine()
    @classmethod
    def tearDownClass(cls): cls.e.close()
    def test_exact_cro_metadata_and_no_account_values(self):
        x=a.reconcile_cro(self.e);self.assertEqual(len(x['registry']),44);self.assertEqual(len(x['filings']),41)
        reg={r['company_num']:r for r in x['registry']}
        self.assertEqual(reg['684880']['company_name'],'DEDALUS HEALTHCARE IRELAND LIMITED')
        self.assertEqual(reg['580201']['company_status'],'Dissolved PostMerger')
        self.assertEqual(reg['660578']['company_status'],'Liquidation')
        self.assertEqual(len({r['submission_num'] for r in x['filings']}),41)
        self.assertTrue(all(r['company_name']==reg[r['company_num']]['company_name'] and r['exact_register_match'] and not r['financial_values_acquired'] and not r['document_downloaded'] for r in x['filings']))
        self.assertEqual(x['selected_extract_sha256'],digest(CRO_EXTRACT))
    def test_registry_tamper_and_unknown_query_rejected(self):
        for mutate in (lambda d:d['registry'][0].update(company_name='wrong'),lambda d:d['filings'][0].update(company_num='42'),lambda d:d['filings'].append(d['filings'][0]),lambda d:d['queries'][0].update(url='https://opendata.cro.ie/api/3/action/datastore_search_sql?sql=SELECT%20fake'),lambda d:d['registry'][0].update(address='not allowed'),lambda d:d['filings'][0].update(submissions_accounts_to_date='2025-01-01T00:00:00')):
            y=copy.deepcopy(CRO_EXTRACT);mutate(y)
            with self.assertRaises(ValueError): a.reconcile_cro(self.e,y)
    def test_actual_cbcr_scope_zero_and_native_units(self):
        rows=a.fact_rows(self.e);self.assertEqual(len(rows),38)
        self.assertEqual(len([r for r in rows if r['category']=='irish_cbcr']),18)
        for cid,value,unit in [('ericsson',2250774366,'SEK'),('qualcomm',138319477,'USD'),('novo-nordisk',1620,'DKK million')]:
            x=next(r for r in rows if r['company_id']==cid and r['metric']=='CbCR revenue')
            self.assertEqual((x['value'],x['unit'],x['geography']),(value,unit,'Ireland'))
        self.assertEqual(next(r['value'] for r in rows if r['company_id']=='qualcomm' and r['metric']=='CbCR income tax paid'),0)
        self.assertFalse(any(r['company_id']=='astellas-ireland' for r in rows))
        self.assertTrue(all(r['geography']=='Global' for r in rows if r['category']=='global_financial'))
    def test_delivery_source_scope_and_no_double_count(self):
        rows=[r for r in a.fact_rows(self.e) if r['category']=='delivery']; self.assertEqual(len(rows),5)
        r=next(r for r in rows if r['status']=='exact_reported_cohort_candidate');self.assertEqual((r['project_id'],r['value'],r['period_end']),('datavant-2025',100,'2026-04-29'))
        self.assertEqual(len([r for r in rows if r['status']=='exact_reported_cohort_candidate']),1)
        self.assertTrue(all(not r['canonical_promoted'] for r in rows)); self.assertIsNone(self.e.records['project:datavant-2025']['data']['actual_jobs'])
    def test_coverage_counts_exclude_cro_metadata_and_approx_spend(self):
        r=a.report(self.e);s=r['summary'];self.assertEqual([s[k] for k in ('baseline_financial_companies','candidate_financial_companies','baseline_irish_financial_companies','candidate_irish_financial_companies')],[5,12,4,7]);self.assertEqual([s[k] for k in ('baseline_exact_jobs_projects','candidate_exact_jobs_projects','canonical_actual_spend_projects')],[1,2,0])
        self.assertEqual((s['registry_missing_company_coverage'],s['filing_missing_company_coverage'],s['missing_company_denominator']),(21,19,22));self.assertEqual(s['cro_financial_amounts_acquired'],0)
        self.assertEqual(r['remaining_registry_gap'],['Levels']);self.assertEqual((len(r['purchase_shortlist']),r['estimated_shortlist_cost_eur']),(18,45.0))
        self.assertTrue(all(x['cro_number'] not in {'580201','633514','662127','660578','683776','698194'} for x in r['purchase_shortlist']))
        self.assertEqual(len(self.e.records),409);self.assertEqual(len(acquisition.rows(self.e)),47)
    def test_review_inventory_and_pending_gates(self):
        i=h.inventory(self.e);s=h.review_status(self.e);self.assertEqual(len(i),170);self.assertEqual(s['pending'],170);self.assertEqual(s['beta_gates_total'],11);self.assertEqual(s['beta_gates_recorded'],0)
        self.assertTrue(all(r['candidate_id'] not in self.e.records for r in i));self.assertFalse(s['participant_access_enabled'])
    def test_review_validation_not_approval(self):
        d=h.review_template(self.e);d.update(reviewer='Developer test fixture',reviewed_on='2026-12-30',independence_declared=True)
        d['items'][0].update(decision='accept_candidate',source_rights='confirmed_for_intended_use',evidence_reference='synthetic fixture only',reason='synthetic fixture only')
        s=h.review_status(self.e,d);self.assertEqual(s['decisions_recorded'],1);self.assertEqual(s['canonical_promoted'],0);self.assertFalse(s['independent_review_authenticated']);self.assertFalse(s['participant_access_enabled'])
        for mutate in (lambda x:x.update(runtime_sha256='0'*64),lambda x:x['items'][0].update(record_sha256='0'*64),lambda x:x['items'][0].update(source_rights='pending'),lambda x:x['items'][1].update(decision='reject'),lambda x:x['items'].pop()):
            y=copy.deepcopy(d);mutate(y)
            with self.assertRaises(ValueError):h.review_status(self.e,y)
    def test_export_private_handoff_exact_blank_labels(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'review'; r=h.export(self.e,path);self.assertEqual(r['files'],10)
            self.assertEqual(path.stat().st_mode&0o777,0o700)
            self.assertTrue(all(x.stat().st_mode&0o777==0o600 for x in path.iterdir()))
            self.assertEqual(json.loads((path/'holdout_labels_template.json').read_text())['cases'],[])
            self.assertEqual(len(json.loads((path/'canonical_evidence.json').read_text())['records']),409)
            self.assertEqual(json.loads((path/'release_binding.json').read_text())['runtime_sha256'],r['runtime_sha256'])
            with self.assertRaises(FileExistsError):h.export(self.e,path)
