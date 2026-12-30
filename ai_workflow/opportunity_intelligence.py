"""Private opportunity dossiers, prospective pathway sensitivities and retrospective holdouts."""
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from math import sqrt
from .engine import check_text, valid_url
from .models import forecast_benchmark, outlook_scenario, bounded, HORIZONS
from .release_identity import identity

LIMIT = ("Frozen selected evidence; independent source and methodology reviews pending. "
         "Research hypotheses are not qualified leads, investment intent, forecasts or recommendations.")
PRESETS = (-25, 0, 25)


def envelope(engine,status,data,caveat=LIMIT):
    return engine.envelope(status,data,caveat)|{"runtime_sha256":identity(),"production_ready":False}


def _prospects(engine):
    rows=engine.snapshot["outlook_evidence"]["prospects"]
    result={}
    for row in rows:
        key=check_text(row["name"],100)
        if key in result or type(row["qualified"]) is not bool or row["qualified"] or any(row[k] is not None for k in ("suitability_score","investment_probability")):
            raise ValueError("Invalid selected lead qualification")
        if row["presence_class"] not in ("unknown","announced_irish_project"):
            raise ValueError("Unsupported presence classification")
        if not row["evidence"] or any(not valid_url(url) for url in [*row["evidence"],row["review_url"]]):
            raise ValueError("Missing or invalid lead source")
        result[key]=row
    return result


def opportunity_inventory(engine):
    rows=_prospects(engine)
    return envelope(engine,"opportunity_inventory",{
        "leads":[{"name":r["name"],"sector":r["sector"],"hq":r["hq"],"checked":r["checked"],
                  "presence_class":r["presence_class"],"qualified":False,
                  "track":"expansion_context_only" if r["presence_class"]=="announced_irish_project" else "presence_verification_required"}
                 for r in rows.values()],
        "presence_counts":dict(Counter(r["presence_class"] for r in rows.values())),
        "qualified_count":0,"confirmed_first_entry_count":0,"ranked":False})


def opportunity(engine,name):
    name=check_text(name,100)
    row=_prospects(engine).get(name)
    if row is None:return envelope(engine,"insufficient_evidence",None)
    refs={}
    for url,role in [(u,"recorded_signal_reference") for u in row["evidence"]]+[(row["review_url"],"recorded_footprint_review_reference")]:
        item=refs.setdefault(url,{"url":url,"roles":[],"live_checked":False,"rights_status":"source-specific review pending"})
        if role not in item["roles"]:item["roles"].append(role)
    cro=engine.snapshot["outlook_evidence"]["scenario"]["sources"]
    registry=[{"url":cro[k],"role":"verification_resource_not_company_evidence"} for k in ("cro","croSearch")]
    if not all(valid_url(r["url"]) for r in registry):raise ValueError("Invalid registry resource")
    return envelope(engine,"research_lead_only",{
        "lead":row,"references":list(refs.values()),"registry_resources":registry,
        "track":"expansion_context_only" if row["presence_class"]=="announced_irish_project" else "presence_verification_required",
        "first_entry_qualified":False,"verified_irish_legal_entity":None,"verified_irish_operations":None,
        "gates":[{"check":"Exact legal entity and aliases (CRO)","status":"unverified"},
                 {"check":"Immediate/ultimate group ownership","status":"unverified"},
                 {"check":"Irish activities and actual operational footprint","status":"unverified"},
                 {"check":"Additionality versus other locations and existing commitments","status":"unassessed"},
                 {"check":"Site, regulatory and infrastructure feasibility","status":"unassessed"},
                 {"check":"Independent evidence and source rights","status":"pending"}],
        "forecast":None,"recommendation":None})


def _decimal(value):
    return Decimal(str(value))


