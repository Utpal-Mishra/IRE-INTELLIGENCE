"""Offline lexical + curated concept-space retrieval; no learned embedding claims."""
from __future__ import annotations
import re
from math import sqrt

VERSION = "concept-fusion-1"
# Fixed, auditable vocabulary. Aliases represent retrieval equivalence, NOT
# interchangeable observations or compatible analytical populations.
CONCEPTS = {
    "modified_income": ("modified gni", "gni star", "gni*", "modified gross national income", "de globalised national income"),
    "housing_completion": ("new dwellings completed", "housing completions", "homes built", "houses built", "finished housing", "completed homes"),
    "employment": ("employment", "jobs", "headcount", "workforce", "people in work"),
    "poverty_risk": ("at risk of poverty", "poverty risk", "risk of poverty"),
    "renewable_share": ("renewable energy share", "res overall", "clean energy fraction", "renewables share"),
    "renewable_electricity": ("renewable electricity", "res e", "green power fraction"),
    "ai_adoption": ("enterprise ai adoption", "artificial intelligence uptake", "business ai use", "artificial intelligence adoption"),
    "fdi_position": ("inward fdi stock", "inward fdi position", "foreign direct investment stock", "foreign investment position"),
    "fdi_transactions": ("net inward fdi transactions", "net foreign investment flows", "net inward investment flows"),
    "fdi_return": ("fdi rate of return", "foreign investment yield", "foreign direct investment return"),
    "research_commitment": ("rd&i commitments", "r d i commitments", "research development innovation promises", "innovation commitments"),
    "research_spend": ("in house r d", "in house research expenditure", "actual research spending"),
    "capex": ("capital investment", "capital expenditure", "capex", "capital spending"),
    "semiconductors": ("semiconductors", "semiconductor", "microchips", "chipmaking", "chip industry"),
    "life_sciences": ("health life sciences", "life sciences", "medical technology", "biopharma", "biopharmaceuticals", "medtech"),
    "corporation_tax": ("corporation tax", "corporate tax", "company profit tax"),
    "revenue": ("revenue", "sales to customers", "net sales", "turnover"),
    "job_churn": ("job churn", "labour turnover", "job turnover"),
    "ehealth": ("access to e health records", "electronic patient record access", "online medical record access"),
    "life_satisfaction": ("life satisfaction", "subjective wellbeing", "subjective well being"),
    "outpatient": ("outpatient consultation", "outpatient wait", "specialist appointment waiting list"),
    "greenhouse": ("ghg emissions", "greenhouse gas emissions", "climate pollution"),
    "datacentre": ("data centre", "data centres", "datacenter", "server farms"),
    "startup": ("startup financing", "start up financing", "venture funding", "startup funding"),
}
def normalize(text):
    return " ".join(re.findall(r"[^\W_]+", text.casefold()))

_PATTERNS = {concept: tuple(re.compile(r"(?<!\w)" + re.escape(normalize(alias)) + r"(?!\w)")
                            for alias in aliases) for concept, aliases in CONCEPTS.items()}

def concept_vector(text):
    text = normalize(text)
    return {name for name, patterns in _PATTERNS.items() if any(p.search(text) for p in patterns)}

def semantic_rank(records, query, collection):
    q = concept_vector(query)
    if not q:
        return []
    found = []
    for eid, record in records.items():
        if collection and record["collection"] != collection:
            continue
        # The title carries the economic meaning. Avoid deriving semantic
        # equivalence from negated caveats in context (e.g. "not capex").
        d = concept_vector(record["title"])
        if q & d:
            score = len(q & d) / sqrt(len(q) * len(d))
            # Explicit query year and exact name fragments are ranking signals
            # only; cannot establish period or statistical comparability.
            qyears = set(re.findall(r"\b(?:19|20)\d{2}\b", query))
            if qyears and qyears.intersection(re.findall(r"\b(?:19|20)\d{2}\b", record["context"])):
                score += .15
            found.append((eid, score))
    return [eid for eid, _ in sorted(found, key=lambda x: (-x[1], x[0]))]

def fuse(lexical, semantic):
    # Reciprocal rank fusion without combining incomparable raw scores.
    # Semantic-only candidates are allowed; no network or approximate answers.
    scores = {}
    for ranks, weight in ((lexical, 1.0), (semantic, 1.0)):
        for rank, eid in enumerate(ranks[:100], 1):
            scores[eid] = scores.get(eid, 0) + weight / (20 + rank)
    return sorted(scores, key=lambda eid: (-scores[eid], eid))
