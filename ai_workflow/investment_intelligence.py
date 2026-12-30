"""Private, read-only corporate delivery and regional research views.

All values use the frozen dashboard snapshot. Derived changes are same-series
arithmetic, not predictions, rankings, site approvals or causal outcomes.
"""
from collections import Counter, defaultdict
from decimal import Decimal
import math
from .engine import check_text, valid_url
from .services import county_profile, _regional_source
from .release_identity import identity

LIMIT = ("Selected technical-candidate evidence; independent source and methodology review pending. "
         "No inferred Irish turnover, ownership, realised expenditure, investment suitability or forecast.")


def _number(v):
    return type(v) in (int, float) and math.isfinite(v)


def _unique(rows, field):
    keys = [r[field] for r in rows]
    if len(set(keys)) != len(keys):
        raise ValueError("Duplicate " + field)
    return dict(zip(keys, rows))


def _source(engine, section, key):
    raw = engine.snapshot[section]["sources"][key]
    if not valid_url(raw.get("url")):
        raise ValueError("Invalid source URL")
    return {"source_id": section + ":" + key, "publisher": raw["publisher"], "title": raw["title"],
            "published": raw.get("date") or raw.get("period"), "url": raw["url"],
            "rights_status": "source-specific review pending"}


def _envelope(engine, status, data):
    return engine.envelope(status, data, LIMIT) | {"runtime_sha256": identity(), "production_ready": False}


def _record(engine, eid, raw):
    record = engine.records.get(eid)
    if not record or record["data"] != raw or not record["sources"]:
        raise ValueError("Unreconciled evidence: " + eid)
    return record


def corporate(engine, company_id):
    """Exact client ID; series separated by definition, scope, unit and filing vintage."""
    company_id = check_text(company_id, 160)
    clients = _unique(engine.snapshot["profile_intelligence"]["clients"], "id")
    c = clients.get(company_id)
    if c is None:
        return _envelope(engine, "insufficient_evidence", None)
    groups = defaultdict(list)
    for i, raw in enumerate(c["financials"]):
        r = _record(engine, f"financial:{company_id}:{i}", raw)
        source = engine.sources.get("profile:" + raw["source"])
        if source is None or r["sources"] != [source]:
            raise ValueError("Financial lineage mismatch")
        if type(raw["year"]) is not int or (raw["value"] is not None and not _number(raw["value"])):
            raise ValueError("Invalid financial row")
        key = tuple(raw[k] for k in ("geography", "metric", "unit", "period", "status", "note", "source"))
        groups[key].append(r)
    series = []
    for key, rows in sorted(groups.items()):
        scope, metric, unit, period, status, definition, sid = key
        if len({r["data"]["year"] for r in rows}) != len(rows):
            raise ValueError("Ambiguous financial period within same filing series")
        rows.sort(key=lambda r:r["data"]["year"])
        changes = []
        for a,b in zip(rows, rows[1:]):
            x,y = a["data"],b["data"]
            if y["year"] != x["year"] + 1 or not (_number(x["value"]) and _number(y["value"])):
                continue
            start,end = Decimal(str(x["value"])), Decimal(str(y["value"]))
            changes.append({"from_year":x["year"],"to_year":y["year"],
                            "absolute_change":float(end-start), "unit":unit,
                            "percent_change":round(float((end-start)/start*100),4) if start>0 else None,
                            "evidence_ids":[a["evidence_id"],b["evidence_id"]]})
        series.append({"geography":scope,"metric":metric,"unit":unit,"period":period,
                       "status":status,"definition":definition,"source":engine.sources["profile:"+sid],
                       "observations":rows,"adjacent_year_changes":changes})
    project_ids = [p["id"] for p in engine.snapshot["profile_intelligence"]["projects"] if p["client"]==company_id]
    if set(project_ids) != set(c["projects"]):
        raise ValueError("Client project membership mismatch")
    listed = []
    for e in c["listedEntities"]:
        source = engine.sources.get("profile:"+e["source"])
        if source is None:
            raise ValueError("Missing legal entity filing source")
        listed.append({"record":e,"source":source})
    return _envelope(engine, "corporate_candidate", {
        "company_id":company_id,"company":c["name"],"financial_record_count":len(c["financials"]),
        "series":series,"project_ids":project_ids,"listed_entities":listed,
        "irish_profit_available":any(r["geography"]=="Ireland" and r["metric"] in ("Profit","Net income") and _number(r["value"]) for r in c["financials"]),
        "no_financial_records":not c["financials"],"group_ownership_inferred":False})


