// Conditional optimisation: delivery first, then maximum weighted preference at fixed delivery.
function strategicAllocation(target,rows,weights,concentration,stressPct){
 const finite=(v,min,max)=>typeof v==="number"&&Number.isFinite(v)&&v>=min&&v<=max;
 if(!finite(target,0,1e9)||!finite(concentration,15,100)||!finite(stressPct,0,100)||!Array.isArray(rows)||!rows.length||rows.length>30||!Array.isArray(weights)||weights.length!==4||!weights.every(v=>finite(v,0,100))||!weights.some(v=>v>0)||rows.some(r=>!finite(r.capacity,0,1e9)||!Array.isArray(r.preferences)||r.preferences.length!==4||!r.preferences.every(v=>finite(v,0,100))))throw Error("Enter valid scenario inputs and at least one positive objective weight.");
 const c=concentration/100, eps=1e-8, sum=a=>a.reduce((s,v)=>s+v,0),norm=w=>w.map(v=>v/sum(w));
 function solve(cap,w){
  const n=cap.length,sorted=cap.slice().sort((a,b)=>a-b),weight=norm(w);
  // For every subset of saturated sectors, total t must satisfy t <= sum(min(cap_i,c*t)).
  // For a fixed subset size the tightest bound uses the smallest capacities.
  let feasible=target,prefix=0;
  for(let k=0;k<=n;k++){const den=1-(n-k)*c;if(den>1e-12)feasible=Math.min(feasible,prefix/den);prefix+=sorted[k]??0}
  const score=rows.map(r=>sum(r.preferences.map((v,j)=>v*weight[j])));
  const x=cap.map(()=>0),rank=cap.map((_,i)=>i).sort((a,b)=>score[b]-score[a]||cap[b]-cap[a]||a-b);let left=Math.max(0,feasible);
  for(const i of rank){x[i]=Math.min(cap[i],c*feasible,Math.max(0,left));left-=x[i]}
  return pack(x,score);
 }
 function pack(x,score){
  const delivered=sum(x);
  return {allocation:x,delivered,gap:Math.max(0,target-delivered),targetMet:target-delivered<=eps,maxSectorShare:delivered>eps?100*Math.max(...x)/delivered:null,objectives:delivered>eps?weights.map((_,j)=>sum(x.map((v,i)=>v*rows[i].preferences[j]))/delivered):null,weightedPreference:delivered>eps?sum(x.map((v,i)=>v*score[i]))/delivered:null};
 }
 const caps=rows.map(r=>r.capacity),stressed=caps.map(v=>v*(1-stressPct/100)),normal=solve(caps,weights),robust=solve(stressed,weights);
 const fixed=pack(normal.allocation.map((v,i)=>Math.min(v,stressed[i])),rows.map(r=>sum(r.preferences.map((v,j)=>v*norm(weights)[j]))));
 return {status:"conditional_only_not_policy_recommendation",measure:"Additional client capex, constant 2024 EUR billion",target,rows,weights,normalizedWeights:norm(weights),concentration,stressPct,normal,robust,fixed,objectiveAlternatives:weights.map((_,j)=>solve(caps,weights.map((_,k)=>Number(k===j)))),evidenceGate:"No measured sector capex shares, capacity limits, attributable marginal outcomes or independently calibrated risk; no recommendation or expected jobs, GDP, R&D or ROI."};
}
