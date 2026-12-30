"""Acquired 2026-12-30 public evidence; separate from canonical retrieval.

The CRO responses contain filing references, not accounting line items. The issuer
facts are deliberately scoped; neither a registry name nor a CbCR country row is
proof of individual project delivery, direct ownership or audited Irish accounts.
"""
from collections import Counter
from datetime import date
import copy
import re
from urllib.parse import urlparse, parse_qs
from .acquisition_live_data import CRO_EXTRACT
from .orchestration import digest
from .release_identity import identity

AS_OF = "2026-12-30"
CRO_FILING = "https://opendata.cro.ie/en_GB/dataset/financial-statements/resource/4dc79788-845b-4373-aaf9-77be6feb049b"
CRO_REGISTER = "https://opendata.cro.ie/en_GB/dataset/companies/resource/3fef41bc-b8f4-4b10-8434-ce51c29b1bba"
CRO_RIGHTS = "https://creativecommons.org/licenses/by/4.0/"
CRO_FEES = "https://cro.ie/publications/cro-re-use-of-info/"
IDA_RIGHTS = "https://www.idaireland.com/legal"
ERICSSON = "https://www.ericsson.com/en/about-us/corporate-governance/public-country-by-country-report"
QUALCOMM = "https://www.qualcomm.com/company/corporate-responsibility/acting-responsibly/public-policy/our-positions/taxation/public-country-by-country-reports/italy-country-by-country-public-report"
NOVO = "https://www.novonordisk.com/content/dam/nncorp/global/en/investors/irmaterial/annual_report/2026/novo-nordisk-tax-report-2025.pdf#page=9"
ASTELLAS = "https://www.astellas.com/content/dam/astellas-com/global/en/documents/policies-and-position-statements/our-tax-data-2025.pdf"
DATAVANT = "https://www.datavant.com/press-release/datavant-hits-100-hires-as-it-officially-opens-new-state-of-the-art-global-rd-centre-in-galway"
DATAVANT_IDA = "https://www.idaireland.com/latest-news/press-release/datavant-hits-100-hires"
DATAVANT_ORIGINAL = "https://www.datavant.com/press-release/datavant-one-of-the-worlds-leading-health-data-companies-opens-global-hub-in-galway"
LILLY = "https://www.lilly.com/ie/who-we-are/about-lilly-limerick"
IDA_REGIONS = "https://www.idaireland.com/latest-news/insights/making-the-case-for-a-regional-base-in-ireland"
IBM_ORIGINAL = "https://www.idaireland.com/latest-news/press-release/ida-ireland-welcomes-expansion-of-ibm%E2%80%99s-software-developer-presence-in-waterford"
# Exact issuer-name context; not independent verification, immediate parent or site linkage.
LINKS = {
    "16226": ("https://www.sec.gov/Archives/edgar/data/51143/000005114326000010/ibm-20251231x10kex21.htm", "2025 Exhibit 21 lists IBM Ireland Limited, Ireland; group ownership reported, not immediate parent."),
    "92815": ("https://www.sec.gov/Archives/edgar/data/51143/000005114326000010/ibm-20251231x10kex21.htm", "2025 Exhibit 21 lists IBM Ireland Product Distribution Limited, Ireland."),
    "684880": ("https://www.dedalus.com/uki/company-information-for-dedalus-healthcare-uk-and-ireland/", "Issuer explicitly identifies trading company and CRO number 684880."),
    "21679": (ERICSSON, "FY2025 report section 3 names L M Ericsson Limited; punctuation differs."),
    "624989": (ERICSSON, "FY2025 report section 3 lists Ericsson Software Technology without full registered suffix; candidate, not an exact issuer legal-name match."),
    "527068": (QUALCOMM, "FY2025 report section 3 names QT Technologies Ireland Limited."),
    "61378": (NOVO, "FY2025 report page 10 names Novo Nordisk Limited, Ireland."),
    "737423": (NOVO, "FY2025 report page 10 names Novo Nordisk Production Ireland without registered suffix; candidate."),
    "660578": (NOVO, "FY2025 report page 10 names Neotope Neuroscience Limited; CRO query currently returns Liquidation, do not assume ongoing operations."),
    "422164": ("https://www.paypal.com/ie/legalhub/paypal/bcr", "Issuer Annex I names PayPal Europe Services Limited as group member."),
    "646492": ("https://www.paypal.com/ie/legalhub/paypal/bcr", "Issuer Annex I names PayPal Limited as group member."),
    "513174": ("https://support.stripe.com/questions/stripe-service-provider-in-ireland?locale=en-GB", "Issuer names Stripe Payments Europe Limited, Ireland; punctuation differs."),
    "737350": ("https://openai.com/en-GB/policies/eu-services-privacy-policy/", "Issuer identifies OpenAI Ireland Limited as EEA data controller; no equity inference."),
    "111917": (ASTELLAS, "Section III names Astellas Ireland Co., Ltd.; suffix differs."),
    "397235": (ASTELLAS, "Section III names Astellas Pharma Co., Ltd.; suffix differs."),
    "774342": ("https://hexis.live/terms-conditions", "Issuer explicitly identifies legal entity and CRO number 774342."),
    "637935": ("https://cordis.europa.eu/project/id/190105118", "EC CORDIS names EQUAL 1 LABORATORIES IRELAND LIMITED as coordinator of QUENML."),
}

