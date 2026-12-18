"""Reproducible horizon-specific benchmarks on the reviewed release snapshot.

These are screening experiments, not independently validated policy forecasts.
No future observations, no missing-value imputation, no mix of survey cohorts.
"""
import math
HORIZONS=(1,3,5,10)
MODELS=("Last observation","Trailing 3-year mean","3-year drift")
MIN_FOLDS=4
def predict(y,h,k):
    return max(0.0, y[-1] if k==0 else sum(y[-3:])/3 if k==1 else y[-1]+h*(y[-1]-y[-4])/3)
def stats(errors):
    return [round(sum(abs(x) for x in errors)/len(errors),6),round(math.sqrt(sum(x*x for x in errors)/len(errors)),6),round(sum(errors)/len(errors),6)]
def experiment(years,values,h,min_train,limit,blocked=None):
    n=len(values)
    result={"horizon":h,"status":"withheld","reason":blocked or "insufficient_history","anchor_year":years[-1] if years else None,"target_year":years[-1]+h if years else None,"folds":0,"selected":None,"models":[],"holdout":None,"point":None,"error_range":None}
    if blocked or not n:return result
    # Holdout forecast origin is n-h (number of observations available).
    # All selection target dates MUST be on/before that origin; no holdout leakage.
    origins=list(range(min_train,n-2*h+1))
    if len(origins)<MIN_FOLDS:return result
    y=values
    all_errors=[[y[o+h-1]-predict(y[:o],h,k) for o in origins] for k in range(len(MODELS))]
    winner=min(range(len(MODELS)),key=lambda k:(sum(abs(e) for e in all_errors[k]),k))
    predicted=predict(y[:-h],h,winner)
    actual=y[-1]
    error=actual-predicted
    relative=abs(error)/abs(actual) if actual!=0 else None
    result.update(folds=len(origins),selection_target_years=[years[origins[0]+h-1],years[origins[-1]+h-1]],holdout_origin=years[-h-1],selected=MODELS[winner],
                  models=[{"name":name,"mae":m[0],"rmse":m[1],"bias_actual_minus_predicted":m[2]} for name,m in zip(MODELS,map(stats,all_errors))],
                  holdout={"year":years[-1],"actual":actual,"predicted":round(predicted,6),"error":round(error,6),"relative_error":None if relative is None else round(relative,8),"limit":limit})
    if relative is None or relative>limit:
        result["reason"]="holdout_error_exceeds_gate";return result
    point=predict(y,h,winner)
    # Empirical sensitivity, not a statistically calibrated confidence/prediction interval.
    # Include the held-out residual so observed validation error is not hidden.
    bounds=[min(0,*all_errors[winner],error),max(0,*all_errors[winner],error)]
    result.update(status="screened_benchmark",reason="screen_passed_not_independent_validation",point=round(point,6),error_range=[round(max(0,point+bounds[0]),6),round(max(0,point+bounds[1]),6)])
    return result
def tail(years,values,minimum):
    pairs=[]
    for year,val in reversed(list(zip(years,values))):
        if year<minimum or val is None or not isinstance(val,(int,float)) or not math.isfinite(val) or val<0:break
        if pairs and year!=pairs[-1][0]-1:break
        pairs.append((year,val))
    return list(reversed(pairs))
def build_predictive(d):
    rows=[]
    for t in d["enterpriseEvidence"]["tables"]:
        source=d["enterpriseEvidence"]["sources"][t["source"]]
        for i,r in enumerate(t["rows"]):
            # Irish services before 2014 were publisher estimates, including the direct expenditure sum.
            cutoff=2014 if t["id"] in ("irish_services","direct_expenditure") else t["years"][0]
            series=tail(t["years"],r["values"],cutoff)
            years=[p[0] for p in series];values=[p[1] for p in series]
            blocked="latest_observation_missing_or_negative" if not years or years[-1]!=t["years"][-1] else None
            limit=.15 if t["unit"]=="people" else .25
            rows.append({"id":f"{t['id']}:{i}","table":t["id"],"sector":r["sector"],"label":t["label"],"unit":t["unit"],"source":source["csv"],"vintage":source["vintage"],"observations":len(values),"first_year":years[0] if years else None,"last_year":years[-1] if years else None,"results":[experiment(years,values,h,5 if t["source"]=="aes" else 8,limit,blocked) for h in HORIZONS]})
    # Explicit abstention for measures outside comparable annual survey history.
    exclusions=[
      {"measure":"IDA project count","reason":"Existing 2025 holdout error 25.3%; original-release benchmark only. No fitted forward forecast."},
      {"measure":"Investment capex by sector or region","reason":"Four non-contiguous IDA national capex years; no validated sector shares or real price series."},
      {"measure":"Innovation / national GERD","reason":"Six annual figures are published estimates, not sufficient for this screening protocol."},
      {"measure":"Net FDI flows","reason":"Signed series and mixed release vintages; not compatible with nonnegative survey benchmark."},
      {"measure":"Company outcomes / fiscal returns","reason":"Selected cohorts and sparse disclosures; no comparable annual panel or causal design."}]
    return {"schema_version":"1.0","reviewed":"2026-12-18","status":"experimental_screening_not_independently_validated","horizons":list(HORIZONS),"protocol":{"min_selection_folds":MIN_FOLDS,"min_training_observations":{"ABSEI":8,"AES":5},"holdout_absolute_percentage_error_limit":{"people":.15,"nominal_eur":.25},"error_range":"Minimum/maximum observed actual-minus-predicted residuals on selection folds and untouched holdout, including zero, shifted to benchmark point; not a confidence/prediction interval.","limits":"Latest contiguous nonnegative published observations only; no imputation. Selection folds overlap at longer horizons and use retrospective same-vintage history, not real-time vintages. Thresholds are engineering screens, not calibrated policy criteria; no sector aggregation."},"series":rows,"exclusions":exclusions}
