"""Read-only public service integrity probe; no access to user data or secrets."""
import datetime, hashlib, json, pathlib, re, sys, time, urllib.request
BASE="https://utpal-mishra.github.io/IRE-INTELLIGENCE/"
def fetch(path):
    req=urllib.request.Request(BASE+path,headers={"User-Agent":"IRE-Intelligence-service-monitor/1.0","Cache-Control":"no-cache"})
    with urllib.request.urlopen(req,timeout=30) as r:
        if r.status!=200: raise ValueError("Unexpected HTTP status")
        raw=r.read(8_000_001)
        if len(raw)>8_000_000: raise ValueError("Response exceeds size limit")
        return raw
def validate(html,manifest,api):
    if hashlib.sha256(html).hexdigest()!=manifest["html_sha256"]: raise ValueError("Published HTML hash differs from manifest")
    match=re.search(rb'<script id="dataset" type="application/json">([\s\S]*?)</script>',html)
    if not match: raise ValueError("Missing embedded data")
    d=json.loads(match.group(1))
    if not (d["version"]==manifest["version"]==api["release"]): raise ValueError("Release mismatch")
    if not (d["snapshot"]==manifest["snapshot"]==api["snapshot"]): raise ValueError("Snapshot date mismatch")
    expected=[dict(id=r[0],metric=r[1],domain=r[2],period=r[3],value=r[4],unit=r[5],status=r[6],source_id=r[7],source_url=d["sources"][r[7]][3],caveat=r[8]) for r in d["metrics"]]
    if api["observations"]!=expected or api["sources"]!=d["sources"] or len(expected)!=manifest["observations"] or len(d["sources"])!=manifest["sources"]: raise ValueError("Evidence mismatch")
    for k,j in (("local_authorities","authorities"),("relationships","relationships"),("group_investments","groupInvestments"),("investment_performance","performance"),("assurance","assurance"),("outlook_evidence","outlookEvidence"),("investment_lifecycle","lifecycle"),("alpha_candidate","alphaCandidate"),("enterprise_evidence","enterpriseEvidence"),("annual_refresh_2025","annualRefresh2025"),("outcome_contribution","outcomeContribution"),("corporate_intelligence","corporateIntelligence"),("strategic_allocation","strategicAllocation"),("profile_intelligence","profileIntelligence"),("historical_impact","historicalImpact"),("accountability","accountability"),("regional_readiness","regionalReadiness"),("public_value","publicValue"),("resilience","resilience")):
        if j in d and api.get(k)!=d[j]: raise ValueError("API mismatch: "+k)
    return {"release":d["version"],"snapshot":d["snapshot"],"observations":len(expected),"sources":len(d["sources"])}
def main():
    report={"checked_at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"url":BASE,"status":"failed"}
    try:
        # Retry transient mixed-cache or deployment states.
        for attempt in range(3):
            try:
                api=json.loads(fetch("api/v1/observations.json"))
                html=fetch("");result=validate(html,json.loads(fetch("release-manifest.json")),api)
                if "alpha_candidate" in api:
                    forecast=json.loads(fetch("api/v1/forecast.json"));prospects=json.loads(fetch("api/v1/prospects.json"))
                    if forecast["release"]!=result["release"] or prospects["release"]!=result["release"] or forecast["project_count_benchmark"]!=api["alpha_candidate"]["count_benchmark"] or prospects["records"]!=api["outlook_evidence"]["prospects"]: raise ValueError("Forecast or prospect endpoint mismatch")
                embedded=json.loads(re.search(rb'<script id="dataset" type="application/json">([\s\S]*?)</script>',html).group(1))
                if "predictiveIntelligence" in embedded:
                    predictive=json.loads(fetch("api/v1/predictive.json"))
                    if predictive!=dict(release=result["release"],snapshot=result["snapshot"],**embedded["predictiveIntelligence"]): raise ValueError("Predictive API mismatch")
                if "strategicAllocation" in embedded:
                    strategic=json.loads(fetch("api/v1/strategic-allocation.json"))
                    if strategic!=dict(release=result["release"],snapshot=result["snapshot"],**embedded["strategicAllocation"]): raise ValueError("Strategic API mismatch")
                if "profileIntelligence" in embedded:
                    profiles=json.loads(fetch("api/v1/profiles.json"))
                    if profiles!=dict(release=result["release"],snapshot=result["snapshot"],**embedded["profileIntelligence"]): raise ValueError("Profile API mismatch")
                if "historicalImpact" in embedded:
                    historical=json.loads(fetch("api/v1/historical-impact.json"))
                    if historical!=dict(release=result["release"],snapshot=result["snapshot"],**embedded["historicalImpact"]): raise ValueError("Historical API mismatch")
                if "accountability" in embedded:
                    accountability=json.loads(fetch("api/v1/accountability.json"))
                    if accountability!=dict(release=result["release"],snapshot=result["snapshot"],**embedded["accountability"]): raise ValueError("Accountability API mismatch")
                if "regionalReadiness" in embedded:
                    regional=json.loads(fetch("api/v1/regional-readiness.json"))
                    if regional!=dict(release=result["release"],snapshot=result["snapshot"],**embedded["regionalReadiness"]): raise ValueError("Regional readiness API mismatch")
                if "publicValue" in embedded:
                    public=json.loads(fetch("api/v1/public-value.json"))
                    if public!=dict(release=result["release"],snapshot=result["snapshot"],**embedded["publicValue"]): raise ValueError("Public value API mismatch")
                if "resilience" in embedded:
                    risk=json.loads(fetch("api/v1/resilience.json"))
                    if risk!=dict(release=result["release"],snapshot=result["snapshot"],**embedded["resilience"]): raise ValueError("Resilience API mismatch")
                report.update(result,status="passed");break
            except Exception:
                if attempt==2: raise
                time.sleep(5)
    except Exception as exc:
        report["error"]=type(exc).__name__+": "+str(exc)[:300]
    pathlib.Path("service-health.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report))
    if report["status"]!="passed": raise SystemExit(1)
if __name__=="__main__":main()
