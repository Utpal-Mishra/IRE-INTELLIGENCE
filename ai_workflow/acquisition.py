"""Public-source checked candidate evidence; never part of canonical retrieval.

Manually transcribed published statistical values and dataset metadata, 2026-12-30.
No network loader, personal data or automatic promotion. CRO extracts remain local.
"""
import argparse
from datetime import date
from decimal import Decimal
import json
import math
import re
from .engine import EvidenceEngine, check_text
from .orchestration import digest
from .release_identity import identity
from .intelligence_quality import conflicts, coverage

AS_OF="2026-12-30"
CSO_RIGHTS="https://www.cso.ie/en/aboutus/whoweare/copyrightpolicy/"
EU_RIGHTS="https://ec.europa.eu/eurostat/help/copyright-notice"
CC="https://creativecommons.org/licenses/by/4.0/"
CRO_REGISTER="https://data.gov.ie/dataset/companies"
CRO_FINANCE="https://opendata.cro.ie/en_GB/dataset/financial-statements"
CRO_2024="https://opendata.cro.ie/en_GB/dataset/financial-statements/resource/4dc79788-845b-4373-aaf9-77be6feb049b"
CRO_REGISTER_RESOURCE="https://data.gov.ie/dataset/companies/resource/3fef41bc-b8f4-4b10-8434-ce51c29b1bba"
def src(publisher,title,url,published,rights,locator,attribution,license_name="CC BY 4.0"):
    return {"publisher":publisher,"title":title,"url":url,"published":published,"accessed":AS_OF,
            "rights_url":rights,"license":license_name,"license_url":CC if license_name=="CC BY 4.0" else rights,
            "locator":locator,"attribution":attribution,"rights_status":"publisher reuse terms documented; operator review pending"}
COUNTY=src("Central Statistics Office","County Incomes and GDP 2024","https://www.cso.ie/en/releasesandpublications/ep/p-cirgdp/countyincomesandgdp2024/disposableincomebycounty/","2026-02-04",CSO_RIGHTS,"Figure 1.3 and Table 1.1 commentary; RAA02","CSO, County Incomes and GDP 2024; selected published values transcribed.")
RD=src("Central Statistics Office","Ireland's UN SDGs Goal 9: Industry, Innovation and Infrastructure 2026","https://www.cso.ie/en/releasesandpublications/ep/p-sdg9/irelandsunsdgs-goal9industryinnovationandinfrastructure2026/innovation/","2026-06-19",CSO_RIGHTS,"Table 6.2","CSO and Department of Further and Higher Education, Research, Innovation and Science; selected values transcribed.")
FDI_ANNUAL=src("Central Statistics Office","Foreign Direct Investment Annual 2024","https://www.cso.ie/en/releasesandpublications/ep/p-fdia/foreigndirectinvestmentannual2024/","2025-12-18",CSO_RIGHTS,"Headline results table, 2024, € million","CSO; selected values transcribed and converted to €bn.")
FDI_INTRO=src("Central Statistics Office","Foreign Direct Investment in Ireland 2024","https://www.cso.ie/en/releasesandpublications/ep/p-fdi/foreigndirectinvestmentinireland2024/intro/","2026-06-18",CSO_RIGHTS,"Introduction chart, 2024 inward position, €bn; BPA34","CSO; selected value transcribed.")
FDI_Q=src("Central Statistics Office","International Accounts Q3 2026","https://www.cso.ie/en/releasesandpublications/ep/p-ia/internationalaccountsq32026/balanceofinternationalpayments/","2026-12-04",CSO_RIGHTS,"Table 1.4, Direct Investment In Ireland, annual 2024, € million","CSO; selected value converted to €bn.")
EU24=src("Eurostat","Renewables share of EU energy in 2024","https://ec.europa.eu/eurostat/en/web/products-eurostat-news/w/ddn-20251218-2","2025-12-18",EU_RIGHTS,"nrg_ind_ren, news release","Eurostat, nrg_ind_ren; selected Ireland/EU published figures, no images.","Eurostat statistical data reuse with attribution")
EU25=src("Eurostat","Renewables share of EU energy in 2025","https://ec.europa.eu/eurostat/en/web/products-eurostat-news/w/ddn-20261221-1","2026-12-21",EU_RIGHTS,"nrg_ind_ren, news release","Eurostat, nrg_ind_ren; selected Ireland/EU published figures, no images.","Eurostat statistical data reuse with attribution")
# Exact transcribed percentage shares of disposable income from Figure 1.3; no imputed cells.
SOCIAL={"Dublin":18.84695,"Wicklow":25.70056,"Kildare":21.7816,"Meath":23.76666,"Cork":23.34523,"Westmeath":28.83819,"Galway":23.03438,"Louth":30.41079,"Laois":28.52921,"Kilkenny":24.77288,"Clare":27.03733,"Limerick":25.80983,"Offaly":31.37715,"Sligo":29.24884,"Kerry":30.64132,"Cavan":28.04484,"Tipperary":28.57241,"Mayo":30.54547,"Roscommon":30.04422,"Monaghan":27.92553,"Waterford":28.20323,"Carlow":29.40735,"Leitrim":33.26829,"Longford":35.18247,"Wexford":30.70106,"Donegal":35.75905}
INCOME={"Dublin":33889,"Longford":23725,"Roscommon":24685,"Donegal":24686,"Limerick":30879,"Cork":30748,"Wicklow":30235}
GERD=((2023,8099.2,1.59,2.78),(2024,7757.7,1.48,2.47),(2025,8436.9,1.51,2.55))

