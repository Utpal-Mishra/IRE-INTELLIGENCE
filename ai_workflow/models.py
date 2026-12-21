"""Deterministic, bounded adapters for the dashboard's experimental models.

Dashboard reference functions: predict/backtest, countModel, scenarioRows,
allocationModel, strategicAllocation (index.html). Results are historical
benchmarks or conditional arithmetic, never validated forecasts/returns.
"""
from math import floor, isfinite, sqrt
from .engine import check_text, valid_url

EPS = 1e-8
HORIZONS = (3, 5, 10)
MODEL_VERSION = "dashboard-model-contract-1"
BENCHMARK_YEARS = list(range(2015, 2026))


def bounded(value, low, high, label):
    if type(value) not in (int, float) or not low <= value <= high or not isfinite(value):
        raise ValueError(f"{label} must be finite and in [{low}, {high}]")
    return value


def vector(values, size, low, high, label, default):
    if values is None:
        return [default] * size
    if type(values) is not list or len(values) != size:
        raise ValueError(f"{label} must contain exactly {size} values in canonical sector/objective order")
    return [bounded(v, low, high, label) for v in values]


def _predict(values, model):
    if model == 0:
        return max(0, values[-1])
    if model == 1:
        return max(0, sum(values[-3:])/3)
    return max(0, values[-1] + (values[-1]-values[-4])/3)


def _js_round(value):
    return floor(value + 0.5)


def _count_model(series):
    """Same split, candidates, selection tie-break and metrics as countModel."""
    vals = [r["value"] for r in series]
    results = []
    for model, name in enumerate(("Last year", "Trailing 3-year mean", "3-year drift")):
        rows = []
        for i in range(5, len(vals)-1):
            p = _predict(vals[:i], model)
            rows.append({"year": series[i]["year"], "actual": vals[i], "predicted": p,
                         "error": p-vals[i]})
        mae = sum(abs(r["error"]) for r in rows)/len(rows)
        rmse = sqrt(sum(r["error"]**2 for r in rows)/len(rows))
        bias = sum(r["error"] for r in rows)/len(rows)
        hold = _predict(vals[:-1], model)
        scale = sum(abs(vals[i]-vals[i-1]) for i in range(1,5))/4
        results.append({"name": name, "model": model, "rows": rows, "mae": mae,
                        "rmse": rmse, "bias": bias, "mase": mae/scale if scale else None,
                        "holdout": {"year": series[-1]["year"], "actual": vals[-1],
                                    "predicted": hold, "error": hold-vals[-1]}})
    selected = min(results, key=lambda x: (x["mae"], x["model"]))
    return {"status": "historical benchmark only; not a validated forecast",
            "measure": "Annual IDA secured project count", "trainingYears": [series[0]["year"],series[4]["year"]],
            "validationYears": [series[5]["year"],series[-2]["year"]], "holdoutYear": series[-1]["year"],
            "selected": selected["name"], "results": results, "benchmarkYear": series[-1]["year"]+1,
            "benchmark": _predict(vals,selected["model"]), "capexForecast": None, "sectorForecast": None,
            "notes": "Original release vintages; small sample, structural changes and 2026 H1 excluded. Select on 2020–24 only; 2025 is independent of model selection. Benchmark ignores 2026 H1 and is not an official forecast. MASE uses initial training naive error scale."}


def _housing_model(series):
    vals = [r["value"] for r in series]
    results = []
    for model, identifier in ((0,"naive"),(2,"drift3")):
        errors = []
        for i in range(6,len(vals)):
            p = _predict(vals[:i],model)
            errors.append({"year":series[i]["year"],"actual": vals[i],
                           "predicted": _js_round(p),"error": abs(vals[i]-p)})
        results.append({"model":identifier,"mae":sum(r["error"] for r in errors)/len(errors),
                        "errors":errors})
    results.sort(key=lambda r:r["mae"])
    winner=results[0]
    p=_predict(vals,0 if winner["model"]=="naive" else 2)
    err=max(r["error"] for r in winner["errors"])
    return {"results":results,"selected":winner["model"],"benchmarkYear":series[-1]["year"]+1,
            "benchmark":_js_round(p),"error_envelope":[max(0,_js_round(p-err)),_js_round(p+err)],
            "trainingYears":[series[0]["year"],series[5]["year"]],
            "validationYears":[series[6]["year"],series[-1]["year"]],
            "independent_holdout":None,
            "notes":"Single revised CSO 2026 vintage; model selected on the same five years used to evaluate it. Largest absolute error envelope, not a calibrated interval; ignores available 2026 quarters."}


