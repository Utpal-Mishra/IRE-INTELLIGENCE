"""Model contract, boundary and cross-language parity tests."""
import json
import math
import random
import shutil
import subprocess
import unittest
from pathlib import Path

from ai_workflow.engine import EvidenceEngine
from ai_workflow import models

ROOT=Path(__file__).resolve().parents[1]
# Evaluate the actual dashboard function bodies, not manually copied fixtures.
# Explicit boundaries fail closed if the declarations change or disappear.
JS_REFERENCE=r"""
const fs=require('node:fs'),vm=require('node:vm');
const html=fs.readFileSync(process.argv[1],'utf8');
const input=JSON.parse(fs.readFileSync(0,'utf8'));
const pick=(start,end)=>{
 const i=html.indexOf(start),j=html.indexOf(end,i+start.length);
 if(i<0||j<0) throw Error('Missing model boundary '+start);
 return html.slice(i,j);
};
const context={D:{metrics:input.metrics,outlookEvidence:input.outlook},input};
vm.createContext(context);
vm.runInContext([
 pick('const housingSeries=','\nfunction forecasting('),
 pick('function countModel(','\nfunction countModelView('),
 pick('function scenarioRows(','\nfunction outlookTrajectory('),
 pick('function allocationModel(','\nconst allocSectors='),
 pick('function strategicAllocation(','\nconst strategicObjectives=')
].join('\n'),context,{timeout:1000});
const result=vm.runInContext(`(()=>{
 const a=housingSeries(),results=backtest(),w=results[0],p=predict(a.map(x=>x.value),w.model),err=Math.max(...w.errors.map(x=>x.error));
 const housing={results,selected:w.model,benchmarkYear:a.at(-1).year+1,benchmark:Math.round(p),
                error_envelope:[Math.max(0,Math.round(p-err)),Math.round(p+err)]};
 const S=D.outlookEvidence.scenario;
 const outputs=input.cases.map(c=>{
   const sc=S.assumptions.find(s=>s.id===c.scenario);
   // Exact dashboard scenarioOutput uses two DOM controls; supply only their values.
   globalThis.el=id=>({value:id==="outlook-scenario"?c.scenario:c.horizon});
   const outlook=scenarioOutput();
   const allocation=allocationModel(S.sectors,sc,{baseline:c.scenario,growth:c.growth_pct,
       horizon:c.horizon,returnWeight:c.return_weight,divCap:c.diversification_cap_pct,
       sectorInputs:S.sectors.map((_,i)=>({cap:c.headroom_pct[i],ret:c.return_indices[i]}))});
   const base=Array.from({length:c.horizon},(_,i)=>sc.capex_eur_bn*(1+sc.capex_real_growth)**i).reduce((a,v)=>a+v,0);
   const rows=S.sectors.map((s,i)=>({name:s.name,capacity:base*s.share_pct/100*c.headroom_pct[i]/100,preferences:c.preferences[i]}));
   const strategic=strategicAllocation(base*c.growth_pct/100,rows,c.weights,c.concentration_pct,c.stress_pct);
   return {outlook,allocation,strategic};
 });
 return {housing,projects:countModel(D.outlookEvidence.projects),outputs};
})()`,context,{timeout:3000});
process.stdout.write(JSON.stringify(result));
"""


def cases():
    cases=[]
    rng=random.Random(125)
    for scenario in ("downside","base","upside"):
        for horizon in (3,5,10):
            cases.append(dict(scenario=scenario,horizon=horizon,growth_pct=20,headroom_pct=[50]*7,
                              return_indices=[50]*7,return_weight=60,diversification_cap_pct=30,
                              preferences=[[50]*4 for _ in range(7)],weights=[25]*4,
                              concentration_pct=30,stress_pct=25))
    for growth,caps,concentration,stress in (
        (0,[50]*7,30,25),(200,[0]*7,30,25),(200,[10]*7,15,100),
        (50,[300,0,0,0,0,0,0],30,25),(50,[100,0,300,0,10,0,0],100,0),
        (20,[50]*7,15,100),(20,[12,80,0,300,42,18,3],25,65)
    ):
        cases.append(dict(scenario="base",horizon=5,growth_pct=growth,headroom_pct=caps,
            return_indices=[80,20,90,10,0,100,50],return_weight=100,diversification_cap_pct=concentration,
            preferences=[[rng.randrange(101) for _ in range(4)] for _ in range(7)],weights=[60,10,20,10],
            concentration_pct=concentration,stress_pct=stress))
    for _ in range(15):
        cases.append(dict(scenario=rng.choice(["base","downside","upside"]),horizon=rng.choice([3,5,10]),
            growth_pct=rng.uniform(0,200),headroom_pct=[rng.uniform(0,300) for i in range(7)],
            return_indices=[rng.uniform(0,100) for i in range(7)],return_weight=rng.uniform(0,100),
            diversification_cap_pct=rng.uniform(15,100),preferences=[[rng.uniform(0,100) for _ in range(4)] for _ in range(7)],
            weights=[rng.uniform(1,100) for _ in range(4)],concentration_pct=rng.uniform(15,100),stress_pct=rng.uniform(0,100)))
    return cases


