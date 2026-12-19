/* Comparison workspace: compare records without aggregating unlike evidence. */
function comparisonView(){
 return '<article class="card section" id="comparison-workbench"><h2>Compare investment evidence</h2><p class="note">Select two records. Project amounts and hiring plans may differ in currency, period and basis; no ranking, currency conversion or causal return is inferred.</p><div class="filter-grid"><label>Compare<select id="cmp-type" value="project"><option value="project">Investment / financing</option><option value="client">Companies</option><option value="survey">Official survey sectors</option></select></label><label>First record<select id="cmp-a"></select></label><label>Second record<select id="cmp-b"></select></label></div><div id="cmp-survey-controls" hidden class="filter-grid"><label>Shared survey measure<select id="cmp-measure"></select></label></div><div id="cmp-result" aria-live="polite"></div><div class="actions"><button id="cmp-export" type="button">Export comparison JSON</button></div></article>';
}
function initComparison(){
 const P=D.profileIntelligence,company=Object.fromEntries(P.clients.map(c=>[c.id,c.name]));
 const name=(r,t)=>t==="project"?company[r.client]+" · "+r.location+" · "+r.period:t==="survey"?r.survey+" · "+r.name:r.name;
 const list=t=>t==="client"?P.clients:t==="survey"?P.surveySectors:P.projects;
 const currentType=()=>el("cmp-type").value||"project";
 const source=id=>{const s=P.sources[id];return s?external(s.url,s.publisher+" · "+s.date):"Not disclosed"};
 const number=v=>Number.isFinite(v)?f(v):"Not disclosed";
 let latest=null;
 const option=(id,label)=>'<option value="'+esc(id)+'">'+esc(label)+'</option>';
 function recordOptions(){
  const t=currentType(),items=list(t);
  for(const key of ["cmp-a","cmp-b"])el(key).innerHTML=items.map(r=>option(r.id,name(r,t))).join("");
  el("cmp-a").value=items[0].id;el("cmp-b").value=items[1].id;render(true);
 }
 function render(resetMeasure=false){
  const t=currentType(),items=list(t),a=items.find(r=>r.id===el("cmp-a").value),b=items.find(r=>r.id===el("cmp-b").value);
  latest=null;el("cmp-survey-controls").hidden=t!=="survey";el("cmp-export").disabled=true;
  if(!a||!b||a.id===b.id){el("cmp-result").innerHTML='<p class="coverage-note">Choose two distinct records to compare.</p>';return}
  let content="",shared=null;
  const labels=[name(a,t),name(b,t)],heads=["Evidence field",...labels];
  if(t==="project"){
   const val=r=>r.amount===null?"Not disclosed":number(r.amount)+" "+r.currency+"m · "+r.amount_basis;
   const jobs=r=>r.planned_jobs===null?"Not disclosed":number(r.planned_jobs)+" · "+r.job_basis;
   const actual=r=>r.actual_jobs===null?(r.approx_jobs?r.approx_jobs+" (approximate)":"Not disclosed"):number(r.actual_jobs);
   content=table(heads,[["Record kind",esc(a.kind),esc(b.kind)],["Reported stage",esc(a.stage),esc(b.stage)],["Sector",esc(a.sector),esc(b.sector)],["Reported amount",esc(val(a)),esc(val(b))],["Planned jobs",esc(jobs(a)),esc(jobs(b))],["Reported filled roles",esc(actual(a)),esc(actual(b))],["Actual expenditure","Not disclosed","Not disclosed"],["Public support","Not disclosed","Not disclosed"],["Source",source(a.source),source(b.source)],["Latest evidence",source(a.latest_source),source(b.latest_source)],["Caveat",esc(a.note),esc(b.note)]])+'<p class="coverage-note">No amount difference or ranking is calculated: announcement, financing, opening value and realised expenditure are distinct. Hiring plans are not net employment.</p>';
  }else if(t==="client"){
   content=table(heads,[["Selected Irish project / financing records",a.projects.length,b.projects.length],["Issuer financial observations",a.financials.length,b.financials.length],["Filing-listed Irish entities",a.listedEntities.length,b.listedEntities.length]])+'<p class="note">Coverage counts are not business performance.</p>';
   for(const geo of ["Ireland","Europe","Global","International (ex-US)"]){
    const ar=a.financials.filter(r=>r.geography===geo),br=b.financials.filter(r=>r.geography===geo);
    const keys=[...new Set([...ar,...br].map(r=>[r.metric,r.year,r.unit].join("|")))].sort();
    const cell=(rows,key)=>{const r=rows.find(x=>[x.metric,x.year,x.unit].join("|")===key);return r?esc(number(r.value)+" "+r.unit+" · "+r.period)+'<br><span class="note">'+esc(r.note)+'</span><br>'+source(r.source):"Not reported"};
    content+='<h3>'+geo+' · issuer-reported evidence</h3>'+(keys.length?table(["Measure · reporting year · unit",...labels],keys.map(k=>[esc(k.split("|").join(" · ")),cell(ar,k),cell(br,k)])):'<p class="note">No verified financial observations in either selected profile.</p>');
   }
   content+='<p class="coverage-note">Issuer financial years and geographic definitions can differ. No cross-company margin, growth, ranking or valuation inferred.</p>';
  }else{
   const common=a.survey===b.survey?a.measures.filter(x=>b.measures.some(y=>y.id===x.id&&y.unit===x.unit&&y.label===x.label)):[];
   const select=el("cmp-measure"),old=select.value;select.innerHTML=common.map(x=>option(x.id,x.label+" · "+x.unit)).join("");
   select.value=common.some(x=>x.id===old)&&!resetMeasure?old:common[0]?.id||"";
   if(!common.length){content='<p class="coverage-note">No shared comparable measure at the same survey grain. Select two sectors from the same survey (AES or ABSEI).</p>'+table(heads,[["Survey",esc(a.survey),esc(b.survey)],["Source",source(a.source),source(b.source)]]);}
   else{
    const x=common.find(m=>m.id===select.value)||common[0],y=b.measures.find(m=>m.id===x.id);
    const years=[...new Set([...x.years,...y.years])].sort((a,b)=>a-b);
    const values=m=>years.map(year=>{const i=m.years.indexOf(year);return i<0?null:m.values[i]??null});
    const va=values(x),vb=values(y);const paired=years.filter((_,i)=>Number.isFinite(va[i])&&Number.isFinite(vb[i]));
    shared={survey:a.survey,measure:x.id,label:x.label,unit:x.unit,years,first:va,second:vb,matched_years:paired};
    content='<p class="note">'+esc(a.survey+" · "+x.label+" · "+x.unit)+' · '+paired.length+' shared reported years. Published sector grain, not company outcomes.</p>'+chartLines(years,[{name:a.name,values:va,color:chartColors.observed},{name:b.name,values:vb,color:chartColors.comparison,dash:"6 3"}],x.unit)+'<p class="note">Missing/suppressed observations remain gaps. Monetary series current-price; no inference of causal investment impact. Sectors may overlap with aggregate categories and are not summed. '+source(a.source)+' · '+source(b.source)+'</p>';
   }
  }
  latest={release:D.version,snapshot:D.snapshot,type:t,first:a,second:b,shared_measure:shared,sources:P.sources,limitations:"Descriptive comparison only; no ranking, causal attribution, or unlike-unit aggregation."};
  el("cmp-result").innerHTML=content;el("cmp-export").disabled=false;
 }
 el("cmp-type").onchange=recordOptions;el("cmp-a").onchange=()=>render(true);el("cmp-b").onchange=()=>render(true);el("cmp-measure").onchange=()=>render(false);
 el("cmp-export").onclick=()=>{if(latest)download("ire-profile-comparison.json",JSON.stringify(latest,null,2),"application/json")};recordOptions();
}
/* Regional evidence: existing region membership in the local-authority snapshot, no inferred project locations. */
function regionalExplorerView(){
 const order=["Border","","Dublin","West","Midlands","Mid-East","Mid-West","South-East","South-West"];
 return '<article class="card section" id="regional-evidence"><h2>Regional evidence explorer</h2><p class="note">Schematic regional tiles, not geographic boundaries. Switch evidence layers or select a region to inspect its local authorities.</p><div class="filter-grid"><label>Evidence layer<select id="reg-layer" value="employment"><option value="employment">IDA client employment change · 2025 (%)</option><option value="housing">Dwelling completions · 2026 Q3 (count)</option></select></label><label>Region<select id="reg-select">'+D.region.map(r=>'<option>'+esc(r[0])+'</option>').join("")+'</select></label></div><div class="region-workspace"><div><div class="region-tiles" id="reg-tiles">'+order.map(n=>n?'<button class="region-tile" data-region="'+esc(n)+'" aria-pressed="false">'+esc(n)+'</button>':'<span class="region-tile blank" aria-hidden="true"></span>').join("")+'</div><div id="reg-legend" class="note"></div></div><div class="region-inspector"><div id="reg-heading" class="region-heading" role="heading" aria-level="3"></div><div id="region-detail" aria-live="polite"></div><div id="reg-table"></div></div></div><div class="actions"><button id="reg-export">Export regional evidence CSV</button><button id="reg-national">Open local-authority housing view</button></div><p class="coverage-note">Employment change refers only to IDA clients. Housing completions are all recorded new dwellings, not investment-related construction. These distinct periods and populations are not causally linked.</p></article>';
}
function initRegionalExplorer(){
 const state={region:D.region[0][0],layer:"employment"};
 const total=region=>D.authorities.filter(r=>r.region===region).reduce((s,r)=>s+r.total,0);
 const max=Math.max(...D.region.map(r=>total(r[0])));
 const signed=n=>(n>0?"+":"")+f(n)+"%";
 function render(){
  state.layer=el("reg-layer").value||"employment";state.region=el("reg-select").value||state.region;
  const growth=D.region.find(r=>r[0]===state.region)[1],rows=D.authorities.filter(r=>r.region===state.region).sort((a,b)=>b.total-a.total);
  const sum=rows.reduce((s,r)=>s+r.total,0);
  document.querySelectorAll("[data-region]").forEach(b=>{const region=b.dataset.region,n=D.region.find(r=>r[0]===region)[1],housing=total(region),employment=state.layer==="employment";b.setAttribute("aria-pressed",String(region===state.region));b.className="region-tile "+(employment?(n>=0?"growth":"decline"):"housing");b.innerHTML=esc(region)+"<small>"+(employment?signed(n):f(housing))+"</small>"+(employment?"":'<span class="regional-meter" aria-hidden="true"><i style="width:'+100*housing/max+'%"></i></span>');});
  el("reg-heading").textContent=state.region;
  el("reg-legend").textContent=state.layer==="employment"?"Green = growth; red = decline. Annual change in IDA client employment.":"Blue bars show absolute completions against the largest regional count; no per-capita ranking.";
  el("region-detail").innerHTML='<p class="note">'+esc(state.region)+' · selected evidence</p><div class="profile-facts"><div class="profile-fact"><small>IDA client employment change · 2025</small><strong>'+signed(growth)+'</strong><span class="note">'+src("A")+'</span></div><div class="profile-fact"><small>New dwelling completions · 2026 Q3</small><strong>'+f(sum)+'</strong><span class="note">'+src(rows[0].source)+'</span></div></div>';
  el("reg-table").innerHTML='<h4>Local authorities · 2026 Q3</h4>'+table(["Authority","Single","Scheme","Apartment","Total"],rows.map(r=>[esc(r.authority),f(r.single),f(r.scheme),f(r.apartment),f(r.total)]))+'<p class="note">Source: '+src(rows[0].source)+'. Regional totals sum published authority counts; no missing housing counts imputed.</p>';
 }
 el("reg-select").value=state.region;
 el("reg-layer").onchange=render;el("reg-select").onchange=render;
 document.querySelectorAll("[data-region]").forEach(b=>b.onclick=()=>{el("reg-select").value=b.dataset.region;render()});
 el("reg-export").onclick=()=>{const r=D.region.find(r=>r[0]===state.region),rows=D.authorities.filter(a=>a.region===state.region);download("ire-regional-evidence.csv",csv(["Geography","Measure","Period","Value","Unit","Source"],[[state.region,"IDA client employment change","2025",r[1],"%",D.sources.A[3]],...rows.map(a=>[a.authority,"New dwelling completions",a.period,a.total,"dwellings",D.sources[a.source][3]])]))};
 el("reg-national").onclick=()=>{show("National development");el("la-region").value=state.region;el("la-region").onchange()};render();
}
