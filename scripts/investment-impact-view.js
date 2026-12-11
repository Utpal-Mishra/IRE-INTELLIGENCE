
function impactSeries(){
 const O=D.outlookEvidence;
 const obs=(r)=>({year:Number(r[3]),value:r[4],source:D.sources[r[7]][3],status:r[6]});
 const byIds=ids=>ids.map(id=>D.metrics.find(r=>r[0]===id)).filter(Boolean).map(obs);
 const years=(prefix,a,b)=>Array.from({length:b-a+1},(_,i)=>prefix+(a+i));
 const series=(label,unit,scope,rows)=>({label,unit,scope,rows});
 const investment={
 projects:series("IDA investment projects secured","projects","Annual project counts, not euro investment.",O.projects.map(r=>({...r,status:"Observed"}))),
 capex:series("IDA client capital expenditure","€bn","Nominal annual client capex; not new FDI. Only four years available.",O.capex.map(r=>({...r,status:"Observed"}))),
 fdi:series("Net inward FDI transactions","€bn","Signed CSO directional flows, original annual-release vintage 2017–2024; not physical capital.",byIds(years("fdiflow",2017,2024)))
 };
 const factors={
 employment:series("Employment · IDA client employment","people","Annual client employment stock, not jobs created.",byIds([...years("ida",17,24),"idaemp"])),
 innovation:series("Innovation · new RD&I commitments","€bn","Announced/committed RD&I; not realised expenditure.",byIds(["rdi23","rdi24","rdi"]).map(r=>({...r,status:"Commitment"}))),
 research:series("Innovation · in-house R&D expenditure","€bn","IDA client reported annual R&D expenditure.",byIds(["research23","research"])),
 growth:series("Economic growth · modified GNI*","€bn","National nominal income level, not real growth rate.",byIds(["gni15","gni24","gni"])),
 development:series("Development · housing completions","dwellings","National annual housing completions; contextual, not IDA-attributable.",byIds(years("dw",2015,2025))),
 expenditure:series("Economic contribution · Irish expenditure","€bn","IDA client annual Irish expenditure, nominal.",byIds(["spend23","spend"])),
 foreign:series("Domestic spillovers · foreign-owned agency-client expenditure","€bn","Broader agency-client scope, rounded chart component sums; not IDA-only.",O.expenditure.map(r=>({year:r.year,value:r.rounded_component_sum,source:O.expenditure_source,status:"Observed (rounded)"}))),
 exports:series("Exports · IDA client gross exports","€bn","Reported annual gross exports, nominal; not domestic value added.",byIds(["exports23","exports"])),
 sustainability:series("Sustainability · renewable energy share","%","National RES-Overall; context, not investment-attributable.",byIds(["renewables24","renewables"])),
 returns:series("Financial returns · inward FDI income rate","%","CSO income-to-position rate; not corporate ROI or national social return.",byIds(years("inroi",2014,2024)))
 };
 return {investment,factors};
}
function impactCompare(investment,factor,start,end,mode){
 const S=impactSeries(),A=S.investment[investment],B=S.factors[factor];
 if(!A||!B||!Number.isInteger(start)||!Number.isInteger(end)||start<2000||end>2025||start>end||!["index","raw"].includes(mode))throw Error("Choose a valid year range and comparison.");
 const rows=Array.from({length:end-start+1},(_,i)=>{const year=start+i;return {year,a:A.rows.find(r=>r.year===year)||null,b:B.rows.find(r=>r.year===year)||null}});
 const paired=rows.filter(r=>r.a&&r.b),base=paired.find(r=>r.a.value>0&&r.b.value>0);
 const indexable=Boolean(base)&&rows.every(r=>(!r.a||r.a.value>=0)&&(!r.b||r.b.value>=0));
 const actualMode=mode==="index"&&indexable?"index":"raw";
 return {A,B,rows,paired:paired.length,base:actualMode==="index"?base.year:null,mode:actualMode,fallback:mode!==actualMode,investment,factor,start,end,points:rows.map(r=>({year:r.year,a:r.a?(actualMode==="index"?100*r.a.value/base.a.value:r.a.value):null,b:r.b?(actualMode==="index"?100*r.b.value/base.b.value:r.b.value):null}))};
}
function impactView(){
 const S=impactSeries(),opts=(obj,selected)=>Object.entries(obj).map(([k,s])=>'<option value="'+k+'" '+(k===selected?"selected":"")+'>'+esc(s.label)+'</option>').join("");
 return '<article class="card section impact-card"><div class="eyebrow">Annual investment &amp; national outcomes</div><h2>Investment impact explorer</h2><p class="muted">Compare investment activity or capital expenditure against employment, innovation, growth and other outcomes by year. Historical evidence only.</p><div class="filter-grid"><label>Investment measure<select id="impact-invest">'+opts(S.investment,"projects")+'</select></label><label>Outcome filter<select id="impact-factor">'+opts(S.factors,"employment")+'</select></label><label>Comparison mode<select id="impact-mode"><option value="index">Indexed comparison · common year = 100</option><option value="raw">Actual values · separate scales</option></select></label><label>From year<input id="impact-start" type="number" min="2000" max="2025" step="1" value="2015"></label><label>To year<input id="impact-end" type="number" min="2000" max="2025" step="1" value="2025"></label></div><div id="impact-result" aria-live="polite"></div><div class="actions"><button id="impact-reset">Reset comparison</button><button id="impact-export">Export annual comparison CSV</button></div><p class="note">Missing observations stay missing; no interpolation, forecast or causal attribution. Same-year comparisons do not measure return on investment.</p></article>';
}
function impactChart(R){
 const W=Math.max(650,R.rows.length*55+75),H=270,L=65,T=24,B=42;
 function draw(points,keys,unit,label){
  const values=points.flatMap(r=>keys.map(k=>r[k])).filter(v=>v!==null);
  const lo=Math.min(0,...values),hi=Math.max(1,...values),span=hi-lo||1,y=v=>T+(hi-v)/span*(H-T-B);
  const step=(W-L-15)/points.length,bw=Math.min(24,(step-8)/keys.length);
  const grid=Array.from({length:5},(_,i)=>lo+span*i/4).map(v=>'<line x1="'+L+'" x2="'+(W-15)+'" y1="'+y(v)+'" y2="'+y(v)+'" stroke="#d9e2d9"/><text x="'+(L-8)+'" y="'+(y(v)+4)+'" text-anchor="end" fill="#536c62" font-size="10">'+f(v)+'</text>').join("");
  const bars=points.map((r,i)=>keys.map((k,j)=>{const v=r[k];if(v===null)return "";const x=L+i*step+(step-bw*keys.length)/2+j*bw,raw=R.rows[i][k];return '<rect x="'+x+'" y="'+Math.min(y(v),y(0))+'" width="'+Math.max(1,bw-2)+'" height="'+Math.max(v===0?1:0,Math.abs(y(v)-y(0)))+'" fill="'+(k==="a"?"#27765b":"#789bbd")+'" rx="2"><title>'+r.year+' · '+esc(k==="a"?R.A.label:R.B.label)+': '+f(raw.value)+' '+esc(k==="a"?R.A.unit:R.B.unit)+(R.mode==="index"?" · index "+f(v):"")+'</title></rect>'}).join("")+'<text x="'+(L+i*step+step/2)+'" y="'+(H-15)+'" text-anchor="middle" fill="#536c62" font-size="11">'+r.year+'</text>').join("");
  return '<div class="impact-chart-scroll"><svg viewBox="0 0 '+W+' '+H+'" style="min-width:'+Math.min(W,Math.max(650,R.rows.length*45))+'px" role="img" aria-label="'+esc(label)+'"><text x="'+L+'" y="12" font-size="11" fill="#536c62">'+esc(unit)+'</text>'+grid+'<line x1="'+L+'" x2="'+(W-15)+'" y1="'+y(0)+'" y2="'+y(0)+'" stroke="#536c62"/>'+bars+'</svg></div>';
 }
 const graph=R.mode==="index"?draw(R.points,["a","b"],"Index · "+R.base+" = 100","Indexed annual investment and outcome comparison"):'<h3>'+esc(R.A.label)+'</h3>'+draw(R.points,["a"],R.A.unit,R.A.label)+'<h3>'+esc(R.B.label)+'</h3>'+draw(R.points,["b"],R.B.unit,R.B.label);
 const display=(r,s)=>r?f(r.value)+" "+esc(s.unit):"Not reported";
 return '<div class="impact-summary"><div><span class="note">Investment observations</span><strong>'+R.rows.filter(r=>r.a).length+'</strong></div><div><span class="note">Outcome observations</span><strong>'+R.rows.filter(r=>r.b).length+'</strong></div><div><span class="note">Matched annual observations</span><strong>'+R.paired+'</strong></div></div><div class="alloc-legend"><span><i class="alloc-key alloc-focused"></i>'+esc(R.A.label)+'</span><span><i class="alloc-key alloc-diversified"></i>'+esc(R.B.label)+'</span></div><p class="note">'+esc(R.A.scope)+' '+esc(R.B.scope)+'</p>'+(R.fallback?'<p class="coverage-note">Index comparison unavailable: signed values or no common positive baseline. Showing actual values on separate scales.</p>':'')+graph+'<p class="note">No bar = no observation (see table). Hover bars for exact values. '+(R.mode==="index"?"First common positive year = "+R.base+"; each series is divided by its own baseline. Index measures relative change, not amounts or causal impact.":"Separate scales preserve units and signed values; bar heights are not comparable across panels.")+'</p><details class="alloc-details"><summary>Annual observations and sources</summary>'+table(["Year",esc(R.A.label),esc(R.B.label),"Investment source","Outcome source"],R.rows.map(r=>[r.year,display(r.a,R.A),display(r.b,R.B),r.a?external(r.a.source,r.a.status):"—",r.b?external(r.b.source,r.b.status):"—"]))+'</details>';
}
function initImpact(){
 let result=null;const ids=["impact-invest","impact-factor","impact-mode","impact-start","impact-end"];
 const render=()=>{try{result=impactCompare(el("impact-invest").value||"projects",el("impact-factor").value||"employment",el("impact-start").valueAsNumber,el("impact-end").valueAsNumber,el("impact-mode").value||"index");el("impact-result").innerHTML=impactChart(result);el("impact-export").disabled=false}catch(e){result=null;el("impact-result").innerHTML='<p class="coverage-note">'+esc(e.message)+'</p>';el("impact-export").disabled=true}};
 ids.forEach(id=>{el(id).onchange=render;el(id).oninput=render});
 el("impact-reset").onclick=()=>{[["impact-invest","projects"],["impact-factor","employment"],["impact-mode","index"],["impact-start","2015"],["impact-end","2025"]].forEach(([id,v])=>el(id).value=v);render()};
 el("impact-export").onclick=()=>{if(result)download("ire-investment-impact.csv",csv(["year","investment_measure","investment_value","investment_unit","investment_status","investment_source","outcome_measure","outcome_value","outcome_unit","outcome_status","outcome_source","investment_index","outcome_index","index_base_year"],result.rows.map((r,i)=>[r.year,result.A.label,r.a?.value??null,result.A.unit,r.a?.status??"",r.a?.source??"",result.B.label,r.b?.value??null,result.B.unit,r.b?.status??"",r.b?.source??"",result.mode==="index"?result.points[i].a:null,result.mode==="index"?result.points[i].b:null,result.base])))};render();
}
