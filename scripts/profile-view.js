function profilesView(){
 const P=D.profileIntelligence,C=P.coverage;
 return '<article id="profile-section" class="card section"><h2>Investment, client and sector profiles</h2><p class="note">Explore selected public records. This is an independent research register, not a complete list of investments or confirmed IDA clients.</p><div class="alloc-kpis">'+[[C.project_records,"Project / cohort records"],[C.financing_records,"Financing milestones"],[C.client_records,"Company profiles"],[P.surveySectors.length,"Published survey sector profiles"]].map(([n,l])=>'<div><span class="note">'+l+'</span><strong class="alloc-amount">'+n+'</strong></div>').join("")+'</div><p class="coverage-note">Only '+C.exact_job_delivery+' project has an exact matched reported job outcome; '+C.approximate_delivery+' has approximate delivery evidence. No project-level actual expenditure is established. National coverage denominator unavailable.</p><div class="filter-grid"><label>Profile type<select id="pr-type"><option value="project">Investment / financing</option><option value="client">Client / company</option><option value="theme">Investment sector (thematic)</option><option value="survey">Official survey sector</option></select></label><label>Search records<input id="pr-query" type="search" placeholder="Company, sector, location"></label><label>Profile<select id="pr-id"></select></label></div><div class="actions"><button id="pr-export">Export displayed profile JSON</button><a href="api/v1/profiles.json">Full profile register API</a></div><div id="pr-result" aria-live="polite"></div><details class="alloc-details"><summary>Coverage, attribution and corrections</summary>'+P.rules.map(r=>'<p class="note">'+esc(r)+'</p>').join("")+'<p class="note">Source records include publication date or reporting period where available; reviewed '+esc(P.reviewed)+'. Report corrections in '+external("https://github.com/Utpal-Mishra/IRE-INTELLIGENCE/issues","GitHub issues")+'. No independent methodology or rights acceptance claimed.</p></details></article>';
}
function initProfiles(){
 const P=D.profileIntelligence,byId=Object.fromEntries(P.projects.map(p=>[p.id,p])),clients=Object.fromEntries(P.clients.map(c=>[c.id,c])),themes=Object.fromEntries(P.themes.map(t=>[t.name,t]));let latest=null;
 const link=(type,id,label)=>'<button type="button" class="profile-link" data-profile-type="'+esc(type)+'" data-profile-id="'+esc(id)+'">'+esc(label)+'</button>';
 const source=id=>{const s=P.sources[id];return s?external(s.url,s.publisher+" · "+s.date)+'<span class="note"> · '+esc(s.title)+'</span>':"Not disclosed"};
 const val=(v,unit="")=>v===null||v===undefined?"Not disclosed":f(v)+(unit?" "+unit:"");
 const projectName=r=>clients[r.client].name+" · "+r.location+" · "+r.period;
 const collection=type=>type==="client"?P.clients:type==="theme"?P.themes:type==="survey"?P.surveySectors:P.projects;
 const label=(r,type)=>type==="project"?projectName(r):type==="survey"?r.survey+" · "+r.name:r.name;
 const queryText=(r,type)=>[label(r,type),r.sector,r.location,r.kind,r.note].filter(Boolean).join(" ").toLowerCase();
 const tr=(r)=>[link("project",r.id,projectName(r)),esc(r.stage),r.amount===null?"Not disclosed":val(r.amount,r.currency+"m"),r.planned_jobs===null?"Not disclosed":val(r.planned_jobs),source(r.source)];
 const projects=ids=>ids.length?table(["Project / milestone","Reported status","Reported amount","Planned jobs","Evidence"],ids.map(id=>tr(byId[id]))):'<p class="note">No selected records in this category; not evidence of no investment.</p>';
 function render(){
  const type=el("pr-type").value||"project",r=collection(type).find(x=>x.id===el("pr-id").value);latest=null;
  if(!r){el("pr-result").innerHTML='<p class="coverage-note">No matching profile in this selected register.</p>';el("pr-export").disabled=true;return}
  let html="";
  if(type==="project"){
   html='<h3>'+esc(projectName(r))+'</h3><div class="actions">'+link("client",r.client,"View company profile")+link("theme",themes[r.sector].id,"View sector profile")+'</div><p class="note">'+esc(r.kind==="financing"?"Financing milestone · not FDI or capex":"Project or recruitment cohort · Ireland")+' · '+esc(r.geography)+'</p>'+table(["Evidence field","Reported value","Source"],[
    ["Stage",esc(r.stage),source(r.latest_source)],["Reported amount",r.amount===null?"Not disclosed":val(r.amount,r.currency+"m")+" · "+esc(r.amount_basis),source(r.source)],["Planned jobs",r.planned_jobs===null?"Not disclosed":val(r.planned_jobs)+" · "+esc(r.job_basis),source(r.source)],["Target year",val(r.due_year),source(r.source)],["Reported filled roles",r.actual_jobs===null?(r.approx_jobs?esc(r.approx_jobs)+" (approximate)":"Not disclosed"):val(r.actual_jobs),source(r.latest_source)],["Matched delivery ratio",r.actual_jobs!==null&&r.planned_jobs>0?f(100*r.actual_jobs/r.planned_jobs)+"% of reported planned roles; not net employment":"Not assessed",source(r.latest_source)],["Actual expenditure","Not disclosed in reviewed evidence","—"],["Public support amount","Not disclosed in reviewed evidence","—"],["Attributable economic, innovation and regional outcomes","Not assessed; no causal estimate","—"]])+'<p class="coverage-note">'+esc(r.note)+'</p>';
   if(r.related_records.length)html+='<p class="note">Overlapping evidence: '+esc(r.related_records.join(", "))+' represented once in this register.</p>';
  }else if(type==="client"){
   html='<h3>'+esc(r.name)+'</h3><p class="note">Documented company or group name; not proof of legal ownership, an IDA client relationship, or exhaustive coverage.</p><h4>Irish project and financing history</h4>'+projects(r.projects)+'<h4>Performance by geography · issuer filings</h4>';
   for(const geo of ["Ireland","Europe","Global"]){const rows=r.financials.filter(x=>x.geography===geo);html+='<h5>'+geo+'</h5>'+(rows.length?table(["Measure","Fiscal year","Value","Scope / caveat","Source"],rows.map(x=>[esc(x.metric),x.year,val(x.value,x.unit),esc(x.note),source(x.source)])):'<p class="note">No verified comparable quantitative financial observations in this profile.</p>')}
   html+='<h4>Filing-listed Irish entities</h4>'+(r.listedEntities.length?table(["Entity","Relationship as disclosed","Period","Source"],r.listedEntities.map(x=>[esc(x.name),esc(x.relationship)+" · direct parent and site linkage unverified",esc(x.as_of),source(x.source)])):'<p class="note">No reviewed legal entity listing in this register.</p>'); 
  }else if(type==="theme"){
   html='<h3>'+esc(r.name)+'</h3><p>'+esc(r.opportunity)+'</p><p class="note">Constraints to investigate: '+esc(r.constraint)+'. Editorial theme, not a validated statistical crosswalk.</p><h4>'+r.projects.length+' selected linked records</h4>'+projects(r.projects)+'<p class="coverage-note">No theme-level investment, employment or outcome total inferred. See official survey sector profiles for historical indicators and Investment Impact Explorer for national context.</p><div class="actions"><button id="pr-impact" type="button">Investment Impact Explorer</button><button id="pr-alloc" type="button">Allocation Lab · conditional scenarios</button></div>';
  }else{
   html='<h3>'+esc(r.survey+" · "+r.name)+'</h3><p class="note">Foreign-owned agency-assisted firms, '+esc(r.survey)+' published grain. No mapping to individual investment themes or company records. '+source(r.source)+'</p>';
   for(const m of r.measures){html+='<h4>'+esc(m.label)+' · '+esc(m.unit)+'</h4>'+chartLines(m.years,[{name:m.label,values:m.values,color:chartColors.observed} ],m.unit)+'<details class="alloc-details"><summary>Historical observations · '+m.years[0]+'–'+m.years.at(-1)+'</summary>'+table(["Year","Observed "+esc(m.unit)],m.years.map((y,i)=>[y,val(m.values[i])]))+'</details>'}
   html+='<p class="coverage-note">Missing / suppressed observations are not zero. Monetary series current-price; no causal project contribution or sector capex allocation inferred.</p>';
  }
  latest={release:D.version,snapshot:D.snapshot,type,record:r,sources:P.sources,rules:P.rules,relatedProjects:type==="client"||type==="theme"?r.projects.map(id=>byId[id]):[]};el("pr-result").innerHTML=html;el("pr-export").disabled=false;
  if(type==="theme"){el("pr-impact").onclick=()=>show("Investment Impact Explorer");el("pr-alloc").onclick=()=>show("Investment Allocation Lab")}
 }
 function filter(preferred){
  const type=el("pr-type").value||"project",q=el("pr-query").value.toLowerCase(),items=collection(type).filter(r=>queryText(r,type).includes(q));const old=preferred??el("pr-id").value;
  el("pr-id").innerHTML=items.map(r=>'<option value="'+esc(r.id)+'">'+esc(label(r,type))+'</option>').join("");
  el("pr-id").value=items.some(r=>r.id===old)?old:items[0]?.id??"";render();
 }
 el("pr-type").onchange=()=>{el("pr-query").value="";filter()};el("pr-query").oninput=()=>filter();el("pr-id").onchange=render;
 el("pr-result").onclick=e=>{const b=e.target.closest("[data-profile-type]");if(b){el("pr-type").value=b.dataset.profileType;el("pr-query").value="";filter(b.dataset.profileId)}};
 el("pr-export").onclick=()=>{if(latest)download("ire-investment-profile.json",JSON.stringify(latest,null,2),"application/json")};filter();
}