def delivery(engine, project_id):
    """Exact project/cohort ID; ratios only for confirmed same-cohort filled roles."""
    project_id=check_text(project_id,160)
    p=engine.snapshot["profile_intelligence"]
    raw=_unique(p["projects"],"id").get(project_id)
    if raw is None:
        return _envelope(engine,"insufficient_evidence",None)
    r=_record(engine,"project:"+project_id,raw)
    client=_unique(p["clients"],"id")[raw["client"]]
    corporate_row=_unique(engine.snapshot["corporate_intelligence"]["delivery"],"id").get(project_id)
    events=[]
    for event in _unique(engine.snapshot["accountability"]["events"],"id").values():
        if event["cohort"]==project_id:
            events.append({"record":event,"source":_source(engine,"accountability",event["source"])})
    events.sort(key=lambda e:(e["record"]["date"],e["record"]["id"]))
    cohort=None
    ratio=None
    if corporate_row:
        c=corporate_row
        if (c["company"]!=client["name"] or c["location"]!=raw["location"]
            or any(c[a]!=raw[b] for a,b in (("target","planned_jobs"),("actual","actual_jobs"),
                                        ("approx_actual","approx_jobs"),("target_due_year","due_year")))):
            raise ValueError("Cohort mismatch")
        sources=[_source(engine,"corporate_intelligence",k) for k in dict.fromkeys((c["baseline_source"],c["latest_source"]))]
        if [x["url"] for x in sources] != [x["url"] for x in r["sources"]]:
            raise ValueError("Cohort source mismatch")
        cohort={"record":c,"sources":sources}
        matched=[e for e in events if e["record"]["kind"]=="delivery" and e["record"]["metric"]=="Reported filled roles"
                 and e["record"]["basis"]=="matched exact" and e["record"]["unit"]=="roles"
                 and e["record"]["value"]==c["actual"] and e["source"]["url"]==sources[-1]["url"]]
        if (c["stage"]=="reported_filled" and c["metric"]=="Announced additional roles"
                and type(c["target"]) is int and c["target"]>0 and type(c["actual"]) is int
                and c["actual"]>=0 and c["approx_actual"] is None and len(matched)==1):
            ratio={"percent":round(100*c["actual"]/c["target"],4),"target":c["target"],"reported_filled":c["actual"],
                   "event_id":matched[0]["record"]["id"],"basis":"Reported gross matched roles, not net job creation"}
    state=("not_a_project" if raw["kind"]!="project" else "matched_reported" if ratio else
           "approximate_reported" if raw["approx_jobs"] else "unassessed")
    return _envelope(engine,"delivery_candidate",{
        "project_id":project_id,"company":client["name"],"project":r,"cohort":cohort,
        "events":events,"jobs_assessment":state,"matched_jobs_ratio":ratio,
        "realised_spend_assessment":"not_reported" if raw["actual_spend"] is None else "reported_unassessed",
        "investment_return":None})


def regional_inventory(engine):
    """Explicit county links only: every project is classified once or left unmapped."""
    r=engine.snapshot["regional_readiness"]
    counties=_unique(r["counties"],"county")
    regions=set(r["regions"])
    if len(regions)!=len(r["regions"]) or any(c["region"] not in regions for c in counties.values()):
        raise ValueError("Invalid region membership")
    projects=_unique(engine.snapshot["profile_intelligence"]["projects"],"id")
    links=_unique(r["project_links"],"project")
    unknown=_unique(r["unassigned_projects"],"project")
    if set(links)&set(unknown) or not (set(links)|set(unknown))<=set(projects):
        raise ValueError("Invalid project link membership")
    if any(v["county"] not in counties or projects[k]["kind"]!="project"
           or projects[k]["location"].split(",")[-1].strip()!=v["county"] for k,v in links.items()):
        raise ValueError("Invalid county project link")
    if any(v["location"]!=projects[k]["location"] for k,v in unknown.items()):
        raise ValueError("Unassigned location mismatch")
    authorities=_unique(engine.snapshot["local_authorities"],"id")
    used=[a for c in counties.values() for a in c["authority_ids"]]
    if set(used)!=set(authorities) or len(used)!=len(set(used)):
        raise ValueError("County authority crosswalk mismatch")
    if any(authorities[a]["region"]!=c["region"] for c in counties.values() for a in c["authority_ids"]):
        raise ValueError("Authority region mismatch")
    unmapped=[{"project_id":k,"location":v["location"],"kind":v["kind"],
               "reason":unknown[k]["reason"] if k in unknown else "No explicit county mapping; funding excluded from project mapping" if v["kind"]!="project" else "No explicit county mapping"}
              for k,v in projects.items() if k not in links]
    return {"regions":r["regions"],"counties":list(counties),"mapped_projects":len(links),
            "unmapped":unmapped,"selected_record_count":len(projects),"authority_count":len(used)}