def forecast_benchmark(engine, series_id):
    series_id=check_text(series_id,80)
    if series_id=="housing_completions":
        records=[engine.records.get("observation:dw"+str(y)) for y in BENCHMARK_YEARS]
        if not all(r and r["data"]["period"]==str(y) and r["data"]["status"]=="Observed"
                   and r["data"]["source_id"]=="T" and r["data"]["unit"]=="dwellings"
                   and r["data"]["metric"]=="New dwellings completed"
                   for y,r in zip(BENCHMARK_YEARS,records)):
            return engine.envelope("insufficient_evidence",None,"Housing model requires its reviewed complete annual vintage.")
        series=[{"year":y,"value":r["data"]["value"],"evidence":r} for y,r in zip(BENCHMARK_YEARS,records)]
        model_fn=_housing_model
    elif series_id=="ida_projects":
        series=engine.snapshot["outlook_evidence"]["projects"]
        if [r["year"] for r in series]!=BENCHMARK_YEARS or not all(valid_url(r.get("source")) for r in series):
            return engine.envelope("insufficient_evidence",None,"Project model requires its reviewed complete source-linked annual series.")
        model_fn=_count_model
    else:
        return engine.envelope("insufficient_evidence",None,"Supported historical benchmarks: housing_completions and ida_projects only.")
    if any(type(r["value"]) is not int or r["value"]<0 for r in series):
        return engine.envelope("insufficient_evidence",None,"Missing or invalid count in model input.")
    return engine.envelope("historical_benchmark_only",{
        "series_id":series_id,"model_version":MODEL_VERSION,"observations":series,
        "evaluation":model_fn(series),"validated_forecast":None,
        "source_review_status":"source-specific rights and independent methodology review pending",
    },"Historical model evaluation only. No official forecast, calibrated uncertainty or policy recommendation.")


def _scenario(engine, scenario, horizon):
    scenario=check_text(scenario,30)
    if scenario not in ("downside","base","upside"):
        raise ValueError("scenario must be downside, base or upside")
    if type(horizon) is not int or horizon not in HORIZONS:
        raise ValueError("horizon must be 3, 5 or 10 years")
    data=engine.snapshot["outlook_evidence"]["scenario"]
    assumptions=next((x for x in data["assumptions"] if x["id"]==scenario),None)
    if assumptions is None:
        raise ValueError("scenario must be downside, base or upside")
    if (data["status"]!="illustrative_planning_assumptions_not_validated_forecast"
        or data["start_year"]!=2027 or data["price_base_year"]!=2024
        or data["end_year"]!=2036 or len(data["sectors"])!=7
        or len({x["name"] for x in data["sectors"]})!=7
        or not all(type(x["share_pct"]) in (int,float) and 0<=x["share_pct"]<=100 for x in data["sectors"])
        or abs(sum(x["share_pct"] for x in data["sectors"])-100)>EPS
        or not all(valid_url(row.get("source")) for row in data["historical_anchors"])
        or not valid_url(data["official_targets"].get("source"))):
        raise ValueError("Stored scenario contract changed; review required")
    bounded(assumptions["projects"],0,1000000,"assumed projects")
    bounded(assumptions["project_growth"],0,1,"assumed project growth")
    bounded(assumptions["capex_eur_bn"],0.000001,100000,"assumed capex")
    bounded(assumptions["capex_real_growth"],0,1,"assumed capex growth")
    return data,assumptions


def _annual(s,horizon):
    return [{"year":2027+i,"projects":_js_round(s["projects"]*(1+s["project_growth"])**i),
             "capex_eur_bn":s["capex_eur_bn"]*(1+s["capex_real_growth"])**i} for i in range(horizon)]


def outlook_scenario(engine, scenario="base", horizon=5):
    d,s=_scenario(engine,scenario,horizon)
    annual=_annual(s,horizon)
    total=sum(r["capex_eur_bn"] for r in annual)
    return engine.envelope("conditional_only",{"model_version":MODEL_VERSION,
        "status":d["status"],"scenario":s["id"],"price_base_year":d["price_base_year"],
        "annual":annual,"projects":sum(r["projects"] for r in annual),"capex_eur_bn":total,
        "sectors":[{"name":r["name"],"share_pct":r["share_pct"],"capex_eur_bn":total*r["share_pct"]/100}
                   for r in d["sectors"]],"assumptions":s,"historical_anchors":d["historical_anchors"],
        "official_targets":d["official_targets"],"sector_allocation_status":d["sector_allocation_status"],
        "validated_forecast":None,
    },"Illustrative pathway, not a forecast. Constant 2024 EUR billion of client capex, not new FDI. Sector shares are assumptions.")


def _allocation_base(engine, scenario, horizon, growth_pct, headroom_pct):
    d,s=_scenario(engine,scenario,horizon)
    growth_pct=bounded(growth_pct,0,200,"growth_pct")
    headroom=vector(headroom_pct,len(d["sectors"]),0,300,"headroom_pct",50)
    annual=[{"year":r["year"],"baseline":r["capex_eur_bn"]} for r in _annual(s,horizon)]
    base=sum(r["baseline"] for r in annual)
    return d,s,annual,base,base*growth_pct/100,headroom


