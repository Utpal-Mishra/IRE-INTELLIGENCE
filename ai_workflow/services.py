"""Read-only, source-linked regional, survey, policy and planning contracts.

These adapters use only the dashboard snapshot. They do not update the corpus,
infer site feasibility, join sector classifications or claim forecasts.
"""
from .engine import check_text, check_limit, valid_url

POLICY_IDS = ("core:G", "core:N", "core:O", "core:Y", "core:AC", "core:AL", "core:AM")
REGIONAL_LIMIT = ("Selected published county/region evidence only; not a site "
                  "feasibility assessment, investment suitability score or approval.")


def _regional_source(engine, key):
    raw = engine.snapshot["regional_readiness"]["sources"].get(key)
    if not raw or not valid_url(raw.get("url")):
        return None
    return {"source_id": "regional:" + key, "publisher": raw["publisher"],
            "title": raw["title"], "published": raw["period"], "url": raw["url"],
            "rights_status": "source-specific review pending"}


def _exact(value, label):
    # No fuzzy or substring matching, so county and region aliases stay distinct.
    return value.casefold() == label.casefold()


def _county_evidence(engine, county):
    income_source = _regional_source(engine, "income")
    housing = [engine.records.get("observation:" + i) for i in county["authority_ids"]]
    housing_valid = (bool(housing) and len(set(county["authority_ids"])) == len(housing)
                      and all(r and r["data"]["period"] == "2026 Q3"
                              and r["data"]["unit"] == "dwellings"
                              and r["data"]["source_id"] == "AE"
                              and r["data"]["status"] == "Observed" for r in housing))
    # Do not publish a derived total unless every authority record reconciles.
    housing_total = county["housing_q3_2026"] if (
        housing_valid and sum(r["data"]["value"] for r in housing) == county["housing_q3_2026"]
    ) else None
    return {
        "county": county["county"], "region": county["region"],
        "income": {"income_deviation_2023_pct": county["income_deviation_2023"],
                   "income_deviation_2024_pct": county["income_deviation_2024"],
                   "foreign_compensation_share_2024_pct": county["foreign_compensation_share_2024"],
                   "source": income_source} if income_source else None,
        "housing": {"period": "2026 Q3", "unit": "dwellings", "total": housing_total,
                    "authorities": housing if housing_valid else [],
                    "reconciled": housing_total is not None},
    }


def county_profile(engine, county, limit=20):
    county, limit = check_text(county, 100), check_limit(limit)
    regional = engine.snapshot["regional_readiness"]
    selected = next((r for r in regional["counties"] if _exact(county, r["county"])), None)
    if selected is None:
        return engine.envelope("insufficient_evidence", None, REGIONAL_LIMIT)
    name = selected["county"]
    links = sorted({r["project"] for r in regional["project_links"] if r["county"] == name})
    projects = [engine.records["project:" + p] for p in links if "project:" + p in engine.records]
    water = []
    for row in regional["water"]:
        if row["county"] == name and (source := _regional_source(engine, row["source"])):
            water.append({"data": row, "source": source})
    return engine.envelope("ok", {
        **_county_evidence(engine, selected), "projects": projects[:limit],
        "project_count": len(projects), "unresolved_project_links": len(links) - len(projects),
        "water": water[:limit], "water_count": len(water),
        "truncated": len(projects) > limit or len(water) > limit,
        "missing_site_capacity": ["grid", "wastewater", "transport", "skills", "land"],
        "limits": regional["limits"], "reviewed": regional["reviewed"],
    }, REGIONAL_LIMIT)


def region_profile(engine, region, limit=20):
    region, limit = check_text(region, 100), check_limit(limit)
    regional = engine.snapshot["regional_readiness"]
    name = next((r for r in regional["regions"] if _exact(region, r)), None)
    if name is None:
        return engine.envelope("insufficient_evidence", None, REGIONAL_LIMIT)
    counties = sorted((r for r in regional["counties"] if r["region"] == name),
                      key=lambda x: x["county"])
    return engine.envelope("ok", {
        "region": name, "county_count": len(counties),
        "counties": [_county_evidence(engine, c) for c in counties[:limit]],
        "truncated": len(counties) > limit, "limits": regional["limits"],
        "reviewed": regional["reviewed"],
    }, REGIONAL_LIMIT + " No sums or weighted regional averages are inferred.")