def regional(engine, geography_type, name):
    """Region-level time series or county context; neither is an industrial capacity score."""
    name=check_text(name,100)
    inv=regional_inventory(engine)
    r=engine.snapshot["regional_readiness"]
    if geography_type=="county" and name in inv["counties"]:
        d=county_profile(engine,name)["data"]
        if not d["housing"]["reconciled"] or d["income"] is None or d["unresolved_project_links"] or d["truncated"]:
            raise ValueError("Incomplete county reconciliation")
        authority_rows=_unique(engine.snapshot["local_authorities"],"id")
        for record in d["housing"]["authorities"]:
            a=authority_rows[record["data"]["id"]]
            if (a["total"]!=record["data"]["value"] or a["period"]!=record["data"]["period"]
                or a["source"]!=record["data"]["source_id"] or a["authority"] not in record["title"]):
                raise ValueError("Housing authority evidence mismatch")
        # No project-to-settlement/site capacity inference.
        expected=[w for w in r["water"] if w["county"]==name]
        if [w["data"] for w in d["water"]]!=expected:
            raise ValueError("Water records missing source")
        sectors=Counter(p["data"]["sector"] for p in d["projects"])
        return _envelope(engine,"regional_candidate",{"geography_type":"county","name":name,**d,
            "editorial_sector_counts":dict(sorted(sectors.items())),
            "infrastructure_registers":[{"type":k,"source":_regional_source(engine,k),"site_capacity":None}
                                       for k in ("water","wastewater","grid")],
            "site_feasibility":None})
    if geography_type=="region" and name in inv["regions"]:
        i=r["regions"].index(name)+1
        series=[]
        for key,unit,source in (("employment","people (estimated workplace employment)","employment"),
                                ("disposable_income","EUR million (nominal household disposable income)","income")):
            rows=r[key]
            if any(len(x)!=len(inv["regions"])+1 or type(x[0]) is not int or not _number(x[i]) for x in rows) or len({x[0] for x in rows})!=len(rows):
                raise ValueError("Malformed regional series")
            s=_regional_source(engine,source)
            if s is None: raise ValueError("Missing regional source")
            series.append({"metric":key,"unit":unit,"source":s,"observations":[{"year":x[0],"value":x[i]} for x in sorted(rows)]})
        return _envelope(engine,"regional_candidate",{
            "geography_type":"region","name":name,"series":series,
            "counties":[c["county"] for c in r["counties"] if c["region"]==name],"limits":r["limits"],
            "site_feasibility":None})
    return _envelope(engine,"insufficient_evidence",None)


def sector(engine, sector_id, measure_id):
    """Exact published survey, measure, source and all stored years; no crosswalk."""
    sector_id, measure_id=check_text(sector_id,160),check_text(measure_id,100)
    s=_unique(engine.snapshot["profile_intelligence"]["surveySectors"],"id").get(sector_id)
    if s is None: return _envelope(engine,"insufficient_evidence",None)
    m=_unique(s["measures"],"id").get(measure_id)
    if m is None: return _envelope(engine,"insufficient_evidence",None)
    source=engine.sources.get("profile:"+s["source"])
    if (source is None or s["survey"] not in ("AES","ABSEI") or s["source"]!="survey:"+s["survey"].lower()
        or len(m["years"])!=len(m["values"]) or len(set(m["years"]))!=len(m["years"])
        or any(type(y) is not int for y in m["years"]) or any(v is not None and not _number(v) for v in m["values"])):
        raise ValueError("Invalid survey series")
    points=[{"year":y,"value":v} for y,v in sorted(zip(m["years"],m["values"]))]
    return _envelope(engine,"survey_candidate",{"sector_id":sector_id,"sector":s["name"],"survey":s["survey"],
        "measure_id":measure_id,"metric":m["label"],"unit":m["unit"],"source":source,"observations":points,
        "missing_count":sum(p["value"] is None for p in points),"geography":"Ireland",
        "population":"Foreign-owned agency-assisted enterprises; survey-specific population",
        "crosswalk":None,"regional_estimate":None,"limits":engine.snapshot["enterprise_evidence"]["caveats"]})


def overview(engine):
    p=engine.snapshot["profile_intelligence"]
    return _envelope(engine,"intelligence_inventory",{
        "companies":[{"id":c["id"],"name":c["name"],"financial_records":len(c["financials"])} for c in p["clients"]],
        "projects":[{"id":r["id"],"company_id":r["client"],"location":r["location"],"stage":r["stage"],"kind":r["kind"]} for r in p["projects"]],
        "regional":regional_inventory(engine),
        "survey_sectors":[{"id":s["id"],"name":s["name"],"survey":s["survey"],
                           "measures":[{"id":m["id"],"label":m["label"]} for m in s["measures"]]} for s in p["surveySectors"]]})


def workbench_dataset(engine):
    i=overview(engine)["data"]
    return {"inventory":i,"corporate":[corporate(engine,c["id"])["data"] for c in i["companies"]],
        "delivery":[delivery(engine,p["id"])["data"] for p in i["projects"]],
        "regional":[regional(engine,k,n)["data"] for k,names in (("county",i["regional"]["counties"]),("region",i["regional"]["regions"])) for n in names],
        "survey":[sector(engine,s["id"],m["id"])["data"] for s in i["survey_sectors"] for m in s["measures"]]}