def sector_allocation(engine, scenario="base", horizon=5, growth_pct=20,
                      headroom_pct=None, return_indices=None, return_weight=60,
                      diversification_cap_pct=30):
    """Original Allocation Lab: focused and diversified paths."""
    d,s,annual,base,target,caps=_allocation_base(engine,scenario,horizon,growth_pct,headroom_pct)
    k=len(d["sectors"])
    returns=vector(return_indices,k,0,100,"return_indices",50)
    return_weight=bounded(return_weight,0,100,"return_weight")
    divcap=bounded(diversification_cap_pct,15,100,"diversification_cap_pct")
    rows=[]
    for i,sector in enumerate(d["sectors"]):
        baseline=base*sector["share_pct"]/100
        rows.append({"name":sector["name"],"share":sector["share_pct"],"baseline":baseline,
                     "capPct":caps[i],"returnIndex":returns[i],"headroom":baseline*caps[i]/100})
    m=max((r["headroom"] for r in rows),default=0)
    alpha=return_weight/100
    for r in rows:
        r["investmentScore"]=100*r["headroom"]/m if m>EPS else 0
        r["score"]=(1-alpha)*r["investmentScore"]+alpha*r["returnIndex"] if r["headroom"]>EPS else 0
    score_sum=sum(r["score"] for r in rows)
    eligible=sum(r["headroom"]>EPS for r in rows)
    for r in rows:
        r["weight"]=(100*r["score"]/score_sum if score_sum>EPS else 100/eligible) if r["headroom"]>EPS else 0
    rank=sorted(range(k),key=lambda i:(-rows[i]["score"],-rows[i]["headroom"],i))
    total_cap=sum(r["headroom"] for r in rows)
    focused=[0]*k
    best_count=k+1
    best_value=-float("inf")
    if target>EPS:
        if total_cap+EPS<target:
            focused=[r["headroom"] for r in rows]
        else:
            for mask in range(1,1<<k):
                ids=[i for i in rank if mask&(1<<i) and rows[i]["headroom"]>EPS]
                if len(ids)>best_count or sum(rows[i]["headroom"] for i in ids)+EPS<target:
                    continue
                x=[0]*k
                left=target
                for i in ids:
                    x[i]=min(rows[i]["headroom"],max(0,left))
                    left-=x[i]
                count=sum(v>EPS for v in x)
                value=sum(v*rows[i]["score"] for i,v in enumerate(x))
                if count<best_count or (count==best_count and value>best_value+EPS):
                    focused,best_count,best_value=x,count,value
    limits=[min(r["headroom"],target*divcap/100) for r in rows]
    diversified=[0]*k
    left=target
    for _ in range(k+1):
        if left<=EPS:
            break
        active=[i for i in rank if limits[i]-diversified[i]>EPS]
        if not active:
            break
        weight=sum(rows[i]["weight"] for i in active)
        given=0
        for i in active:
            amount=min(limits[i]-diversified[i],left*(rows[i]["weight"]/weight if weight>EPS else 1/len(active)))
            diversified[i]+=amount
            given+=amount
        if given<=EPS:
            break
        left-=given

    def pack(name,x):
        delivered=sum(x)
        gap=max(0,target-delivered)
        return {"name":name,"delivered":delivered,"gap":gap,"feasible":gap<=EPS,
                "count":sum(v>EPS for v in x),"maxShare":100*max(x)/delivered if delivered>EPS else 0,
                "returnIndex":sum(v*rows[i]["returnIndex"] for i,v in enumerate(x))/delivered if delivered>EPS else None,
                "sectors":[{"name":r["name"],"baseline":r["baseline"],"additional":x[i],
                            "total":r["baseline"]+x[i]} for i,r in enumerate(rows)],
                "annual":[{"year":r["year"],"baseline":r["baseline"],"additional":delivered*r["baseline"]/base,
                           "total":r["baseline"]+delivered*r["baseline"]/base} for r in annual]}
    result={"status":"Conditional planning only; no observed sector returns or capacity",
            "measure":"Cumulative additional IDA client capex, constant 2024 EUR bn; not new FDI",
            "input":{"baseline":s["id"],"growth":growth_pct,"horizon":horizon,"returnWeight":return_weight,
                     "divCap":divcap,"sectorInputs":[{"cap":c,"ret":r} for c,r in zip(caps,returns)]},
            "base":base,"target":target,"requiredTotal":base+target,"totalCap":total_cap,"rows":rows,
            "focused":pack("Focused / few sectors",focused),
            "diversified":pack("Diversified / multiple sectors",diversified)}
    return _allocation_envelope(engine,result,d,"Diversified cap is a percentage of requested uplift, not delivered capital. Assumed return index is not ROI.")