def survey_series(engine, sector_id, measure_id, limit=20, offset=0):
    sector_id, measure_id = check_text(sector_id, 160), check_text(measure_id, 100)
    limit = check_limit(limit)
    if type(offset) is not int or not 0 <= offset <= 1000:
        raise ValueError("offset must be an integer from 0 to 1000")
    profile = engine.snapshot["profile_intelligence"]
    sector = next((r for r in profile["surveySectors"] if r["id"] == sector_id), None)
    if sector is None:
        return engine.envelope("insufficient_evidence", None)
    measure = next((r for r in sector["measures"] if r["id"] == measure_id), None)
    source = engine.sources.get("profile:" + sector["source"])
    if measure is None or source is None or len(measure["years"]) != len(measure["values"]):
        return engine.envelope("insufficient_evidence", None)
    rows = [{"year": y, "value": v} for y, v in zip(measure["years"], measure["values"])]
    # Most recent first; null values intentionally retained.
    rows.sort(key=lambda r: r["year"], reverse=True)
    return engine.envelope("ok", {
        "sector_id": sector_id, "sector": sector["name"], "survey": sector["survey"],
        "measure_id": measure_id, "metric": measure["label"], "unit": measure["unit"],
        "source": source, "total": len(rows), "offset": offset,
        "truncated": offset + limit < len(rows),
        "next_offset": offset + limit if offset + limit < len(rows) else None,
        "observations": rows[offset:offset+limit], "missing_count": sum(r["value"] is None for r in rows),
        "limits": profile["rules"],
    }, "Published survey vintage and classification only; null is unknown, not zero. No cross-survey join or inflation adjustment.")


def policy_evidence(engine, source_id="", limit=20):
    limit = check_limit(limit)
    if source_id:
        source_id = check_text(source_id, 100)
        if source_id not in POLICY_IDS or source_id not in engine.sources:
            return engine.envelope("insufficient_evidence", None)
        source = engine.sources[source_id]
        rows = [r for r in engine.records.values() if r["collection"] == "observations"
                and any(s["source_id"] == source_id for s in r["sources"])]
        data = {"source": source, "observations": rows[:limit], "total": len(rows),
                "truncated": len(rows) > limit}
    else:
        sources = [engine.sources[s] for s in POLICY_IDS if s in engine.sources]
        data = {"sources": sources[:limit], "total": len(sources), "truncated": len(sources) > limit}
    return engine.envelope("ok", data,
        "Selected strategy and policy source metadata and exact linked observations. Targets and plans are not actual delivery; this is not a legal status or completeness check.")


def planning_context(engine, topic):
    topic = check_text(topic, 40)
    if topic == "outlook":
        evidence = engine.snapshot["outlook_evidence"]
        scenario = evidence["scenario"]
        # The scenario stores assumptions, not validated predictions.
        if not all(valid_url(row.get("source")) for row in scenario["historical_anchors"]):
            return engine.envelope("insufficient_evidence", None)
        if not valid_url(scenario["official_targets"].get("source")):
            return engine.envelope("insufficient_evidence", None)
        return engine.envelope("conditional_only", {
            "status": scenario["status"], "scope": scenario["scope"],
            "as_of": scenario["as_of"], "start_year": scenario["start_year"],
            "end_year": scenario["end_year"], "price_base_year": scenario["price_base_year"],
            "historical_anchors": scenario["historical_anchors"],
            "official_targets": scenario["official_targets"],
            "assumptions": scenario["assumptions"], "sectors": scenario["sectors"],
            "sector_allocation_status": scenario["sector_allocation_status"],
            "coverage": evidence["coverage"], "validated_forecast": None,
        }, "Illustrative planning assumptions only. This does not execute a forecasting model or supply probabilities or intervals.")
    if topic == "allocation":
        allocation = engine.snapshot["strategic_allocation"]
        if not all(valid_url(allocation["evidence_context"].get(k)) for k in ("absei_source", "aes_source")):
            return engine.envelope("insufficient_evidence", None)
        return engine.envelope("conditional_only", {
            "status": allocation["status"], "objectives": allocation["objectives"],
            "method": allocation["method"], "default_assumptions": allocation["default_assumptions"],
            "evidence_context": allocation["evidence_context"], "gates": allocation["gates"],
            "policy_recommendation": None, "expected_outcomes": None, "validated_weights": None,
        }, "Existing allocation contract and evidence gates only; no optimizer execution or policy recommendation.")
    raise ValueError("Topic must be outlook or allocation")
