"""Acquire official enterprise survey CSVs into a review-only candidate folder.

No write to canonical snapshot or published API. Deliberately preserve source table
grain and suppression symbols; schema/semantic/rights approval is a separate step.
"""
import csv, datetime, hashlib, io, json, pathlib, time, urllib.request, urllib.parse
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/"candidate-enterprise-surveys"
SOURCES={
    "absei_foreign_2024":"https://www.enterprise.gov.ie/en/publications/publication-files/absei-2000-2024-foreign-owned.csv",
    "absei_dictionary_2024":"https://www.enterprise.gov.ie/en/publications/publication-files/absei-2000-2024-list-of-tables.csv",
    "aes_foreign_2025":"https://enterprise.gov.ie/en/publications/publication-files/aes-2016-2025-appendix-tables-foreign-firms.csv",
}
MAX_BYTES=5_000_000
def inspect_csv(raw):
    if not raw or len(raw)>MAX_BYTES: raise ValueError("Invalid candidate size")
    for enc in ("utf-8-sig","cp1252"):
        try: text=raw.decode(enc);break
        except UnicodeDecodeError: continue
    else: raise ValueError("Unsupported text encoding")
    if text.lstrip().startswith("<") or "\x00" in text: raise ValueError("Unexpected HTML or binary response")
    try: dialect=csv.Sniffer().sniff(text[:4096],delimiters=",;\t")
    except csv.Error: raise ValueError("Cannot establish CSV delimiter")
    rows=list(csv.reader(io.StringIO(text),dialect,strict=True))
    nonempty=[r for r in rows if any(x.strip() for x in r)]
    if len(nonempty)<2 or max(map(len,nonempty))<2: raise ValueError("Insufficient table structure")
    widths=sorted(set(map(len,nonempty)))
    return {"encoding":enc,"delimiter":dialect.delimiter,"nonempty_rows":len(nonempty),"row_widths":widths,"first_nonempty_row":nonempty[0][:20],"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw),"status":"candidate_requires_semantic_and_rights_review"}
def acquire(url):
    req=urllib.request.Request(url,headers={"User-Agent":"IRE-Intelligence-candidate-research/0.12","Accept":"text/csv,text/plain,application/octet-stream"})
    with urllib.request.urlopen(req,timeout=30) as resp:
        final=urllib.parse.urlparse(resp.geturl())
        if final.scheme!="https" or final.hostname not in ("enterprise.gov.ie","www.enterprise.gov.ie"): raise ValueError("Unexpected source redirect")
        raw=resp.read(MAX_BYTES+1)
        return raw,resp.geturl()
def main():
    OUT.mkdir(exist_ok=True)
    records=[]
    for name,url in SOURCES.items():
        record={"id":name,"source_url":url}
        try:
            for attempt in range(2):
                try:
                    raw,final=acquire(url);info=inspect_csv(raw);break
                except Exception:
                    if attempt==1: raise
                    time.sleep(2)
            tmp=OUT/(name+".tmp");tmp.write_bytes(raw);tmp.replace(OUT/(name+".csv"))
            record.update(info,final_url=final)
        except Exception as exc:
            record.update(status="failed",error=type(exc).__name__+": "+str(exc)[:250])
        records.append(record)
    manifest={"checked_at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"status":"review_only","sources":records,"publication":"No automatic promotion; source grain, units, ownership, disclosure and rights must be reviewed."}
    (OUT/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(manifest))
    if any(r["status"]=="failed" for r in records): raise SystemExit(1)
if __name__=="__main__":main()
