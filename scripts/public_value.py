"""Validate the public-value evidence pack and preserve statistical population boundaries."""
import json, pathlib, math
ROOT=pathlib.Path(__file__).resolve().parents[1]
def validate_public_value(d):
    v=d['publicValue']
    if v!=json.loads((ROOT/'data/public-value-2026.json').read_text()): raise ValueError('Public value evidence mirror')
    if v['status']!='observed_descriptive_not_causal': raise ValueError('Unsupported public value claim')
    rows=v['sector_rows']; sectors={'All sectors','Industry','Construction','Services'}
    if len(rows)!=8 or {(r['year'],r['sector']) for r in rows}!={(y,s) for y in (2023,2024) for s in sectors}: raise ValueError('Public value coverage')
    for r in rows:
        a=r['values']
        if len(a)!=3 or any(len(x)!=4 or any(type(n)!=int or n<=0 for n in x) for x in a): raise ValueError('Public value grain')
        if any(abs(a[0][i]+a[1][i]-a[2][i])>(0 if i<2 else 1) for i in range(4)): raise ValueError('Ownership reconciliation')
    for y in (2023,2024):
        a=next(r['values'] for r in rows if r['year']==y and r['sector']=='All sectors')
        others=[r['values'] for r in rows if r['year']==y and r['sector']!='All sectors']
        if any(abs(sum(x[j][i] for x in others)-a[j][i])>(0 if i<2 else 2) for j in range(3) for i in range(4)): raise ValueError('Sector reconciliation')
        n=next(r['values'] for r in v['nationality_rows'] if r['year']==y)
        if len(n)!=3 or any(len(x)!=4 or any(type(k)!=int or k<=0 for k in x) for x in n): raise ValueError('Country grain')
        if any(abs(sum(x[i] for x in n)-a[1][i])>(0 if i<2 else 1) for i in range(4)): raise ValueError('Country reconciliation')
    if next(r['values'][1][1] for r in rows if r['year']==2024 and r['sector']=='All sectors')!=672766: raise ValueError('CSO headline')
    spend=v['spend']
    if spend['year']!=2024 or any(not math.isclose(sum(r['components']),r['total']) for r in spend['rows']) or not math.isclose(sum(r['total'] for r in spend['rows']),spend['published_total']): raise ValueError('ABSEI spend reconciliation')
    if any(g['status']!='Not assessed' for g in v['gates'][2:]): raise ValueError('Unsupported attribution')
    if any(not s['url'].startswith('https://') or not s['date'] for s in v['sources'].values()): raise ValueError('Source lineage')
