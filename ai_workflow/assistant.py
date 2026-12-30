"""Bounded private multi-turn assistant over verified MCP evidence and models.

No conversation file, no public API, no unrestricted model-authored tool plan.
Only a verified immediately preceding exact observation/model can supply context.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import re
from dataclasses import dataclass

from .engine import EvidenceEngine, normal, check_text
from .release_identity import identity
from .orchestration import (Plan,Step,PERIOD,GUARD,MAX_CANDIDATES,indicator_step,
                            plan_question,run_plan,empty_result)
from .assistant_models import ROUTES,model_plan,execute_model
from .local_refiner import refine,validate_model,validate_refinement

ASSISTANT_VERSION="bounded-conversation-1"
MAX_TURNS=12
ALIASES={
    "homes were completed":"New dwellings completed",
    "homes completed":"New dwellings completed",
    "new homes completed":"New dwellings completed",
    "housing completions":"New dwellings completed",
    "modified gni":"Modified GNI*",
    "gross national income modified":"Modified GNI*",
    "renewable energy share":"Renewable energy share (RES-Overall)",
    "renewables share":"Renewable energy share (RES-Overall)",
    "national employment":"National employment",
    "ida employment":"IDA client employment",
    "ida client jobs":"IDA client employment",
    "ida exports":"IDA client exports",
}
AMBIGUOUS={"jobs","investment","fdi","renewables","income","employment","housing"}
SCENARIO=r"(base|downside|upside)"
HORIZON=r"(3|5|10)"
GROWTH=r"([0-9]{1,3}(?:\.[0-9]{1,6})?)"


@dataclass(frozen=True)
class Context:
    kind:str
    metric:str|None=None
    evidence_id:str|None=None
    period:str|None=None
    plan:Plan|None=None


def resolve_metric(engine,text):
    key=normal(text)
    if key in AMBIGUOUS:
        return None
    target=ALIASES.get(key)
    titles={r["title"] for r in engine.records.values() if r["collection"]=="observations"}
    matches=sorted(t for t in titles if normal(t)==normal(target or text))
    return matches[0] if len(matches)==1 else None


def clarify(reason):
    # This reason is rendered only by the assistant's own controlled envelope.
    return None,reason


def plan_turn(engine,q,context):
    """Returns (internal Plan, mode), or clarification reason without a plan."""
    try:
        text=check_text(q)
        if any(ord(c)<32 or ord(c)==127 for c in q):
            return clarify("invalid_request")
        if text.casefold() in ("reset","clear context","start over"):
            return clarify("reset")
        # Recognised follow-ups never fall through to a guess.
        if re.fullmatch(r"(?:show (?:the )?sources|sources|citations)\??",text,re.I):
            if not context or context.plan is None:
                return clarify("context_required")
            return context.plan,"source_followup"
        follow=re.fullmatch(rf"(?:what about|and|same metric in|in) ({PERIOD})\??",text,re.I)
        comp=re.fullmatch(rf"compare (?:with|to) ({PERIOD})\??",text,re.I)
        if follow or comp:
            if not context or context.kind!="observation":
                return clarify("context_required")
            period=(follow or comp)[1]
            step=indicator_step(context.metric+" | "+period)
            if follow:
                return Plan("exact_indicator",(step,)),"period_followup"
            rows=engine.get_indicator(**step.args)["data"]
            if len(rows)!=1 or rows[0]["evidence_id"]==context.evidence_id:
                return clarify("ambiguous_comparison")
            a=engine.records.get(context.evidence_id)
            b=rows[0]
            if not a:
                return clarify("context_required")
            # Sort by exact canonical period year only. Actual tool still
            # enforces same-vintage chronological comparability and refuses
            # mismatched quarterly/annual definitions.
            years=[re.search(r"[0-9]{4}",r["data"]["period"]) for r in (a,b)]
            if any(y is None for y in years) or years[0][0]==years[1][0]:
                return clarify("ambiguous_comparison")
            earlier,later=(a,b) if years[0][0]<years[1][0] else (b,a)
            return Plan("comparison",(Step("compare_observations",
                     {"earlier_id":earlier["data"]["id"],"later_id":later["data"]["id"]}),)),"comparison_followup"
        change_horizon=re.fullmatch(r"(?:same scenario for|make it|change horizon to) ([0-9]+) years?\??",text,re.I)
        change_scenario=re.fullmatch(r"(?:switch to|same horizon with) (base|downside|upside)\??",text,re.I)
        change_growth=re.fullmatch(rf"(?:change growth target to|growth target) {GROWTH}%\??",text,re.I)
        if change_horizon or change_scenario or change_growth:
            if not context or context.kind!="model" or context.plan.route=="historical_benchmark":
                return clarify("context_required")
            args=dict(context.plan.steps[0].args)
            if change_horizon: args["horizon"]=int(change_horizon[1])
            elif change_scenario: args["scenario"]=change_scenario[1].lower()
            elif "growth_pct" in args: args["growth_pct"]=float(change_growth[1])
            else: return clarify("invalid_model_parameters")
            return model_plan(context.plan.route,args),"model_followup"

        # Explicit analytical routes, all parameters supplied by the operator.
        match=re.fullmatch(r"(benchmark|outlook|allocation|strategic):\s*(.+)",text,re.I)
        if match:
            route=match[1].lower()
            parts=[p.strip().lower() for p in match[2].split("|")]
            if route=="benchmark":
                if len(parts)!=1: return clarify("invalid_model_parameters")
                return model_plan("historical_benchmark",{"series_id":parts[0]}),"explicit_model"
            if len(parts)!=(2 if route=="outlook" else 3) or not re.fullmatch(HORIZON,parts[1]):
                return clarify("invalid_model_parameters")
            args={"scenario":parts[0],"horizon":int(parts[1])}
            if route!="outlook":
                if not re.fullmatch(GROWTH,parts[2]): return clarify("invalid_model_parameters")
                args["growth_pct"]=float(parts[2])
            return model_plan({"outlook":"outlook_scenario","allocation":"sector_allocation","strategic":"strategic_allocation"}[route],args),"explicit_model"
        match=re.fullmatch(rf"(?:show|run) (?:the )?{SCENARIO} outlook (?:for|over) {HORIZON} years?\??",text,re.I)
        if match:
            return model_plan("outlook_scenario",{"scenario":match[1].lower(),"horizon":int(match[2])}),"natural_model"
        match=re.fullmatch(rf"(?:run|show) (?:the )?(sector|strategic) allocation {SCENARIO} (?:for|over) {HORIZON} years? (?:at|with) {GROWTH}% growth\??",text,re.I)
        if match:
            return model_plan(match[1].lower()+"_allocation",{"scenario":match[2].lower(),"horizon":int(match[3]),"growth_pct":float(match[4])}),"natural_model"
        match=re.fullmatch(r"(?:show|run) (?:the )?historical benchmark for (housing completions|ida projects)\??",text,re.I)
        if match:
            return model_plan("historical_benchmark",{"series_id":match[1].lower().replace(" ","_")}),"natural_model"

        # Explicit v0.26 requests continue to work; guard free-form interpretation.
        if re.match(r"^(indicator|compare|brief|search):",text,re.I):
            return plan_question(engine,text),"explicit_evidence"
        if GUARD.search(text):
            return plan_question(engine,text),"intent_guard"

        match=re.fullmatch(rf"(?:what (?:was|is)|how many|how much|show|give me|tell me) (.+?) (?:in|for) ({PERIOD})\??",text,re.I)
        if match:
            metric=resolve_metric(engine,match[1])
            if metric:
                return Plan("exact_indicator",(indicator_step(metric+" | "+match[2]),)),"metric_alias"
            if normal(match[1]) in AMBIGUOUS:
                return clarify("ambiguous_metric")
            # The assistant does not infer a fact from fuzzy title similarity.
            return Plan("retrieval",(Step("search_evidence",{"query":text,"limit":MAX_CANDIDATES,"mode":"hybrid"}),)),"retrieval_only"
        match=re.fullmatch(rf"compare (.+?) (?:between|from) ({PERIOD}) (?:and|to) ({PERIOD})\??",text,re.I)
        if match:
            metric=resolve_metric(engine,match[1])
            if metric:
                return plan_question(engine,f"compare {metric} between {match[2]} and {match[3]}"),"metric_alias"
            return clarify("ambiguous_metric")
        if re.match(r"^(?:what about|and |same |compare with|compare to|switch to|change |make it|growth target)",text,re.I):
            return clarify("explicit_followup_required")
        return plan_question(engine,text),"retrieval_only"
    except (ValueError,TypeError):
        return clarify("invalid_request")


def response_notice(engine,runtime,reason):
    messages={
        "reset":"Context cleared. Start a new question.",
        "context_required":"No immediately preceding verified context. Specify a metric or explicit scenario and period.",
        "ambiguous_metric":"Specify the exact metric, for example national employment or IDA client employment.",
        "ambiguous_comparison":"Specify distinct exact periods from the same observation series.",
        "invalid_model_parameters":"Specify a base/downside/upside scenario, 3/5/10-year horizon, and growth target from 0 to 200% when required.",
        "explicit_followup_required":"Specify an exact reporting period or supported model parameter.",
        "invalid_request":"Use a supported evidence or explicit conditional model request.",
        "session_limit":"Session turn limit reached. Start a new private session.",
        "runtime_changed":"Runtime or snapshot identity changed. Start a new verified session.",
    }
    status="context_cleared" if reason=="reset" else "verification_failed" if reason=="runtime_changed" else "clarification_required"
    from .answer_assurance import no_claims_assurance
    return engine.envelope(status,{"assurance":no_claims_assurance(),"runtime_sha256":runtime,"route":"assistant_notice","reason":reason,
        "claims":[],"citations":[],"candidates":[],"trace":[],"tool_calls":0,"answer":messages[reason],
        "production_ready":False,"independent_review":"pending"})


class AssistantSession:
    """Ephemeral, serialised and runtime-bound; no raw conversation history."""
    def __init__(self,*,local_model=None):
        if local_model is not None:
            validate_model(local_model)
        self.engine=EvidenceEngine()
        self.runtime=identity()
        self.local_model=local_model
        self.context=None
        self.turn=0
        self.closed=False
        self.lock=asyncio.Lock()

    def close(self):
        if not self.closed:
            self.context=None
            self.engine.close()
            self.closed=True

    def _annotate(self,result,mode,refiner="not_requested"):
        d=result["data"]
        d["assistant"]={"version":ASSISTANT_VERSION,"turn":self.turn,"interpretation":mode,
                        "local_model_refinement":refiner,"context_available":self.context is not None,
                        "context_kind":self.context.kind if self.context else None,"session_scope":"in_memory_only","independent_review":"pending"}
        return result

    async def ask(self,question):
        async with self.lock:
            if self.closed:
                raise RuntimeError("Private session is closed")
            if self.turn>=MAX_TURNS:
                self.context=None
                return self._annotate(response_notice(self.engine,self.runtime,"session_limit"),"session_limit")
            self.turn+=1
            if identity()!=self.runtime:
                self.context=None
                return self._annotate(response_notice(self.engine,self.runtime,"runtime_changed"),"runtime_changed")
            plan,mode=plan_turn(self.engine,question,self.context)
            previous=self.context
            self.context=None  # No stale context survives any new request/failure.
            if plan is None:
                return self._annotate(response_notice(self.engine,self.runtime,mode),mode)
            refiner="not_requested"
            if self.local_model and plan.route=="retrieval":
                original=plan.steps[0].args["query"]
                try:
                    query=await asyncio.wait_for(refine(original,self.local_model),timeout=7)
                    # Validate again at the actual execution boundary, even if adapter mocked.
                    query=validate_refinement({"tool":"search_evidence","query":query},original)
                    plan=Plan("retrieval",(Step("search_evidence",{"query":query,"limit":MAX_CANDIDATES,"mode":"hybrid"}),))
                    refiner="candidate_query_only"
                except Exception:
                    refiner="unavailable_or_rejected_original_retained"
            if plan.route in ROUTES:
                result=await run_plan(self.engine,plan,execute_model)
            else:
                result=await run_plan(self.engine,plan)
            d=result["data"]
            if (identity()!=self.runtime or result["snapshot_sha256"]!=self.engine.snapshot_hash
                or d.get("runtime_sha256")!=self.runtime):
                return self._annotate(response_notice(self.engine,self.runtime,"runtime_changed"),"runtime_changed",refiner)
            if mode=="source_followup" and result["status"] in ("grounded","conditional_comparison","conditional_only","historical_benchmark_only"):
                self.context=previous
                result["status"]="source_references"
                d["claims"]=[]
                d.pop("model_data",None)
                d.pop("analytical_summary",None)
                d["answer"]="Recorded source references for the previous verified request. No source rights or live-source verification is implied."
                from .answer_assurance import no_claims_assurance
                d["assurance"]=no_claims_assurance("source_references_only", d["distinct_source_urls"])
            elif result["status"]=="grounded" and plan.route=="exact_indicator" and len(d["claims"])==1:
                claim=d["claims"][0]
                eid=claim["evidence_ids"][0]
                exact=Plan("exact_indicator",(Step("get_indicator",{"identifier":eid.split(":",1)[1],"period":claim["period"]}),))
                self.context=Context("observation",claim["metric"],eid,claim["period"],exact)
            elif result["status"]=="conditional_only" and plan.route in ROUTES:
                self.context=Context("model",plan=plan)
            elif result["status"] in ("conditional_comparison","historical_benchmark_only","grounded"):
                # No metric/scenario inheritance from ambiguous multi-item responses.
                self.context=Context("sources_only",plan=plan)
            return self._annotate(result,mode,refiner)


async def conversation(questions,local_model=None):
    if not 1<=len(questions)<=MAX_TURNS:
        raise ValueError("Provide 1 to 12 turns")
    session=AssistantSession(local_model=local_model)
    try:
        return [await session.ask(q) for q in questions]
    finally:
        session.close()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("questions",nargs="+")
    parser.add_argument("--local-model",help="Opt-in installed loopback Ollama model for candidate search refinement only")
    args=parser.parse_args()
    results=asyncio.run(conversation(args.questions,args.local_model))
    print(json.dumps(results,ensure_ascii=False,indent=2,allow_nan=False))
    if any(r["status"]=="verification_failed" for r in results):
        raise SystemExit(1)


if __name__=="__main__":
    main()
