"""Rebuild the offline dashboard from the reviewed JSON; never promote candidates implicitly."""
import json, pathlib, re, math, hashlib, argparse, sys
from predictive_intelligence import build_predictive
from strategic_protocol import build_strategic
from profile_intelligence import build_profiles
from historical_impact import validate_historical
from accountability import validate_accountability
from regional_readiness import validate_regional
from public_value import validate_public_value
from resilience import validate_resilience
ROOT=pathlib.Path(__file__).resolve().parents[1]
DATA=ROOT/"data"/"phase0-snapshot.json"
HTML=ROOT/"index.html"
PATTERN=re.compile(r'<script id="dataset" type="application/json">([\s\S]*?)</script>')
STATUSES={"Observed","Committed","Announced","Target","Estimated"}
def validate(d):
    seen=set()
    for r in d["metrics"]:
        if len(r)!=9 or not r[0] or r[0] in seen or r[7] not in d["sources"]: raise ValueError("Invalid metric ID or lineage")
        seen.add(r[0])
        if r[6] not in STATUSES: raise ValueError("Invalid status")
        if r[4] is not None and (type(r[4]) not in (float,int) or not math.isfinite(r[4])): raise ValueError("Invalid metric value")
        if not all(isinstance(r[i],str) and r[i] for i in (1,2,3,5,8)): raise ValueError("Missing measurement definition")
    for k,s in d["sources"].items():
        if len(s)!=4 or not all(isinstance(x,str) and x for x in s) or not s[3].startswith("https://"): raise ValueError("Invalid source "+k)
    for row in d["cases"]:
        if len(row)!=8 or row[7] not in d["sources"]: raise ValueError("Invalid case source")
    for p in d["policies"]:
        if p[4] not in d["sources"]: raise ValueError("Invalid policy source")
    m={r[0]:r[4] for r in d["metrics"]}
    if sum(m[k] for k in ("homeSingle","homeScheme","homeApt"))!=m["home26q3"]: raise ValueError("Dwelling reconciliation")
    if m["invest25"]+m["invest26"]!=d["targets"][0][1] or m["reg25"]+m["reg26"]!=d["targets"][1][1] or m["planned25"]+m["planned26"]!=d["targets"][2][1]: raise ValueError("Strategy arithmetic")
    if len(d.get("authorities",[]))!=31 or len({r["id"] for r in d["authorities"]})!=31: raise ValueError("Local authority coverage")
    for k,id in (("single","homeSingle"),("scheme","homeScheme"),("apartment","homeApt"),("total","home26q3")):
        if sum(r[k] for r in d["authorities"])!=m[id]: raise ValueError("Local authority reconciliation "+k)
    if any(r["source"] not in d["sources"] or r["total"]!=r["single"]+r["scheme"]+r["apartment"] for r in d["authorities"]): raise ValueError("Invalid authority record")
    if any(r[4] not in d["sources"] for r in d["relationships"]): raise ValueError("Invalid relationship source")
    groups=d["groupInvestments"]
    if len({r["id"] for r in groups})!=len(groups): raise ValueError("Duplicate group project")
    for r in groups:
        if r["source"] not in d["sources"] or r["currency"] not in ("EUR","USD") or (r["amount"] is None and r["include"]): raise ValueError("Invalid group evidence")
        if r["amount"] is not None and (type(r["amount"]) not in (int,float) or r["amount"]<0 or not math.isfinite(r["amount"])): raise ValueError("Invalid reported project amount")
    for year in (2023,2024):
        if abs(sum(m[k+str(year)] for k in ("equity","reinvest","other"))-m["fdiflow"+str(year)])>0.002: raise ValueError("FDI component reconciliation")
    if sum(r["amount"] for r in groups if r["group"]=="Eli Lilly and Company" and r["include"])!=2800: raise ValueError("Lilly incremental amount reconciliation")
    a=d["assurance"]; audit=a["sourceAudit"]
    if len(audit)!=len(d["sources"]) or {r["id"] for r in audit}!=set(d["sources"]): raise ValueError("Source audit coverage")
    for r in audit:
        s=d["sources"][r["id"]]
        if [r["publisher"],r["release"],r["date"],r["url"]]!=s or r["metric_count"]!=sum(x[7]==r["id"] for x in d["metrics"]): raise ValueError("Source audit mismatch")
    if a["candidateTotal"]!=sum(x[1] for x in a["candidateCounts"]): raise ValueError("Candidate count mismatch")
    for r in a["coverage"]:
        if r["total"]!=len(groups) or r["reported"]!=sum(x[r["field"]] is not None for x in groups): raise ValueError("Group coverage mismatch")
    o=d["outlookEvidence"]
    if [r["year"] for r in o["projects"]]!=list(range(2015,2026)): raise ValueError("Project series coverage")
    if [r["year"] for r in o["expenditure"]]!=list(range(2000,2025)): raise ValueError("ABSEI series coverage")
    for r in o["expenditure"]:
        if abs(r["payroll"]+r["irish_materials"]+r["irish_services"]-r["rounded_component_sum"])>0.001: raise ValueError("Rounded component sum")
    if sum(x["share_pct"] for x in o["scenario"]["sectors"])!=100: raise ValueError("Scenario allocation")
    if len({r["name"] for r in o["prospects"]})!=7 or any(r["qualified"] or r["suitability_score"] is not None or r["investment_probability"] is not None for r in o["prospects"]): raise ValueError("Invalid Day 1 prospect claims")
    if sum(r["presence_class"]=="announced_irish_project" for r in o["prospects"])!=1: raise ValueError("Project exclusion")
    life=d.get("lifecycle")
    if life:
        ls=life["sources"]
        if any(len(s)!=4 or not s[3].startswith("https://") for s in ls.values()): raise ValueError("Lifecycle source schema")
        for key in ("startup_years","startups","events"):
            if any(r["source"] not in ls for r in life[key]): raise ValueError("Lifecycle source reference")
        if life["brexit"]["source"] not in ls: raise ValueError("Brexit source reference")
        if len({r["name"] for r in life["startups"]})!=len(life["startups"]): raise ValueError("Duplicate startup")
        if any(r["planned"] is not None or r["actual"] is not None for r in life["events"]): raise ValueError("Unreviewed lifecycle outcome")
    if "alphaCandidate" in d:
        a=d["alphaCandidate"]
        if a["status"]!="technical_candidate_not_formal_alpha" or len(a["workstreams"])!=7: raise ValueError("Alpha gate metadata")
        b=a["count_benchmark"]
        v=[r["value"] for r in o["projects"]]
        for r in b["results"]:
            k=r["model"]
            def predict(h):
                return max(0,h[-1] if k==0 else sum(h[-3:])/3 if k==1 else h[-1]+(h[-1]-h[-4])/3)
            for i,row in enumerate(r["rows"],5):
                if row["year"]!=o["projects"][i]["year"] or row["actual"]!=v[i] or abs(row["predicted"]-predict(v[:i]))>1e-8: raise ValueError("Model rolling validation mismatch")
            if r["holdout"]["year"]!=2025 or r["holdout"]["actual"]!=v[-1] or abs(r["holdout"]["predicted"]-predict(v[:-1]))>1e-8: raise ValueError("Model holdout mismatch")
            if abs(r["mae"]-sum(abs(x["predicted"]-x["actual"]) for x in r["rows"])/len(r["rows"]))>1e-8: raise ValueError("Model MAE mismatch")
        if b["selected"]!=min(b["results"],key=lambda r:(r["mae"],r["model"]))["name"] or b["capexForecast"] is not None or b["sectorForecast"] is not None: raise ValueError("Model selection / abstention")
        if len(a["sector_evidence"]["rows"])!=3 or not a["sector_evidence"]["source"].startswith("https://"): raise ValueError("Sector evidence contract")
    if "enterpriseEvidence" in d:
        validate_enterprise(d["enterpriseEvidence"])
    if "corporateIntelligence" in d: validate_corporate(d["corporateIntelligence"])
    if "predictiveIntelligence" in d and d["predictiveIntelligence"]!=build_predictive(d): raise ValueError("Predictive benchmark reproduction mismatch")
    if "strategicAllocation" in d and d["strategicAllocation"]!=build_strategic(d): raise ValueError("Strategic protocol mismatch")
    if "profileIntelligence" in d and d["profileIntelligence"]!=build_profiles(d): raise ValueError("Profile register reproduction mismatch")
    if "historicalImpact" in d: validate_historical(d)
    if "accountability" in d: validate_accountability(d)
    if "regionalReadiness" in d: validate_regional(d)
    if "publicValue" in d: validate_public_value(d)
    if "resilience" in d: validate_resilience(d)
    return len(seen)
