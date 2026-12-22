"""Generate an evidence review queue; never auto-approve rights or methodology."""
import json
from .engine import EvidenceEngine, valid_url
from .analytics import comparison_inventory
from .models import forecast_benchmark
from .benchmark import evaluate

def report(engine):
    # Unique URLs with all namespace aliases, including regional mapping sources.
    from .services import _regional_source
    sources = dict(engine.sources)
    for key in engine.snapshot["regional_readiness"]["sources"]:
        src = _regional_source(engine,key)
        if src:
            sources[src["source_id"]] = src
    by_url = {}
    for sid, source in sources.items():
        row = by_url.setdefault(source["url"], {"url":source["url"], "aliases":[],
                              "publishers":[], "rights_decision":"pending", "reviewer":None,
                              "document_accessed":False})
        row["aliases"].append(sid)
        if source["publisher"] not in row["publishers"]:
            row["publishers"].append(source["publisher"])
    # Also enumerate URL references anywhere in the canonical snapshot,
    # including non-indexed analytical and policy sections. These are review
    # candidates, not an assertion that every URL is an evidence publication.
    def walk(value, path="snapshot"):
        if isinstance(value, dict):
            for key, child in value.items():
                yield from walk(child,path+"."+str(key))
        elif isinstance(value,list):
            for index,child in enumerate(value):
                yield from walk(child,path+"["+str(index)+"]")
        elif valid_url(value):
            yield path,value
    for path,url in walk(engine.snapshot):
        row=by_url.setdefault(url,{"url":url,"aliases":[],"publishers":[],
                                  "rights_decision":"pending","reviewer":None,
                                  "document_accessed":False})
        row.setdefault("snapshot_references",[]).append(path)
    groups = comparison_inventory()
    benchmarks = {}
    for series in ("housing_completions","ida_projects"):
        b = forecast_benchmark(engine,series)
        benchmarks[series] = {"status":b["status"],"data":b["data"],"reviewer":None}
    metrics = evaluate(engine)["data"]
    return engine.envelope("review_required",{
        "rights_queue":list(by_url.values()), "comparison_groups":groups,
        "forecast_benchmarks":benchmarks,
        "retrieval_benchmark":{**metrics,"modes":[{k:v for k,v in m.items() if k!="cases"} for m in metrics["modes"]]},
        "release_gates":{
            "source_rights":{"status":"pending","requirement":"Named reviewer checks source-level permitted reuse, attribution and storage; record supporting terms and decision."},
            "empirical_forecast":{"status":"pending","requirement":"Independent statistical review, real-time vintages/holdout and uncertainty calibration; no validated forecasts."},
            "allocation":{"status":"pending","requirement":"Validate economic headroom, capital data and preferences, capacity constraints and outcome coefficients with specialists."},
            "comparison":{"status":"pending","requirement":"Verify original definitions, geography, unit, vintage, scope and period for each allowlisted group."},
            "private_host":{"status":"pending","requirement":"Approved persistent private host, operator-managed tunnel, secret rotation, live remote smoke and rollback."},
            "retrieval":{"status":"pending","requirement":"Independent relevance/answer-quality evaluation; curated concept retrieval is not learned dense embedding retrieval."}
        }}, "Technical evidence inventory only; no external source documents fetched, no approvals inferred.")

def main():
    e=EvidenceEngine()
    try: print(json.dumps(report(e),indent=2,allow_nan=False))
    finally: e.close()

if __name__=="__main__": main()