REG_FIELDS = {"company_num", "company_name", "company_status", "company_type", "company_name_eff_date", "last_accounts_date", "client_id", "query_batch"}
FILING_FIELDS = {"_id", "file_name", "company_num", "company_name", "submission_num", "submission_rec_date", "submission_eff_date", "submissions_accounts_to_date", "client_id", "query_batch"}

def _timestamp(value, nullable=False):
    if value is None and nullable: return
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T00:00:00", value): raise ValueError("Invalid CRO date")
    d=date.fromisoformat(value[:10]);
    if d>date.fromisoformat(AS_OF): raise ValueError("Future CRO date")


def reconcile_cro(e, source=None):
    """Strict exact number/name join, with no silent dropping or cross-brand mapping."""
    src=copy.deepcopy(CRO_EXTRACT if source is None else source)
    if set(src)!={"accessed","queries","filings","registry"} or src["accessed"]!=AS_OF: raise ValueError("Invalid acquisition extract")
    clients={c["id"] for c in e.snapshot["profile_intelligence"]["clients"]}
    q={x["id"]:x for x in src["queries"]}
    if len(q)!=len(src["queries"]) or not q: raise ValueError("Duplicate/missing query batch")
    for key,v in q.items():
        u=urlparse(v["url"])
        if set(v)!={"id","url","total_returned"} or not re.fullmatch(r"(?:registry|filing)-[1-9]",key) or u.scheme!="https" or u.netloc!="opendata.cro.ie" or u.path!="/api/3/action/datastore_search_sql" or type(v["total_returned"]) is not int or v["total_returned"]<0: raise ValueError("Invalid CRO query provenance")
        resource="3fef41bc-b8f4-4b10-8434-ce51c29b1bba" if key.startswith("registry-") else "4dc79788-845b-4373-aaf9-77be6feb049b"
        sql=parse_qs(u.query).get("sql",[])
        if len(sql)!=1 or f'FROM "{resource}"' not in sql[0] or not sql[0].startswith("SELECT "): raise ValueError("Wrong CRO resource provenance")
    counts=Counter(r["query_batch"] for r in src["registry"]+src["filings"])
    if any(k not in q or n>q[k]["total_returned"] for k,n in counts.items()): raise ValueError("Returned row count mismatch")
    bynum={}; reg=[]; filings=[]; seen=set(); sub=set()
    for r in src["registry"]:
        if set(r)!=REG_FIELDS or r["client_id"] not in clients or not r["query_batch"].startswith("registry-") or not re.fullmatch(r"[1-9][0-9]{0,8}",r["company_num"]) or r["company_num"] in bynum: raise ValueError("Invalid or conflicting CRO registry record")
        if any(not isinstance(r[k],str) or not r[k].strip() for k in ("company_name","company_status","company_type")): raise ValueError("Missing registry value")
        _timestamp(r["company_name_eff_date"]);_timestamp(r["last_accounts_date"],True)
        bynum[r["company_num"]]=r
        link=LINKS.get(r["company_num"])
        reg.append(dict(r, candidate_id="cro-reg:"+r["company_num"], source_url=q[r["query_batch"]]["url"],record_sha256=digest(r),
                        issuer_reference=link[0] if link else None,issuer_context=link[1] if link else "Brand-name discovery only; verify legal entity group mapping independently.",
                        ownership_verified=False,canonical_promoted=False))
    for r in src["filings"]:
        if set(r)!=FILING_FIELDS or not r["query_batch"].startswith("filing-") or type(r["_id"]) is not int or r["_id"]<1 or r["_id"] in seen or r["submission_num"] in sub or not re.fullmatch(r"[0-9]+\.pdf",r["file_name"]) or not re.fullmatch(r"SR[0-9]+",r["submission_num"]): raise ValueError("Invalid or duplicate CRO filing")
        match=bynum.get(r["company_num"])
        if not match or match["company_name"]!=r["company_name"] or match["client_id"]!=r["client_id"]: raise ValueError("Registry name/number/client mismatch; review exception before accepting")
        for k in ("submission_rec_date","submission_eff_date","submissions_accounts_to_date"): _timestamp(r[k])
        if not r["submissions_accounts_to_date"].startswith("2024-"): raise ValueError("Wrong fiscal resource period")
        if r["submission_eff_date"]<r["submissions_accounts_to_date"] or r["submission_rec_date"]<r["submissions_accounts_to_date"]: raise ValueError("Invalid filing chronology")
        seen.add(r["_id"]);sub.add(r["submission_num"])
        filings.append(dict(r,candidate_id="cro-filing:"+str(r["_id"]),source_url=q[r["query_batch"]]["url"],record_sha256=digest(r),
                            registry_candidate_id="cro-reg:"+r["company_num"], exact_register_match=True, document_downloaded=False,financial_values_acquired=False,canonical_promoted=False))
    return {"accessed":AS_OF,"query_batches":src["queries"],"registry":reg,"filings":filings,"selected_extract_sha256":digest(src),
            "source_resource":CRO_FILING,"register_resource":CRO_REGISTER,"license":"CC BY 4.0; CRO attribution; source and document reuse separate", "license_url":CRO_RIGHTS,
            "attribution":"Companies Registration Office, Company Records and Financial Statements 2024, selected fields via CKAN SQL API; accessed 2026-12-30.",
            "limitation":"Selected rows directly retrieved through CRO CKAN API via an approved web retrieval service. The register is a point-in-time result; no exhaustive search, raw PDFs, financial values or proof of ownership."}