def validate_enterprise(e):
    expected={"sales":494167,"employment":264644,"exports":474982,"payroll":26029,"irish_materials":5123,"irish_services":12162,"value_added":199737,"direct_expenditure":43314,"aes_total":325288,"aes_pft":306679}
    if set(expected)!={t["id"] for t in e["tables"]}: raise ValueError("Survey table coverage")
    for t in e["tables"]:
        aes=t["source"]=="aes"
        if t["years"]!=list(range(2016,2026) if aes else range(2000,2025)): raise ValueError("Survey vintage")
        rows=t["rows"]
        if len(rows)!=(24 if aes else 7) or len({r["sector"] for r in rows})!=len(rows) or rows[-1]["sector"]!="Grand Total": raise ValueError("Survey grain")
        if any(len(r["values"])!=len(t["years"]) or any(v is not None and (type(v)!=int or (v<0 and t["id"]!="value_added")) for v in r["values"]) for r in rows): raise ValueError("Survey values")
        if rows[-1]["values"][-1]!=expected[t["id"]]: raise ValueError("Survey headline")
        for i in range(len(t["years"])):
            values=[r["values"][i] for r in rows]
            if values[-1] is None or (aes and None in values): raise ValueError("Survey totals missing")
            if None not in values and abs(sum(values[:-1])-values[-1])>(0 if aes else 2): raise ValueError("Survey sector reconciliation")
