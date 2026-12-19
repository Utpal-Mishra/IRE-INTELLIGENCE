"""Conservative source, cohort, financial grain and fiscal reconciliation."""
import pathlib,json,math
ROOT=pathlib.Path(__file__).resolve().parents[1]
def validate_accountability(d):
    a=d['accountability']
    if a!=json.loads((ROOT/'data/accountability-2026.json').read_text()): raise ValueError('Accountability mirror mismatch')
    if a['status']!='selected_public_evidence_not_audited_delivery': raise ValueError('Accountability status')
    for s in a['sources'].values():
        if not s['url'].startswith('https://') or not all(s.get(k) for k in ('date','publisher','title')): raise ValueError('Accountability source lineage')
    profiles={p['id']:p for p in d['profileIntelligence']['projects']}
    if len({r['id'] for r in a['projects']})!=len(a['projects']): raise ValueError('Duplicate project')
    for r in a['projects']:
        if r['actual_jobs'] is not None or r['actual_spend'] is not None: raise ValueError('Unsupported new actual')
        p=profiles[r['id']]
        if p['planned_jobs']!=r['planned_jobs'] or p['amount']!=r['amount'] or p['source']!='accountability:'+r['source'] or r['source'] not in a['sources'] or r['latest_source'] not in a['sources']: raise ValueError('Project lineage')
    if len({e['id'] for e in a['events']})!=len(a['events']): raise ValueError('Duplicate milestone')
    for e in a['events']:
        if e['cohort'] not in profiles or e['source'] not in a['sources'] or e['date']!=a['sources'][e['source']]['date']: raise ValueError('Milestone lineage')
        if e['value'] is not None and (type(e['value']) not in (int,float) or not math.isfinite(e['value']) or e['value']<0): raise ValueError('Milestone value')
        if e['basis']=='matched exact' and (e['kind']!='delivery' or e['value']!=profiles[e['cohort']]['actual_jobs']): raise ValueError('Invalid delivery match')
        if e['kind'] in ('site_stock','country_stock','opening') and e['basis']=='matched exact': raise ValueError('Stock treated as delivery')
    if len({(f['name'],f['geography'],f['metric'],f['year']) for f in a['financials']})!=len(a['financials']): raise ValueError('Duplicate financial observation')
    for r in a['financials']:
        if r['source'] not in a['sources'] or r['geography'] not in ('Ireland','Global','International (ex-US)') or r['unit']!='USD million' or not math.isfinite(r['value']) or r['value']<0: raise ValueError('Financial grain')
        c=next(c for c in d['profileIntelligence']['clients'] if c['name']==r['name'])
        if {**{k:v for k,v in r.items() if k!='name'},'source':'accountability:'+r['source']} not in c['financials']: raise ValueError('Financial profile mismatch')
    f=a['fiscal']
    if f['source'] not in a['sources'] or [r[0] for r in f['concentration']]!=list(range(2021,2026)): raise ValueError('Fiscal lineage')
    if any(len(r)!=5 or not 0<=r[2]<=r[4]<=100 or not 0<=r[1]<=r[3] for r in f['concentration']): raise ValueError('Fiscal measure')
    if f['concentration'][-1]!=[2025,18603,56,19526,59] or f['total_2025']!=32942: raise ValueError('Fiscal reconciliation')
    if sum(r[1] for r in f['ownership_2025'])!=32942 or sum(r[2] for r in f['ownership_2025'])!=99: raise ValueError('Fiscal ownership')
