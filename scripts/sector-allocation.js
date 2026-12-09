
function allocationModel(sectors,scenario,input){
 const {growth,horizon,returnWeight,divCap,sectorInputs}=input;
 const eps=1e-8;
 if(![3,5,10].includes(horizon)||!Number.isFinite(growth)||growth<0||growth>200||!Number.isFinite(returnWeight)||returnWeight<0||returnWeight>100||!Number.isFinite(divCap)||divCap<15||divCap>100||sectorInputs.length!==sectors.length||sectorInputs.some(s=>!Number.isFinite(s.cap)||s.cap<0||s.cap>300||!Number.isFinite(s.ret)||s.ret<0||s.ret>100))throw Error("Enter valid numeric assumptions within the stated bounds.");
 const annual=Array.from({length:horizon},(_,i)=>({year:2027+i,baseline:scenario.capex_eur_bn*(1+scenario.capex_real_growth)**i}));
 const base=annual.reduce((a,r)=>a+r.baseline,0),target=base*growth/100;
 const rows=sectors.map((s,i)=>({name:s.name,share:s.share_pct,baseline:base*s.share_pct/100,capPct:sectorInputs[i].cap,returnIndex:sectorInputs[i].ret,headroom:base*s.share_pct/100*sectorInputs[i].cap/100}));
 const max=Math.max(...rows.map(r=>r.headroom),0),alpha=returnWeight/100;
 rows.forEach(r=>{r.investmentScore=max>eps?100*r.headroom/max:0;r.score=r.headroom>eps?(1-alpha)*r.investmentScore+alpha*r.returnIndex:0});
 const sum=rows.reduce((a,r)=>a+r.score,0),eligible=rows.filter(r=>r.headroom>eps).length;
 rows.forEach(r=>r.weight=r.headroom>eps?(sum>eps?100*r.score/sum:100/eligible):0);
 const k=rows.length,rank=rows.map((_,i)=>i).sort((a,b)=>rows[b].score-rows[a].score||rows[b].headroom-rows[a].headroom||a-b);
 const totalCap=rows.reduce((a,r)=>a+r.headroom,0),zero=()=>Array(k).fill(0);
 let focused=zero(),bestCount=Infinity,bestValue=-Infinity;
 if(target>eps){
  if(totalCap+eps<target)focused=rows.map(r=>r.headroom);
  else for(let mask=1;mask<(1<<k);mask++){
   const ids=rank.filter(i=>(mask&(1<<i))&&rows[i].headroom>eps);
   if(ids.length>bestCount||ids.reduce((a,i)=>a+rows[i].headroom,0)+eps<target)continue;
   const x=zero();let left=target;
   for(const i of ids){x[i]=Math.min(rows[i].headroom,Math.max(0,left));left-=x[i]}
   const count=x.filter(v=>v>eps).length,value=x.reduce((a,v,i)=>a+v*rows[i].score,0);
   if(count<bestCount||(count===bestCount&&value>bestValue+eps)){focused=x;bestCount=count;bestValue=value}
  }
 }
 const limits=rows.map(r=>Math.min(r.headroom,target*divCap/100)),diversified=zero();let left=target;
 for(let j=0;j<k+1&&left>eps;j++){
  const active=rank.filter(i=>limits[i]-diversified[i]>eps);if(!active.length)break;
  const w=active.reduce((a,i)=>a+rows[i].weight,0);let given=0;
  for(const i of active){const amount=Math.min(limits[i]-diversified[i],left*(w>eps?rows[i].weight/w:1/active.length));diversified[i]+=amount;given+=amount}
  if(given<=eps)break;left-=given;
 }
 function pack(name,x){
  const delivered=x.reduce((a,v)=>a+v,0),gap=Math.max(0,target-delivered);
  return {name,delivered,gap,feasible:gap<=eps,count:x.filter(v=>v>eps).length,maxShare:delivered>eps?100*Math.max(...x)/delivered:0,returnIndex:delivered>eps?x.reduce((a,v,i)=>a+v*rows[i].returnIndex,0)/delivered:null,
   sectors:rows.map((r,i)=>({name:r.name,baseline:r.baseline,additional:x[i],total:r.baseline+x[i]})),
   annual:annual.map(r=>({year:r.year,baseline:r.baseline,additional:delivered*r.baseline/base,total:r.baseline+delivered*r.baseline/base}))};
 }
 return {status:"Conditional planning only; no observed sector returns or capacity",measure:"Cumulative additional IDA client capex, constant 2024 EUR bn; not new FDI",input,base,target,requiredTotal:base+target,totalCap,rows,focused:pack("Focused / few sectors",focused),diversified:pack("Diversified / multiple sectors",diversified)};
}