def validate_corporate(c):
    sources=c["sources"]
    if any(not s["url"].startswith("https://") or not s["date"] or not s["publisher"] for s in sources.values()): raise ValueError("Corporate source lineage")
    for collection in ("delivery","entities","funding"):
        rows=c[collection]
        if len({r["id"] for r in rows})!=len(rows): raise ValueError("Duplicate corporate record")
    for r in c["delivery"]:
        if r["baseline_source"] not in sources or r["latest_source"] not in sources or r["as_of"]!=sources[r["latest_source"]]["date"]: raise ValueError("Delivery lineage")
        if r["stage"] not in ("announced","reported_filled","reported_in_progress","facility_opened"): raise ValueError("Delivery status")
        if any(v is not None and (type(v)!=int or v<=0) for v in (r["target"],r["actual"],r["target_due_year"])): raise ValueError("Delivery units")
        if r["actual"] is not None and (r["target"] is None or r["approx_actual"] is not None): raise ValueError("Unmatched numeric delivery")
        if (r["stage"]=="reported_filled")!=(r["target"] is not None and r["actual"] is not None and r["actual"]>=r["target"]): raise ValueError("Delivery status mismatch")
        if (r["stage"]=="reported_in_progress")!=bool(r["approx_actual"]): raise ValueError("Approximate delivery mismatch")
    for r in c["entities"]:
        if r["source"] not in sources or r["jurisdiction"]!="Ireland" or r["as_of"]!=sources[r["source"]]["date"]: raise ValueError("Entity lineage")
        if any(r[k] is not None for k in ("cro_id","direct_parent","ownership_pct","annual_revenue_eur","annual_profit_eur","site_link")): raise ValueError("Unsupported ownership/financial claim")
    for r in c["funding"]:
        if r["source"] not in sources or r["currency"] not in ("EUR","USD") or type(r["amount"])!=int or r["amount"]<=0 or r["status"] not in ("secured_reported","closed_reported","potential_ceiling"): raise ValueError("Invalid funding evidence")
        if (r["stage"]=="Equity due diligence")!=(r["status"]=="potential_ceiling"): raise ValueError("Potential funding must not be closed")
    if any(r["source"] not in sources for r in c["gaps"]): raise ValueError("Gap lineage")
