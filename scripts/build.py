"""Rebuild the offline dashboard from the reviewed JSON; never promote candidates implicitly."""
import json, pathlib, re, math, hashlib, argparse, sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
DATA=ROOT/"data"/"phase0-snapshot.json"
HTML=ROOT/"index.html"
PATTERN=re.compile(r'<script id="dataset" type="application/json">([\s\S]*?)</script>')
STATUSES={"Observed","Committed","Announced","Target","Estimated"}
def validate(d):
    seen=set()
    for r in d["metrics"]:
        if len(r)!=9 or not r[0] or r[0] in seen or r[7] not in d["sources"]: raise ValueError("Invalid metric ID or lineage")
        seen.add(r[0])
        if r[6] not in STATUSES: raise ValueError("Invalid status")
        if r[4] is not None and (type(r[4]) not in (float,int) or not math.isfinite(r[4])): raise ValueError("Invalid metric value")
        if not all(isinstance(r[i],str) and r[i] for i in (1,2,3,5,8)): raise ValueError("Missing measurement definition")
    for k,s in d["sources"].items():
        if len(s)!=4 or not all(isinstance(x,str) and x for x in s) or not s[3].startswith("https://"): raise ValueError("Invalid source "+k)
    for row in d["cases"]:
        if len(row)!=8 or row[7] not in d["sources"]: raise ValueError("Invalid case source")
    for p in d["policies"]:
        if p[4] not in d["sources"]: raise ValueError("Invalid policy source")
    m={r[0]:r[4] for r in d["metrics"]}
    if sum(m[k] for k in ("homeSingle","homeScheme","homeApt"))!=m["home26q3"]: raise ValueError("Dwelling reconciliation")
    if m["invest25"]+m["invest26"]!=d["targets"][0][1] or m["reg25"]+m["reg26"]!=d["targets"][1][1] or m["planned25"]+m["planned26"]!=d["targets"][2][1]: raise ValueError("Strategy arithmetic")
    return len(seen)
def run(check=False):
    raw=DATA.read_bytes(); d=json.loads(raw); n=validate(d)
    html=HTML.read_text(encoding="utf-8")
    match=PATTERN.search(html)
    if not match: raise ValueError("Missing embedded dataset")
    if check:
        if json.loads(match.group(1))!=d: raise ValueError("Embedded snapshot differs from reviewed source")
    else:
        payload=json.dumps(d,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")
        updated=PATTERN.sub(lambda _: '<script id="dataset" type="application/json">'+payload+'</script>',html,count=1)
        HTML.write_text(updated,encoding="utf-8")
    manifest={"version":d.get("version"),"snapshot":d.get("snapshot"),"observations":n,"sources":len(d["sources"]),"snapshot_sha256":hashlib.sha256(raw).hexdigest(),"html_sha256":hashlib.sha256(HTML.read_bytes()).hexdigest(),"validation":"schema_and_reconciliation_passed","release_status":"preview_candidate"}
    print(json.dumps(manifest,indent=2))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--check",action="store_true");run(p.parse_args().check)
