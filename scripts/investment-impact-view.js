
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
 const H=D.historicalImpact;
 for(const [i,m] of H.economy.measures.entries()){
   const key=m.id==="gni_star"?"growth":"national_"+m.id;
   factors[key]=series(m.label+" · national context",m.unit,m.scope+" · 2026 CSO publication, "+m.table+"; no causal attribution.",H.economy.rows.map(r=>({year:r[0],value:r[i+1],source:H.sources.economy.url,status:"Observed"})));
 }
 for(const [i,label] of ["Single","Scheme","Apartment","Total"].entries()){
   const key=i===3?"development":"national_housing_"+i;
   factors[key]=series("Housing · "+label+" completions","dwellings",H.housing.scope+" · Q3 2026 vintage; annual full years only.",H.housing.annual.map(r=>({year:r[0],value:r[i+1],source:H.sources.housing.url,status:"Observed"})));
 }
 const fiscal=D.accountability.fiscal;
 for(const [i,name,unit] of [[1,"Top ten companies · net corporation tax receipts","€m"],[2,"Top ten companies · share of net corporation tax","%"],[3,"Top ten corporate groups · net corporation tax receipts","€m"],[4,"Top ten corporate groups · share of net corporation tax","%"]]){
   factors["fiscal_"+i]=series(name,unit,fiscal.scope,fiscal.concentration.map(r=>({year:r[0],value:r[i],source:D.accountability.sources[fiscal.source].url,status:"Observed"})));
 }
 // Survey measures retain their published grain, units and vintage.
 for(const t of D.enterpriseEvidence.tables){
   const source=D.enterpriseEvidence.sources[t.source],scope=D.enterpriseEvidence.scope+" · "+t.table+" · "+source.vintage+" vintage; "+(t.unit==="€m"?"nominal EUR million; ":"")+(t.id==="irish_services"?"pre-2014 estimated; ":"")+"not causal impact.";
   for(const [i,r] of t.rows.entries()){
     factors["survey_"+t.id+"_"+i]=series(t.label+" · "+r.sector,t.unit,scope,t.years.flatMap((year,j)=>r.values[j]===null?[]:[{year,value:r.values[j],source:source.csv,status:t.id==="irish_services"&&year<2014?"Estimated":"Observed"}]));
   }
 }
 return {investment,factors};
}
function impactCompare(investment,factor,start,end,mode){
 const S=impactSeries(),A=S.investment[investment],B=S.factors[factor];
 if(!A||!B||!Number.isInteger(start)||!Number.isInteger(end)||start<2000||end>2025||start>end||!["index","raw","dual"].includes(mode))throw Error("Choose a valid year range and comparison.");
 const rows=Array.from({length:end-start+1},(_,i)=>{const year=start+i;return {year,a:A.rows.find(r=>r.year===year)||null,b:B.rows.find(r=>r.year===year)||null}});
 const paired=rows.filter(r=>r.a&&r.b),base=paired.find(r=>r.a.value>0&&r.b.value>0);
 const indexable=Boolean(base)&&rows.every(r=>(!r.a||r.a.value>=0)&&(!r.b||r.b.value>=0));
 const actualMode=mode==="index"&&!indexable?"raw":mode;
 return {A,B,rows,paired:paired.length,base:actualMode==="index"?base.year:null,mode:actualMode,fallback:mode!==actualMode,investment,factor,start,end,points:rows.map(r=>({year:r.year,a:r.a?(actualMode==="index"?100*r.a.value/base.a.value:r.a.value):null,b:r.b?(actualMode==="index"?100*r.b.value/base.b.value:r.b.value):null}))};
}
function impactView(){
 const S=impactSeries(),opts=(obj,selected)=>Object.entries(obj).map(([k,s])=>'<option value="'+k+'" '+(k===selected?"selected":"")+'>'+esc(s.label)+'</option>').join("");
 return '<article class="card section impact-card"><div class="eyebrow">Annual investment &amp; national outcomes</div><h2>Investment impact explorer</h2><p class="muted">Compare annual investment and economic outcomes. Use the indexed trend for relative growth or separate actual-value axes for original units.</p><div class="filter-grid"><label>Investment measure<select id="impact-invest">'+opts(S.investment,"projects")+'</select></label><label>Outcome filter<select id="impact-factor">'+opts(S.factors,"employment")+'</select></label><label>Comparison mode<select id="impact-mode"><option value="index">Indexed comparison · common year = 100</option><option value="raw">Actual values · aligned charts</option><option value="dual">Actual values · dual-axis overlay</option></select></label><label>From year<input id="impact-start" type="number" min="2000" max="2025" step="1" value="2015"></label><label>To year<input id="impact-end" type="number" min="2000" max="2025" step="1" value="2025"></label><label>Chart type<select id="impact-type"><option value="auto">Auto · recommended lines</option><option value="line">Line with observations</option><option value="bar">Annual bars (split in actual mode)</option></select></label></div><div id="impact-result" aria-live="polite"></div><div class="actions"><button id="impact-reset">Reset comparison</button><button id="impact-export">Export annual comparison CSV</button></div><p class="note">Historical association is not causal impact or a return on investment. Missing observations are never interpolated.</p></article>'+enterpriseEvidenceView();
}
// Zero-based (or signed) domains, with clean 1/2/2.5/5/10 ticks and 10% headroom.
// Indexed chart must always include the 100 reference, even if a selection is sparse.
function impactScale(values,indexed=false){
 const v=values.filter(x=>x!==null&&Number.isFinite(x));if(indexed)v.push(100);
 const min=Math.min(0,...v),max=Math.max(0,...v);
 let low=min<0?min*1.1:0,high=max>0?max*1.1:0;
 if(high===low)high=1;
 const rough=(high-low)/5,mag=Math.pow(10,Math.floor(Math.log10(rough))),step=([1,2,2.5,5,10].find(n=>n*mag>=rough)||10)*mag;
 low=Math.floor(low/step+1e-10)*step;high=Math.ceil(high/step-1e-10)*step;
 if(high<=low)high=low+step;
 const ticks=Array.from({length:Math.round((high-low)/step)+1},(_,i)=>Number((low+i*step).toPrecision(12)));
 return {low,high,step,ticks};
}
function impactSegments(points,key){
 const runs=[];let run=[];for(const p of points){if(p[key]===null){if(run.length)runs.push(run);run=[]}else run.push(p)}if(run.length)runs.push(run);return runs;
}
function impactChart(R,chartType="auto"){
 const type=chartType==="bar"?"bar":"line",dual=R.mode==="dual"&&type==="line",indexed=R.mode==="index";
 const W=Math.max(720,R.rows.length*47+155),H=315,L=86,T=38,B=69,right=W-86;
 const colors={a:"#007b55",b:"#426eaa"},series={a:R.A,b:R.B},x=i=>L+(right-L)*(i+.5)/R.points.length;
 const unit=k=>indexed?"Index":series[k].unit;
 const tooltip=(r,k)=>{const raw=R.rows.find(v=>v.year===r.year)[k];return r.year+" · "+series[k].label+": "+f(raw.value)+" "+series[k].unit+(indexed?" · Index "+f(r[k]):"")+" · "+raw.status+" · Source: "+raw.source};
 function draw(keys,overlay=false){
  const values=keys.flatMap(k=>R.points.map(p=>p[k])),common=impactScale(values,indexed);
  const scales=Object.fromEntries(keys.map(k=>[k,overlay?impactScale(R.points.map(p=>p[k])):common]));
  const y=(v,s)=>T+(s.high-v)/(s.high-s.low)*(H-T-B);
  const a=keys[0],primary=scales[a],step=(right-L)/R.points.length,bw=Math.min(25,(step-8)/keys.length);
  const tickLabel=v=>Math.abs(v)>=1000000?f(v/1000000)+"m":Math.abs(v)>=1000?f(v/1000)+"k":f(v);
  const axis=(s,side,k,grid)=>s.ticks.map(v=>'<g>'+ (grid?'<line class="plot-grid" x1="'+L+'" x2="'+right+'" y1="'+y(v,s)+'" y2="'+y(v,s)+'" stroke="#dce5df"/>':"")+'<text x="'+(side==="left"?L-10:right+10)+'" y="'+(y(v,s)+4)+'" text-anchor="'+(side==="left"?"end":"start")+'" fill="'+(overlay?colors[k]:"#536c62")+'" font-size="11">'+tickLabel(v)+'</text></g>').join("");
  const ref=indexed?'<line class="impact-baseline" x1="'+L+'" x2="'+right+'" y1="'+y(100,primary)+'" y2="'+y(100,primary)+'" stroke="#74847a" stroke-dasharray="6 4" stroke-width="1.5"/><text x="'+(right-5)+'" y="'+(y(100,primary)-7)+'" text-anchor="end" fill="#536c62" font-size="11">Baseline 100</text>':"";
  const labels=R.points.map((r,i)=>'<text x="'+x(i)+'" y="'+(H-40)+'" text-anchor="middle" fill="#536c62" font-size="11">'+r.year+'</text>').join("");
  const marks=keys.map((k,j)=>{
   const s=scales[k],c=colors[k];
   if(type==="bar")return R.points.map((r,i)=>r[k]===null?"":'<rect class="impact-bar" x="'+(x(i)-bw*keys.length/2+j*bw)+'" y="'+Math.min(y(r[k],s),y(0,s))+'" width="'+Math.max(1,bw-2)+'" height="'+Math.max(r[k]===0?1:0,Math.abs(y(r[k],s)-y(0,s)))+'" fill="'+c+'" rx="2"><title>'+esc(tooltip(r,k))+'</title></rect>').join("");
   const paths=impactSegments(R.points,k).filter(run=>run.length>1).map(run=>'<polyline class="impact-line" data-series="'+k+'" points="'+run.map(p=>x(p.year-R.start)+","+y(p[k],s)).join(" ")+'" fill="none" stroke="'+c+'" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" vector-effect="non-scaling-stroke"/>').join("");
   const points=R.points.map((r,i)=>r[k]===null?"":'<circle class="impact-point" cx="'+x(i)+'" cy="'+y(r[k],s)+'" r="4.3" fill="#fff" stroke="'+c+'" stroke-width="2"><title>'+esc(tooltip(r,k))+'</title></circle>').join("");
   return paths+points;
  }).join("");
  const heading=indexed?"Index · "+R.base+" = 100":overlay?"Left axis · Investment ("+R.A.unit+")":series[a].label+" ("+unit(a)+")";
  const other=overlay?plotAxisTitle("Right axis · Outcome · "+R.B.unit,right,17,"y-right","end",colors.b):"";
  const zeros=overlay?keys.map(k=>'<line x1="'+L+'" x2="'+right+'" y1="'+y(0,scales[k])+'" y2="'+y(0,scales[k])+'" stroke="'+colors[k]+'" stroke-opacity=".5" stroke-dasharray="3 4"/>').join(""):'<line x1="'+L+'" x2="'+right+'" y1="'+y(0,primary)+'" y2="'+y(0,primary)+'" stroke="#74847a"/>';
  return '<div class="impact-chart-scroll"><svg viewBox="0 0 '+W+' '+H+'" style="min-width:'+Math.max(680,R.rows.length*43+140)+'px" role="img" aria-label="'+esc(heading+(overlay?" and "+R.B.label+" on independent right axis":""))+'">'+plotAxisTitle(heading,L,17,"y","start",overlay?colors.a:"#36594b")+other+axis(primary,"left",a,true)+(overlay?axis(scales.b,"right","b",false):"")+zeros+ref+marks+labels+plotAxisTitle("Year",(L+right)/2,H-12,"x")+'</svg></div>';
 }
 const graph=indexed||dual?draw(["a","b"],dual):draw(["a"])+draw(["b"]);
 const aCount=R.rows.filter(r=>r.a).length,bCount=R.rows.filter(r=>r.b).length;
 const matched=R.rows.filter(r=>r.a&&r.b),first=matched[0],last=matched.at(-1),n=R.rows.length;
 const growth=k=>first&&last&&first.year!==last.year&&first[k].value>0&&last[k].value>=0&&matched.every(r=>r[k].value>=0)?(last[k].value/first[k].value-1)*100:null;
 const signed=v=>(v>=0?"+":"")+f(v)+"%";
 const changes=first&&last&&first.year!==last.year?'<div class="impact-change"><strong>Matched-period change · '+first.year+'–'+last.year+'</strong><span>Investment: '+(growth("a")===null?"Not comparable":signed(growth("a")))+' · Outcome: '+(growth("b")===null?"Not comparable":signed(growth("b")))+'</span><span class="note">Relative change in each original measure, not a causal relationship. Percentage-rate changes here are relative percentages, not percentage points.</span></div>':"";
 const display=(r,s)=>r?f(r.value)+" "+esc(s.unit):"Not reported";
 const coverage=(aCount<n||bCount<n)?'<p class="coverage-note">Incomplete annual coverage: investment '+aCount+'/'+n+' years; outcome '+bCount+'/'+n+' years. '+(R.paired<2?"Fewer than two shared years; do not infer a comparative trend. ":"")+'Gaps are not zero and lines stop at missing years.</p>':"";
 return '<div class="impact-summary"><div><span class="note">Investment observations</span><strong>'+aCount+'</strong></div><div><span class="note">Outcome observations</span><strong>'+bCount+'</strong></div><div><span class="note">Matched annual observations</span><strong>'+R.paired+'</strong></div></div><div class="alloc-legend"><span><i class="alloc-key alloc-focused"></i>'+esc(R.A.label)+'</span><span><i class="alloc-key" style="background:#426eaa"></i>'+esc(R.B.label)+'</span></div><p class="note">'+esc(R.A.scope)+' '+esc(R.B.scope)+'</p>'+coverage+(R.fallback?'<p class="coverage-note">Index comparison unavailable: signed values or no common positive baseline. Showing actual values on separate scales.</p>':"")+(R.mode==="dual"&&!dual?'<p class="coverage-note">Bar selection uses separate scales rather than a dual-axis overlay. Choose Line or Auto for the overlay.</p>':"")+(dual?'<p class="coverage-note">Dual-axis overlay: green investment uses the left axis; blue outcome uses the right axis. Independent scales can exaggerate apparent relationships. Crossovers and slopes across axes are not directly comparable.</p>':"")+graph+changes+'<p class="note">Hover '+(type==="line"?"markers":"bars")+' for raw values, status and source. '+(indexed?"First common positive year = "+R.base+"; each series is divided by its own baseline. Dashed line = 100.":"Actual values retain original units and signed values. "+(dual?"Axes have independent ranges.":"Aligned panels use separate scales."))+' Full observations and source links are below.</p><details class="alloc-details"><summary>Annual observations and sources</summary>'+table(["Year",esc(R.A.label),esc(R.B.label),"Investment source","Outcome source"],R.rows.map(r=>[r.year,display(r.a,R.A),display(r.b,R.B),r.a?external(r.a.source,r.a.status):"—",r.b?external(r.b.source,r.b.status):"—"]))+'</details>';
}
function initImpact(){
 let result=null;const ids=["impact-invest","impact-factor","impact-mode","impact-start","impact-end","impact-type"];
 const render=()=>{try{result=impactCompare(el("impact-invest").value||"projects",el("impact-factor").value||"employment",el("impact-start").valueAsNumber,el("impact-end").valueAsNumber,el("impact-mode").value||"index");el("impact-result").innerHTML=impactChart(result,el("impact-type").value||"auto");el("impact-export").disabled=false}catch(e){result=null;el("impact-result").innerHTML='<p class="coverage-note">'+esc(e.message)+'</p>';el("impact-export").disabled=true}};
 ids.forEach(id=>{el(id).onchange=render;el(id).oninput=render});
 el("impact-reset").onclick=()=>{[["impact-invest","projects"],["impact-factor","employment"],["impact-mode","index"],["impact-start","2015"],["impact-end","2025"],["impact-type","auto"]].forEach(([id,v])=>el(id).value=v);render()};
 el("impact-export").onclick=()=>{if(result)download("ire-investment-impact.csv",csv(["year","investment_measure","investment_value","investment_unit","investment_status","investment_source","outcome_measure","outcome_value","outcome_unit","outcome_status","outcome_source","investment_index","outcome_index","index_base_year"],result.rows.map((r,i)=>[r.year,result.A.label,r.a?.value??null,result.A.unit,r.a?.status??"",r.a?.source??"",result.B.label,r.b?.value??null,result.B.unit,r.b?.status??"",r.b?.source??"",result.mode==="index"?result.points[i].a:null,result.mode==="index"?result.points[i].b:null,result.base])))};render();
}