def _row(category,geo,metric,period,value,unit,source,status,caveat):
    key=[category,geo,metric,period,source["url"]]
    return {"candidate_id":"acq:"+digest(key)[:24],"category":category,"geography":geo,"metric":metric,"period":period,
        "value":value,"unit":unit,"observation_status":status,"source":dict(source),"caveat":caveat,
        "review_status":"source_checked_candidate","canonical_promoted":False}

def rows(e):
    if set(SOCIAL)!={x["county"] for x in e.snapshot["regional_readiness"]["counties"]}:raise ValueError("County inventory mismatch")
    out=[]
    for county,value in sorted(SOCIAL.items()):
        out.append(_row("regional",county,"Social benefits and other transfers share of disposable income","2024",value,"%",COUNTY,"Published estimate","Household income component, not investment returns or site feasibility."))
    for county,value in sorted(INCOME.items()):
        out.append(_row("regional",county,"Disposable income per person","2024",value,"EUR/person",COUNTY,"Published estimate","Selected rounded county values, not salaries or complete county table."))
    for year,amount,gdp,gni in GERD:
        for metric,value,unit in (("Gross expenditure on R&D",amount,"EUR million"),("GERD share of GDP",gdp,"%"),("GERD share of modified GNI",gni,"%")):
            out.append(_row("innovation","Ireland",metric,str(year),value,unit,RD,"Published estimate" if year>=2024 else "Published historical figure","Whole-economy GERD, not IDA-client or sector-specific R&D; 2025 is estimated, rounded table vintage."))
    for year,ie,eu,source in ((2024,16.1,25.2,EU24),(2025,17.3,26.6,EU25)):
        for geo,value in (("Ireland",ie),("EU",eu)):
            out.append(_row("energy",geo,"Renewable share of gross final energy consumption",str(year),value,"%",source,"Published figure","Not electricity-only; statistical releases may be revised, Ireland/EU are distinct populations."))
    out.append(_row("fdi","Ireland","Inward FDI stock","2024",1089.1497,"EUR billion",FDI_INTRO,"Published figure","June 2026 introduction chart vintage; end-year position, not annual expenditure."))
    ids=[r["candidate_id"] for r in out]
    if len(set(ids))!=len(ids) or set(ids)&set(e.records):raise ValueError("Candidate identity overlap")
    return out

def _env(e,status,data):
    return e.envelope(status,data,"Separate source-checked evidence candidates; no canonical promotion, investment recommendation or independent approval.")|{"runtime_sha256":identity(),"production_ready":False}

def candidates(e,category="all",geography="all"):
    all_rows=rows(e)
    if category not in {"all","regional","innovation","energy","fdi"} or geography not in {"all",*(r["geography"] for r in all_rows)}:raise ValueError("Exact category and geography required")
    matched=[r for r in all_rows if category in ("all",r["category"]) and geography in ("all",r["geography"])]
    return _env(e,"acquisition_candidates",{"rows":matched,"matched":len(matched),"candidate_total":len(all_rows),
        "canonical_records":len(e.records),"canonical_promoted":0,"independent_review":"pending","source_pages":len({r["source"]["url"] for r in all_rows}),"as_of":AS_OF})