def strategic_allocation(engine, scenario="base", horizon=5, growth_pct=20,
                         headroom_pct=None, preferences=None, weights=None,
                         concentration_pct=30, stress_pct=25):
    """Strategic Lab: maximise deliverable target then linear preference."""
    d,s,annual,base,target,headroom=_allocation_base(engine,scenario,horizon,growth_pct,headroom_pct)
    k=len(d["sectors"])
    weights=vector(weights,4,0,100,"weights",25)
    if not any(weights):
        raise ValueError("At least one objective weight must be positive")
    if preferences is None:
        preferences=[[50]*4 for _ in range(k)]
    if type(preferences) is not list or len(preferences)!=k:
        raise ValueError("preferences must contain one four-value row per canonical sector")
    if any(row is None for row in preferences):
        raise ValueError("Each preference row must be a four-value list")
    preferences=[vector(row,4,0,100,"preferences",50) for row in preferences]
    concentration=bounded(concentration_pct,15,100,"concentration_pct")
    stress=bounded(stress_pct,0,100,"stress_pct")
    c=concentration/100
    rows=[{"name":sector["name"],"capacity":base*sector["share_pct"]/100*headroom[i]/100,
           "preferences":preferences[i]} for i,sector in enumerate(d["sectors"])]

    def norm(w):
        return [v/sum(w) for v in w]

    def score_for(w):
        weight=norm(w)
        return [sum(v*weight[j] for j,v in enumerate(r["preferences"])) for r in rows]

    def pack(x,score):
        delivered=sum(x)
        return {"allocation":x,"delivered":delivered,"gap":max(0,target-delivered),
                "targetMet":target-delivered<=EPS,"maxSectorShare":100*max(x)/delivered if delivered>EPS else None,
                "objectives":[sum(v*rows[i]["preferences"][j] for i,v in enumerate(x))/delivered
                              for j in range(4)] if delivered>EPS else None,
                "weightedPreference":sum(v*score[i] for i,v in enumerate(x))/delivered if delivered>EPS else None}

    def solve(cap,w):
        sorted_caps=sorted(cap)
        feasible=target
        prefix=0
        for n in range(k+1):
            den=1-(k-n)*c
            if den>1e-12:
                feasible=min(feasible,prefix/den)
            if n<k:
                prefix+=sorted_caps[n]
        score=score_for(w)
        x=[0]*k
        rank=sorted(range(k),key=lambda i:(-score[i],-cap[i],i))
        left=max(0,feasible)
        for i in rank:
            x[i]=min(cap[i],c*feasible,max(0,left))
            left-=x[i]
        return pack(x,score)
    caps=[r["capacity"] for r in rows]
    stressed=[v*(1-stress/100) for v in caps]
    normal=solve(caps,weights)
    robust=solve(stressed,weights)
    fixed=pack([min(v,stressed[i]) for i,v in enumerate(normal["allocation"])],score_for(weights))
    result={"status":"conditional_only_not_policy_recommendation",
            "measure":"Additional client capex, constant 2024 EUR billion","target":target,
            "rows":rows,"weights":weights,"normalizedWeights":norm(weights),
            "concentration":concentration,"stressPct":stress,
            "normal":normal,"robust":robust,"fixed":fixed,
            "objectiveAlternatives":[solve(caps,[int(j==i) for j in range(4)]) for i in range(4)],
            "evidenceGate":"No measured sector capex shares, capacity limits, attributable marginal outcomes or independently calibrated risk; no recommendation or expected jobs, GDP, R&D or ROI.",
            "scenario":{"baseline":s["id"],"horizon":horizon,"growth":growth_pct,"base":base}}
    result["concentration_compliance"]={key:(r["maxSectorShare"] is None or r["maxSectorShare"]<=concentration+1e-7)
                                         for key,r in (("normal",normal),("robust",robust),("fixed",fixed))}
    return _allocation_envelope(engine,result,d,"Actual-delivered concentration limit. Fixed stressed plan is not reoptimised and can breach concentration; this is reported, not hidden.")


def _allocation_envelope(engine,result,scenario,caveat):
    evidence=engine.snapshot["strategic_allocation"]
    return engine.envelope("conditional_only",{"model_version":MODEL_VERSION,"result":result,
        "sector_order":[r["name"] for r in scenario["sectors"]],"objective_order":evidence["objectives"],
        "evidence_context":evidence["evidence_context"],"evidence_gates":evidence["gates"],
        "historical_anchors":scenario["historical_anchors"],
        "policy_recommendation":None,"expected_outcomes":None,"validated_weights":None,
    },"Hypothetical scenario inputs, not measured capacity, expected outcomes or investment recommendations. "+caveat)
