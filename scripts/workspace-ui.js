/* Search only curated profile records and existing dashboard sections. */
function initWorkspaceSearch(){
 const input=el("workspace-search"),results=el("workspace-results");if(!input||!results)return;
 const P=D.profileIntelligence,company=Object.fromEntries(P.clients.map(c=>[c.id,c.name]));
 const items=[...Object.keys(views).map(view=>({view,label:view,kind:"Dashboard section",terms:view})),
 {view:"Investment Performance",anchor:"accountability-section",label:"Investment accountability",kind:"Delivery evidence",terms:"promised delivered hiring milestone projects headcount"},
 {view:"Investment Performance",anchor:"fiscal-accountability",label:"Corporation-tax concentration",kind:"Fiscal evidence",terms:"tax fiscal receipts multinational revenue"},
 {view:"Investment",anchor:"comparison-workbench",label:"Compare investment evidence",kind:"Comparison workspace",terms:"compare companies projects sectors survey"},
 {view:"Foresight",anchor:"resilience",label:"Economic resilience and dependency risk",kind:"Risk evidence",terms:"stress test trade concentration corporation tax employment imports exports"},
 {view:"Public explorer",anchor:"public-value",label:"Public value and socioeconomic outcomes",kind:"Public evidence",terms:"domestic spending ownership multinational enterprise jobs value added spillovers"},
 {view:"Regions & partners",anchor:"regional-readiness",label:"Regional investment and infrastructure readiness",kind:"Regional workspace",terms:"county income employment water electricity site feasibility"},
 {view:"Regions & partners",anchor:"regional-evidence",label:"Regional evidence explorer",kind:"Regional workspace",terms:"region housing local authority IDA"} ,
 ...P.projects.map(r=>({type:"project",id:r.id,label:company[r.client]+" · "+r.location+" · "+r.period,kind:"Investment / financing",terms:[r.sector,r.location,r.stage].join(" ")})),
 ...P.clients.map(r=>({type:"client",id:r.id,label:r.name,kind:"Company profile",terms:r.name})),
 ...P.themes.map(r=>({type:"theme",id:r.id,label:r.name,kind:"Investment sector",terms:r.name})),
 ...P.surveySectors.map(r=>({type:"survey",id:r.id,label:r.survey+" · "+r.name,kind:"Official survey sector",terms:r.name}))];
 let matches=[];
 function close(){results.hidden=true;input.setAttribute("aria-expanded","false")}
 function render(){const q=input.value.trim().toLowerCase();if(!q){close();return}matches=items.filter(r=>q.split(/\s+/).every(t=>(r.label+" "+r.kind+" "+r.terms).toLowerCase().includes(t))).sort((a,b)=>Number(b.label.toLowerCase().startsWith(q))-Number(a.label.toLowerCase().startsWith(q))).slice(0,12);results.innerHTML=matches.length?matches.map((r,i)=>'<button type="button" data-workspace-index="'+i+'"><strong>'+esc(r.label)+'</strong><small>'+esc(r.kind)+'</small></button>').join(""):'<p class="note">No matching section or curated profile.</p>';results.hidden=false;input.setAttribute("aria-expanded","true")}
 function open(r){if(!r)return;close();input.value="";if(r.view){show(r.view,!r.anchor);if(r.anchor){const section=el(r.anchor);section.setAttribute("tabindex","-1");section.focus();section.scrollIntoView({block:"start"})}return}show("Investment",false);el("pr-type").value=r.type;el("pr-type").onchange();el("pr-id").value=r.id;el("pr-id").onchange();const section=el("profile-section");section.setAttribute("tabindex","-1");section.focus();section.scrollIntoView({block:"start"})}
 input.addEventListener("input",render);input.addEventListener("focus",()=>{if(input.value)render()});input.addEventListener("keydown",e=>{if(e.key==="Escape")close();if(e.key==="Enter"&&!results.hidden&&matches.length){e.preventDefault();open(matches[0])}if(e.key==="ArrowDown"&&!results.hidden){e.preventDefault();results.querySelector("button")?.focus()}});
 results.addEventListener("click",e=>{const b=e.target.closest("[data-workspace-index]");if(b)open(matches[Number(b.dataset.workspaceIndex)])});
 results.addEventListener("keydown",e=>{if(e.key==="Escape"){close();input.focus()}});
 document.addEventListener("click",e=>{if(!e.target.closest(".workspace-search"))close()});
}
initWorkspaceSearch();
