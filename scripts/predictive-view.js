// Horizon-specific, retrospectively screened outcome benchmarks. Not investment allocation forecasts.
const PI=D.predictiveIntelligence;
const piReason={insufficient_history:"Insufficient non-overlapping holdout history",latest_observation_missing_or_negative:"Latest source observation missing or negative",holdout_error_exceeds_gate:"Holdout error failed screening",screen_passed_not_independent_validation:"Screen passed · experimental only"};
const piTables= D.enterpriseEvidence.tables;
function piOptions(rows,selected){return rows.map(([v,label])=>'<option value="'+esc(v)+'"'+(v===selected?' selected':'')+'>'+esc(label)+'</option>').join("")}
function predictiveView(){
 const counts=PI.horizons.map(h=>[h,PI.series.filter(r=>r.results.find(x=>x.horizon===h).status==="screened_benchmark").length]);
 return '<article class="card section"><h2>Predictive intelligence · enterprise outcomes</h2><p class="note">Forecast research on historical foreign-owned agency-client observations. Targets are relative to the source vintage (2024 ABSEI / 2025 AES), not necessarily future calendar years. No causal investment or policy forecast, no calibrated probability interval.</p>'+table(["Horizon from vintage","Passed screening","Withheld"],counts.map(([h,n])=>[h+" year"+(h===1?"":"s"),n,PI.series.length-n]))+'<div class="filter-grid"><label>Measure<select id="pi-measure">'+piOptions(piTables.map(t=>[t.id,t.label]),"aes_pft")+'</select></label><label>Published sector<select id="pi-sector"></select></label><label>Horizon<select id="pi-horizon">'+piOptions(PI.horizons.map(h=>[String(h),h+" year"+(h===1?"":"s")]),"1")+'</select></label></div><div id="pi-results" aria-live="polite"></div><button id="pi-export">Export selected benchmark JSON</button> <a href="api/v1/predictive.json" download>Download all benchmark records (JSON)</a><details class="section"><summary>Methods, limitations and withheld outcomes</summary><p class="note">'+esc(PI.protocol.limits)+'</p><p class="note">'+esc(PI.protocol.error_range)+'</p>'+table(["Measure","Why no fitted forecast"],PI.exclusions.map(r=>[esc(r.measure),esc(r.reason)]))+'</details></article>';
}
function initPredictive(){
 const measure=el("pi-measure"),sector=el("pi-sector"),horizon=el("pi-horizon");
 let selected=null;
 const sectors=()=>{const t=piTables.find(t=>t.id===(measure.value||"aes_pft"));sector.innerHTML=piOptions(t.rows.map((r,i)=>[String(i),r.sector]),String(t.rows.length-1));sector.value=String(t.rows.length-1);render()};
 function render(){
  const t=piTables.find(t=>t.id===(measure.value||"aes_pft"));const i=Number(sector.value||String(t.rows.length-1)),h=Number(horizon.value||1);
  const rec=PI.series.find(r=>r.id===t.id+":"+i),x=rec.results.find(a=>a.horizon===h);selected={series:rec,result:x,protocol:PI.protocol};
  const source=external(rec.source,"Official survey CSV · "+rec.vintage);
  const context='<p class="note">'+esc(rec.label)+" · "+esc(rec.sector)+' · '+esc(rec.unit)+(rec.unit==="€m"?" (nominal)":"")+' · '+rec.observations+' contiguous eligible observations · '+source+'</p>';
  const badge=x.status==="screened_benchmark"?'<h3>Screened experimental benchmark · '+x.target_year+'</h3><div class="result">'+f(x.point)+' '+esc(rec.unit)+'</div><p>Observed-error sensitivity range: '+f(x.error_range[0])+'–'+f(x.error_range[1])+' '+esc(rec.unit)+' (not a calibrated interval).</p>':'<h3>Benchmark withheld</h3><p class="coverage-note">'+esc(piReason[x.reason])+' · no forward estimate published.</p>';
  const audit=x.holdout?'<p class="note">Model selected only on '+x.folds+' rolling-origin target dates ('+x.selection_target_years.join("–")+'). Holdout origin '+x.holdout_origin+'; target '+x.holdout.year+'. No holdout data used for selection.</p>'+table(["Selected method","Holdout actual","Holdout prediction","Absolute percentage error","Screen limit"],[[esc(x.selected),f(x.holdout.actual),f(x.holdout.predicted),x.holdout.relative_error===null?"Undefined":f(x.holdout.relative_error*100)+"%",f(x.holdout.limit*100)+"%"]])+table(["Method","MAE ("+rec.unit+")","RMSE ("+rec.unit+")","Mean actual − predicted"],x.models.map(r=>[esc(r.name),f(r.mae),f(r.rmse),f(r.bias_actual_minus_predicted)])):"";
  const history=t.rows[i].values,years=t.years.slice();let graph="";
  if(x.status==="screened_benchmark"){
    const gap=Array.from({length:h},(_,j)=>years.at(-1)+j+1);
    const ys=years.concat(gap);
    graph=chartLines(ys,[{name:"Published observations",values:history.concat(gap.map(()=>null)),color:chartColors.observed},{name:"Experimental endpoint (not annual path)",values:years.map(()=>null).concat(gap.map((_,j)=>j===h-1?x.point:null)),color:chartColors.comparison}],rec.unit);
  }else graph=chartLines(years,[{name:"Published observations",values:history,color:chartColors.observed}],rec.unit);
  el("pi-results").innerHTML=context+badge+audit+graph;
 }
 measure.onchange=sectors;sector.onchange=render;horizon.onchange=render;
 el("pi-export").onclick=()=>download("ire-predictive-benchmark.json",JSON.stringify(selected,null,2),"application/json");sectors();
}