class ModelContracts(unittest.TestCase):
    def setUp(self):
        self.e=EvidenceEngine()

    def tearDown(self):
        self.e.close()

    def test_manifest_model_discovery(self):
        manifest=self.e.manifest()["data"]["model_execution"]
        self.assertEqual(manifest["version"],models.MODEL_VERSION)
        self.assertEqual(manifest["historical_benchmarks"],["housing_completions","ida_projects"])
        self.assertFalse(manifest["validated_forecast"])
        self.assertFalse(manifest["policy_recommendation"])

    def test_benchmarks_and_abstention(self):
        housing=models.forecast_benchmark(self.e,"housing_completions")
        count=models.forecast_benchmark(self.e,"ida_projects")
        self.assertEqual(housing["status"],"historical_benchmark_only")
        self.assertEqual(count["status"],"historical_benchmark_only")
        self.assertIsNone(housing["data"]["validated_forecast"])
        self.assertIsNone(count["data"]["validated_forecast"])
        self.assertEqual(housing["data"]["evaluation"]["validationYears"],[2021,2025])
        self.assertIsNone(housing["data"]["evaluation"]["independent_holdout"])
        c=count["data"]["evaluation"]
        self.assertEqual(c["validationYears"],[2020,2024])
        self.assertEqual(c["holdoutYear"],2025)
        self.assertEqual(c["selected"],min(c["results"],key=lambda r:(r["mae"],r["model"]))["name"])
        self.assertIsNone(c["capexForecast"])
        self.assertIsNone(c["sectorForecast"])
        self.assertEqual(models.forecast_benchmark(self.e,"GDP")["status"],"insufficient_evidence")
        del self.e.records["observation:dw2019"]
        self.assertEqual(models.forecast_benchmark(self.e,"housing_completions")["status"],"insufficient_evidence")

    def test_modified_snapshot_or_missing_source_abstains(self):
        self.e.snapshot["outlook_evidence"]["projects"][0]["source"]=""
        self.assertEqual(models.forecast_benchmark(self.e,"ida_projects")["status"],"insufficient_evidence")
        self.e.snapshot["outlook_evidence"]["scenario"]["sectors"][0]["share_pct"]+=1
        with self.assertRaises(ValueError):
            models.outlook_scenario(self.e)

    def test_bounds(self):
        for horizon in (True,5.0,4,"5",1000):
            with self.assertRaises(ValueError):
                models.outlook_scenario(self.e,horizon=horizon)
        with self.assertRaises(ValueError):
            models.outlook_scenario(self.e,"unknown")
        for value in (True,float("nan"),float("inf"),-1,201,"20"):
            for fn in (models.sector_allocation,models.strategic_allocation):
                with self.assertRaises(ValueError):
                    fn(self.e,growth_pct=value)
        for kwargs in ({"headroom_pct":[50]*6},{"headroom_pct":[True]*7},
                       {"headroom_pct":[301]*7},{"return_indices":[-1]*7},
                       {"return_weight":101},{"diversification_cap_pct":14.9}):
            with self.assertRaises(ValueError):
                models.sector_allocation(self.e,**kwargs)
        for kwargs in ({"preferences":[[50]*4]*6},{"preferences":[None]*7},
                       {"preferences":[[50]*3]*7},{"weights":[0]*4},{"weights":[101]*4},
                       {"stress_pct":101},{"concentration_pct":14.9}):
            with self.assertRaises(ValueError):
                models.strategic_allocation(self.e,**kwargs)

    def test_allocation_constraints_and_accounting(self):
        for c in cases():
            inputs={k:c[k] for k in ("scenario","horizon","growth_pct","headroom_pct")}
            a=models.sector_allocation(self.e,**inputs,return_indices=c["return_indices"],
                return_weight=c["return_weight"],diversification_cap_pct=c["diversification_cap_pct"])["data"]
            s=models.strategic_allocation(self.e,**inputs,preferences=c["preferences"],weights=c["weights"],
                concentration_pct=c["concentration_pct"],stress_pct=c["stress_pct"])["data"]
            for data in (a,s):
                self.assertIsNone(data["policy_recommendation"])
                self.assertIsNone(data["expected_outcomes"])
                self.assertIsNone(data["validated_weights"])
            r=a["result"]
            for path in ("focused","diversified"):
                p=r[path]
                self.assertAlmostEqual(sum(x["additional"] for x in p["sectors"]),p["delivered"])
                self.assertAlmostEqual(sum(x["additional"] for x in p["annual"]),p["delivered"])
                self.assertAlmostEqual(p["delivered"]+p["gap"],r["target"])
                for i,x in enumerate(p["sectors"]):
                    self.assertLessEqual(x["additional"],r["rows"][i]["headroom"]+1e-7)
                    if path=="diversified":
                        self.assertLessEqual(x["additional"],r["target"]*c["diversification_cap_pct"]/100+1e-7)
            r=s["result"]
            for path in ("normal","robust","fixed"):
                p=r[path]
                self.assertAlmostEqual(sum(p["allocation"]),p["delivered"])
                self.assertAlmostEqual(p["delivered"]+p["gap"],r["target"])
                for i,x in enumerate(p["allocation"]):
                    cap=r["rows"][i]["capacity"]*(1-c["stress_pct"]/100 if path!="normal" else 1)
                    self.assertLessEqual(x,cap+1e-7)
                if path in ("normal","robust"):
                    self.assertTrue(r["concentration_compliance"][path])
            self.assertLessEqual(r["robust"]["delivered"],r["normal"]["delivered"]+1e-7)
            # Fixed plan clipping can breach actual-delivered concentration, so
            # robust is only guaranteed >= fixed when fixed stays feasible.
            if r["concentration_compliance"]["fixed"]:
                self.assertGreaterEqual(r["robust"]["delivered"]+1e-7,r["fixed"]["delivered"])

    def _tree(self,actual,reference,path=""):
        if isinstance(reference,dict):
            self.assertIsInstance(actual,dict,path)
            for k,v in reference.items():
                self.assertIn(k,actual,path)
                self._tree(actual[k],v,path+"."+k)
        elif isinstance(reference,list):
            self.assertEqual(len(actual),len(reference),path)
            for i,(a,b) in enumerate(zip(actual,reference)):
                self._tree(a,b,path+f"[{i}]")
        elif type(reference) in (int,float):
            self.assertTrue(math.isclose(actual,reference,rel_tol=1e-10,abs_tol=1e-7),f"{path}: {actual} != {reference}")
        else:
            self.assertEqual(actual,reference,path)

    @unittest.skipUnless(shutil.which("node"),"Node required for cross-language model parity")
    def test_actual_dashboard_js_parity(self):
        fixtures=cases()
        inputs={
            "metrics":[[x["id"],x["metric"],x["domain"],x["period"],x["value"]] for x in self.e.snapshot["observations"]],
            "outlook":self.e.snapshot["outlook_evidence"],"cases":fixtures,
        }
        proc=subprocess.run(["node","-e",JS_REFERENCE,str(ROOT/"index.html")],
            input=json.dumps(inputs),text=True,capture_output=True,timeout=15,check=True)
        reference=json.loads(proc.stdout)
        self._tree(models.forecast_benchmark(self.e,"housing_completions")["data"]["evaluation"],reference["housing"],"housing")
        self._tree(models.forecast_benchmark(self.e,"ida_projects")["data"]["evaluation"],reference["projects"],"projects")
        for i,(c,js) in enumerate(zip(fixtures,reference["outputs"])):
            self._tree(models.outlook_scenario(self.e,c["scenario"],c["horizon"])["data"],js["outlook"],f"outlook[{i}]")
            inputs={k:c[k] for k in ("scenario","horizon","growth_pct","headroom_pct")}
            allocation=models.sector_allocation(self.e,**inputs,return_indices=c["return_indices"],
                return_weight=c["return_weight"],diversification_cap_pct=c["diversification_cap_pct"])["data"]["result"]
            strategic=models.strategic_allocation(self.e,**inputs,preferences=c["preferences"],weights=c["weights"],
                concentration_pct=c["concentration_pct"],stress_pct=c["stress_pct"])["data"]["result"]
            self._tree(allocation,js["allocation"],f"allocation[{i}]")
            self._tree(strategic,js["strategic"],f"strategic[{i}]")
