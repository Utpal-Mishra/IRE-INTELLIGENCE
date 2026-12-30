"""Deterministic evidence-maintenance signals; no live polling or investor risk model."""
import argparse
from collections import Counter
from datetime import date
import hashlib
import json
from pathlib import Path
from .engine import EvidenceEngine, check_text
from .evidence_quality import report as quality
from .opportunity_intelligence import opportunity_inventory,opportunity
from .orchestration import digest,same
from .release_identity import identity

PREVIEW_AS_OF="2026-12-30"
PREVIOUS_SNAPSHOT="15f320506942f8ad28613eb3d5963697aceb30e1068524e5d4a4bad098683576"
CATEGORIES=("lead_review","delivery_evidence","source_review","policy_evidence")
LEAD_REVIEW_DAYS=90
SOURCE_REVIEW_DAYS=365
MAX_BASELINE_BYTES=8*1024*1024
LIMIT="Research-maintenance signals from selected frozen evidence only. Publication age is not a freshness guarantee; missing outcomes are not underperformance. No investor risk score, live changes, forecasts, or external alerts."

def exact_date(value):
    if type(value) is not str or len(value)!=10:raise ValueError("Exact YYYY-MM-DD required")
    d=date.fromisoformat(value)
    if d.isoformat()!=value:raise ValueError("Exact YYYY-MM-DD required")
    return d

def publication_date(value):
    try:return exact_date(value)
    except (ValueError,TypeError):return None

def envelope(e,status,data):
    return e.envelope(status,data,LIMIT)|{"runtime_sha256":identity(),"production_ready":False}

def require_quality(e):
    q=quality(e)
    if q["status"]!="reconciled_review_required" or q["data"]["issue_counts"]["blocking"]:
        raise ValueError("Evidence reconciliation failed; monitoring withheld")

def alerts(e,as_of):
    today=exact_date(as_of); runtime=identity(); require_quality(e); out=[]
    def add(category,key,label,reason,next_action,refs,details):
        out.append({"id":digest([e.snapshot_hash,runtime,category,key,reason,as_of])[:24],
                    "category":category,"key":key,"label":label,"reason":reason,
                    "next_research_action":next_action,"references":refs,"details":details,
                    "investment_risk_assessed":False,"outreach_authorized":False})
    for r in opportunity_inventory(e)["data"]["leads"]:
        d=publication_date(r["checked"])
        age=(today-d).days if d else None
        reasons=["irish_presence_unverified" if r["presence_class"]=="unknown" else "announced_project_status_unverified"]
        if age is None or age<0:reasons.append("review_date_unusable_as_of")
        elif age>=LEAD_REVIEW_DAYS:reasons.append("review_age_threshold_reached")
        a=opportunity(e,r["name"])["data"]
        for reason in reasons:
            add("lead_review",r["name"],r["name"],reason,"Verify legal entity and dated Irish footprint/project evidence",a["references"],{"recorded_review_date":r["checked"],"review_age_days":age if age is not None and age>=0 else None,"presence_class":r["presence_class"],"qualified":False})
    for eid,r in sorted(e.records.items()):
        if r["collection"]!="projects":continue
        d=r["data"]; missing=[k for k in ("actual_spend","actual_jobs") if d.get(k) is None or d.get(k)==""]
        if not missing:continue
        due=d.get("due_year"); elapsed=type(due) is int and due<today.year
        add("delivery_evidence",eid,r["title"],"planned_year_elapsed_outcomes_unrecorded" if elapsed else "outcomes_unrecorded",
            "Locate dated comparable realised-outcome evidence; do not infer delay or underperformance",r["sources"],
            {"stage":d["stage"],"recorded_due_year":due,"missing_fields":missing,"recorded_period":d["period"]})
    # Alias grouping is by exact URL, never count aliases as independent sources.
    groups={}
    for sid,s in sorted(e.sources.items()):groups.setdefault(s["url"],[]).append(s)
    for url,src in sorted(groups.items()):
        dates={s["published"] for s in src}
        d=publication_date(next(iter(dates))) if len(dates)==1 else None
        age=(today-d).days if d else None
        reason="publication_date_precision_or_conflict" if d is None else "publication_date_after_as_of" if age<0 else "publication_age_threshold_reached" if age>=SOURCE_REVIEW_DAYS else None
        if reason:
            add("source_review",url,src[0]["title"] or src[0]["source_id"],reason,"Check source publication metadata, revision and rights; do not assume replacement",src,
                {"source_aliases":[s["source_id"] for s in src],"published_values":sorted(str(x) for x in dates),"publication_age_days":age if age is not None and age>=0 else None})
    # Selected policy observations only; never infer regulatory change from age.
    for eid,r in sorted(e.records.items()):
        d=r["data"]
        if r["collection"]!="observations" or "policy" not in d["domain"].casefold():continue
        add("policy_evidence",eid,r["title"],"policy_context_reverification","Confirm current policy position and source applicability before use",r["sources"],{"recorded_domain":d["domain"],"recorded_period":d["period"]})
    if identity()!=runtime:raise ValueError("Runtime changed during monitoring")
    return sorted(out,key=lambda a:(CATEGORIES.index(a["category"]),a["label"].casefold(),a["reason"],a["id"]))

