"""Final response guard, technical lineage tiers, and exact claim closure.

No confidence probabilities, licensed-source approval, or factual certification.
The bounded route's expected payload is reconstructed before response emission.
"""
from .release_identity import identity
from .orchestration import (VerificationError, same, observation_claim,
                            comparison_claim, render_claim, checked_record,
                            expected_result, MAX_CALLS, digest)

VERSION = "answer-integrity-1"


def _require(condition, reason):
    if not condition:
        raise VerificationError(reason)


def _base(engine, plan, response):
    d = response["data"]
    _require(response["snapshot_sha256"]==engine.snapshot_hash
             and d["runtime_sha256"]==identity() and d["route"]==plan.route
             and d["production_ready"] is False and d["independent_review"]=="pending",
             "Response identity or readiness mismatch")
    _require(type(d["tool_calls"]) is int and 0<d["tool_calls"]<=MAX_CALLS
             and d["tool_calls"]==len(d["trace"])
             and all(t["snapshot_parity"] is True for t in d["trace"]),
             "Response trace mismatch")
    return d


def _trace(engine,d,steps):
    expected=[("get_release_manifest",engine.manifest()),*steps,("get_release_manifest",engine.manifest())]
    _require(len(d["trace"])==len(expected),"Trace length mismatch")
    for t,(tool,payload) in zip(d["trace"],expected):
        _require(set(t)=={"tool","status","result_sha256","snapshot_parity","transport"}
                 and t["tool"]==tool and t["status"]==payload["status"]
                 and t["result_sha256"]==digest(payload)
                 and isinstance(t["transport"],str) and bool(t["transport"]),
                 "Trace digest mismatch")


def _citations(records, engine):
    ids=sorted({s["source_id"] for r in records for s in r["sources"]})
    return [{**engine.sources[sid],"evidence_ids":[r["evidence_id"] for r in records
            if any(s["source_id"]==sid for s in r["sources"])]} for sid in ids]


def _tier(kind, count, source_count):
    return {"version":VERSION,"integrity":"verified_against_local_snapshot",
            "evidence_tier":kind,"claim_count":count,"distinct_source_urls":source_count,
            "source_rights":"not_independently_reviewed",
            "factual_accuracy":"not_independently_reviewed",
            "confidence_probability":None,"production_ready":False}


def no_claims_assurance(kind="no_claims_released", source_count=0):
    return {"version":VERSION,"integrity":"no_numeric_claims_released","evidence_tier":kind,
            "claim_count":0,"distinct_source_urls":source_count,"source_rights":"not_independently_reviewed",
            "factual_accuracy":"not_independently_reviewed","confidence_probability":None,"production_ready":False}


def verify_answer(engine, plan, response):
    """Validate all emitted claims/citations and exact rendered prose, not only tool outputs."""
    d=_base(engine,plan,response)
    claims, records, candidates=[],[],[]
    steps=[]
    for step in plan.steps:
        payload=expected_result(engine,step.tool,step.args)
        steps.append((step.tool,payload))
        if step.tool=="get_indicator":
            _require(payload["status"]=="ok" and len(payload["data"])==1,"Expected exact observation")
            record=checked_record(engine,payload["data"][0])
            c=observation_claim(record)
            _require(c is not None and record["evidence_id"] not in {r["evidence_id"] for r in records},
                     "Missing value or duplicate evidence")
            claims.append(c); records.append(record)
        elif step.tool=="compare_observations":
            _require(payload["status"]=="conditional_comparison","Incompatible comparison")
            records=[checked_record(engine,r) for r in payload["data"]["observations"]]
            claims=[observation_claim(r) for r in records]+[comparison_claim(payload,records)]
        elif step.tool=="search_evidence":
            records=[checked_record(engine,r) for r in payload["data"]]
            _require(bool(records),"No candidates")
            candidates=[{"evidence_id":r["evidence_id"],"title":r["title"],"collection":r["collection"],
                         "source_ids":[s["source_id"] for s in r["sources"]]} for r in records]
        else:
            raise VerificationError("Unsupported response route")
    # Confirm selected record payloads and source metadata against the raw snapshot,
    # not just the retrieval index. Duplicate aliases do not increase source counts.
    from .evidence_quality import expected_inventory
    raw, raw_sources=expected_inventory(engine.snapshot)
    declared={eid:(coll,data,sids) for eid,coll,data,sids in raw}
    for r in records:
        coll,data,sids=declared[r["evidence_id"]]
        _require(r["collection"]==coll and same(r["data"],data)
                 and same(r["sources"],[raw_sources[sid] for sid in sids]),
                 "Indexed record diverges from declared snapshot")
    cites=_citations(records,engine)
    steps.extend(("get_source",engine.get_source(c["source_id"])) for c in cites)
    _trace(engine,d,steps)
    distinct=len({c["url"] for c in cites})
    status="retrieved_candidates" if candidates else "conditional_comparison" if plan.route=="comparison" else "grounded"
    answer="Related evidence candidates only; not a verified answer." if candidates else "\n".join(render_claim(c) for c in claims)
    _require(set(d)=={"orchestration_version","runtime_sha256","route","reason","claims","citations","candidates","trace","tool_calls","distinct_source_urls","answer","production_ready","independent_review"}
             and response["status"]==status and d["reason"] is None
             and same(d["claims"],claims) and same(d["citations"],cites)
             and same(d["candidates"],candidates) and d["answer"]==answer
             and type(d["distinct_source_urls"]) is int and d["distinct_source_urls"]==distinct,
             "Rendered answer, claim or citation closure mismatch")
    tier={"grounded":"exact_reported_observation","conditional_comparison":"conditional_same_vintage_difference",
          "retrieved_candidates":"retrieval_candidates_only"}[status]
    return _tier(tier,len(claims),distinct)


def verify_model(engine, plan, response):
    """Recompute conditional outputs and source reference closure; no forecast confidence."""
    from .assistant_models import ROUTES, references, summary
    d=_base(engine,plan,response)
    _,func,_=ROUTES[plan.route]
    args=plan.steps[0].args
    expected=func(engine,**args)
    expected_data=expected["data"]
    refs=references(engine,plan.route,expected_data)
    steps=[(plan.steps[0].tool,expected)]
    for ref in refs:
        candidates=sorted(sid for sid,s in engine.sources.items() if s["url"]==ref["url"])
        ref.update(source_id=None,source_metadata=None,metadata_status="snapshot_reference_only_unindexed",live_source_checked=False)
        if candidates:
            sid=candidates[0]
            ref.update(source_id=sid,source_metadata=engine.sources[sid],metadata_status="canonical_metadata_verified")
            steps.append(("get_source",engine.get_source(sid)))
    _trace(engine,d,steps)
    _require(set(d)=={"runtime_sha256","route","reason","claims","citations","candidates","trace","tool_calls","analytical_summary","model_data","model_references","distinct_source_urls","answer","production_ready","independent_review"}
             and response["status"]==expected["status"] and d["reason"] is None
             and same(d["model_data"],expected_data)
             and same(d["analytical_summary"],summary(plan.route,args,expected_data))
             and same(d["model_references"],refs) and d["answer"]==expected["caveat"]
             and d["distinct_source_urls"]==len(refs)
             and d["claims"]==[] and d["citations"]==[] and d["candidates"]==[],
             "Conditional model response or reference mismatch")
    return _tier("historical_benchmark_only" if plan.route=="historical_benchmark" else "illustrative_scenario_only",0,len(refs))