def derived_endpoints(d):
    o=d['outlookEvidence']
    s=o["scenario"]
    scenarios=[]
    for a in s["assumptions"]:
        for n in (3,5,10):
            annual=[dict(year=2027+i,projects=math.floor(a["projects"]*(1+a["project_growth"])**i+0.5),capex_eur_bn=round(a["capex_eur_bn"]*(1+a["capex_real_growth"])**i,6)) for i in range(n)]
            total=sum(r["capex_eur_bn"] for r in annual)
            scenarios.append(dict(scenario=a["id"],horizon=n,annual=annual,projects=sum(r["projects"] for r in annual),capex_eur_bn=round(total,6),sectors=[dict(name=x["name"],share_pct=x["share_pct"],capex_eur_bn=round(total*x["share_pct"]/100,6)) for x in s["sectors"]]))
    return {"forecast.json":dict(schema_version="1.0",release=d["version"],snapshot=d["snapshot"],status="conditional_scenarios_not_validated_forecast",assumptions=s,project_count_benchmark=d["alphaCandidate"]["count_benchmark"],coverage=o["coverage"],scenarios=scenarios),
            "prospects.json":dict(schema_version="1.0",release=d["version"],snapshot=d["snapshot"],status="research_only_no_qualified_investor_pipeline",records=o["prospects"])}
