"""Generate reviewed survey subset from artifact 16624705745; never auto-promote."""
import csv, hashlib, json, pathlib, sys
ABSEI={1:("sales","Sales"),2:("employment","ABSEI employment"),4:("exports","Exports"),6:("payroll","Payroll"),9:("irish_materials","Irish-sourced materials"),12:("irish_services","Irish-sourced services"),14:("value_added","Value added"),19:("direct_expenditure","Direct expenditure in Ireland")}
def build(root):
    root=pathlib.Path(root)
    manifest=json.loads((root/"manifest.json").read_text())
    def read(id):
        row=next(x for x in manifest["sources"] if x["id"]==id)
        raw=(root/(id+".csv")).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==row["sha256"]
        return list(csv.reader(raw.decode("utf-8-sig").splitlines()))
    def number(v):
        v=v.strip().replace(",","")
        return None if v in ("","…","..","...","-") else int(v)
    a=read("absei_foreign_2024"); dictionary=read("absei_dictionary_2024"); e=read("aes_foreign_2025")
    tables=[]
    for k,(id,label) in ABSEI.items():
        start=next(i for i,row in enumerate(a) if row[1].startswith(f"Table {k}:"))
        assert any(row[0].strip()==str(k) for row in dictionary)
        h=next(i for i in range(start+1,start+12) if a[i][2]=="2000")
        assert list(map(int,a[h][2:27]))==list(range(2000,2025))
        rows=[{"sector":r[1].strip(),"values":[number(v) for v in r[2:27]]} for r in a[h+2:h+9]]
        assert rows[-1]["sector"]=="Grand Total"
        tables.append(dict(id=id,label=label,source="absei",table=str(k),unit="people" if k==2 else "€m",years=list(range(2000,2025)),rows=rows))
    for start,id,label,tab in [(0,"aes_total","AES total employment","A7"),(32,"aes_pft","AES permanent full-time employment","A8")]:
        assert e[start][0].startswith(tab+" ") and list(map(int,e[start+1][1:11]))==list(range(2016,2026))
        indices=[*range(start+3,start+18),start+19,*range(start+21,start+28),start+28]
        rows=[{"sector":e[i][0].strip(),"values":[number(v) for v in e[i][1:11]]} for i in indices]
        tables.append(dict(id=id,label=label,source="aes",table=tab,unit="people",years=list(range(2016,2026)),rows=rows))
    return dict(reviewed="2026-12-18",artifact_id=16624705745,scope="Foreign-owned agency-assisted firms; survey-specific populations and vintages",sources={
        "absei":{"publication":"https://www.enterprise.gov.ie/en/publications/annual-business-survey-of-economic-impact-2024.html","csv":manifest["sources"][0]["source_url"],"vintage":2024,"sha256":manifest["sources"][0]["sha256"],"dictionary_sha256":manifest["sources"][1]["sha256"]},
        "aes":{"publication":"https://enterprise.gov.ie/en/publications/annual-employment-survey-2025.html","csv":manifest["sources"][2]["source_url"],"vintage":2025,"sha256":manifest["sources"][2]["sha256"]}},
        rights="DETE published statistics; attributed PSI reuse subject to exceptions: https://enterprise.gov.ie/en/re-use-of-public-service-info/",
        caveats=["ABSEI monetary values are current-price €m; pre-2014 Irish services are estimated. Unexpected 2025 cells in the 2024 CSV are excluded as outside the official publication vintage.","Suppressed or blank observations remain null; totals are published, not reconstructed from incomplete sectors. Broad ABSEI sectors are not interchangeable with AES subsectors or the seven planning sectors.","AES total and permanent full-time employment are separate series; ABSEI employment is not the AES population. No sector capex, fiscal ROI, causal attribution or R&D allocation is inferred."],tables=tables)
if __name__=="__main__":
    print(json.dumps(build(sys.argv[1]),ensure_ascii=False,indent=2))