def _fact(client, category, metric, value, unit, start, end, source, locator, geography, definition, *, published=None, status="issuer_reported", project=None, corroboration=None):
    key=[client,category,metric,start,end,source,project]
    return {"candidate_id":"live:"+digest(key)[:24],"company_id":client,"category":category,"metric":metric,"value":value,"unit":unit,
        "period_start":start,"period_end":end,"geography":geography,"definition":definition,"source_url":source,"source_locator":locator,
        "published":published,"accessed":AS_OF,"status":status,"project_id":project,"corroborating_source":corroboration,
        "rights_status":"Facts only; original source attributed and linked; source-specific reuse review pending. No copied reports or images.","canonical_promoted":False}


def fact_rows(e):
    rows=[]
    # Ireland jurisdiction aggregates in publisher currency. Each field is distinct; do not combine with consolidated net revenue or project spend.
    configs=[
        ("ericsson",ERICSSON,"2025-01-01","2025-12-31","SEK",[2250774366,76886900,3301927,9652602,898825786,1506],None,"Entity consolidation data before intra-group elimination; not Irish commercial operating profit."),
        ("qualcomm",QUALCOMM,"2024-09-30","2025-09-28","USD",[138319477,32593997,0,1824181,95705307,730],None,"Jurisdiction reporting under tax reporting instructions. Zero cash tax is reported, not a conclusion about tax liability."),
        ("novo-nordisk",NOVO,"2025-01-01","2025-12-31","DKK million",[1620,65,78,17,16,333],"2026-05-06","Voluntary Novo Nordisk A/S and subsidiaries only, not the broader Foundation; employees are year-end FTEs; current tax on taxable profit is distinct from taxes paid.")]
    for cid,url,start,end,currency,values,published,note in configs:
        metrics=["CbCR revenue","CbCR profit before income tax","CbCR income tax paid","CbCR current-year tax","CbCR accumulated or retained earnings","CbCR employees"]
        for i,(m,v) in enumerate(zip(metrics,values)):
            if cid=="novo-nordisk" and i==5: m="CbCR year-end FTEs"
            if cid=="novo-nordisk" and i==4: m="CbCR retained earnings"
            rows.append(_fact(cid,"irish_cbcr",m,v,currency if i<5 else ("FTE" if cid=="novo-nordisk" else "employees"),start,end,url,"Section 2, Ireland row" if cid!="novo-nordisk" else "Tax Report 2025, page 9, Ireland row","Ireland",note,published=published))
    # Worldwide issuer financials: precise FY and original units; not Irish subsidiary accounts.
    for cid,url,dates,values,unit,locator,metric in [
        ("ge-healthcare","https://www.sec.gov/Archives/edgar/data/1932393/000193239326000007/gehc-20251231.htm",["2023-12-31","2024-12-31","2025-12-31"],[19552,19672,20625],"USD million","Consolidated Statements of Income, total revenues","Consolidated total revenue"),
        ("ibm","https://www.sec.gov/Archives/edgar/data/51143/000005114326000027/ibmars2025.pdf#page=68",["2023-12-31","2024-12-31","2025-12-31"],[61860,62753,67535],"USD million","Annual report, page 66 (PDF page 68), reconciliation of total revenue","Consolidated total revenue"),
        ("paypal","https://www.sec.gov/Archives/edgar/data/1633917/000163391726000024/pypl-20251231.htm",["2023-12-31","2024-12-31","2025-12-31"],[29771,31797,33172],"USD million","FY 2025 Form 10-K, Item 7, consolidated financial results","Consolidated net revenue"),
        ("opentext","https://www.sec.gov/Archives/edgar/data/1002638/000100263826000068/R5.htm",["2024-06-30","2025-06-30","2026-06-30"],[5769577,5168405,5246401],"USD thousand","10-K XBRL Consolidated Statements of Income, total revenues","Consolidated total revenue"),
        ("qualcomm","https://www.sec.gov/Archives/edgar/data/804328/000080432826000128/qcom-20260927.htm",["2024-09-29","2025-09-28","2026-09-27"],[38962,44284,43120],"USD million","FY2026 Form 10-K, Consolidated Statements of Operations, total revenues","Consolidated total revenue")]:
        for end,v in zip(dates,values):
            # Fiscal end exact; omit inferred starts where publisher uses week-based or July FY.
            rows.append(_fact(cid,"global_financial",metric,v,unit,None,end,url,locator,"Global","Group consolidated fiscal-year revenue, not Ireland revenue, Irish actual investment or a forecast."))
    # One matched, dated, exactly reported cohort; one lower-bound stock and one approximate site total (not matched spend).
    rows.append(_fact("datavant","delivery","Reported filled hiring cohort",100,"jobs",None,"2026-04-29",DATAVANT,"Opening announcement and 125-role target comparison","Galway / Ireland","100 hires against the stated up-to-125 target by end 2027; reported filled roles, not audited net employment. Same issuer announcement republished by IDA, not independent corroboration.",published="2026-04-29",status="exact_reported_cohort_candidate",project="datavant-2025",corroboration=DATAVANT_IDA))
    rows.append(_fact("eli-lilly-and-company","delivery","Reported site employees (strict lower bound)",300,"employees",None,None,LILLY,"Limerick site profile, document code CMAT-44812 August 2026","Limerick","Over 300 full-time site employees; not an exact count or verified incremental hires against the 450 target. Observation day not disclosed.",published="2026-08",status="lower_bound_site_stock",project="lilly-lim-2024"))
    rows.append(_fact("eli-lilly-and-company","delivery","Reported approximate total site investment",2000,"USD million",None,None,LILLY,"Economic Investment, document code CMAT-44812 August 2026","Limerick","Approximately $2bn site total; overlaps the revised 2024 commitment, rather than a new amount. No dated cash disbursement, expenditure series or audit; do not populate exact actual_spend.",published="2026-08",status="approximate_cumulative_site_investment",project="lilly-lim-2024"))
    rows.append(_fact("eli-lilly-and-company","delivery","Reported expansion cost",800,"USD million",None,"2024",IDA_REGIONS,"Continued FDI commitment into regional sites, Kinsale statement","Cork","IDA describes completed expansion cost; overlaps previously recorded $800m project value. Article date not explicit, no audited cash flow; do not promote as actual_spend.",status="reported_project_cost_unreconciled",project="lilly-kinsale-2024"))
    rows.append(_fact("ibm","delivery","Retrospectively reported new roles",75,"jobs",None,None,IDA_REGIONS,"Continued FDI commitment into regional sites, Waterford statement","Waterford","IDA retrospective uses past tense, but its linked original announcement says up to 75 over three years; no count of filled positions or date. Retain discrepancy without treating as actual hires.",status="ambiguous_delivery_wording",project="case-ibm-2025",corroboration=IBM_ORIGINAL))
    clients={c["id"] for c in e.snapshot["profile_intelligence"]["clients"]}; projects={p["id"]:p for p in e.snapshot["profile_intelligence"]["projects"]}
    if len({x["candidate_id"] for x in rows})!=len(rows): raise ValueError("Duplicate acquired fact")
    for r in rows:
        if r["company_id"] not in clients or r["candidate_id"] in e.records or not r["source_url"].startswith("https://") or (r["project_id"] and projects[r["project_id"]]["client"]!=r["company_id"]): raise ValueError("Invalid fact scope")
    p=projects["datavant-2025"]
    if p["actual_jobs"] is not None or p["planned_jobs"]!=125 or p["due_year"]!=2027: raise ValueError("Datavant baseline changed; reconcile first")
    return rows


