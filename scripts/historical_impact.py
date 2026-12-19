"""Reconcile reviewed historical observations, preserving vintage and grain."""
import json, pathlib, math
ROOT=pathlib.Path(__file__).resolve().parents[1]
def validate_historical(d):
    h=d['historicalImpact']
    if h!=json.loads((ROOT/'data/historical-impact-2026.json').read_text()): raise ValueError('Historical mirror drift')
    if h['status']!='observed_national_context_not_attribution': raise ValueError('Historical evidence status')
    if set(h['sources'])!={'economy','housing'} or any(not s['url'].startswith('https://www.cso.ie/') or not s['vintage'] for s in h['sources'].values()): raise ValueError('Historical lineage')
    e=h['economy']; rows=e['rows']
    if e['years']!=list(range(2015,2026)) or [r[0] for r in rows]!=e['years']: raise ValueError('Annual period coverage')
    if len(e['measures'])!=10 or len({m['id'] for m in e['measures']})!=10: raise ValueError('Economy measures')
    for r in rows:
        if len(r)!=11 or any(type(v) not in (int,float) or not math.isfinite(v) or v<0 for v in r[1:]): raise ValueError('Economy values')
        if abs(100*r[3]/r[1]-r[4])>0.1 or any(v>100 for v in r[6:]): raise ValueError('Economy ratios')
    if rows[-1]!=[2025,602.4,430,334,55.4,61183,74.6,78.4,70.9,4.7,6]: raise ValueError('Economy 2025 headline')
    hsg=h['housing']; a,q=hsg['annual'],hsg['quarterly']
    if [r[0] for r in a]!=list(range(2015,2026)) or [tuple(r[:2]) for r in q]!=[(y,n) for y in range(2015,2027) for n in range(1,5 if y<2026 else 4)]: raise ValueError('Housing vintage or incomplete-year leak')
    for r in a+q:
        if any(type(x)!=int or x<0 for x in r) or sum(r[-4:-1])!=r[-1]: raise ValueError('Housing component reconciliation')
    for r in a:
        if [sum(x[i+2] for x in q if x[0]==r[0]) for i in range(4)]!=r[1:]: raise ValueError('Housing annual/quarter mismatch')
    if a[-2:]!=d['annualRefresh2025']['housing']['rows']: raise ValueError('Housing latest-vintage reconciliation')
    if q[-1]!=[2026,3,1527,5163,3464,10154]: raise ValueError('Q3 housing headline')
    if len(h['limitations'])<5: raise ValueError('Historical limitations missing')
    return len(rows)*10+(len(a)+len(q))*4
