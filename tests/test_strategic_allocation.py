import json,pathlib,subprocess,sys,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from strategic_protocol import build_strategic
class StrategicTests(unittest.TestCase):
    def test_gate_reproduction(self):
        d=json.loads((ROOT/"data/phase0-snapshot.json").read_text())
        self.assertEqual(d["strategicAllocation"],build_strategic(d))
        self.assertIsNone(d["strategicAllocation"]["policy_recommendation"])
        self.assertIsNone(d["strategicAllocation"]["expected_outcomes"])
        self.assertIsNone(d["strategicAllocation"]["validated_weights"])
    def test_optimiser_invariants_and_exact_cases(self):
        code=(ROOT/"scripts/strategic-allocation.js").read_text()+"""
const near=(a,b)=>Math.abs(a-b)<1e-7;
const assert=(x,m)=>{if(!x)throw Error(m)};
const r=c=>c.map((capacity,i)=>({capacity,preferences:[i*10,100-i*10,50,50]}));
const run=(t,c,p,s=25,w=[25,25,25,25])=>strategicAllocation(t,r(c),w,p,s);
assert(near(run(100,[90,10],50).normal.delivered,20),"actual share shortfall");
assert(near(run(100,[90,10],30).normal.delivered,0),"infeasible concentration");
assert(near(run(100,[100,100,100,100],25).normal.delivered,100),"exact equal allocation");
assert(near(run(100,[100,100,100,100],25,100).robust.delivered,0),"full stress");
assert(run(0,[100,100],50).normal.objectives===null,"zero target no index");
assert(run(10,[100,100],100,0,[100,0,0,0]).normal.allocation[1]===10,"objective chooses high score");
assert(run(10,[100,100],100,0,[0,100,0,0]).normal.allocation[0]===10,"objective chooses alternative");
for(const t of [0,1,25,100,200])for(const p of [15,25,30,50,100])for(const st of [0,25,80,100]){
 const caps=[23,0,12,100,50,20,7],R=run(t,caps,p,st);
 for(const [x,cap] of [[R.normal,caps],[R.robust,caps.map(v=>v*(1-st/100))]]){
 assert(near(x.delivered+x.gap,t),"target reconcile");
 assert(x.allocation.every((v,i)=>v>=-1e-8&&v<=cap[i]+1e-8),"capacity");
 assert(x.maxSectorShare===null||x.maxSectorShare<=p+1e-7,"actual concentration");
 }
 assert(R.robust.delivered<=R.normal.delivered+1e-7,"stress cannot improve");
}
let invalid=false;try{run(10,[100,100],50,0,[0,0,0,0])}catch(e){invalid=true}assert(invalid,"zero weights rejected");
"""
        subprocess.run(["node","-e",code],check=True)
