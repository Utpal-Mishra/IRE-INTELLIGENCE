import json, hashlib, pathlib, urllib.request, datetime, math, sys, re, os, tempfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
DATASETS={"QLF01":"Labour force","NDQ01":"Housing completions","NDQ06":"Local authority housing","NDA02":"Annual housing","BPA33":"Direct investment flows","BPA34":"Direct investment positions","BPA37":"Direct investment income","ABS03":"Annual Business Survey of Economic Impact indicators"}
BASE="https://ws.cso.ie/public/api.restful/PxStat.Data.Cube_API.ReadDataset/{}/JSON-stat/2.0/en"
def fetch(dataset="QLF01"):
    if dataset not in DATASETS: raise ValueError("Unsupported dataset")
    req=urllib.request.Request(BASE.format(dataset),headers={"User-Agent":"IRE-Intelligence/0.5 public research","Accept":"application/json"})
    with urllib.request.urlopen(req,timeout=60) as r:
        raw=r.read(25_000_001)
    if len(raw)>25_000_000: raise ValueError("Response exceeds limit")
    return raw
def validate(raw):
    d=json.loads(raw)
    if d.get("class")!="dataset" or d.get("version")!="2.0": raise ValueError("Unexpected JSON-stat schema")
    ids=d["id"]; sizes=d["size"]
    if not ids or len(ids)!=len(sizes) or len(set(ids))!=len(ids) or any(type(s)!=int or s<1 for s in sizes): raise ValueError("Bad dimensions")
    n=math.prod(sizes)
    if n>2_000_000: raise ValueError("Unexpected cube size")
    for k,s in zip(ids,sizes):
        cat=d["dimension"][k]["category"]; idx=cat["index"]
        positions=list(idx.values()) if isinstance(idx,dict) else list(range(len(idx)))
        if len(positions)!=s or sorted(positions)!=list(range(s)): raise ValueError("Bad category index "+k)
    vals=d["value"]
    if isinstance(vals,list):
        if len(vals)!=n: raise ValueError("Unexpected array size")
        iterable=enumerate(vals)
    elif isinstance(vals,dict):
        iterable=((int(k),v) for k,v in vals.items())
    else: raise ValueError("Bad value storage")
    count=0
    for i,v in iterable:
        if i<0 or i>=n: raise ValueError("Out-of-range observation")
        if v is not None:
            if type(v) not in (float,int) or not math.isfinite(v): raise ValueError("Invalid observation")
            count+=1
    if not count: raise ValueError("No numeric observations")
    return d,{"dimensions":ids,"shape":sizes,"numeric_observations":count}
def atomic(path,content):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        f.write(content); temp=f.name
    os.replace(temp,path)
def acquire(dataset):
    raw=fetch(dataset); d,checks=validate(raw); digest=hashlib.sha256(raw).hexdigest()
    folder=ROOT/"data"/"candidates"/dataset
    atomic(folder/(digest+".json"),raw)
    manifest={"dataset":dataset,"publisher":"DETE via PxStat" if dataset=="ABS03" else "CSO","source":BASE.format(dataset),"retrieved_at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"source_updated":d.get("updated"),"sha256":digest,"status":"schema_validated_pending_semantic_review","checks":checks,"published":False}
    atomic(folder/"latest.json",(json.dumps(manifest,indent=2)+"\n").encode())
    return manifest

def main():
    results=[]; failures=[]
    for dataset in DATASETS:
        try: results.append(acquire(dataset))
        except Exception as exc: failures.append({"dataset":dataset,"error":type(exc).__name__+": "+str(exc)[:300]})
    summary={"retrieved_at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"results":results,"failures":failures,"published":False}
    atomic(ROOT/"data"/"candidates"/"run.json",(json.dumps(summary,indent=2)+"\n").encode())
    print(json.dumps(summary))
    if failures: raise SystemExit(1)
if __name__=="__main__":main()
