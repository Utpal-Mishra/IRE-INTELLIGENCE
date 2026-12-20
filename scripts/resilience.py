"""Validate release-scoped exposure evidence and preserve population boundaries."""
import json,pathlib,math
ROOT=pathlib.Path(__file__).resolve().parents[1]
def validate_resilience(d):
    r=d['resilience']
    if r!=json.loads((ROOT/'data/resilience-2026.json').read_text()): raise ValueError('Resilience evidence mirror')
    if r['status']!='observed_exposures_and_conditional_arithmetic_not_forecast': raise ValueError('Unsupported forecast')
    for key in ('services','goods'):
        x=r[key]
        if x['years']!=[2024,2025] or len({a[0] for a in x['rows']})!=len(x['rows']): raise ValueError('Trade periods')
        if any(len(a)!=3 or any(v is not None and (type(v) not in (int,float) or not math.isfinite(v) or v<0) for v in a[1:]) for a in x['rows']): raise ValueError('Trade grain')
    s={a[0]:a[2] for a in r['services']['rows']};g={a[0]:a[2] for a in r['goods']['rows']}
    f=d['accountability']['fiscal'];b=next(a['values'] for a in d['publicValue']['sector_rows'] if a['year']==2024 and a['sector']=='All sectors');n=next(a['values'] for a in d['publicValue']['nationality_rows'] if a['year']==2024)
    expected={'foreign-tax':(f['ownership_2025'][0][1],f['total_2025'],'fiscal',True),'top10-tax':(f['concentration'][-1][3],f['total_2025'],'fiscal',True),'foreign-jobs':(b[1][1],b[2][1],'business',True),'us-jobs':(n[0][1],b[2][1],'business',True),'us-gva':(n[0][3],b[2][3],'business',True),'us-goods':(g['US goods exports'],g['Total goods exports'],'goods',True),'pharma-goods':(g['Medical and pharmaceutical goods exports'],g['Total goods exports'],'goods',True),'us-services':(s['US exports'],s['Total services exports'],'services',True),'computer-services':(s['Computer services exports'],s['Total services exports'],'services',True),'us-imports':(s['US imports'],s['Total services imports'],'services',False),'royalties':(s['Royalties/licences imports'],s['Total services imports'],'services',False)}
    if len(r['exposures'])!=len(expected) or {e['id']:(e['base'],e['total'],e['source'],e['scenario']) for e in r['exposures']}!=expected: raise ValueError('Exposure reconciliation')
    if any(not 0<e['base']<=e['total'] or e['year']!=(2024 if e['source']=='business' else 2025) or e['unit']!=('persons' if e['id'].endswith('jobs') else '€ billion' if e['source']=='goods' else '€ million') for e in r['exposures']): raise ValueError('Exposure denominator')
    if s['Computer services exports']!=308441 or s['Total services exports']!=517299: raise ValueError('Trade table vintage')
    if any(not a['url'].startswith('https://') or not a['date'] for a in r['sources'].values()): raise ValueError('Source lineage')