def reconciliation(e):
    groups=conflicts(e)["data"]["groups"]
    bymetric={g["metric"]:g for g in groups}
    expected={"Inward FDI stock":{"observation:fdi":1089,"observation:fdistock24":1089.152},
              "Net inward FDI transactions":{"observation:fdiflow2024":-34.305,"observation:fdiflowLatest24":-39.443}}
    for metric,vals in expected.items():
        if {r["evidence_id"]:r["value"] for r in bymetric[metric]["records"]}!=vals:raise ValueError("Conflict baseline differs")
    r=[
        {"group_id":bymetric["Inward FDI stock"]["id"],"metric":"Inward FDI stock","assessment":"rounding_and_small_release_vintage_difference",
         "published_values":[{"value":1089.152,"source":FDI_ANNUAL},{"value":1089.1497,"source":FDI_INTRO}],"rounded_billion":1089,
         "difference_eur_million":float((Decimal("1089.152")-Decimal("1089.1497"))*1000),
         "explanation":"Both precise vintages round to 1089 billion; the later chart differs by 2.3 million. Do not mix precision or vintages."},
        {"group_id":bymetric["Net inward FDI transactions"]["id"],"metric":"Net inward FDI transactions","assessment":"different_published_release_vintages",
         "published_values":[{"value":-34.305,"source":FDI_ANNUAL},{"value":-39.443,"source":FDI_Q}],
         "difference_eur_million":float((Decimal("-39.443")-Decimal("-34.305"))*1000),
         "explanation":"Annual 2024 vintage and Q3 2026 table 1.4 report different values for 2024. Retain separately; no inference on the statistical cause of revision."}]
    for item in r:item.update(unit="EUR billion",canonical_records=bymetric[item["metric"]]["records"],preferred_record=None,operator_resolution="pending",canonical_changed=False)
    return _env(e,"reconciliation_candidates",{"groups":r,"source_checked_groups":len(r),"operator_resolved":0})

def plan(e):
    from .acquisition_live import report as live_report
    live=live_report(e)
    s=coverage(e)["data"]["summary"];clients=e.snapshot["profile_intelligence"]["clients"]
    companies=[]
    for c in clients:
        if not c["financials"]:
            companies.append({"company_id":c["id"],"name":c["name"],"listed_legal_entities":[x["name"] for x in c["listedEntities"]],
                              "next":"Find exact Irish legal entity and CRO registration number; then inspect filed entity-level accounts.","acquired":False})
    return _env(e,"acquisition_plan_candidate",{"source_catalog":[
        {"id":"cro-register","title":"CRO Company Records","url":CRO_REGISTER,"resource_url":CRO_REGISTER_RESOURCE,"license":"CC BY 4.0","license_url":CC,"scope":"Company identity and registry status only; no personal addresses, ownership or financial inference.","access":"Public CKAN API rows acquired for selected names; see live acquisition report."},
        {"id":"cro-accounts","title":"CRO Financial Statements","url":CRO_FINANCE,"resource_url":CRO_2024,"license":"CC BY 4.0","license_url":CC,"scope":"2022, 2023 and 2024 resources listed; 2024 metadata updated 2026-10-12. Verify field definitions, entity, currency, filing and fiscal period.","access":"Selected 2024 filing-reference rows acquired; underlying account PDFs and line items not downloaded."},
        {"id":"cso-statistics","title":"CSO statistical reuse","url":CSO_RIGHTS,"license":"CC BY 4.0","license_url":CC,"scope":"Statistical figures, subject to attribution and exceptions.","access":"Selected published figures transcribed."},
        {"id":"eurostat","title":"Eurostat statistical reuse","url":EU_RIGHTS,"license":"Reuse with attribution; exceptions apply","license_url":EU_RIGHTS,"scope":"Selected EU/Ireland statistical data, no images or third-party content.","access":"Selected published figures transcribed."}],
        "companies_missing_financials":companies,"remaining_project_gaps":s["project_fields"],"remaining_survey_missing_cells":s["survey_missing_cells"],
        "company_accounts_imported":0,"matched_project_actuals_imported":0,"candidate_records":len(rows(e)),"canonical_promoted":0,
        "live_acquisition":live,
        "next_steps":["Review acquired CRO registration and filing references, confirm entity scope and acquire underlying accounts only with authorisation.","Independently review Datavant cohort and other labelled delivery candidates; no exact actual spend inferred.","Review county infrastructure/site evidence and missing survey cells.","Independent review of every promotion candidate and sealed holdout labels before any canonical change."],"no_network_ingestion":True})

def cro_template(e):
    return {"schema":1,"snapshot_sha256":e.snapshot_hash,"runtime_sha256":identity(),"register_resource":CRO_REGISTER_RESOURCE,"financial_resource":CRO_2024,
            "reviewer":None,"reviewed_on":None,"attribution":None,"rows":[]}

