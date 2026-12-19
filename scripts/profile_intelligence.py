"""Build selected linked profiles, preserving source scope and abstention."""
import re
def slug(s): return re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")
ALIASES={"Analog Devices, Inc.":"Analog Devices","Qualcomm Incorporated":"Qualcomm"}
SECTORS={"Eli Lilly and Company":"Health & Life Sciences","Analog Devices":"Semiconductors","Johnson & Johnson":"Health & Life Sciences","Qualcomm":"Semiconductors","Freudenberg Medical":"Health & Life Sciences","Dexcom":"Health & Life Sciences","Dedalus":"Health & Life Sciences","OpenAI":"AI & Digitalisation","Infineon Technologies":"Semiconductors","Astellas Ireland":"Health & Life Sciences"}
def build_profiles(d):
    sources={}; projects=[]; clients={}; c=d["corporateIntelligence"]
    def source(key, publisher,title,date,url):
        sources[key]=dict(publisher=publisher,title=title,date=date,url=url);return key
    def core(key):
        p,t,dt,u=d["sources"][key];return source("core:"+key,p,t,dt,u)
    def corporate(key):
        r=c["sources"][key];return source("corporate:"+key,r["publisher"],r["title"],r["date"],r["url"])
    def client(name):
        name=ALIASES.get(name,name); k=slug(name)
        clients.setdefault(k,dict(id=k,name=name,projects=[],listedEntities=[],financials=[]));return k
    def add(id,name,sector,location,period,kind,stage,src,**kw):
        cid=client(name)
        r=dict(id=id,client=cid,sector=sector,location=location,period=str(period),kind=kind,stage=stage,source=src,latest_source=src,amount=None,currency=None,amount_basis=None,planned_jobs=None,job_basis=None,actual_jobs=None,approx_jobs=None,due_year=None,actual_spend=None,note="",related_records=[],geography="Ireland",**{}) 
        r.update(kw);projects.append(r);clients[cid]["projects"].append(id)
    # Two explicitly overlapping case rows are represented by richer group records.
    for i,r in enumerate(d["cases"]):
        name,sector,location,period,amount,jobs,note,src=r
        if name in ("Analog Devices","Qualcomm"):continue
        add("case-"+slug(name)+"-"+slug(period),name,sector,location,period,"project","announcement",core(src),amount=amount,currency="EUR" if amount is not None else None,amount_basis="Reported announced amount" if amount is not None else None,planned_jobs=jobs,job_basis="Reported planned roles" if jobs is not None else None,note=note)
    for r in d["groupInvestments"]:
        name=ALIASES.get(r["group"],r["group"])
        add(r["id"],name,SECTORS[name],r["location"],r["year"],"project","reported opening" if r["kind"]=="Reported project value at opening" else "reported project milestone",core(r["source"]),amount=r["amount"],currency=r["currency"] if r["amount"] is not None else None,amount_basis=r["kind"] if r["amount"] is not None else None,planned_jobs=r["jobs"],job_basis="Reported planned roles" if r["jobs"] is not None else None,note=r["status"]+". "+r["relation"]+". "+r["note"],related_records=["case:Analog Devices 2023"] if r["id"]=="adi-2023" else ["case:Qualcomm 2026 H1"] if r["id"]=="qcom-2026" else [])
    for r in c["delivery"]:
        job_basis=None if r["target"] is None else "At least (combined announcements)" if r["id"]=="oas-2026" else "Reported planned additional roles"
        add(r["id"],r["company"],SECTORS[r["company"]],r["location"],r["id"].split("-")[-1],"project",r["stage"].replace("_"," "),corporate(r["baseline_source"]),latest_source=corporate(r["latest_source"]),planned_jobs=r["target"],job_basis=job_basis,actual_jobs=r["actual"],approx_jobs=r["approx_actual"],due_year=r["target_due_year"],note=r["note"])
    for r in c["funding"]:
        add("fund-"+r["id"],r["name"],"Startup financing (separate)",r["location"],c["sources"][r["source"]]["date"],"financing",r["status"].replace("_"," "),corporate(r["source"]),amount=r["amount"]/1e6,currency=r["currency"],amount_basis=r["stage"],note=r["note"],geography="Ireland and US" if r["id"]=="manna" else "Irish enterprise; funding geography not allocated")
    sony=source("new:sony","IDA Ireland","Sony Interactive Entertainment digital innovation office","2025-04-17","https://www.idaireland.com/latest-news/press-release/sony-interactive-entertainment-establishes-digital-innovation-and-engineering-centre-in-ireland")
    dat=source("new:datavant","IDA Ireland","Datavant opens Galway R&D hub","2025-03-31","https://www.idaireland.com/latest-news/press-release/datavant-opens-global-r-d-hub-in-galway")
    add("sony-2025","Sony Interactive Entertainment","AI & Digitalisation","Dublin","2025-04-17","project","announcement",sony,planned_jobs=100,job_basis="Reported planned roles",note="New digital innovation office; recruitment announced. Government support reported through IDA, financial amount not disclosed.")
    add("datavant-2025","Datavant","Health & Life Sciences","Galway","2025-03-31","project","facility opened",dat,planned_jobs=125,job_basis="Up to (initial hiring plan)",due_year=2027,note="Global development centre opening reported; recruitment underway. Up to 125 roles by end 2027, no matched realised count. IDA support reported, amount not disclosed.")
    for r in c["entities"]:
        clients[client(r["group"])]["listedEntities"].append(dict(id=r["id"],name=r["name"],source=corporate(r["source"]),as_of=r["as_of"],relationship=r["relationship"],cro_id=None,direct_parent=None,site_link=None))
    adi=source("financial:adi","Analog Devices, Inc. / Form 10-K","FY2025 Form 10-K, Note 4 Geographic Information","2025-11-25","https://investor.analog.com/static-files/c7b1cfe4-9a97-4bad-8451-133d50ee23e3#page=70")
    lly=source("financial:lly","Eli Lilly and Company / Form 10-K","2025 Form 10-K, geographic revenue and income tax notes","2026-02-12","https://investor.lilly.com/static-files/0d64699c-0cc7-490e-9152-b2ba1de08634")
    jj=source("financial:jj","Johnson & Johnson / SEC EDGAR","2025 Form 10-K, geographic sales","2026 (2025 annual report)","https://www.sec.gov/Archives/edgar/data/200406/000020040626000016/jnj-20251228.htm")
    def fin(name,geo,metric,values,src,note,period="Fiscal year",unit="USD million"):
        for year,val in values:
            clients[client(name)]["financials"].append(dict(geography=geo,metric=metric,year=year,period=period,value=val,unit=unit,source=src,note=note,status="Issuer filing reported"))
    yrs=[2023,2024,2025]
    fin("Analog Devices","Global","Revenue",list(zip(yrs,[12305.539,9427.157,11019.707])),adi,"Consolidated worldwide revenue; not Irish operations.")
    fin("Analog Devices","Europe","Revenue",list(zip(yrs,[3001.871,2109.529,2285.598])),adi,"Issuer-defined geography (includes Israel); distributor/OEM location, not production or end-customer location.")
    fin("Analog Devices","Ireland","Property, plant and equipment",list(zip(yrs,[573.684,625.658,651.330])),adi,"Balance-sheet stock located in Ireland; not annual capex or investment cash flow.")
    fin("Eli Lilly and Company","Global","Revenue",list(zip(yrs,[34124,45043,65179])),lly,"Consolidated revenue; calendar year.")
    fin("Eli Lilly and Company","Europe","Revenue",list(zip(yrs,[6175,6921,11558])),lly,"Customer or other party location; not European production.")
    fin("Eli Lilly and Company","Ireland","Cash income tax payments",[(2025,6600)],lly,"Rounded $6.6bn group cash payments to Ireland; includes prior-year payment. Not recurring annual liability or project-attributable tax.")
    fin("Johnson & Johnson","Global","Sales to customers",list(zip(yrs,[85159,88821,94193])),jj,"Worldwide sales; not Irish operations.")
    fin("Johnson & Johnson","Europe","Sales to customers",list(zip(yrs,[20410,20212,21535])),jj,"Issuer-reported Europe geographic sales; not Irish output.")
    if "accountability" in d:
        a=d["accountability"]
        for k,r in a["sources"].items():
            source("accountability:"+k,r["publisher"],r["title"],r["date"],r["url"])
        for r in a["projects"]:
            add(r["id"],r["name"],r["sector"],r["location"],r["period"],"project",r["stage"],"accountability:"+r["source"],latest_source="accountability:"+r["latest_source"],amount=r["amount"],currency=r["currency"],amount_basis=r["amount_basis"],planned_jobs=r["planned_jobs"],job_basis=r["job_basis"],due_year=r["due_year"],note=r["note"])
        for r in a["financials"]:
            fin(r["name"],r["geography"],r["metric"],[(r["year"],r["value"])],"accountability:"+r["source"],r["note"],r["period"],r["unit"])
    themes=[dict(id=slug(r[0]),name=r[0],opportunity=r[1],constraint=r[2],projects=[]) for r in d["lifecycle"]["sector_directions"]]
    themes.append(dict(id=slug("Startup financing (separate)"),name="Startup financing (separate)",opportunity="Follow public financing milestones",constraint="Not FDI, capex or an Irish-only funding allocation",projects=[]))
    for r in projects:
        next(t for t in themes if t["name"]==r["sector"])["projects"].append(r["id"])
    e=d["enterpriseEvidence"];stat=[]
    for src in ("absei","aes"):
        meta=e["sources"][src];sid=source("survey:"+src,"DETE",src.upper()+" published tables",str(meta["vintage"]),meta["publication"])
        tables=[t for t in e["tables"] if t["source"]==src]
        for sector in dict.fromkeys(r["sector"] for t in tables for r in t["rows"]):
            if sector=="Grand Total":continue
            stat.append(dict(id=src+":"+slug(sector),name=sector,survey=src.upper(),source=sid,measures=[dict(id=t["id"],label=t["label"],unit=t["unit"],years=t["years"],values=next(r["values"] for r in t["rows"] if r["sector"]==sector)) for t in tables if any(r["sector"]==sector for r in t["rows"])]))
    return dict(schema_version="1.0",reviewed=d.get("accountability",{}).get("reviewed","2026-12-18"),status="selected_public_evidence_not_complete_register",sources=sources,projects=projects,clients=sorted(clients.values(),key=lambda x:x["name"]),themes=themes,surveySectors=stat,coverage=dict(profile_records=len(projects),project_records=sum(r["kind"]=="project" for r in projects),financing_records=sum(r["kind"]=="financing" for r in projects),client_records=len(clients),listed_entities=sum(len(x["listedEntities"]) for x in clients.values()),financial_observations=sum(len(x["financials"]) for x in clients.values()),exact_job_delivery=sum(r["actual_jobs"] is not None for r in projects),approximate_delivery=sum(r["approx_jobs"] is not None for r in projects),actual_spend=sum(r["actual_spend"] is not None for r in projects),universe_total=None,source_overlap_removed=2),rules=["Selected records, not all Irish investments or confirmed IDA client list; no national coverage percentage.","Themes are editorial navigation, not official statistical crosswalks. Survey sector profiles stay separate by published source grain and vintage.","Funding and projects, currencies, milestones, planned and delivered outcomes are never summed; project records may represent distinct cohorts or incremental commitments, not unique sites.","Unknown means not disclosed in reviewed evidence; absence is not zero, failure or no investment.","European customer sales, Irish asset stock and cash tax payments are separate measures, not attributed project outcomes. No causal ROI, government contribution or forecast inferred."])
