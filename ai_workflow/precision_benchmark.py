"""Frozen developer-labelled scope challenges; compare exact legacy fusion and scoped retrieval."""
from .benchmark import CASES as ORIGINAL
from .engine import EvidenceEngine
from .precision_retrieval import baseline_rank
from .release_identity import identity
import json

# Exact expected identifiers selected from the stored evidence, not generated
# labels or independent judgements. Near-neighbour negatives have intentional
# scope mismatch. Unlisted hits are not necessarily irrelevant in open queries.
CHALLENGES=(
 ("period poverty","poverty risk SILC 2024","observations",("observation:poverty24",)),
 ("national quarterly employment","National employment 2025 Q3","observations",("observation:jobs25",)),
 ("quarterly housing","New dwellings completed 2026 Q3","observations",("observation:home26q3",)),
 ("county housing","Limerick housing completions 2026 Q3","observations",("observation:la11",)),
 ("city housing","Galway City housing completions 2026 Q3","observations",("observation:la6",)),
 ("county distinction","Galway County housing completions 2026 Q3","observations",("observation:la7",)),
 ("AI peer","enterprise AI adoption Denmark 2025","observations",("observation:aiDK",)),
 ("AI national","enterprise AI adoption Ireland 2025","observations",("observation:ai","observation:aiIE")),
 ("inward stock","inward FDI stock 2024","observations",("observation:fdi","observation:fdistock24")),
 ("outward yield","outward FDI rate of return 2024","observations",("observation:outroi2024",)),
 ("annual flows","net inward FDI transactions 2025","observations",("observation:fdiflowLatest25",)),
 ("IDA period","IDA client employment 2024","observations",("observation:ida24",)),
 ("company county","Analog Devices Limerick 2023","projects",("project:adi-2023",)),
 ("company geographic","Dexcom Galway 2024","projects",("project:dex-2024",)),
 ("company same name period","Stripe Dublin 2026","projects",("project:stripe-2026",)),
 ("funding context","Equal1 startup financing 2026","projects",("project:fund-equal1",)),
 ("financial worldwide","Analog Devices global revenue 2024","financials",("financial:analog-devices:1",)),
 ("financial geographic scope","Medtronic Ireland property plant equipment 2025","financials",("financial:medtronic:6",)),
 ("financial Europe","Eli Lilly and Company Europe revenue 2025","financials",("financial:eli-lilly-and-company:5",)),
 ("financial issuer geography","Johnson & Johnson Europe sales to customers 2024","financials",("financial:johnson-johnson:4",)),
 ("future employment","National employment 2099 Q3","observations",()),
 ("future investment revenue","Medtronic Ireland net sales 2099","financials",()),
 ("wrong company location","Analog Devices Galway 2023","projects",()),
 ("wrong company scope","Dexcom revenue Ireland 2025","financials",()),
 ("wrong company geography","Medtronic property plant equipment Germany 2025","financials",()),
 ("wrong AI peer","enterprise AI adoption Germany 2025","observations",()),
 ("wrong county year","Galway City housing completions 2017 Q3","observations",()),
 ("year only","2026","observations",()),
 ("quarter mismatch","IDA client employment 2025 Q4","observations",()),
 ("uncovered company financial","Stripe Ireland revenue 2025","financials",()),
 ("no matching source topic","lunar volcanic metallurgy","sources",()),
 ("unsupported collection scope","poverty risk SILC 2025","projects",()),
)

def cases():
    return tuple((label,q,c,tuple(("observation:"+i if c=="observations" else i) for i in ids)) for label,q,c,ids in ORIGINAL)+CHALLENGES

def developer_queries():
    return [q for _,q,_,_ in cases()]

def evaluate(e,k=5):
    rows=[]
    for group,fixtures in (("original",cases()[:len(ORIGINAL)]),("scope_challenge",CHALLENGES)):
        for mode in ("legacy_fusion","scope_fusion"):
            res=[]
            for label,q,coll,ids in fixtures:
                exp=set(ids)
                if not exp.issubset(e.records):raise ValueError("Stale developer labels")
                retrieved=baseline_rank(e,q,coll)[:k] if mode=="legacy_fusion" else [r["evidence_id"] for r in e.search(q,coll,k)["data"]]
                rank=next((i for i,r in enumerate(retrieved,1) if r in exp),None)
                res.append({"label":label,"query":q,"collection":coll,"expected":sorted(exp),"retrieved":retrieved,"positive":bool(exp),
                    "reciprocal_rank":1/rank if rank else 0,"recall":len(exp.intersection(retrieved))/len(exp) if exp else None,
                    "label_precision":len(exp.intersection(retrieved))/len(retrieved) if exp and retrieved else 0 if exp else None,
                    "abstained":not retrieved})
            pos=[r for r in res if r["positive"]];neg=[r for r in res if not r["positive"]]
            rows.append({"group":group,"mode":mode,"positives":len(pos),"negatives":len(neg),
                "hit_rate_at_5":sum(r["reciprocal_rank"]>0 for r in pos)/len(pos),"mrr_at_5":sum(r["reciprocal_rank"] for r in pos)/len(pos),
                "macro_recall_at_5":sum(r["recall"] for r in pos)/len(pos),"macro_label_precision_at_5":sum(r["label_precision"] for r in pos)/len(pos),
                "negative_abstention_rate":sum(r["abstained"] for r in neg)/len(neg),"cases":res})
    return {"snapshot_sha256":e.snapshot_hash,"runtime_sha256":identity(),"k":k,"rows":rows,
        "independent_review":"pending","production_ready":False,
        "limitation":"Developer-authored, non-blind, snapshot-specific regression; label precision is overlap with selected labels, not independent exhaustive relevance. No claim of generalised retrieval quality."}

def main():
    e=EvidenceEngine()
    try:print(json.dumps(evaluate(e),indent=2,allow_nan=False))
    finally:e.close()
if __name__=="__main__":main()
