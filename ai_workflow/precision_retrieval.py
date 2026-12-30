"""Scope-aware hybrid candidate ranking with traceable filters, not answer inference."""
import re
from .retrieval import concept_vector, normalize, fuse, semantic_rank
from .engine import tokens

VERSION="scope-fusion-2"
YEARS=re.compile(r"\b(?:19|20)\d{2}\b")
QUARTERS=re.compile(r"\bq[1-4]\b",re.I)
GENERIC=set("show find retrieve evidence information data figure figures number numbers rate value values reported recorded current latest previous record records compare what which how much many amount please tell provide about for in from of on and or the a an was were is are ireland irish".split())

def _phrase(text,phrase):
    return bool(phrase and re.search(r"(?<!\w)"+re.escape(phrase)+r"(?!\w)",text))

def lexical_rank(e,query,collection):
    terms=tokens(query)
    if not terms:return []
    match=" OR ".join('"'+term+'"' for term in terms)
    hits=e.db.execute("SELECT evidence_id, bm25(evidence, 0.0, 5.0, 1.0) AS score FROM evidence WHERE evidence MATCH ? ORDER BY score, evidence_id",(match,)).fetchall()
    return [eid for eid,_ in hits if not collection or e.records[eid]["collection"]==collection]

def baseline_rank(e,query,collection):
    return fuse(lexical_rank(e,query,collection),semantic_rank(e.records,query,collection))

def _metadata(r):
    d=r["data"];coll=r["collection"]
    if coll=="sources":
        return normalize(" ".join(str(d.get(k) or "") for k in ("publisher","title")))
    # Do not treat negated caveats or narrative context as exact scope.
    return normalize(" ".join([r["title"],*(str(d.get(k) or "") for k in ("metric","domain","geography","location","sector","stage","kind","status","label","scope","unit"))]))

def _period(r):
    d=r["data"]
    if r["collection"]=="sources":return str(d.get("published") or "")
    if r["collection"] in ("financials","exposures"):return str(d.get("year") or "")
    return str(d.get("period") or "")

def scoped_rank(e,query,collection):
    q=normalize(query);qy=set(YEARS.findall(query));qq=set(x.lower() for x in QUARTERS.findall(query))
    qconcept=concept_vector(query)
    names=sorted({normalize(c["name"]) for c in e.snapshot["profile_intelligence"]["clients"] if len(normalize(c["name"]))>2},key=lambda x:-len(x))
    companies=[n for n in names if _phrase(q,n)]
    # Company names can overlap; longest exact names suppress embedded aliases.
    companies=[n for n in companies if not any(n!=o and _phrase(o,n) for o in companies)]
    counties=sorted({normalize(c["county"]) for c in e.snapshot["regional_readiness"]["counties"]},key=lambda x:-len(x))
    places=[n for n in counties if _phrase(q,n)]
    geos=[g for g in ("ireland","global","europe","international") if _phrase(q,g)]
    peer_places=[g for g in ("denmark","finland","netherlands","germany","sweden","eu average","eu27") if _phrase(q,g)]
    authority_places=[g for g in ("galway city","galway county","cork city","cork county","dublin city","south dublin") if _phrase(q,g)]
    if not (set(tokens(query))-GENERIC-qy-set(qq)):return []
    lexical=lexical_rank(e,query,collection);semantic=semantic_rank(e.records,query,collection)
    legacy=fuse(lexical,semantic);order={k:i for i,k in enumerate(legacy)}
    found=[]
    # Scan bounded selected inventory as well as FTS/concept candidates; exact
    # structured scope (e.g. location, period) may not be indexed in the title.
    for eid,r in e.records.items():
        coll=r["collection"]
        if collection and coll!=collection:continue
        d=r["data"];title=normalize(r["title"]);meta=_metadata(r);period=_period(r)
        if qy and not qy.intersection(YEARS.findall(period)):continue
        if qq and not (len(qq)==1 and re.fullmatch(r"(?:19|20)\d{2}\s+q[1-4]",period,re.I) and qq=={x.lower() for x in QUARTERS.findall(period)}):continue
        if companies and not any(_phrase(title,n) for n in companies):continue
        if places:
            location=normalize(str(d.get("location") or "")) if coll=="projects" else title if coll=="observations" else ""
            if not any(_phrase(location,p) for p in places):continue
        if coll=="observations" and authority_places and not any(_phrase(title,p) for p in authority_places):continue
        if coll=="observations" and peer_places and not any(_phrase(title,p) for p in peer_places):continue
        if coll=="observations" and "inward" in q.split() and _phrase(title,"outward"):continue
        if coll=="observations" and "outward" in q.split() and _phrase(title,"inward"):continue
        if coll=="observations" and "ireland" in geos and any(_phrase(title,p) for p in ("denmark","finland","netherlands","germany","sweden","eu average","eu27")):
            continue
        if coll=="financials" and geos:
            g=normalize(d.get("geography",""))
            if not any(_phrase(g,p) for p in geos):continue
        dc=concept_vector(r["title"]);concept_overlap=len(qconcept&dc)
        # When a recognised concept has a matching title, suppress lexical-only
        # near neighbours (stock/flow, energy/electricity, revenue/assets).
        terms=set(tokens(query))-GENERIC-qy-set(qq)
        title_terms=set(title.split());metadata_terms=set(meta.split())
        hits=terms&metadata_terms
        if qconcept and (collection or companies) and not concept_overlap:continue
        if coll=="financials" and companies and not qconcept:
            residual=terms-set(" ".join(companies).split())-set(geos)
            if residual and not residual.issubset(metadata_terms):continue
        if not (hits or concept_overlap):continue
        if not concept_overlap and not (terms&title_terms) and not companies:continue
        annual_preference=int(len(qy)==1 and not qq and period==next(iter(qy)))
        # If the user names general inward FDI stock, prioritise exact metric
        # rather than investor-specific slices of position.
        exact_general=int("fdi_position" in qconcept and title in ("inward fdi stock","inward fdi position") and not any(_phrase(q,k) for k in ("us","ultimate","immediate")))
        found.append((eid,concept_overlap,exact_general,annual_preference,len(terms&title_terms),len(hits),order.get(eid,10000)))
    # Only use a concept preference if at least one scoped record matches it.
    if qconcept and any(x[1] for x in found):
        found=[x for x in found if x[1]]
    # For exact company/region matches preserve candidate ordering; otherwise
    # prefer exact title overlap before baseline rank. No raw relevance score shown.
    found.sort(key=lambda x:(-x[1],-x[2],-x[3],-x[4],-x[5],x[6],x[0]))
    return [x[0] for x in found]
