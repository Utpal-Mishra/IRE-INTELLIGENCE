"""Coverage, source portfolio and human-review conflict intelligence for frozen evidence."""
from collections import Counter,defaultdict
from .engine import check_text,valid_url
from .evidence_quality import report
from .orchestration import digest,same
from .release_identity import identity
from .precision_retrieval import baseline_rank,_period
from .retrieval import concept_vector
from .investment_intelligence import regional_inventory,sector

LIMIT="Frozen selected evidence inventory; counts are not completeness, independent corroboration, source accuracy, investment suitability or validated confidence. No new external ingestion or automatic conflict resolution."

def env(e,status,data):
    return e.envelope(status,data,LIMIT)|{"runtime_sha256":identity(),"production_ready":False}

def require(e):
    q=report(e)
    if q["status"]!="reconciled_review_required" or q["data"]["issue_counts"]["blocking"]:raise ValueError("Evidence reconciliation failed")
    return q["data"]

def coverage(e):
    q=require(e);p=e.snapshot["profile_intelligence"];regional=e.snapshot["regional_readiness"]
    projects=p["projects"]
    companies=[]
    for c in sorted(p["clients"],key=lambda x:x["name"].casefold()):
        rs=[x for x in projects if x["client"]==c["id"]]
        fs=[r for r in e.records.values() if r["collection"]=="financials" and r["evidence_id"].startswith("financial:"+c["id"]+":")]
        prs=[e.records["project:"+x["id"]] for x in rs]
        urls=sorted({s["url"] for r in fs+prs for s in r["sources"]})
        companies.append({"id":c["id"],"name":c["name"],"project_or_funding_records":len(rs),"financial_records":len(fs),
            "irish_financial_records":sum(r["data"]["geography"]=="Ireland" for r in fs),
            "project_actual_spend_recorded":sum(x.get("actual_spend") is not None for x in rs),
            "project_actual_jobs_recorded":sum(x.get("actual_jobs") is not None for x in rs),
            "distinct_source_urls":len(urls),"source_urls":urls,"legal_ownership_verified":False,
            "next_research_action":"Review comparable issuer/local legal-entity accounts and verify ownership" if not fs else "Review financial geography, fiscal period, entity scope and provenance"})
    inv=regional_inventory(e);links=regional["project_links"]
    counties=[{"name":c["county"],"region":c["region"],"mapped_project_records":sum(x["county"]==c["county"] for x in links),
        "housing_authorities":len(c["authority_ids"]),"selected_water_rows":sum(x["county"]==c["county"] for x in regional["water"]),
        "site_feasibility_verified":False,"next_research_action":"Verify site-specific grid, water, planning and delivery evidence"} for c in regional["counties"]]
    sectors=[]
    for s in sorted(p["surveySectors"],key=lambda x:x["id"]):
        series=[sector(e,s["id"],m["id"])["data"] for m in s["measures"]]
        points=sum(len(r["observations"]) for r in series);missing=sum(r["missing_count"] for r in series)
        sectors.append({"id":s["id"],"name":s["name"],"survey":s["survey"],"measure_series":len(series),"stored_cells":points,
            "missing_cells":missing,"source":series[0]["source"] if series else None,"crosswalk_verified":False,
            "next_research_action":"Review survey-year gaps and official population definitions; no inferred regional crosswalk"})
    return env(e,"coverage_intelligence_candidate",{"canonical_records":q["indexed_records"],"companies":companies,"counties":counties,"sectors":sectors,
        "summary":{"selected_companies":len(companies),"companies_with_financials":sum(r["financial_records"]>0 for r in companies),
            "companies_with_irish_financials":sum(r["irish_financial_records"]>0 for r in companies),"selected_projects_or_funding":len(projects),
            "project_fields":q["project_fields"],"counties":len(counties),"counties_with_selected_water_rows":sum(r["selected_water_rows"]>0 for r in counties),
            "mapped_project_records":inv["mapped_projects"],"survey_profiles":len(sectors),"survey_series":sum(r["measure_series"] for r in sectors),
            "survey_cells":sum(r["stored_cells"] for r in sectors),"survey_missing_cells":sum(r["missing_cells"] for r in sectors)},
        "scope":"Canonical inventory plus separately governed stored county and survey views; cells and project links are not additional canonical record counts."})