def validate_cro(e,doc):
    base=cro_template(e)
    if type(doc) is not dict or set(doc)!=set(base) or any(type(doc[k])!=type(base[k]) or doc[k]!=base[k] for k in ("schema","snapshot_sha256","runtime_sha256","register_resource","financial_resource")):raise ValueError("Exact source and snapshot binding required")
    rs=doc["rows"]
    if type(rs) is not list or not 1<=len(rs)<=200:raise ValueError("Provide 1–200 local normalized rows")
    check_text(doc["reviewer"],160);check_text(doc["attribution"],500);day=check_text(doc["reviewed_on"],10)
    if date.fromisoformat(day).isoformat()!=day:raise ValueError("Exact review date required")
    known={c["id"]:{x["name"] for x in c["listedEntities"]} for c in e.snapshot["profile_intelligence"]["clients"]}
    seen=set();number_to_entity={};entity_to_number={}
    for r in rs:
        if type(r) is not dict or set(r)!={"company_id","legal_entity","cro_number","fiscal_period_end","metric","value","currency","filing_reference","register_reference","entity_match_basis","entity_match_reference"}:raise ValueError("Unexpected row fields; no addresses or personal data")
        if type(r["company_id"]) is not str or r["company_id"] not in known:raise ValueError("Exact selected company required")
        name=check_text(r["legal_entity"],250)
        if name!=r["legal_entity"] or r["entity_match_basis"] not in ("previously_listed_name","operator_candidate_new_entity"):raise ValueError("Explicit entity candidate required")
        if r["entity_match_basis"]=="previously_listed_name" and name not in known[r["company_id"]]:raise ValueError("Name not previously listed")
        if r["entity_match_basis"]=="operator_candidate_new_entity" and name in known[r["company_id"]]:raise ValueError("Use previously listed name status")
        check_text(r["entity_match_reference"],500)
        if type(r["cro_number"]) is not str or not re.fullmatch(r"[1-9][0-9]{0,8}",r["cro_number"]):raise ValueError("Invalid CRO registration number")
        end=check_text(r["fiscal_period_end"],10)
        if date.fromisoformat(end).isoformat()!=end:raise ValueError("Invalid fiscal period")
        if r["metric"] not in ("Revenue","Profit after tax","Total assets","Net assets","Property, plant and equipment") or r["currency"] not in ("EUR","USD","GBP"):raise ValueError("Exact metric and currency required")
        if type(r["value"]) not in (int,float) or not math.isfinite(r["value"]) or abs(r["value"])>1e15:raise ValueError("Invalid financial amount in currency units")
        for field in ("filing_reference","register_reference"):check_text(r[field],500)
        entity=(r["company_id"],name)
        if r["cro_number"] in number_to_entity and number_to_entity[r["cro_number"]]!=entity:raise ValueError("Registration number linked to conflicting entities")
        if entity in entity_to_number and entity_to_number[entity]!=r["cro_number"]:raise ValueError("Entity linked to conflicting registration numbers")
        number_to_entity[r["cro_number"]]=entity;entity_to_number[entity]=r["cro_number"]
        k=(r["cro_number"],end,r["metric"])
        if k in seen:raise ValueError("Repeated or conflicting metric; review revisions separately")
        seen.add(k)
    return {"snapshot_sha256":e.snapshot_hash,"runtime_sha256":identity(),"rows":len(rs),"unique_registration_numbers":len({r["cro_number"] for r in rs}),
            "new_entity_candidate_rows":sum(r["entity_match_basis"]=="operator_candidate_new_entity" for r in rs),"submission_sha256":digest(doc),"status":"structure_valid_unverified","canonical_promoted":0,"ownership_verified":False,"reviewer_authenticated":False,"production_ready":False,
            "limitation":"Normalized operator-supplied extracts only; underlying CRO row, number/name match, scope, unit and filing authenticity must be checked independently. No raw data returned. New candidate entity links are not verified ownership."}

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="action",required=True)
    for k in ("plan","candidates","reconcile","cro-template"):sub.add_parser(k)
    v=sub.add_parser("validate-cro");v.add_argument("submission")
    a=p.parse_args();e=EvidenceEngine()
    try:
        if a.action=="validate-cro":
            from .independent_holdout import load_private
            result=validate_cro(e,load_private(a.submission))
        else:result={"plan":plan,"candidates":candidates,"reconcile":reconciliation,"cro-template":cro_template}[a.action](e)
        print(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False))
    finally:e.close()
if __name__=="__main__":main()
