"""Reproducible readiness register; no inferred capex weights or impact coefficients."""
def build_strategic(d):
    e=d["enterpriseEvidence"]
    return {
        "schema_version":"1.0","status":"conditional_only_not_policy_recommendation",
        "objectives":["Economic contribution","Employment","Innovation","Regional benefit"],
        "method":"Maximise delivered target with actual-delivered concentration cap, then linear weighted preference; compare fixed and reoptimised stressed capacity.",
        "default_assumptions":{"weights":[25,25,25,25],"neutral_preference":50,"maximum_delivered_sector_pct":30,"headroom_reduction_pct":25},
        "evidence_context":{"absei_vintage":e["sources"]["absei"]["vintage"],"aes_vintage":e["sources"]["aes"]["vintage"],"survey_series":len(d["predictiveIntelligence"]["series"]),"planning_sectors":len(d["outlookEvidence"]["scenario"]["sectors"]),"absei_source":e["sources"]["absei"]["publication"],"aes_source":e["sources"]["aes"]["publication"]},
        "gates":[{"measure":m,"status":"Withheld — "+r} for m,r in [
            ("Sector capital shares","no validated capex allocation crosswalk"),
            ("Sector and regional capacity","no verified infrastructure or capacity constraints"),
            ("Marginal employment, innovation and economic contribution","no attributable outcome coefficients"),
            ("Regional benefit","no location-level allocation or local causal estimates"),
            ("Forecast and risk calibration","experimental benchmarks are not capex or outcome conversion forecasts"),
            ("Independent policy recommendation","methodology and empirical inputs require independent review")]],
        "policy_recommendation":None,"expected_outcomes":None,"validated_weights":None
    }