def source_portfolio(e):
    require(e);groups=defaultdict(list)
    for s in e.sources.values():groups[s["url"]].append(s)
    by_label=defaultdict(set);alias_conflicts=[]
    for url,rows in sorted(groups.items()):
        # Explicit name normalization, not inference of independence.
        labels={("CSO" if s["publisher"]=="Central Statistics Office" else str(s["publisher"] or "Unknown")) for s in rows}
        if len(labels)>1:alias_conflicts.append({"url":url,"publisher_labels":sorted(labels)})
        for label in labels:by_label[label].add(url)
    publishers=[{"publisher":k,"distinct_urls":len(v),"share_of_canonical_urls":len(v)/len(groups)} for k,v in sorted(by_label.items(),key=lambda x:(-len(x[1]),x[0]))]
    scenario=e.snapshot["outlook_evidence"]["scenario"]["sources"];regional=e.snapshot["regional_readiness"]["sources"]
    requests=[
        ("legal_entity_and_ownership","CRO registry","Exact legal entity IDs, registration and ownership evidence",[scenario["cro"],scenario["croSearch"]]),
        ("delivery_outcome","IDA programme reporting and issuer filings","Match original commitments to dated actual jobs/spend; verify cohort definition",[scenario["annual2024"],scenario["annual2025"]]),
        ("regional_feasibility","Infrastructure registers","Check site-specific water, wastewater and grid constraints",[regional[k]["url"] for k in ("water","wastewater","grid")]),
        ("county_economic_context","CSO county accounts","Review income and employment vintages and definitions",[regional[k]["url"] for k in ("income","employment")]),
        ("sector_policy","Official sector and energy policy","Verify current strategy scope, effective date and applicability",[scenario[k] for k in ("silicon","energy")]),
    ]
    proposals=[]
    for k,label,action,refs in requests:
        if not all(valid_url(u) for u in refs):raise ValueError("Invalid stored reference")
        proposals.append({"id":k,"source_family":label,"required_evidence":action,"references":[{"url":u,"in_canonical_source_registry":u in groups} for u in refs],
            "status":"rights_and_evidence_review_required","acquisition_authorized":False})
    return env(e,"source_portfolio_candidate",{"canonical_source_aliases":len(e.sources),"distinct_canonical_urls":len(groups),"publisher_groups":publishers,
        "multi_label_url_groups":alias_conflicts,"proposals":proposals,"new_sources_ingested":0,
        "limitation":"A distinct URL or publisher label is not an independent source. Same URL aliases grouped; publisher labels can overlap. Proposals reuse already stored verification references only."})

def conflicts(e):
    require(e);group=defaultdict(list)
    for eid,r in e.records.items():
        if r["collection"]!="observations":continue
        d=r["data"];group[tuple(d[k] for k in ("metric","period","unit","status"))].append(r)
    rows=[]
    for key,rs in sorted(group.items()):
        if len(rs)<2:continue
        ids=sorted(r["evidence_id"] for r in rs);values={digest(r["data"]["value"]) for r in rs}
        rows.append({"id":digest([e.snapshot_hash,key,ids])[:24],"metric":key[0],"period":key[1],"unit":key[2],"status":key[3],
            "review_reason":"different_reported_values" if len(values)>1 else "potential_duplicate_or_overlap",
            "records":[{"evidence_id":r["evidence_id"],"value":r["data"]["value"],"domain":r["data"]["domain"],"caveat":r["data"]["caveat"],"sources":r["sources"]} for r in sorted(rs,key=lambda r:r["evidence_id"])],
            "resolution":"unresolved_review_required","preferred_record":None,"next_research_action":"Review population, scope, units, rounding and release vintage against original sources; retain both until reviewed."})
    return env(e,"conflict_review_candidate",{"groups":rows,"confirmed_conflicts":0,"automatically_resolved":0,
        "limitation":"Same metric, published period, unit and status are candidate comparison keys, not proof of comparable population or conflict."})

def explain(e,query,collection):
    require(e);query=check_text(query,200)
    if collection not in ("all","observations","projects","financials","exposures","sources"):raise ValueError("Exact collection required")
    coll="" if collection=="all" else collection
    baseline=baseline_rank(e,query,coll)[:5];current=e.search(query,coll,5)["data"]
    rows=[{"evidence_id":r["evidence_id"],"title":r["title"],"collection":r["collection"],"recorded_period":_period(r),
           "matched_title_concepts":sorted(concept_vector(query)&concept_vector(r["title"])),"sources":r["sources"]} for r in current]
    return env(e,"retrieval_explanation_candidate",{"query":query,"collection":collection,"legacy_top5":baseline,"scoped_top5":rows,
        "dropped_from_legacy_top5":[k for k in baseline if k not in {r["evidence_id"] for r in rows}],
        "rules":["Explicit year/quarter matched to stored period; quarter requires exact recorded quarter","Known company and county/peer scope filters","Explicit financial geography","Prefer title concept and token overlap; baseline rank breaks ties"],
        "answer_supported":False,"claims":[],"confidence_probability":None})