def pathways(engine,horizon,project_shock_pct,capex_shock_pct):
    """Apply separate explicit level shocks to each stored scenario's annual outputs."""
    if type(horizon) is not int or horizon not in HORIZONS:raise ValueError("Choose 3, 5 or 10 years")
    for value,label in ((project_shock_pct,"project shock"),(capex_shock_pct,"capex shock")):
        bounded(value,-100,100,label)
    project_factor=1+_decimal(project_shock_pct)/100
    capex_factor=1+_decimal(capex_shock_pct)/100
    paths=[]
    for name in ("downside","base","upside"):
        d=outlook_scenario(engine,name,horizon)["data"]
        annual=[]
        for r in d["annual"]:
            p=int((_decimal(r["projects"])*project_factor).quantize(Decimal("1"),rounding=ROUND_HALF_UP))
            c=float(_decimal(r["capex_eur_bn"])*capex_factor)
            annual.append({"year":r["year"],"baseline_projects":r["projects"],"projects":p,
                           "baseline_capex_eur_bn":r["capex_eur_bn"],"capex_eur_bn":c})
        projects=sum(r["projects"] for r in annual)
        capex=sum(r["capex_eur_bn"] for r in annual)
        paths.append({"scenario":name,"annual":annual,"projects":projects,"capex_eur_bn":capex,
                      "baseline_projects":d["projects"],"baseline_capex_eur_bn":d["capex_eur_bn"],
                      "project_delta":projects-d["projects"],"capex_delta_eur_bn":capex-d["capex_eur_bn"],
                      "assumptions":d["assumptions"]})
    return envelope(engine,"conditional_only",{
        "horizon":horizon,"project_shock_pct":project_shock_pct,"capex_shock_pct":capex_shock_pct,
        "price_base_year":2024,"paths":paths,"historical_anchors":d["historical_anchors"],
        "official_targets":d["official_targets"],"validated_forecast":None,"prediction_interval":None,
        "method":"Separate constant level shocks to each already rounded annual project count (half-up) and real capex path; no estimated relationship between the measures.",
        "scope":"IDA secured project counts and client capex (constant 2024 EUR billion); capex is not new FDI."},
        "Conditional sensitivity only; assumptions do not establish likelihood, sector or regional outcomes. No causal link, probability or investment recommendation.")


def _predict(v,model):
    if model=="last_year":return float(v[-1])
    if model=="trailing_mean":return sum(v[-3:])/3
    return max(0,v[-1]+(v[-1]-v[-4])/3)


def holdout(engine,series_id):
    """Same fixed chronological split for both series, no 2025 selection leakage."""
    b=forecast_benchmark(engine,series_id)
    if b["status"]!="historical_benchmark_only":return envelope(engine,"insufficient_evidence",None)
    rows=b["data"]["observations"]
    if [r["year"] for r in rows]!=list(range(2015,2026)):raise ValueError("Unexpected annual series")
    vals=[r["value"] for r in rows]
    metrics=[]
    for model in ("last_year","trailing_mean","three_year_drift"):
        errors=[_predict(vals[:i],model)-vals[i] for i in range(5,10)]
        metrics.append({"model":model,"mae":sum(map(abs,errors))/5,"rmse":sqrt(sum(e*e for e in errors)/5),
                        "validation_rows":[{"year":rows[i]["year"],"actual":vals[i],"predicted":_predict(vals[:i],model),
                                            "error":errors[i-5]} for i in range(5,10)]})
    winner=min(enumerate(metrics),key=lambda p:(p[1]["mae"],p[0]))[1]
    predict=_predict(vals[:10],winner["model"])
    return envelope(engine,"retrospective_holdout_only",{
        "series_id":series_id,"unit":"dwellings" if series_id=="housing_completions" else "IDA secured project count",
        "initial_training_years":[2015,2019],"rolling_validation_years":[2020,2024],"holdout_year":2025,
        "selection_rule":"Minimum rolling one-step validation MAE, fixed candidate order for ties; 2025 excluded from selection.",
        "candidates":metrics,"selected_model":winner["model"],"holdout":{"actual":vals[-1],"predicted":predict,"error":predict-vals[-1]},
        "observations":rows,"historical_vintage_note":b["data"]["evaluation"]["notes"],
        "validated_forecast":None,"prediction_interval":None},
        "Retrospective chronological holdout using the frozen stored vintages, not a reconstruction of data available at each prediction date. One holdout cannot establish generalisation. No future forecast or calibrated interval.")


def workbench_dataset(engine):
    inventory=opportunity_inventory(engine)["data"]
    return {"inventory":inventory,"leads":[opportunity(engine,r["name"])["data"] for r in inventory["leads"]],
            "pathways":[pathways(engine,h,p,c)["data"] for h in HORIZONS for p in PRESETS for c in PRESETS],
            "holdouts":[holdout(engine,s)["data"] for s in ("ida_projects","housing_completions")]}