def run(check=False):
    raw=DATA.read_bytes(); d=json.loads(raw); n=validate(d)
    html=HTML.read_text(encoding="utf-8")
    match=PATTERN.search(html)
    if not match: raise ValueError("Missing embedded dataset")
    if check:
        if json.loads(match.group(1))!=d: raise ValueError("Embedded snapshot differs from reviewed source")
    else:
        payload=json.dumps(d,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")
        updated=PATTERN.sub(lambda _: '<script id="dataset" type="application/json">'+payload+'</script>',html,count=1)
        HTML.write_text(updated,encoding="utf-8")
    api={"schema_version":"1.0","snapshot":d["snapshot"],"release":d["version"],"observations":[dict(id=r[0],metric=r[1],domain=r[2],period=r[3],value=r[4],unit=r[5],status=r[6],source_id=r[7],source_url=d["sources"][r[7]][3],caveat=r[8]) for r in d["metrics"]],"sources":d["sources"],"local_authorities":d["authorities"],"relationships":d["relationships"],"group_investments":d["groupInvestments"],"investment_performance":d["performance"],"assurance":d["assurance"],"outlook_evidence":d["outlookEvidence"]}
    if "lifecycle" in d: api["investment_lifecycle"]=d["lifecycle"]
    if "alphaCandidate" in d: api["alpha_candidate"]=d["alphaCandidate"]
    for key,api_key in (("enterpriseEvidence","enterprise_evidence"),("annualRefresh2025","annual_refresh_2025"),("outcomeContribution","outcome_contribution"),("corporateIntelligence","corporate_intelligence"),("strategicAllocation","strategic_allocation"),("profileIntelligence","profile_intelligence"),("historicalImpact","historical_impact"),("accountability","accountability"),("regionalReadiness","regional_readiness"),("publicValue","public_value"),("resilience","resilience")):
        if key in d: api[api_key]=d[key]
    api_path=ROOT/"api"/"v1"/"observations.json"
    if check:
        if json.loads(api_path.read_text(encoding="utf-8"))!=api: raise ValueError("Static API snapshot mismatch")
    else:
        api_path.parent.mkdir(parents=True,exist_ok=True); api_path.write_text(json.dumps(api,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    if "alphaCandidate" in d:
        for name,payload in derived_endpoints(d).items():
            target=ROOT/"api"/"v1"/name
            if check:
                if json.loads(target.read_text(encoding="utf-8"))!=payload: raise ValueError("Derived endpoint mismatch "+name)
            else: target.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    if "predictiveIntelligence" in d:
        target=ROOT/"api"/"v1"/"predictive.json"
        payload=dict(release=d["version"],snapshot=d["snapshot"],**d["predictiveIntelligence"])
        if check:
            if json.loads(target.read_text(encoding="utf-8"))!=payload: raise ValueError("Predictive API mismatch")
        else: target.write_text(json.dumps(payload,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    if "strategicAllocation" in d:
        target=ROOT/"api"/"v1"/"strategic-allocation.json"
        payload=dict(release=d["version"],snapshot=d["snapshot"],**d["strategicAllocation"])
        if check:
            if json.loads(target.read_text(encoding="utf-8"))!=payload: raise ValueError("Strategic API mismatch")
        else: target.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    if "profileIntelligence" in d:
        target=ROOT/"api"/"v1"/"profiles.json"
        payload=dict(release=d["version"],snapshot=d["snapshot"],**d["profileIntelligence"])
        if check:
            if json.loads(target.read_text(encoding="utf-8"))!=payload: raise ValueError("Profile API mismatch")
        else: target.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    if "historicalImpact" in d:
        target=ROOT/"api"/"v1"/"historical-impact.json"
        payload=dict(release=d["version"],snapshot=d["snapshot"],**d["historicalImpact"])
        if check:
            if json.loads(target.read_text(encoding="utf-8"))!=payload: raise ValueError("Historical API mismatch")
        else: target.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    if "accountability" in d:
        target=ROOT/"api"/"v1"/"accountability.json"
        payload=dict(release=d["version"],snapshot=d["snapshot"],**d["accountability"])
        if check:
            if json.loads(target.read_text(encoding="utf-8"))!=payload: raise ValueError("Accountability API mismatch")
        else: target.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    if "regionalReadiness" in d:
        target=ROOT/"api"/"v1"/"regional-readiness.json"
        payload=dict(release=d["version"],snapshot=d["snapshot"],**d["regionalReadiness"])
        if check:
            if json.loads(target.read_text(encoding="utf-8"))!=payload: raise ValueError("Regional readiness API mismatch")
        else: target.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    if "publicValue" in d:
        target=ROOT/"api"/"v1"/"public-value.json"
        payload=dict(release=d["version"],snapshot=d["snapshot"],**d["publicValue"])
        if check:
            if json.loads(target.read_text(encoding="utf-8"))!=payload: raise ValueError("Public value API mismatch")
        else: target.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    if "resilience" in d:
        target=ROOT/"api"/"v1"/"resilience.json"
        payload=dict(release=d["version"],snapshot=d["snapshot"],**d["resilience"])
        if check:
            if json.loads(target.read_text(encoding="utf-8"))!=payload: raise ValueError("Resilience API mismatch")
        else: target.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    manifest={"version":d.get("version"),"snapshot":d.get("snapshot"),"observations":n,"sources":len(d["sources"]),"snapshot_sha256":hashlib.sha256(raw).hexdigest(),"html_sha256":hashlib.sha256(HTML.read_bytes()).hexdigest(),"validation":"schema_and_reconciliation_passed","release_status":"preview_candidate"}
    print(json.dumps(manifest,indent=2))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--check",action="store_true");run(p.parse_args().check)
