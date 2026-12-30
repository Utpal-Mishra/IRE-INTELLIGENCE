"""Generate a local, offline, source-linked research workbench (no server)."""
import argparse
import json
import os
from pathlib import Path
from .engine import EvidenceEngine, ROOT
from .profile_navigation import KINDS, contextual_evidence
from .profile_views import profile, graph_neighborhood
from .profile_comparison import coverage_summary
from .models import forecast_benchmark, outlook_scenario
from .release_identity import identity
from .evidence_quality import report as quality_report
from .investment_intelligence import workbench_dataset
from .opportunity_intelligence import workbench_dataset as opportunity_dataset
from .targeting import workbench_dataset as targeting_dataset
from .beta_control import review_status, review_template
from .monitoring import workbench_dataset as monitoring_dataset
from .beta_operations import status as operational_status, demo as operational_demo
from .precision_benchmark import evaluate as precision_benchmark
from .intelligence_quality import coverage as intelligence_coverage, source_portfolio, conflicts, explain
from .decision_evaluation import template as decision_review_template
from . import acquisition, independent_holdout, reviewer_handoff


def dataset(engine):
    quality=quality_report(engine)
    if quality["status"]=="integrity_failed":
        raise ValueError("Evidence reconciliation failed; workbench withheld")
    entities = []
    for node in sorted(engine.graph.nodes.values(), key=lambda n: (n["kind"], n["label"].casefold(), n["id"])):
        if node["kind"] not in KINDS:
            continue
        key = node["id"]
        result = profile(engine, key)
        entities.append({"node": node, "profile": result["data"],
                         "coverage": coverage_summary(result["data"]),
                         "graph": graph_neighborhood(engine, key)["data"],
                         "brief": contextual_evidence(engine, key, "brief")["data"]})
    return {"snapshot_sha256": engine.snapshot_hash, "runtime_sha256": identity(),
            "public_release": engine.snapshot["release"], "snapshot_date": engine.snapshot["snapshot"],
            "entities": entities, "record_count": len(engine.records), "production_ready": False,
            "quality":quality["data"],
            "investment_intelligence":workbench_dataset(engine),
            "opportunity_intelligence":opportunity_dataset(engine),
            "targeting":targeting_dataset(engine),
            "beta":review_status(engine), "beta_template":review_template(engine),
            "monitoring":monitoring_dataset(engine), "operations":operational_status(engine), "operations_demo":operational_demo(engine),
            "precision":precision_benchmark(engine), "intel_coverage":intelligence_coverage(engine)["data"],
            "source_portfolio":source_portfolio(engine)["data"], "conflicts":conflicts(engine)["data"],
            "retrieval_example":explain(engine,"Medtronic Ireland property plant equipment 2025","financials")["data"],
            "decision_review":decision_review_template(engine),
            "acquisition":acquisition.candidates(engine)["data"],"acquisition_plan":acquisition.plan(engine)["data"],
            "fdi_reconciliation":acquisition.reconciliation(engine)["data"],"cro_template":acquisition.cro_template(engine),
            "independent_holdout":independent_holdout.status(engine)["data"],"holdout_template":independent_holdout.template(engine),
            "candidate_review":reviewer_handoff.review_status(engine),
            "indicators":[r for r in engine.records.values() if r["collection"]=="observations"],
            "benchmarks": [forecast_benchmark(engine, key) for key in ("ida_projects", "housing_completions")],
            "scenarios": [outlook_scenario(engine, s, h) for s in ("downside", "base", "upside") for h in (3, 5, 10)]}


PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src 'none'; connect-src 'none'; base-uri 'none'; form-action 'none'">
<title>IRE-INTELLIGENCE | Private research workbench</title>
<style>
:root{--ink:#18232e;--muted:#52636e;--green:#006b4b;--mint:#e5f3ec;--paper:#f5f7f9;--line:#d5dfe5;--forest:#102f29}
*{box-sizing:border-box}body{margin:0;font:15px/1.55 system-ui,sans-serif;background:var(--paper);color:var(--ink)}header{background:var(--forest);color:white;padding:22px max(5vw,16px)}header strong{font-size:21px;border-left:4px solid #45d6a0;padding-left:12px;letter-spacing:.04em}header p{margin:5px 0;color:#d4e4df}main{max-width:1450px;margin:auto;padding:24px min(4vw,36px)}h1{font-size:clamp(25px,3vw,37px);letter-spacing:-.03em;line-height:1.2;margin:0 0 8px}h2{font-size:21px;margin:0 0 12px}h3{font-size:16px;margin:0 0 6px}p{margin:0 0 12px}.muted,small{color:var(--muted)}.caution{border-left:4px solid #92611e;background:#fff5e3;padding:11px 15px;margin:15px 0}.layout{display:grid;grid-template-columns:minmax(230px,285px) minmax(0,1fr);gap:20px;align-items:start}.card{background:white;border:1px solid var(--line);border-radius:9px;padding:20px;min-width:0;margin-bottom:16px;box-shadow:0 1px 3px #162c3510}label{font-weight:650;display:block;margin:10px 0 4px}input,select,button{font:inherit;min-height:44px;border:1px solid #b9c9cf;background:white;color:var(--ink);border-radius:6px;padding:8px 11px}input,select{width:100%}button{cursor:pointer;text-align:left}button:hover,button[aria-pressed=true]{background:var(--mint);border-color:var(--green)}button:focus-visible,a:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #b67a23;outline-offset:2px}a{color:var(--green);overflow-wrap:anywhere}#results{max-height:62vh;overflow:auto;display:grid;gap:4px}#results button{width:100%;display:grid;gap:1px}.tabs{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:15px}.tabs button[aria-pressed=true]{background:var(--green);color:white}.metrics{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:10px;margin:16px 0}.metric{border:1px solid var(--line);border-left:3px solid var(--green);border-radius:6px;padding:12px;background:#f8faf9}.metric strong{display:block;font-size:26px}.entry{padding:14px 0;border-top:1px solid var(--line);overflow-wrap:anywhere}dl{display:grid;grid-template-columns:minmax(100px,160px) 1fr;gap:4px 12px;margin:10px 0}dt{font-weight:650;color:var(--muted)}dd{margin:0;overflow-wrap:anywhere}.source{display:block;margin:5px 0}.graph{display:grid;grid-template-columns:minmax(90px,1fr) minmax(0,2fr);align-items:center;gap:24px}.hub{background:var(--forest);color:white;border-radius:8px;text-align:center;padding:15px;overflow-wrap:anywhere}.branches{display:grid;gap:8px}.branch{position:relative;border-left:2px solid #699b8c;padding-left:14px;min-width:0}.branch:before{content:"";position:absolute;left:0;top:50%;width:14px;border-top:2px solid #699b8c}.branch button,.branch span{display:block;width:100%;overflow-wrap:anywhere}.branch span{padding:8px;background:#f5f7f9;border-radius:5px}.bar{height:15px;background:#e5eeea;border-radius:4px;overflow:hidden}.bar i{display:block;height:100%;background:#167956}.bar-row{display:grid;grid-template-columns:minmax(65px,1fr) minmax(80px,3fr) 100px;gap:10px;align-items:center;margin:8px 0}.filters{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}.meta{font-size:12px;overflow-wrap:anywhere;margin-top:18px}.research-table{border-collapse:collapse;width:100%;table-layout:fixed;margin:12px 0;font-size:14px}.research-table th,.research-table td{border-bottom:1px solid var(--line);padding:8px 6px;text-align:left;overflow-wrap:anywhere;vertical-align:top}.research-table th{color:var(--muted);background:#f5f7f9}.research-table td:last-child{font-variant-numeric:tabular-nums}.primary{background:var(--green);color:white}.primary:hover{color:var(--green)}
@media(max-width:750px){.layout{grid-template-columns:1fr}#results{max-height:230px}.card{padding:15px}.graph{grid-template-columns:1fr;gap:10px}.branch{margin-left:15px}dl{grid-template-columns:1fr;gap:0}dd{margin-bottom:5px}.bar-row{grid-template-columns:60px 1fr 85px}}
@media print{aside,.tabs,.filters,#print,.meta{display:none!important}.layout{display:block}.card{box-shadow:none;border:0}header{background:white;color:var(--ink)}header p{color:var(--muted)}}
</style></head><body>
<header><strong>IRE-INTELLIGENCE</strong><p>Private research workbench · Ireland Investment Platform</p></header>
<main><h1>Investment intelligence explorer</h1><p class="muted" id="snapshot"></p>
<div class="caution" role="note">Technical candidate only. Evidence is selected and independently unreviewed. Announcements are not realised outcomes; no company-level forecast, ownership inference or investment-intent claim.</div>
<div class="layout"><aside class="card"><h2>Entity discovery</h2>
<label for="query">Search entities</label><input id="query" type="search" placeholder="Company, project, sector or location">
<label for="kind">Entity type</label><select id="kind"><option value="">All types</option><option value="company">Companies</option><option value="project">Investments</option><option value="sector_label">Sectors</option><option value="location_label">Locations</option></select>
<p id="count" class="muted" aria-live="polite"></p><div id="results"></div></aside>
<div><div class="tabs" aria-label="Research view"><button data-tab="profile" aria-pressed="true">Profile</button><button data-tab="graph" aria-pressed="false">Relationships</button><button data-tab="brief" aria-pressed="false">Evidence brief</button><button data-tab="coverage" aria-pressed="false">Research coverage</button><button data-tab="compare" aria-pressed="false">Compare coverage</button><button data-tab="quality" aria-pressed="false">Evidence quality</button><button data-tab="corporate" aria-pressed="false">Corporate finance</button><button data-tab="delivery" aria-pressed="false">Delivery tracker</button><button data-tab="regional" aria-pressed="false">Regional intelligence</button><button data-tab="sector" aria-pressed="false">Sector surveys</button><button data-tab="opportunity" aria-pressed="false">Opportunities</button><button data-tab="targeting" aria-pressed="false">Investor targeting</button><button data-tab="monitor" aria-pressed="false">Evidence monitoring</button><button data-tab="operations" aria-pressed="false">Beta operations</button><button data-tab="precision" aria-pressed="false">Retrieval evaluation</button><button data-tab="intelcoverage" aria-pressed="false">Coverage intelligence</button><button data-tab="decisionreview" aria-pressed="false">Decision review</button><button data-tab="acquisition" aria-pressed="false">Evidence acquisition</button><button data-tab="independent" aria-pressed="false">Independent evaluation</button><button data-tab="beta" aria-pressed="false">Beta readiness</button><button data-tab="pathways" aria-pressed="false">Scenario lab</button><button data-tab="packet" aria-pressed="false">Research packet</button><button data-tab="outlook" aria-pressed="false">Conditional outlook</button></div>
<section class="card" id="content" aria-live="polite"></section></div></div>
<p class="meta" id="identity"></p></main>
<script type="application/json" id="data">__DATA__</script>
<script>
"use strict";
const D=JSON.parse(document.getElementById("data").textContent), $=id=>document.getElementById(id);
const E=new Map(D.entities.map(e=>[e.node.id,e])); let selected=null,tab="profile";
const kinds={company:"Company",project:"Investment",sector_label:"Sector label",location_label:"Location label",listed_entity:"Listed entity",event:"Event",participant:"Participant"};
const el=(tag,txt,cls)=>{let n=document.createElement(tag);if(txt!==undefined)n.textContent=txt;if(cls)n.className=cls;return n};
const pretty=v=>v===null?"Not available":typeof v==="object"?JSON.stringify(v):String(v);
const heading=(parent,title,subtitle)=>{parent.append(el("h2",title));if(subtitle)parent.append(el("p",subtitle,"muted"))};
function links(parent, sources){for(const s of sources){try{let u=new URL(s.url);if(u.protocol!=="https:")continue;let a=el("a",s.publisher+" — "+(s.title||s.source_id)+" ("+(s.published||"date unavailable")+")","source");a.href=u.href;a.target="_blank";a.rel="noopener noreferrer";parent.append(a,el("small",s.source_id+" · "+s.rights_status))}catch{}}}
function fields(parent,data){let dl=el("dl");for(const [k,v] of Object.entries(data)){dl.append(el("dt",k.replaceAll("_"," ")),el("dd",pretty(v)))}parent.append(dl)}
function record(parent,r){let n=el("article",undefined,"entry");n.append(el("h3",r.title),el("small",r.evidence_id+" · "+r.review_status),el("p",r.context));fields(n,r.data);links(n,r.sources);parent.append(n)}
function metrics(parent,items){let n=el("div",undefined,"metrics");for(const [k,v]of items){let box=el("div",undefined,"metric");box.append(el("small",k),el("strong",v));n.append(box)}parent.append(n)}
function select(id){if(!E.has(id))return;selected=id;tab="profile";render();drawList()}
function drawList(){const q=$("query").value.trim().toLocaleLowerCase(),k=$("kind").value;let matches=D.entities.filter(e=>(!k||e.node.kind===k)&&(!q||(e.node.label+" "+e.node.id).toLocaleLowerCase().includes(q)));$("count").textContent=matches.length+" matches · select explicitly";$("results").replaceChildren();for(const e of matches){let b=el("button");b.type="button";b.setAttribute("aria-pressed",String(selected===e.node.id));b.append(el("strong",e.node.label),el("small",kinds[e.node.kind]));b.onclick=()=>select(e.node.id);$("results").append(b)}}
function coverage(p){heading(p,"Research coverage","Inventory of selected evidence, not an investment ranking or an assessment of opportunity. Missing records mean not covered in this snapshot.");let subset=D.entities.filter(e=>["sector_label","location_label"].includes(e.node.kind));metrics(p,[["Companies",D.entities.filter(e=>e.node.kind==="company").length],["Investments",D.entities.filter(e=>e.node.kind==="project").length],["Sector labels",subset.filter(e=>e.node.kind==="sector_label").length],["Location labels",subset.filter(e=>e.node.kind==="location_label").length]]);for(let kind of ["sector_label","location_label"]){p.append(el("h3",kinds[kind]+"s — selected record counts"));let rows=subset.filter(e=>e.node.kind===kind);let max=Math.max(1,...rows.map(e=>e.profile.record_total));for(let e of rows){let row=el("div",undefined,"bar-row"),b=el("button",e.node.label),bar=el("div",undefined,"bar"),fill=el("i");b.onclick=()=>select(e.node.id);fill.style.width=(100*e.profile.record_total/max)+"%";bar.append(fill);row.append(b,bar,el("span",e.profile.record_total+" records"));p.append(row)}}p.append(el("p","Counts can overlap; do not aggregate into totals. Use the profiles and source links to identify evidence gaps before considering research targets.","muted"))}
function compare(p){
 heading(p,"Compare evidence coverage","Compare two distinct entities of the same kind. Evidence counts do not measure performance, economics or investment potential.");
 let controls=el("div",undefined,"filters"),a=el("select"),b=el("select"),result=el("div");
 a.setAttribute("aria-label","First entity");b.setAttribute("aria-label","Second entity");
 function options(target,list,placeholder){target.replaceChildren();let o=el("option",placeholder);o.value="";target.append(o);for(let e of list){let o=el("option",e.node.label+" · "+kinds[e.node.kind]);o.value=e.node.id;target.append(o)}}
 options(a,D.entities,"Select first entity");options(b,[],"Select second entity");
 let update=()=>{result.replaceChildren();let x=E.get(a.value),y=E.get(b.value);if(!x||!y){result.append(el("p","Choose two matching entity types explicitly.","muted"));return}
 let t=el("table");t.style.width="100%";t.style.tableLayout="fixed";t.style.overflowWrap="anywhere";
 let head=el("tr");for(let title of ["Coverage",x.node.label,y.node.label]){let c=el("th",title);c.scope="col";head.append(c)}t.append(head);
 for(let [label,key] of [["Selected records","record_total"],["Direct relationships","relationship_total"],["Shown project records","shown_project_records"],["Shown financial records","shown_financial_records"],["Distinct shown source URLs","shown_source_urls"]]){let tr=el("tr"),th=el("th",label);th.scope="row";tr.append(th);for(let e of [x,y]){let v=e.coverage[key];tr.append(el("td",Array.isArray(v)?v.length:v))}t.append(tr)}
 result.append(t);if(x.coverage.truncated||y.coverage.truncated)result.append(el("p","One or both profiles are truncated; shown counts describe only the first 20 records and relationships.","caution"));
 let shared=x.coverage.shown_source_urls.filter(u=>y.coverage.shown_source_urls.includes(u));result.append(el("h3","Shared shown sources ("+shared.length+")"),el("p","Shared URLs are not independent corroboration.","muted"));
 let sourceMap=new Map([...x.brief.sources,...y.brief.sources].map(s=>[s.url,s]));links(result,shared.map(u=>sourceMap.get(u)).filter(Boolean));
 for(let entity of [x,y]){let button=el("button","Open "+entity.node.label);button.onclick=()=>select(entity.node.id);result.append(button)}
 };
 a.onchange=()=>{let x=E.get(a.value);options(b,x?D.entities.filter(e=>e.node.kind===x.node.kind&&e.node.id!==x.node.id):[],"Select second entity");update()};b.onchange=update;controls.append(a,b);p.append(controls,result);if(selected){a.value=selected;a.onchange()}else update()
}
function quality(p){
 const q=D.quality;
 heading(p,"Evidence quality & reconciliation","Technical audit of the selected frozen snapshot. Missing data is not zero; review flags do not prove errors or source-rights approval.");
 metrics(p,[["Declared records",q.declared_records],["Indexed records",q.indexed_records],["Reconciled lineage",q.reconciled_lineage_records],["Review issues",q.issue_counts.review],["Blocking issues",q.issue_counts.blocking],["Comparison pairs",q.comparison_pairs.reconciled+" / "+q.comparison_pairs.expected]]);
 p.append(el("h3","Recorded project fields"),el("p","Counts of non-missing values, not verified realised outcomes.","muted"));
 const names={amount:"Reported amount",planned_jobs:"Planned jobs",actual_jobs:"Actual jobs field",actual_spend:"Actual spend field",due_year:"Due year"};
 for(const [key,item] of Object.entries(q.project_fields)){let row=el("div",undefined,"bar-row"),bar=el("div",undefined,"bar"),fill=el("i");fill.style.width=(100*item.reported/item.denominator)+"%";bar.append(fill);row.append(el("span",names[key]),bar,el("span",item.reported+" / "+item.denominator));p.append(row)}
 p.append(el("p","Financial records: "+q.company_financial_coverage.with_any_financial_record+" of "+q.company_financial_coverage.total_companies+" selected companies. "+q.source_aliases+" source aliases represent "+q.distinct_source_urls+" distinct URLs.","muted"),el("h3","Review queue"));
 let filter=el("select");filter.setAttribute("aria-label","Quality issue filter");
 for(let [value,label] of [["all","All issues"],["blocking","Blocking integrity issues"],["review","Review and coverage issues"]]){let o=el("option",label);o.value=value;filter.append(o)}
 const list=el("div");p.append(filter,list);
 function update(){let rows=q.issues.filter(i=>filter.value==="all"||i.severity===filter.value);list.replaceChildren(el("p",rows.length+" matching issues","muted"));for(let i of rows){let entry=el("article",undefined,"entry");entry.append(el("h3",i.code.replaceAll("_"," ")+(i.field?" · "+i.field.replaceAll("_"," "):"")),el("p",i.severity+" · "+i.ids.length+" affected identifier(s)","muted"));let details=el("details");details.append(el("summary","Affected identifiers"),el("p",i.ids.join(" · ")));entry.append(details);list.append(entry)}}
 filter.onchange=update;update();
}
const I=D.investment_intelligence;
function chooser(parent,label,items,onchange,initial){
 const id="choice-"+label.toLowerCase().replaceAll(" ","-"),l=el("label",label),s=el("select");l.htmlFor=id;s.id=id;
 for(let [value,title] of items){let o=el("option",title);o.value=value;s.append(o)}
 if(initial!==undefined&&items.some(x=>x[0]===initial))s.value=initial;
 parent.append(l,s);s.onchange=()=>onchange(s.value);return s
}
function table(parent,headers,rows){let t=el("table",undefined,"research-table"),head=el("thead"),tr=el("tr");for(let h of headers){let th=el("th",h);th.scope="col";tr.append(th)}head.append(tr);t.append(head);let body=el("tbody");for(let row of rows){let r=el("tr");for(let value of row)r.append(el("td",pretty(value)));body.append(r)}t.append(body);parent.append(t)}
function corporateView(p){
 heading(p,"Corporate financial intelligence","Issuer-specific, same-definition and same-filing series. Global or European sales are not Irish revenue; Irish asset stocks and tax payments are not project expenditure.");
 metrics(p,[["Companies",I.corporate.length],["With financial records",I.corporate.filter(c=>c.financial_record_count).length],["Financial observations",I.corporate.reduce((n,c)=>n+c.financial_record_count,0)]]);
 let result=el("div"),select=chooser(p,"Financial company",I.corporate.map(c=>[c.company_id,c.company+" · "+c.financial_record_count+" records"]),update,selected?.startsWith("company:")?selected.split(":")[1]:"analog-devices");
 p.append(result);
 function update(id){let c=I.corporate.find(x=>x.company_id===id);result.replaceChildren(el("h3",c.company));
 if(c.no_financial_records)result.append(el("p","No financial records in the selected evidence. This does not imply zero revenue or no activity.","caution"));
 if(!c.irish_profit_available)result.append(el("p","Irish profit: not reported in this selected evidence.","muted"));
 for(let s of c.series){let n=el("article",undefined,"entry");n.append(el("h3",s.geography+" · "+s.metric),el("p",s.definition,"muted"),el("small",s.period+" · "+s.status+" · "+s.unit));table(n,["Year","Reported value","Evidence ID"],s.observations.map(r=>[r.data.year,r.data.value,r.evidence_id]));if(s.adjacent_year_changes.length){n.append(el("h3","Same-series changes"));table(n,["Years","Change ("+s.unit+")","Change (%)"],s.adjacent_year_changes.map(x=>[x.from_year+"–"+x.to_year,x.absolute_change,x.percent_change]))}links(n,[s.source]);result.append(n)}
 result.append(el("h3","Filing-listed entities"),el("p","Direct parent, ownership percentage and site links are not inferred.","muted"));for(let e of c.listed_entities){let n=el("div",undefined,"entry");fields(n,e.record);links(n,[e.source]);result.append(n)}if(!c.listed_entities.length)result.append(el("p","No listed entities in selected evidence.","muted"));
 result.append(el("h3","Selected project records"));for(let id of c.project_ids){let b=el("button",id);b.onclick=()=>{selected="project:"+id;tab="delivery";render()};result.append(b)}}
 update(select.value)
}
function deliveryView(p){
 heading(p,"Investment delivery tracker","Separate project/cohort records, plans, reported milestone events, approximate observations and actual fields. No aggregate realised return or failure labels.");
 metrics(p,[["Selected records",I.delivery.length],["Matched reported cohorts",I.delivery.filter(x=>x.matched_jobs_ratio).length],["Reported actual spend fields",I.delivery.filter(x=>x.project.data.actual_spend!==null).length]]);
 let result=el("div"),s=chooser(p,"Project or cohort",I.delivery.map(x=>[x.project_id,x.company+" · "+x.project_id]),update,selected?.startsWith("project:")?selected.split(":")[1]:"freu-2024");p.append(result);
 function update(id){let x=I.delivery.find(d=>d.project_id===id),r=x.project.data;result.replaceChildren(el("h3",x.company+" · "+r.location),el("p",r.stage+" · "+r.period,"muted"));
 metrics(result,[["Planned roles",pretty(r.planned_jobs)],["Reported exact actual roles",pretty(r.actual_jobs)],["Approximate report",pretty(r.approx_jobs)],["Matched delivery ratio",x.matched_jobs_ratio?x.matched_jobs_ratio.percent+"%":"Unassessed"]]);
 fields(result,{job_basis:r.job_basis,due_year:r.due_year,reported_amount:r.amount,currency:r.currency,amount_basis:r.amount_basis,actual_spend:r.actual_spend,assessment:x.jobs_assessment});
 result.append(el("p",r.note,"caution"));links(result,x.project.sources);
 if(x.cohort){result.append(el("h3","Documented cohort baseline and latest report"));fields(result,x.cohort.record);links(result,x.cohort.sources)}
 result.append(el("h3","Source-linked milestone timeline"));
 if(!x.events.length)result.append(el("p","No separately documented event rows; the project-level evidence above remains available.","muted"));
 for(let e of x.events){let n=el("article",undefined,"entry");n.append(el("h3",e.record.date+" · "+e.record.kind.replaceAll("_"," ")));fields(n,e.record);links(n,[e.source]);result.append(n)}
 if(x.matched_jobs_ratio)result.append(el("p",x.matched_jobs_ratio.basis,"caution"));
 }update(s.value)
}
function regionalView(p){
 heading(p,"Regional & infrastructure intelligence","County and NUTS 3 evidence remain distinct. Project links are explicitly curated; settlement water status is not industrial connection approval or site feasibility.");
 let v=I.inventory.regional;metrics(p,[["Counties",v.counties.length],["NUTS 3 regions",v.regions.length],["Explicit project links",v.mapped_projects],["Unmapped records",v.unmapped.length]]);
 let controls=el("div"),result=el("div"),type,where;
 function choose(k){controls.replaceChildren();let names=k==="county"?v.counties:v.regions;where=chooser(controls,"Geography",names.map(n=>[n,n]),update,names.includes("Galway")?"Galway":names[0]);update(where.value)}
 type=chooser(p,"Geography type",[["county","County"],["region","NUTS 3 region"]],choose,"county");p.append(controls,result);
 function update(name){let x=I.regional.find(r=>r.geography_type===type.value&&r.name===name);result.replaceChildren(el("h3",x.name+" · "+x.geography_type));
 if(x.geography_type==="region"){for(let s of x.series){result.append(el("h3",s.metric.replaceAll("_"," ")),el("p",s.unit,"muted"));table(result,["Year","Reported value"],s.observations.map(r=>[r.year,r.value]));links(result,[s.source])}result.append(el("h3","Counties"));for(let c of x.counties){let b=el("button",c);b.onclick=()=>{type.value="county";choose("county");where.value=c;update(c)};result.append(b)}}
 else{fields(result,{region:x.region,income_deviation_2023_pct:x.income.income_deviation_2023_pct,income_deviation_2024_pct:x.income.income_deviation_2024_pct,foreign_compensation_share_2024_pct:x.income.foreign_compensation_share_2024_pct,housing_completions_2026_q3:x.housing.total});links(result,[x.income.source]);for(let a of x.housing.authorities){let n=el("div",undefined,"entry");n.append(el("h3",a.title+" · "+a.data.value+" dwellings"));links(n,a.sources);result.append(n)}
 result.append(el("h3","Selected project records by editorial sector"));table(result,["Sector label","Record count"],Object.entries(x.editorial_sector_counts));for(let r of x.projects){let b=el("button",r.title+" · "+r.data.id);b.onclick=()=>{selected="project:"+r.data.id;tab="delivery";render()};result.append(b)}
 result.append(el("h3","Water supply register — selected settlements"));if(!x.water.length)result.append(el("p","No settlement-level record in selected evidence; not proof of no water capacity.","muted"));for(let w of x.water){let n=el("article",undefined,"entry");n.append(el("h3",w.data.settlement));fields(n,w.data);links(n,[w.source]);result.append(n)}
 result.append(el("h3","Infrastructure verification checklist"));for(let row of x.infrastructure_registers){result.append(el("p",row.type+" · site-specific capacity unverified"));links(result,[row.source])}result.append(el("p","Missing site-level evidence: "+x.missing_site_capacity.join(", "),"caution"))}
 for(let note of x.limits)result.append(el("p",note,"muted"))}
 choose(type.value);
 let details=el("details");details.append(el("summary","Unmapped project / funding records ("+v.unmapped.length+")"));table(details,["Record","Location","Reason"],v.unmapped.map(x=>[x.project_id,x.location,x.reason]));p.append(details)
}
function sectorView(p){
 heading(p,"Sector survey intelligence","National published AES and ABSEI survey series retain their own classifications and source vintage. Editorial investment sectors are not a statistical crosswalk.");
 metrics(p,[["Survey sectors",I.inventory.survey_sectors.length],["Metric series",I.survey.length]]);
 let controls=el("div"),result=el("div"),s=chooser(p,"Survey sector",I.inventory.survey_sectors.map(x=>[x.id,x.survey+" · "+x.name]),select,"absei:modern-manufacturing");p.append(controls,result);
 function select(id){controls.replaceChildren();let list=I.survey.filter(x=>x.sector_id===id),m=chooser(controls,"Survey measure",list.map(x=>[x.measure_id,x.metric]),update);update(m.value)}
 function update(measure){let x=I.survey.find(r=>r.sector_id===s.value&&r.measure_id===measure);result.replaceChildren(el("h3",x.metric+" · "+x.sector),el("p",x.survey+" · "+x.population+" · "+x.unit,"muted"));links(result,[x.source]);result.append(el("p",x.missing_count+" missing values; missing is not zero.","caution"));table(result,["Year","Published value ("+x.unit+")"],x.observations.map(r=>[r.year,r.value]));for(let note of x.limits)result.append(el("p",note,"muted"));}
 select(s.value)
}
const O=D.opportunity_intelligence;
function refLinks(parent,refs){for(let r of refs){let url=r.url||r.source;if(!url)continue;try{let u=new URL(url);if(u.protocol!=="https:")continue;let a=el("a",r.title||r.metric||r.roles?.join(", ")||r.role||"Stored original source","source");a.href=u.href;a.target="_blank";a.rel="noopener noreferrer";parent.append(a,el("small",u.hostname+" · source-specific review pending"))}catch{}}}
function opportunityView(p){
 heading(p,"Opportunity research","Selected snapshot leads only. Irish absence, investment intent and site suitability are not established.");
 metrics(p,[["Selected leads",O.leads.length],["Presence unverified",O.inventory.presence_counts.unknown],["Announced Irish project",O.inventory.presence_counts.announced_irish_project],["Qualified first entries",O.inventory.confirmed_first_entry_count]]);
 let result=el("div"),filter=chooser(p,"Opportunity track",[["all","All research leads"],["presence_verification_required","Presence verification required"],["expansion_context_only","Existing project / expansion context"]],populate),choices=el("div");p.append(choices,result);
 function populate(track){choices.replaceChildren();let rows=O.leads.filter(x=>track==="all"||x.track===track);let s=chooser(choices,"Research lead",rows.map(x=>[x.lead.name,x.lead.name+" · "+x.lead.sector]),update);update(s.value)}
 function update(name){let x=O.leads.find(x=>x.lead.name===name),r=x.lead;result.replaceChildren(el("h3",r.name+" · "+r.sector),el("p","Stored review date "+r.checked+" · "+r.status,"muted"),el("p",r.presence,"caution"));
 for(let [label,value] of [["Recorded signal",r.signal],["Recorded footprint review",r.review_result],["Research hypothesis (not a recommendation)",r.hypothesis],["Recorded constraints",r.risk]]){result.append(el("h3",label),el("p",value))}
 result.append(el("h3","Recorded source references"));refLinks(result,x.references);result.append(el("h3","Verification gates"));table(result,["Required check","Status"],x.gates.map(g=>[g.check,g.status]));result.append(el("h3","Registry verification resources (not evidence of company presence)"));refLinks(result,x.registry_resources);
 }populate(filter.value)
}
function scenarioView(p){
 heading(p,"Scenario sensitivity lab","Compare all three stored paths at a common horizon. Separate assumed level shocks to project counts and real client capital expenditure; no probabilities or calibrated forecast.");
 let controls=el("div",undefined,"filters"),result=el("div"),h=chooser(controls,"Sensitivity horizon",[[3,"3 years"],[5,"5 years"],[10,"10 years"]],update,5),pr=chooser(controls,"Project-count shock",[[-25,"−25%"],[0,"0%"],[25,"+25%"]],update,0),ca=chooser(controls,"Capex shock",[[-25,"−25%"],[0,"0%"],[25,"+25%"]],update,0);p.append(controls,result);
 function update(){let x=O.pathways.find(r=>r.horizon===Number(h.value)&&r.project_shock_pct===Number(pr.value)&&r.capex_shock_pct===Number(ca.value));result.replaceChildren(el("p",x.scope,"muted"),el("p",x.method,"caution"));
 table(result,["Scenario","Projects","Project change","Capex (2024 €bn)","Capex change (€bn)"],x.paths.map(r=>[r.scenario,r.projects,r.project_delta,r.capex_eur_bn.toFixed(2),r.capex_delta_eur_bn.toFixed(2)]));
 for(let [label,key,base] of [["Projects","projects","baseline_projects"],["Client capex · 2024 €bn","capex_eur_bn","baseline_capex_eur_bn"]]){result.append(el("h3",label+" · scenario totals"));let max=Math.max(1,...x.paths.map(r=>r[key]));for(let r of x.paths){let row=el("div",undefined,"bar-row"),bar=el("div",undefined,"bar"),fill=el("i");fill.style.width=100*r[key]/max+"%";bar.append(fill);row.append(el("span",r.scenario),bar,el("span",key==="projects"?r[key]:r[key].toFixed(2)));result.append(row)}}
 for(let r of x.paths){let details=el("details");details.append(el("summary",r.scenario+" annual pathway and assumptions"));fields(details,r.assumptions);table(details,["Year","Projects","Capex (2024 €bn)"],r.annual.map(y=>[y.year,y.projects,y.capex_eur_bn.toFixed(2)]));result.append(details)}
 result.append(el("h3","Historical context and official targets (not calibrated inputs)"));refLinks(result,[...x.historical_anchors,x.official_targets]);}
 update();
 p.append(el("h2","Retrospective holdout evaluation"),el("p","2015–2019 initial training; rolling 2020–2024 validation selects a model. The 2025 value is held out from selection. Stored vintages are retrospective, not point-in-time operational inputs.","caution"));
 for(let b of O.holdouts){let n=el("article",undefined,"entry");n.append(el("h3",b.series_id.replaceAll("_"," ")),el("p","Selected model: "+b.selected_model.replaceAll("_"," ")+" · "+b.unit));table(n,["Model","Validation MAE","Validation RMSE"],b.candidates.map(c=>[c.model.replaceAll("_"," "),c.mae.toFixed(2),c.rmse.toFixed(2)]));metrics(n,[["2025 actual",b.holdout.actual],["Held-out estimate",b.holdout.predicted.toFixed(2)],["Signed error",b.holdout.error.toFixed(2)]]);n.append(el("p",b.historical_vintage_note,"muted"));let refs=[];for(let r of b.observations){if(r.evidence)refs.push(...r.evidence.sources);else refs.push({url:r.source,title:"Historical observation "+r.year})}refLinks(n,[...new Map(refs.map(r=>[r.url,r])).values()]);p.append(n)}
}
const T=D.targeting;
const mandateLabel=m=>m==="first_entry_research"?"First-entry verification":"Expansion research";
function targetingView(p){
 heading(p,"Investor targeting & due diligence","Filter selected leads by an explicit research mandate. Alphabetical queue, not a ranking. No investment recommendation or outreach.");
 let filters=el("div",undefined,"filters"),result=el("div"),m=chooser(filters,"Research mandate",T.inventory.mandates.map(x=>[x,mandateLabel(x)]),update),s=chooser(filters,"Research sector",[["all","All recorded sectors"],...T.inventory.sectors.map(x=>[x,x])],update);p.append(filters,result);
 function update(){let q=T.queues.find(x=>x.mandate===m.value&&x.sector===s.value);
 result.replaceChildren();metrics(result,[["Included for research",q.included_count],["Excluded",q.excluded_count],["Qualified investors",q.qualified_count]]);
 result.append(el("p","Unknown Irish presence is not absence. An announced project does not establish operational presence.","caution"));
 table(result,["Lead","Research decision","Next research task"],q.rows.map(r=>[r.name+" · "+r.sector,(r.included?"Included: ":"Excluded: ")+r.reason,r.next_research_action||"Not eligible for this selection"]));
 let rows=q.rows.filter(r=>r.included),detail=el("div");if(!rows.length){result.append(el("p","No eligible research leads in this selection."));return}
 let pick=chooser(result,"Due-diligence lead",rows.map(r=>[r.name,r.name]),show);result.append(detail);show(pick.value);
 function show(name){let a=T.plans.find(x=>x.name===name&&x.mandate===m.value);detail.replaceChildren(el("h3",a.name+" · evidence action plan"),el("p",a.decision_reason,"caution"),el("p",a.signal),el("p",a.constraints,"muted"));table(detail,["Step / action","Required evidence","Workflow state"],a.actions.map(r=>[r.step+". "+r.action,r.evidence_required,r.workflow_state==="next_research_task"?"Next research task":"Blocked by prior review"]));detail.append(el("h3","Recorded source references"));refLinks(detail,a.references);detail.append(el("h3","Registry verification resources (not evidence of presence)"));refLinks(detail,a.registry_resources)}
 }update()
}
function betaView(p){
 let b=D.beta;heading(p,"Controlled private-beta readiness","Developer rehearsal and independent-review handoff, bound to this exact snapshot and runtime.");
 metrics(p,[["Recorded approvals",b.recorded_approvals+" / "+b.total_gates],["Participant access","Withheld"],["Production ready","No"]]);
 p.append(el("p","All review decisions are pending in this offline candidate. Successful technical tests alone cannot authorize participant access.","caution"));
 table(p,["Required human review","Recorded decision"],b.gates.map(g=>[g.label,g.recorded_decision]));
 p.append(el("p",b.limitation,"muted"),el("h3","Local operator rehearsal"),el("p","In the installed private runtime: python -m ai_workflow.beta_control drill --acknowledge-local-drill. This runs fixed cases, halts on failure and returns redacted outcomes only. This offline file does not run MCP or collect participant data."),el("h3","Independent review template"));
 let t=el("textarea");t.readOnly=true;t.setAttribute("aria-label","Beta review template JSON");t.style.width="100%";t.rows=8;t.value=JSON.stringify(D.beta_template,null,2);p.append(t,el("p","Validate a completed local review document with python -m ai_workflow.beta_control validate-review <path>. Validation never enables participant access.","muted"));
}
const M=D.monitoring;
const monitorLabel=k=>({all:"All categories",lead_review:"Company & opportunity",delivery_evidence:"Delivery evidence",source_review:"Source review",policy_evidence:"Policy context"})[k]||k;
function monitoringView(p){
 heading(p,"Evidence monitoring & review queue","Selected frozen evidence · explicit review cut-off "+M.as_of+". No live polling, external alerts or investment-risk assessment.");
 metrics(p,M.categories.map(k=>[monitorLabel(k),M.rows.filter(r=>r.category===k).length]));
 p.append(el("p",M.same_as_previous_snapshot?"Snapshot identical to the v0.38 verified baseline. No new evidence or real-world change established.":"Previous snapshot differs; run the explicit local baseline comparison before interpreting changes.","caution"));
 p.append(el("p","Research thresholds: lead review age ≥ "+M.thresholds.lead_review_days+" days; source publication age ≥ "+M.thresholds.publication_age_review_days+" days. These are review prompts, not validated staleness thresholds.","muted"));
 let controls=el("div"),result=el("div"),c=chooser(p,"Monitoring category",[["all","All categories"],...M.categories.map(k=>[k,monitorLabel(k)])],populate,"lead_review");p.append(controls,result);
 function populate(k){controls.replaceChildren();let rows=M.rows.filter(r=>k==="all"||r.category===k);if(!rows.length){result.replaceChildren(el("p","No matching review signals in the selected snapshot."));return}let q=chooser(controls,"Review signal",rows.map(r=>[r.id,r.label+" · "+r.reason.replaceAll("_"," ")]),show);show(q.value)}
 function show(id){let a=M.rows.find(r=>r.id===id);result.replaceChildren(el("h3",a.label),el("p",a.reason.replaceAll("_"," "),"caution"),el("h3","Next research action"),el("p",a.next_research_action));fields(result,a.details);result.append(el("h3","Stored original source references"));refLinks(result,a.references);result.append(el("p","Alert ID "+a.id+" · release and date bound","meta"))}populate(c.value);
}
function operationsView(p){
 let o=D.operations,d=D.operations_demo;heading(p,"Private beta operations","Local operator control candidate. No real participant accounts, live monitoring or incident data.");
 metrics(p,[["Reconciled records",o.records_reconciled],["Blocking integrity issues",o.blocking_integrity_issues],["Approvals",o.recorded_approvals+" / "+o.review_gates],["Participant access","Withheld"]]);
 p.append(el("p","Live operating health is not assessed. The role model is a local rehearsal policy, not authenticated access control.","caution"),el("h3","Rehearsal permissions · deny by default"));
 table(p,["Simulated role","Permitted local rehearsal actions"],Object.entries(o.role_matrix).map(([k,v])=>[k,v.join(", ")]));
 p.append(el("h3","Incident and feedback rehearsal"),el("p","Precomputed developer demonstration; a critical evidence-integrity issue causes a stop, then passes through triage, mitigation, simulated verification and closure. A usability issue remains open. This does not resolve any real incident.","muted"));
 metrics(p,[["Initial critical state",d.stop_checkpoint.rehearsal_state.replaceAll("_"," ")],["Final critical issues",d.final_checkpoint.open_critical_rehearsal_issues]]);
 table(p,["Sequence","Category","Action / simulated role"],d.journal.events.map(e=>[e.sequence,e.category.replaceAll("_"," "),e.action+" · "+e.role]));
 p.append(el("h3","Operator handoff"),el("p","Run python -m ai_workflow.beta_operations demo --acknowledge-local-drill in the installed local runtime. Structured journal templates and transitions are available through the CLI; never put real participant data in them.","muted"));
}
function precisionView(p){
 let b=D.precision;heading(p,"Retrieval precision evaluation","Same frozen snapshot, same developer-labelled queries, legacy versus scope-aware hybrid retrieval. Not an independent or blinded benchmark.");
 const pct=x=>(100*x).toFixed(1)+"%";
 table(p,["Test set / method","MRR@5","Label recall@5","Label precision@5","Negative abstention"],b.rows.map(r=>[(r.group==="original"?"Original":"Scope challenge")+" · "+(r.mode==="legacy_fusion"?"Legacy":"Scoped"),r.mrr_at_5.toFixed(3),pct(r.macro_recall_at_5),pct(r.macro_label_precision_at_5),pct(r.negative_abstention_rate)]));
 p.append(el("p",b.limitation,"caution"),el("h3","Inspect benchmark query"));
 let old=b.rows.filter(r=>r.mode==="legacy_fusion").flatMap(r=>r.cases),now=b.rows.filter(r=>r.mode==="scope_fusion").flatMap(r=>r.cases),result=el("div"),pick=chooser(p,"Developer query",now.map((r,i)=>[i,r.label+" · "+r.query]),show);p.append(result);
 function show(i){let a=old[Number(i)],c=now[Number(i)];result.replaceChildren(el("h3",c.query),el("p","Collection: "+(c.collection||"all")+" · "+(c.positive?"Positive label":"Unsupported query"),"muted"));table(result,["Selected relevance labels","Legacy top 5","Scoped top 5"],[[c.expected.join(" · ")||"No matching evidence expected",a.retrieved.join(" · ")||"Abstained",c.retrieved.join(" · ")||"Abstained"]]);result.append(el("p","These IDs identify retrieval candidates, not an accepted answer.","muted"))}
 show(pick.value);
}
function intelligenceCoverageView(p){
 let c=D.intel_coverage,s=D.source_portfolio,f=D.conflicts;
 heading(p,"Evidence coverage intelligence","Selected inventory, not national completeness or source quality assurance.");
 metrics(p,[["Companies with financial records",c.summary.companies_with_financials+" / "+c.summary.selected_companies],["Irish financial coverage",c.summary.companies_with_irish_financials+" / "+c.summary.selected_companies],["Recorded actual spend",c.summary.project_fields.actual_spend.reported+" / "+c.summary.selected_projects_or_funding],["Survey missing cells",c.summary.survey_missing_cells+" / "+c.summary.survey_cells]]);
 let result=el("div"),pick=chooser(p,"Coverage dimension",[["companies","Company evidence"],["counties","County evidence"],["sectors","Sector survey evidence"],["portfolio","Source portfolio"],["conflicts","Unresolved conflicts"]],show);p.append(result);
 function show(k){result.replaceChildren();
 if(k==="companies")table(result,["Company","Project/funding rows","Financial rows (Irish)","Distinct source URLs","Next research action"],c.companies.map(r=>[r.name,r.project_or_funding_records,r.financial_records+" ("+r.irish_financial_records+")",r.distinct_source_urls,r.next_research_action]));
 else if(k==="counties")table(result,["County","Mapped projects","Housing authorities","Selected water rows"],c.counties.map(r=>[r.name,r.mapped_project_records,r.housing_authorities,r.selected_water_rows]));
 else if(k==="sectors")table(result,["Survey / sector","Measure series","Stored cells","Missing cells"],c.sectors.map(r=>[r.survey+" · "+r.name,r.measure_series,r.stored_cells,r.missing_cells]));
 else if(k==="portfolio"){metrics(result,[["Canonical source aliases",s.canonical_source_aliases],["Distinct URLs",s.distinct_canonical_urls],["New sources acquired",s.new_sources_ingested]]);table(result,["Publisher label","Distinct URLs","Share of canonical URLs"],s.publisher_groups.map(r=>[r.publisher,r.distinct_urls,(r.share_of_canonical_urls*100).toFixed(1)+"%"]));result.append(el("p",s.limitation,"caution"),el("h3","Source diversification review proposals"));for(let a of s.proposals){let n=el("article",undefined,"entry");n.append(el("h3",a.source_family),el("p",a.required_evidence));refLinks(n,a.references);result.append(n)}}
 else{result.append(el("p",f.limitation,"caution"));for(let a of f.groups){let n=el("article",undefined,"entry");n.append(el("h3",a.metric+" · "+a.period),el("p","Unresolved review required · "+a.unit));table(n,["Evidence ID","Reported value","Domain / caveat"],a.records.map(r=>[r.evidence_id,r.value,r.domain+" · "+r.caveat]));refLinks(n,a.records.flatMap(r=>r.sources));n.append(el("p",a.next_research_action,"muted"));result.append(n)}}
 }show(pick.value)
}
function decisionReviewView(p){
 let d=D.decision_review;heading(p,"Operator decision-support review","Nine exact evidence tasks for reviewing practical usefulness; independent operator judgements remain pending.");
 metrics(p,[["Review tasks",d.tasks.length],["Recorded usable",0],["Participant access","Withheld"]]);
 table(p,["Decision task","Required interpretation","Review status"],d.tasks.map(r=>[r.task,r.criterion,r.decision]));
 p.append(el("p","The actual local MCP developer evaluation is run with python -m ai_workflow.decision_evaluation evaluate. This offline file does not run the evaluation or authenticate reviews.","caution"),el("h3","Operator review template"));
 let t=el("textarea");t.readOnly=true;t.setAttribute("aria-label","Decision review template JSON");t.style.width="100%";t.rows=8;t.value=JSON.stringify(d,null,2);p.append(t);
}
function acquisitionView(p){
 let d=D.acquisition,a=D.acquisition_plan,f=D.fdi_reconciliation,L=a.live_acquisition,S=L.summary;
 heading(p,"Evidence acquisition","Original source evidence, with distinct filing references, issuer facts and delivery candidates. None promoted to canonical RAG.");
 metrics(p,[["Earlier statistical candidates",d.candidate_total],["New financial facts",S.financial_candidate_rows],["CRO filing references",S.filing_rows],["Canonical promoted",d.canonical_promoted]]);
 table(p,["Coverage (selected companies/projects)","Canonical", "Including unapproved candidates"],[["Companies with financial facts",S.baseline_financial_companies+" / "+S.selected_companies,S.candidate_financial_companies+" / "+S.selected_companies],["Irish financial facts",S.baseline_irish_financial_companies+" / "+S.selected_companies,S.candidate_irish_financial_companies+" / "+S.selected_companies],["Exact matched job reports",S.baseline_exact_jobs_projects+" / "+S.selected_projects,S.candidate_exact_jobs_projects+" / "+S.selected_projects],["Exact actual spend",S.canonical_actual_spend_projects+" / "+S.selected_projects,"Unchanged"]]);
 let result=el("div"),pick=chooser(p,"Acquisition view",[["livefinancial","New financial evidence"],["livedelivery","New delivery evidence"],["registry","CRO registry matches"],["filings","CRO filing references"],["corporate","Remaining accounts / shortlist"],["regional","Regional context"],["innovation","R&D evidence"],["energy","Energy comparison"],["fdi","FDI source values"],["reconcile","FDI reconciliation"],["sources","Acquisition sources"]],show);p.append(result);
 function show(k){
  result.replaceChildren();
  const ref=(n,url,title,publisher="Original publisher")=>links(n,[{url,title,publisher,rights_status:"Independent review pending"}]);
  if(k==="livefinancial"||k==="livedelivery"){
   let chosen=L.facts.filter(r=>k==="livedelivery"?r.category==="delivery":r.category!=="delivery");
   result.append(el("p",k==="livefinancial"?"Ireland CbCR is not audited legal-entity accounts or consolidated global revenue. Native currency and fiscal dates retained.":"Directly linked project candidates only; exact, approximate, site stock and ambiguous wording remain distinct.","caution"));
   for(let id of new Set(chosen.map(r=>r.company_id))){let group=chosen.filter(r=>r.company_id===id),n=el("article",undefined,"entry");n.append(el("h3",id.replaceAll("-"," ")));table(n,["Metric and scope","Period end","Value / unit","Status"],group.map(r=>[r.metric+" · "+r.geography,r.period_end||"Not stated",r.value.toLocaleString()+" "+r.unit,r.status.replaceAll("_"," ")]));for(let r of new Map(group.map(r=>[r.source_url,r])).values()){n.append(el("p",r.definition,"caution"));ref(n,r.source_url,r.source_locator);if(r.corroborating_source)ref(n,r.corroborating_source,"Related source (not necessarily independent)")}result.append(n)}
   for(let x of L.exceptions){result.append(el("p",x.company+": "+x.reason,"caution"));ref(result,x.source_url,"Source for unresolved exception")}return;
  }
  if(k==="registry"||k==="filings"){
    result.append(el("p",L.cro.attribution,"muted"),el("p",L.cro.limitation,"caution"));ref(result,L.cro.license_url,"Licence CC BY 4.0","CRO");
    if(k==="registry"){table(result,["Registered entity","CRO number","Register status","Selected profile"],L.cro.registry.map(r=>[r.company_name,r.company_num,r.company_status.trim(),r.client_id]));for(let r of L.cro.registry.filter(r=>r.issuer_reference)){let n=el("div",undefined,"entry");n.append(el("strong",r.company_name),el("p",r.issuer_context));ref(n,r.issuer_reference,"Issuer / public source context");result.append(n)}ref(result,L.cro.register_resource,"Registry resource","CRO")}
    else{table(result,["Registered entity","CRO / submission","Accounts to","PDF reference"],L.cro.filings.map(r=>[r.company_name,r.company_num+" / "+r.submission_num,r.submissions_accounts_to_date.slice(0,10),r.file_name]));ref(result,L.cro.source_resource,"2024 filing metadata resource","CRO")}
    for(let q of L.cro.query_batches.filter(q=>q.id.startsWith(k==="registry"?"registry":"filing")))ref(result,q.url,q.id+" · original query","CRO");return;
  }
  if(k==="reconcile"){for(let g of f.groups){let n=el("article",undefined,"entry");n.append(el("h3",g.metric),el("p",g.explanation),el("p","Operator resolution pending; no preferred record.","caution"));table(n,["Vintage","Value (€bn)"],g.published_values.map(r=>[r.source.published,r.value]));links(n,g.published_values.map(r=>r.source));result.append(n)}return}
  if(k==="sources"){for(let r of a.source_catalog){let n=el("article",undefined,"entry");n.append(el("h3",r.title),el("p",r.scope),el("p",r.access));links(n,[{url:r.url,title:r.title,publisher:"Original publisher",rights_status:r.license},{url:r.license_url,title:"Reuse terms",publisher:"Licence"}]);if(r.resource_url)links(n,[{url:r.resource_url,title:"Resource metadata",publisher:"Source"}]);result.append(n)}return}
  if(k==="corporate"){result.append(el("p","Actual account documents remain unacquired. No purchase initiated. These are selected acquisition gaps, not absent companies.","caution"));metrics(result,[["Original missing-company registry leads",S.registry_missing_company_coverage+" / "+S.missing_company_denominator],["Filing metadata coverage",S.filing_missing_company_coverage+" / "+S.missing_company_denominator],["Estimated shortlist only","€"+L.estimated_shortlist_cost_eur.toFixed(2)]]);table(result,["Company","Entity / CRO","Submission","Accounts to"],L.purchase_shortlist.map(r=>[r.company,r.legal_entity+" / "+r.cro_number,r.submission_num,r.accounts_to]));ref(result,L.fee_source,"CRO document fee information","CRO");result.append(el("p","Remaining registry discovery: "+L.remaining_registry_gap.join(", ")),el("p","No 2024 filing reference yet: "+L.remaining_2024_filing_gap.join(", ")));let t=el("textarea");t.readOnly=true;t.setAttribute("aria-label","CRO extract template JSON");t.style.width="100%";t.rows=6;t.value=JSON.stringify(D.cro_template,null,2);result.append(el("h3","Local normalized extract template"),t);return}
  let records=d.rows.filter(r=>r.category===k);
  table(result,["Geography","Metric","Period","Value / unit","Status"],records.map(r=>[r.geography,r.metric,r.period,r.value+" "+r.unit,r.observation_status]));
  for(let caveat of new Set(records.map(r=>r.caveat)))result.append(el("p",caveat,"caution"));
  for(let r of new Map(records.map(r=>[r.source.url,r])).values()){links(result,[r.source,{url:r.source.rights_url,title:"Publisher reuse policy",publisher:r.source.publisher}]);result.append(el("p",r.source.attribution+" · "+r.source.locator,"muted"))}
 }show(pick.value)
}
function independentView(p){
 let d=D.independent_holdout;heading(p,"Independent holdout protocol","Independent labels have not been supplied. A two-phase commitment separates reviewer labels from the question-only prediction run.");
 metrics(p,[["Minimum questions",d.minimum_total],["Independent cases scored",d.independent_cases_scored],["Candidate review items",D.candidate_review.candidate_inventory],["Recorded candidate decisions",D.candidate_review.decisions_recorded],["Participant access","Withheld"]]);
 p.append(el("p","Private handoff ready on this release: use python -m ai_workflow.reviewer_handoff export /private/new-review-directory. Reviewer supplies real labels and source decisions; no developer-generated independent results.","caution"));
 let list=el("ol");for(let x of d.instructions)list.append(el("li",x));p.append(list,el("h3","Proposed acceptance criteria"));
 table(p,["Criterion","Threshold"],Object.entries(d.criteria).map(([k,v])=>[k.replaceAll("_"," "),Math.round(100*v)+"%"]));
 p.append(el("p","No score is an approval. Reviewers supply their own questions and labels; preserve the commitment before the prediction run. This file does not run or authenticate a review.","caution"));
 let t=el("textarea");t.readOnly=true;t.setAttribute("aria-label","Independent holdout template JSON");t.style.width="100%";t.rows=8;t.value=JSON.stringify(D.holdout_template,null,2);p.append(el("h3","Reviewer template"),t);
}
let packetSelections=[];
function packetView(p){
 heading(p,"Unified research packet","Assemble up to six explicitly selected, independent sections. Co-selection is not a relationship or recommendation. This offline file previews stored data only; the local MCP runtime can verify the exact plan separately.");
 let types=[["indicator","National indicator"],["profile","Entity profile"],["corporate","Corporate finance"],["delivery","Delivery cohort"],["regional","Regional context"],["sector","Sector survey series"],["opportunity","Opportunity dossier"],["target_queue","Investor research queue"],["due_diligence","Due-diligence action plan"],["monitor_queue","Evidence review queue"],["monitor_item","Evidence review signal"],["coverage_review","Coverage intelligence"],["source_portfolio","Source portfolio"],["conflict_queue","Conflict review queue"],["retrieval_explanation","Scoped retrieval example"],["acquisition_plan","Acquisition plan"],["acquired_candidates","Source-checked candidates"],["fdi_reconciliation","FDI reconciliation"],["pathways","Scenario comparison"],["holdout","Historical holdout"]];
 let controls=el("div"),result=el("div"),choice,kind=chooser(p,"Research section type",types,repopulate),add=el("button","Add research section","primary");p.append(controls,add,result);
 function options(k){switch(k){
 case "indicator":return D.indicators.map(r=>[r.data.id,r.title+" · "+r.data.period,{identifier:r.data.id,period:r.data.period},[r]]);
 case "profile":return D.entities.map(r=>[r.node.id,r.node.label+" · "+r.node.kind,{identifier:r.node.id},r.profile]);
 case "corporate":return I.corporate.map(r=>[r.company_id,r.company,{company_id:r.company_id},r]);
 case "delivery":return I.delivery.map(r=>[r.project_id,r.company+" · "+r.project_id,{project_id:r.project_id},r]);
 case "regional":return I.regional.map(r=>[r.geography_type+":"+r.name,r.name+" · "+r.geography_type,{geography_type:r.geography_type,name:r.name},r]);
 case "sector":return I.survey.map(r=>[r.sector_id+":"+r.measure_id,r.survey+" · "+r.sector+" · "+r.metric,{sector_id:r.sector_id,measure_id:r.measure_id},r]);
 case "opportunity":return O.leads.map(r=>[r.lead.name,r.lead.name,{name:r.lead.name},r]);
 case "target_queue":return T.queues.map(r=>[r.mandate+":"+r.sector,mandateLabel(r.mandate)+" · "+r.sector,{mandate:r.mandate,sector:r.sector},r]);
 case "due_diligence":return T.plans.map(r=>[r.mandate+":"+r.name,r.name+" · "+mandateLabel(r.mandate)+(r.research_queue_eligible?"":" (excluded)"),{name:r.name,mandate:r.mandate},r]);
 case "monitor_queue":return M.queues.map(r=>[r.category,monitorLabel(r.category),{as_of:r.as_of,category:r.category},r]);
 case "monitor_item":return M.rows.map(r=>[r.id,r.label+" · "+r.reason.replaceAll("_"," "),{as_of:M.as_of,alert_id:r.id},r]);
 case "coverage_review":return [["coverage","Selected evidence coverage",{},D.intel_coverage]];
 case "source_portfolio":return [["sources","Canonical source portfolio",{},D.source_portfolio]];
 case "conflict_queue":return [["conflicts","Unresolved potential scope or vintage conflicts",{},D.conflicts]];
 case "acquisition_plan":return [["acquisition","Public-source acquisition plan",{},D.acquisition_plan]];
 case "acquired_candidates":return [["all","All source-checked evidence candidates",{category:"all",geography:"all"},D.acquisition]];
 case "fdi_reconciliation":return [["fdi","Source-checked FDI vintage review",{},D.fdi_reconciliation]];
 case "retrieval_explanation":return [["example",D.retrieval_example.query,{query:D.retrieval_example.query,collection:D.retrieval_example.collection},D.retrieval_example]];
 case "pathways":return O.pathways.map(r=>[[r.horizon,r.project_shock_pct,r.capex_shock_pct].join(":"),r.horizon+" years · project "+r.project_shock_pct+"% · capex "+r.capex_shock_pct+"%",{horizon:r.horizon,project_shock_pct:r.project_shock_pct,capex_shock_pct:r.capex_shock_pct},r]);
 case "holdout":return O.holdouts.map(r=>[r.series_id,r.series_id.replaceAll("_"," "),{series_id:r.series_id},r]);}}
 function repopulate(k){controls.replaceChildren();choice=chooser(controls,"Exact research selection",options(k).map(x=>[x[0],x[1]]),()=>{});}
 function sourceList(obj){let urls=new Map();function visit(x){if(!x||typeof x!=="object")return;if(typeof x.url==="string"&&x.url.startsWith("https:"))urls.set(x.url,x);if(typeof x.source==="string"&&x.source.startsWith("https:"))urls.set(x.source,{url:x.source,title:x.metric||"Stored source reference"});for(let v of Object.values(x))visit(v)}visit(obj);return [...urls.values()]}
 add.onclick=()=>{let x=options(kind.value).find(r=>r[0]===choice.value),request={route:kind.value,args:x[2]};if(packetSelections.length>=6||packetSelections.some(s=>JSON.stringify(s.request)===JSON.stringify(request)))return;packetSelections.push({request,label:x[1],data:x[3]});draw()};
 function draw(){result.replaceChildren(el("h3","Selected sections ("+packetSelections.length+" / 6)"));add.disabled=packetSelections.length>=6;if(!packetSelections.length){result.append(el("p","Select a section and add it to your packet.","muted"));return}
 for(let [i,s] of packetSelections.entries()){let n=el("article",undefined,"entry"),remove=el("button","Remove "+s.label);remove.onclick=()=>{packetSelections.splice(i,1);draw()};n.append(el("h3",s.label),el("small",s.request.route+" · frozen evidence preview"),remove);refLinks(n,sourceList(s.data));let details=el("details"),pre=el("pre",JSON.stringify(s.data,null,2));pre.style.whiteSpace="pre-wrap";pre.style.overflowWrap="anywhere";details.append(el("summary","Complete section record"),pre);n.append(details);result.append(n)}
 let clear=el("button","Clear packet");clear.onclick=()=>{packetSelections=[];draw()};let print=el("button","Print packet");print.onclick=()=>window.print();result.append(clear,print,el("h3","Explicit MCP request JSON"),el("p","Copy the JSON as the single argument to python -m ai_workflow.unified_research in the verified local runtime. This offline preview has not executed MCP.","muted"));let req=el("textarea");req.readOnly=true;req.setAttribute("aria-label","MCP request JSON");req.style.width="100%";req.rows=8;req.value=JSON.stringify(packetSelections.map(x=>x.request),null,2);result.append(req,el("p","Snapshot "+D.snapshot_sha256+" · Runtime "+D.runtime_sha256,"meta"));
 }repopulate(kind.value);draw();
}
function outlook(p){heading(p,"National outlook","Illustrative planning scenarios and historical model benchmarks. Not predictions about specific companies, sectors or investment returns.");let controls=el("div",undefined,"filters"),a=el("select"),h=el("select");a.setAttribute("aria-label","Scenario");h.setAttribute("aria-label","Horizon");for(let x of ["downside","base","upside"]){let o=el("option",x);o.value=x;a.append(o)}a.value="base";for(let x of [3,5,10]){let o=el("option",x+" years");o.value=x;h.append(o)}h.value="5";controls.append(a,h);let result=el("div");p.append(controls,result);let update=()=>{let envelope=D.scenarios.find(s=>s.data.scenario===a.value&&s.data.annual.length===Number(h.value)),d=envelope.data;result.replaceChildren(el("p",envelope.caveat,"caution"));metrics(result,[["Illustrative projects",d.projects],["Client capex · 2024 €bn",d.capex_eur_bn.toFixed(1)]]);let max=Math.max(...d.annual.map(y=>y.capex_eur_bn));for(let y of d.annual){let row=el("div",undefined,"bar-row"),bar=el("div",undefined,"bar"),fill=el("i");fill.style.width=100*y.capex_eur_bn/max+"%";bar.append(fill);row.append(el("span",y.year),bar,el("span",y.capex_eur_bn.toFixed(2)+" €bn"));result.append(row)}result.append(el("h3","Scenario assumptions"));fields(result,d.assumptions);result.append(el("h3","Historical anchors and official targets"));for(let r of [...d.historical_anchors,d.official_targets]){let n=el("div",undefined,"entry");fields(n,r);if(r.source)links(n,[{url:r.source,publisher:"Original source",title:r.label||"Reference",source_id:"stored scenario anchor",rights_status:"Review pending"}]);result.append(n)}};a.onchange=h.onchange=update;update();p.append(el("h2","Historical model evaluation"));for(let b of D.benchmarks){let d=b.data,n=el("article",undefined,"entry");n.append(el("h3",d.series_id.replaceAll("_"," ")),el("p",b.caveat));let e=d.evaluation;n.append(el("p",e.notes||""));for(let r of e.results||[]){n.append(el("p",r.name+" · MAE "+Number(r.mae).toFixed(2)+(r.holdout?" · 2025 holdout error "+Number(r.holdout.error).toFixed(2):"")))}let details=el("details");details.append(el("summary","Source-linked observations and evaluation"),el("pre",JSON.stringify(d,null,2)));details.lastChild.style.whiteSpace="pre-wrap";details.lastChild.style.overflowWrap="anywhere";n.append(details);p.append(n)}}
function render(){for(let b of document.querySelectorAll("[data-tab]"))b.setAttribute("aria-pressed",String(b.dataset.tab===tab));let p=$("content");p.replaceChildren();if(tab==="coverage"){coverage(p);return}if(tab==="compare"){compare(p);return}if(tab==="quality"){quality(p);return}if(tab==="outlook"){outlook(p);return}if(tab==="opportunity"){opportunityView(p);return}if(tab==="targeting"){targetingView(p);return}if(tab==="monitor"){monitoringView(p);return}if(tab==="operations"){operationsView(p);return}if(tab==="precision"){precisionView(p);return}if(tab==="intelcoverage"){intelligenceCoverageView(p);return}if(tab==="decisionreview"){decisionReviewView(p);return}if(tab==="acquisition"){acquisitionView(p);return}if(tab==="independent"){independentView(p);return}if(tab==="beta"){betaView(p);return}if(tab==="pathways"){scenarioView(p);return}if(tab==="packet"){packetView(p);return}if(tab==="corporate"){corporateView(p);return}if(tab==="delivery"){deliveryView(p);return}if(tab==="regional"){regionalView(p);return}if(tab==="sector"){sectorView(p);return}if(!selected){heading(p,"Select an entity","Search or filter the evidence inventory, then choose an exact entity to inspect its profile, relationships and evidence brief.");return}let e=E.get(selected),d=e.profile;heading(p,e.node.label,kinds[e.node.kind]+" · "+selected);if(d.truncated)p.append(el("p","View limited to the first 20 records and relationships; totals below reflect the selected evidence inventory.","caution"));if(tab==="profile"||tab==="brief"){metrics(p,[["Selected records",d.record_total],["Direct relationships",d.relationship_total],["Shown records",d.records.length]]);if(tab==="brief"){p.append(el("p","Contextual evidence packet — original records and sources, not generated claims. Print to PDF using your browser; the evidence is not approved for publication.","caution"));let b=el("button","Print evidence brief","primary");b.id="print";b.onclick=()=>window.print();p.append(b);p.append(el("h3","Source register"));links(p,e.brief.sources)}for(let r of d.records)record(p,r);if(!d.records.length)p.append(el("p","No matching selected records. This does not establish that no investments exist."));return}heading(p,"One-hop relationship graph",e.graph.edges.length+" of "+e.graph.total_edges+" direct edges. No transitive inference.");let graph=el("div",undefined,"graph"),hub=el("div",e.node.label,"hub"),branches=el("div",undefined,"branches");let nodes=new Map(e.graph.nodes.map(n=>[n.id,n]));for(let x of e.graph.edges){let id=x.subject===selected?x.object:x.subject,n=nodes.get(id),branch=el("div",undefined,"branch");branch.append(el("small",(x.subject===selected?"→ ":"← ")+x.predicate.replaceAll("_"," ")));let target=el(E.has(id)?"button":"span",n.label);if(E.has(id))target.onclick=()=>select(id);branch.append(target);branches.append(branch)}graph.append(hub,branches);p.append(graph);for(let x of e.graph.edges){let n=el("article",undefined,"entry");n.append(el("h3",nodes.get(x.subject).label+" → "+x.predicate.replaceAll("_"," ")+" → "+nodes.get(x.object).label),el("small",x.id));fields(n,x.evidence);links(n,x.sources);p.append(n)}}
$("snapshot").textContent="Snapshot "+D.snapshot_date+" · "+D.record_count+" canonical technical-candidate records · public baseline "+D.public_release;
$("identity").textContent="Snapshot SHA-256: "+D.snapshot_sha256+" | Runtime SHA-256: "+D.runtime_sha256;
$("query").oninput=drawList;$("kind").onchange=drawList;for(let b of document.querySelectorAll("[data-tab]"))b.onclick=()=>{tab=b.dataset.tab;render()};drawList();render();
</script></body></html>"""


def render(engine):
    encoded = json.dumps(dataset(engine), ensure_ascii=True, allow_nan=False).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return PAGE.replace("__DATA__", encoded, 1)


def generate(output):
    output = Path(output).expanduser().absolute()
    parent = output.parent.resolve(strict=True)
    if ROOT.resolve() in (parent, *parent.parents):
        raise ValueError("Output must be outside the repository or installed runtime")
    if parent.stat().st_mode & 0o077:
        raise ValueError("Output directory must be private (0700)")
    engine = EvidenceEngine()
    try:
        page = render(engine)
    finally:
        engine.close()
    with os.fdopen(os.open(parent / output.name, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o600), "w", encoding="utf-8") as f:
        f.write(page)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    print(generate(parser.parse_args().output))


if __name__ == "__main__":
    main()