def report(e):
    cro=reconcile_cro(e); rows=fact_rows(e);p=e.snapshot["profile_intelligence"]
    baseline_global={c["id"] for c in p["clients"] if c["financials"]}
    baseline_ie={c["id"] for c in p["clients"] if any(f["geography"]=="Ireland" for f in c["financials"])}
    acquired={r["company_id"] for r in rows if r["category"] in ("irish_cbcr","global_financial")}
    irish={r["company_id"] for r in rows if r["category"]=="irish_cbcr"}
    missing={c["id"] for c in p["clients"] if not c["financials"]}; by_client={c["id"]:c["name"] for c in p["clients"]}
    filing_clients={r["client_id"] for r in cro["filings"]};registry_clients={r["client_id"] for r in cro["registry"]}
    exact_job_projects={r["project_id"] for r in rows if r["status"]=="exact_reported_cohort_candidate"}
    baseline_jobs={p["id"] for p in p["projects"] if p["actual_jobs"] is not None}
    actual_spend=sum(p["actual_spend"] is not None for p in p["projects"])
    reg_by_num={r["company_num"]:r for r in cro["registry"]}
    # One plausible operating entity per selected company (not automatic purchase); avoid treasury/nominee/dissolved companies.
    preferred={"astellas-ireland":"111917","anthropic":"760497","dedalus":"684880","doterra":"636906","equal1":"637935","ericsson":"21679","freudenberg-medical":"274913","ge-healthcare":"166586","ibm":"16226","infineon-technologies":"323825","mgs":"494068","novo-nordisk":"737423","openai":"737350","opentext":"228481","paypal":"422164","qualcomm":"527068","sony-interactive-entertainment":"316633","stripe":"513174"}
    filing_by_num={r["company_num"]:r for r in cro["filings"]}
    shortlist=[]
    for c,n in sorted(preferred.items()):
        r=filing_by_num[n];v=reg_by_num[n]
        if r["client_id"]!=c or v["company_status"].strip()!="Normal": raise ValueError("Shortlist requires reviewed number and non-dissolved registry status")
        shortlist.append({"company_id":c,"company":by_client[c],"legal_entity":v["company_name"],"cro_number":n,"submission_num":r["submission_num"],"file_name":r["file_name"],"accounts_to":r["submissions_accounts_to_date"][:10],"issuer_reference":v["issuer_reference"],"status":"operator confirm group/entity scope and CORE document before purchase","estimated_document_fee_eur":2.5})
    summary={"selected_companies":len(p["clients"]),"selected_projects":len(p["projects"]),"baseline_financial_companies":len(baseline_global),"candidate_financial_companies":len(baseline_global|acquired),"baseline_irish_financial_companies":len(baseline_ie),"candidate_irish_financial_companies":len(baseline_ie|irish),"new_financial_companies":len(acquired-baseline_global),"irish_cbcr_companies":len(irish),"financial_candidate_rows":sum(r["category"]!="delivery" for r in rows),"delivery_candidate_rows":sum(r["category"]=="delivery" for r in rows),"baseline_exact_jobs_projects":len(baseline_jobs),"candidate_exact_jobs_projects":len(baseline_jobs|exact_job_projects),"canonical_actual_spend_projects":actual_spend,"registry_rows":len(cro["registry"]),"filing_rows":len(cro["filings"]),"exact_filing_register_matches":len(cro["filings"]),"registry_missing_company_coverage":len(registry_clients&missing),"filing_missing_company_coverage":len(filing_clients&missing),"missing_company_denominator":len(missing),"issuer_group_context_rows":sum(bool(r["issuer_reference"]) for r in cro["registry"]),"non_normal_register_statuses":sum(r["company_status"].strip()!="Normal" for r in cro["registry"]),"underlying_cro_documents_downloaded":0,"cro_financial_amounts_acquired":0,"canonical_promoted":0,"independent_reviewed":0}
    return {"snapshot_sha256":e.snapshot_hash,"runtime_sha256":identity(),"as_of":AS_OF,"summary":summary,"cro":cro,"facts":rows,
            "remaining_registry_gap":[by_client[c] for c in sorted(missing-registry_clients)],"remaining_2024_filing_gap":[by_client[c] for c in sorted(missing-filing_clients)],"purchase_shortlist":shortlist,"estimated_shortlist_cost_eur":len(shortlist)*2.5,"fee_source":CRO_FEES,
            "exceptions":[{"company":"Astellas","source_url":ASTELLAS,"reason":"Direct FY2024 PDF (1 April 2024–31 March 2025) shows Ireland row blank; differently indexed source contains figures with unclear release identity. Do not import; verify exact publisher vintage."},{"company":"Equal1","source_url":"https://cordis.europa.eu/project/id/190105118","reason":"Closed QUENML project 2022–24, €2.5m EU contribution, is separate from the 2026 potential funding ceiling; neither a cash payment nor confirmation of latter award."}],
            "review_required":True,"canonical_changed":False,"participant_access_enabled":False,"production_ready":False}