def _queue_data(rows,as_of,category):
    if category not in ("all",*CATEGORIES):raise ValueError("Select exact monitoring category")
    counts=dict(Counter(r["category"] for r in rows))
    chosen=[r for r in rows if category=="all" or r["category"]==category]
    # Compact queue; exact item detail has full stored source references.
    return {"as_of":as_of,"category":category,"category_counts":{k:counts.get(k,0) for k in CATEGORIES},
        "count":len(chosen),"rows":[{k:r[k] for k in ("id","category","label","reason","next_research_action")} for r in chosen],
        "thresholds":{"lead_review_days":LEAD_REVIEW_DAYS,"publication_age_review_days":SOURCE_REVIEW_DAYS},
        "live_monitoring":False,"external_alerts":False,"risk_assessment":False}

def queue(e,as_of,category):
    return envelope(e,"monitor_queue_candidate",_queue_data(alerts(e,as_of),as_of,category))

def item(e,as_of,alert_id):
    check_text(alert_id,24)
    row=next((r for r in alerts(e,as_of) if r["id"]==alert_id),None)
    return envelope(e,"monitor_item_candidate" if row else "insufficient_evidence",row)

def compare_snapshots(e,baseline):
    """Both local engines must reconcile; only source/record/section differences, no inferred events."""
    require_quality(e);require_quality(baseline)
    old,new=baseline.records,e.records
    rows=[]
    # Financial IDs are positional: comparison at collection level only, not matched rows.
    for key in sorted(set(old)|set(new)):
        if key.startswith("financial:"):continue
        a,b=old.get(key),new.get(key)
        if a is not None and b is not None and same(a,b):continue
        rows.append({"evidence_id":key,"change":"added" if a is None else "removed" if b is None else "record_changed",
            "before_sha256":digest(a) if a is not None else None,"after_sha256":digest(b) if b is not None else None,
            "before_sources":[s["url"] for s in a["sources"]] if a else [],"after_sources":[s["url"] for s in b["sources"]] if b else []})
    sections=[k for k in sorted(set(e.snapshot)|set(baseline.snapshot)) if not same(e.snapshot.get(k),baseline.snapshot.get(k))]
    finances=lambda x:sorted(digest({"client":k.split(":")[1],"data":v["data"],"sources":v["sources"]}) for k,v in x.records.items() if k.startswith("financial:"))
    return envelope(e,"snapshot_change_candidate",{"baseline_sha256":baseline.snapshot_hash,"current_sha256":e.snapshot_hash,
        "identical_bytes":baseline.snapshot_hash==e.snapshot_hash,"changed_sections":sections,"record_changes":rows,
        "financial_collection_changed":finances(e)!=finances(baseline),"real_world_change_verified":False,
        "canonical_promotion":False,"scope":"Local snapshot differences; changed record/source metadata may reflect correction, scope or vintage changes, not a real-world event."})

def compare_file(e,path,expected_hash):
    # Caller supplies a trusted local file and its expected hash; hash is identity not authenticity.
    if type(expected_hash) is not str or len(expected_hash)!=64 or any(c not in "0123456789abcdef" for c in expected_hash):raise ValueError("Expected lowercase SHA256 required")
    p=Path(path)
    if p.is_symlink() or not p.is_file():raise ValueError("Expected local regular snapshot file")
    with p.open("rb") as f:raw=f.read(MAX_BASELINE_BYTES+1)
    if len(raw)>MAX_BASELINE_BYTES or hashlib.sha256(raw).hexdigest()!=expected_hash:raise ValueError("Baseline size or hash mismatch")
    # Use verified bytes, not a second read of the operator path.
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        local=Path(d)/"snapshot.json";local.write_bytes(raw)
        b=EvidenceEngine(local)
        try:return compare_snapshots(e,b)
        finally:b.close()

def workbench_dataset(e):
    rows=alerts(e,PREVIEW_AS_OF)
    return {"as_of":PREVIEW_AS_OF,"categories":list(CATEGORIES),"rows":rows,"queues":[_queue_data(rows,PREVIEW_AS_OF,c) for c in ("all",*CATEGORIES)],"thresholds":{"lead_review_days":LEAD_REVIEW_DAYS,"publication_age_review_days":SOURCE_REVIEW_DAYS},
        "previous_snapshot_sha256":PREVIOUS_SNAPSHOT,"same_as_previous_snapshot":e.snapshot_hash==PREVIOUS_SNAPSHOT}

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="action",required=True)
    q=sub.add_parser("queue");q.add_argument("as_of");q.add_argument("category",choices=["all",*CATEGORIES])
    i=sub.add_parser("item");i.add_argument("as_of");i.add_argument("alert_id")
    c=sub.add_parser("compare");c.add_argument("baseline",type=Path);c.add_argument("expected_sha256")
    a=p.parse_args();e=EvidenceEngine()
    try:
        r=queue(e,a.as_of,a.category) if a.action=="queue" else item(e,a.as_of,a.alert_id) if a.action=="item" else compare_file(e,a.baseline,a.expected_sha256)
        print(json.dumps(r,indent=2,allow_nan=False))
    finally:e.close()
if __name__=="__main__":main()
