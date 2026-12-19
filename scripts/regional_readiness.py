"""Reconcile geographic grain, evidence links and source-qualified constraints."""
import json,pathlib,math
ROOT=pathlib.Path(__file__).resolve().parents[1]
def validate_regional(d):
    r=d['regionalReadiness']
    if r!=json.loads((ROOT/'data/regional-readiness-2026.json').read_text()): raise ValueError('Regional mirror drift')
    if r['status']!='descriptive_regional_evidence_no_site_feasibility_score': raise ValueError('Unsupported readiness claim')
    if set(r['regions'])!={x[0] for x in d['region']}: raise ValueError('Regional coverage')
    for key in ('employment','disposable_income'):
        rows=r[key]
        if [x[0] for x in rows]!=list(range(2016,2025)) or any(len(x)!=9 or any(type(v) not in (int,float) or not math.isfinite(v) or v<0 for v in x[1:]) for x in rows): raise ValueError('Regional annual series')
    if r['employment'][-1][1]!=969471.5 or r['disposable_income'][-1][1]!=52012.44: raise ValueError('Regional headline')
    c=r['counties'];a={x['id']:x for x in d['authorities']}
    if len(c)!=26 or len({x['county'] for x in c})!=26 or sorted(i for x in c for i in x['authority_ids'])!=sorted(a): raise ValueError('County geography partition')
    for x in c:
        if not -100<x['income_deviation_2023']<100 or not -100<x['income_deviation_2024']<100 or not 0<=x['foreign_compensation_share_2024']<=100: raise ValueError('County ratios')
        if any(a[i]['region']!=x['region'] for i in x['authority_ids']) or x['housing_q3_2026']!=sum(a[i]['total'] for i in x['authority_ids']): raise ValueError('Housing reconciliation')
    if sum(x['housing_q3_2026'] for x in c)!=10154: raise ValueError('National housing total')
    ids={p['id']:p for p in d['profileIntelligence']['projects'] if p['kind']=='project'}
    if sorted(x['project'] for x in r['project_links']+r['unassigned_projects'])!=sorted(ids): raise ValueError('Project partition')
    names={x['county'] for x in c}
    for l in r['project_links']:
        if l['county'] not in names or ids[l['project']]['location'].split(', ')[-1]!=l['county']: raise ValueError('Unverified geographic link')
    if any(ids[x['project']]['location'].split(', ')[-1] in names for x in r['unassigned_projects']): raise ValueError('Missed resolved project')
    if len({(w['county'],w['settlement'],w['zone']) for w in r['water']})!=len(r['water']): raise ValueError('Duplicate water record')
    for w in r['water']:
        if w['county'] not in names or w['source'] not in r['sources'] or w['period']!=r['sources'][w['source']]['period'] or w['status'] not in ('Capacity Available','Capacity Available - LoS improvement required','Potential Capacity Available - LoS improvement required'): raise ValueError('Water evidence')
    if any(not x['url'].startswith('https://') or not x['period'] for x in r['sources'].values()): raise ValueError('Source lineage')
