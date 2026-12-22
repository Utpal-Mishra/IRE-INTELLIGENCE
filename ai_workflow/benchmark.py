"""Reproducible, developer-labelled retrieval evaluation; not independent validation."""
import json
from .engine import EvidenceEngine

# Cases include verbatim, conceptual, ambiguous/near-neighbour, and negatives.
# Exact expected identifiers are selected from the frozen canonical snapshot.
CASES = (
 ("nominal income", "Modified GNI* 2025", "observations", ("gni",)),
 ("income paraphrase", "modified gross national income 2024", "observations", ("gni24",)),
 ("housing exact", "new dwellings completed 2025 Q3", "observations", ("home25q3",)),
 ("housing paraphrase", "homes built 2024", "observations", ("dw2024",)),
 ("renewables exact", "renewable energy share 2025", "observations", ("renewables",)),
 ("renewables paraphrase", "clean energy fraction 2024", "observations", ("renewables24",)),
 ("AI paraphrase", "artificial intelligence uptake 2025", "observations", ("ai", "aiDK", "aiFI", "aiEU", "aiIE")),
 ("poverty paraphrase", "poverty risk SILC 2025", "observations", ("poverty25",)),
 ("electronic health", "electronic patient record access 2025", "observations", ("ehealth25",)),
 ("outpatient", "specialist appointment waiting list", "observations", ("opwait",)),
 ("job churn", "labour turnover", "observations", ("churn",)),
 ("FDI position", "foreign investment position 2024", "observations", ("fdi", "fdistock24")),
 ("FDI flows", "net foreign investment flows 2025", "observations", ("fdiflowLatest25",)),
 ("FDI return", "foreign investment yield 2024", "observations", ("inroi2024", "outroi2024")),
 ("company project", "Analog Devices Limerick", "projects", ("project:adi-2022", "project:adi-2023")),
 ("medical company", "Dexcom Athenry", "projects", ("project:dex-2024",)),
 ("startup company", "venture funding Equal1", "projects", ("project:fund-equal1",)),
 ("financial disclosure", "Medtronic property plant equipment Ireland", "financials", ("financial:medtronic:6", "financial:medtronic:7")),
 ("tax exposure", "company profit tax", "exposures", ("exposure:foreign-tax", "exposure:top10-tax")),
 ("data centre", "server farms", "observations", ("dcShare", "dcIncrease")),
 ("negative novel", "xyzzyplugh", "", ()),
 ("negative irrelevant", "volcanic lunar basalt", "projects", ()),
 ("negative nonexistent", "quasiparticle superconductor", "financials", ()),
 ("negative filter", "electronic patient record access", "projects", ()),
)

def evaluate(engine, k=5):
    rows = []
    for mode in ("lexical", "semantic", "hybrid"):
        cases = []
        for label, query, collection, ids in CASES:
            expected = {("observation:" + i if collection == "observations" else i) for i in ids}
            if not expected.issubset(engine.records):
                raise ValueError(f"Stale benchmark labels: {label}")
            retrieved = [r["evidence_id"] for r in engine.search(query, collection, k, mode)["data"]]
            rank = next((i for i, eid in enumerate(retrieved, 1) if eid in expected), None)
            cases.append({"label": label, "query": query, "collection": collection, "expected": sorted(expected),
                          "retrieved": retrieved, "reciprocal_rank": 1/rank if rank else 0,
                          "recall": len(expected.intersection(retrieved))/len(expected) if expected else None,
                          "abstained": not retrieved, "positive": bool(expected)})
        positives = [c for c in cases if c["positive"]]
        negatives = [c for c in cases if not c["positive"]]
        rows.append({"mode": mode, "positive_queries": len(positives), "negative_queries": len(negatives),
                     "hit_rate_at_k": sum(c["reciprocal_rank"] > 0 for c in positives)/len(positives),
                     "mrr_at_k": sum(c["reciprocal_rank"] for c in positives)/len(positives),
                     "macro_recall_at_k": sum(c["recall"] for c in positives)/len(positives),
                     "negative_abstention_rate": sum(c["abstained"] for c in negatives)/len(negatives),
                     "cases": cases})
    return engine.envelope("developer_benchmark", {"k": k, "modes": rows,
        "limitations": "Small developer-authored fixture over one snapshot; not independent, representative, or blinded. Retrieval relevance only; no answer correctness or forecast validity."})

def main():
    e = EvidenceEngine()
    try:
        print(json.dumps(evaluate(e), indent=2, allow_nan=False))
    finally:
        e.close()

if __name__ == "__main__":
    main()
