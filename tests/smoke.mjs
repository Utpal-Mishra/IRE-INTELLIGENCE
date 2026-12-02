import fs from "node:fs";
const html=fs.readFileSync(new URL("../index.html",import.meta.url),"utf8");
const data=JSON.parse(html.match(/<script id="dataset" type="application\/json">([\s\S]*?)<\/script>/)[1]);
const script=html.match(/<script>\s*([\s\S]*?)<\/script>/)[1];
const mirror=JSON.parse(fs.readFileSync(new URL("../data/phase0-snapshot.json",import.meta.url),"utf8"));
if(JSON.stringify(data)!==JSON.stringify(mirror))throw Error("Embedded and standalone snapshot differ");
if(new Set(data.metrics.map(r=>r[0])).size!==data.metrics.length||data.metrics.some(r=>!data.sources[r[7]])||data.cases.some(c=>!data.sources[c[7]]))throw Error("Invalid evidence references");
if(data.targets[0][1]!==323+190||data.targets[1][1]!==183+98||data.targets[2][1]!==15319+10410)throw Error("Invalid target sums");
function smoke(script,data){
 const E=new Map(),downloads=[];let rates=[];const checks=[];
 function elem(id="",value=""){let o={id,value,children:[],textContent:"",appendChild(x){this.children.push(x)},setAttribute(){},focus(){},click(){this.download?downloads.push(this.download):this.onclick?.()},checkValidity(){return this.value!==""&&Number(this.value)>=Number(this.min??-Infinity)&&Number(this.value)<=Number(this.max??Infinity)}};Object.defineProperty(o,"valueAsNumber",{get(){return this.value===""?NaN:Number(this.value)}});let markup="";Object.defineProperty(o,"innerHTML",{get(){return markup},set(v){markup=v;if(id==="main")for(const match of v.matchAll(/<(input|select|button|div|span)[^>]*\bid="([^"]+)"[^>]*>/g)){const tag=match[0],key=match[2],val=tag.match(/\bvalue="([^"]*)"/)?.[1]??({"case-sector":"All sectors",domain:"All domains",status:"All statuses",gate:"no"}[key]??"");const n=elem(key,val);n.min=tag.match(/\bmin="([^"]+)"/)?.[1];n.max=tag.match(/\bmax="([^"]+)"/)?.[1];E.set(key,n)}}});return o}
 for(const id of ["main","nav","dataset"])E.set(id,elem(id));E.get("dataset").textContent=JSON.stringify(data);
 const doc={getElementById:id=>E.get(id),createElement:()=>elem(),querySelectorAll:()=>{rates=Array.from({length:8},()=>elem("","3"));return rates}};
 const assert=(condition,label)=>{if(!condition)throw Error(label);checks.push(label)};
 new Function("document","URL","Blob","setTimeout",script)(doc,{createObjectURL:()=>"blob:test",revokeObjectURL(){}},function(){},()=>{});
 const view=n=>E.get("nav").children.find(b=>b.textContent===n).click();const mark=id=>E.get(id).innerHTML;const set=(id,value,evt="onchange")=>{E.get(id).value=value;E.get(id)[evt]()};
 assert(E.get("nav").children.length===6,"six views");assert(mark("main").includes("2,884,100")&&mark("main").includes("1,089"),"overview values");
 view("Investment");assert(mark("cases").includes("9 selected records"),"case table");set("case-sector","Semiconductors");assert(mark("cases").includes("2 selected records"),"sector filter");set("case-query","Cork","oninput");assert(mark("cases").includes("1 selected records"),"combined filters");E.get("case-export").onclick();assert(downloads.includes("ire-investment-announcements.csv"),"case CSV trigger");
 view("Sectors");assert(mark("main").includes("20.2%")&&mark("main").includes("Silicon Island"),"sector profiles");view("Regions & partners");assert(mark("main").includes("-5.3%")&&mark("main").includes("NIBRT"),"regional view");
 view("Strategy lab");assert(mark("scenario-result").includes("3,500"),"default scenario");set("delivery","50","oninput");assert(mark("scenario-result").includes("2,000"),"scenario edit");set("delivery","101","oninput");assert(E.get("scenario-result").textContent.includes("within"),"bounds");E.get("scenario-reset").onclick();assert(mark("scenario-result").includes("3,500"),"reset scenario");assert(E.get("score").textContent.includes("60/100"),"default score");rates[1].value="5";rates[1].oninput();assert(E.get("score").textContent.includes("68/100"),"weighted score");E.get("rating-reset").onclick();assert(E.get("score").textContent.includes("60/100"),"reset score");
 view("Evidence");assert(mark("evidence-table").includes("41 of 41"),"evidence table");set("status","Committed");const committed=data.metrics.filter(r=>r[6]==="Committed").length;assert(mark("evidence-table").includes(committed+" of 41")&&mark("evidence-table").includes("RD&amp;I"),"evidence status filter");E.get("evidence-export").onclick();E.get("source-export").onclick();assert(downloads.includes("ire-observations.csv")&&downloads.includes("ire-sources.csv"),"evidence CSV triggers");return checks;
}
console.log("PASS",smoke(script,data));
