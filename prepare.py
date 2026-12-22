"""Joins UNHCR refugee stocks to UCDP deaths. Run: python3 prepare.py  (needs pandas, pyreadr)"""
import json, math
from pathlib import Path
import pandas as pd, pyreadr
R = Path(__file__).parent; RAW = R/'data_raw'
Y0, Y1 = 1989, 2025                      # years covered by UCDP v26.1
MIN_PEAK = 600_000                       # selection rule: refugee peak of at least this size...
PEAK_AFTER = 1992                        # ...reached after this year, so the build-up is observed
MIN_DEST = 100                           # smaller origin-destination-year cells are folded together
years = list(range(Y0, Y1+1))

# ---------- UCDP: one deaths-per-country-per-year table ----------
NAME = {'Syria':'SYR','Afghanistan':'AFG','Ukraine':'UKR','South Sudan':'SSD','Sudan':'SDN','Iraq':'IRQ',
 'Rwanda':'RWA','Myanmar (Burma)':'MMR','DR Congo (Zaire)':'COD','Somalia':'SOM','Bosnia-Herzegovina':'BIH',
 'Burundi':'BDI','Liberia':'LBR','Central African Republic':'CAF'}
# Rows UCDP lists under several countries have no per-country split. Each is given to ONE country:
# interstate wars to the main battlefield, massacres to where the actor mainly operated.
ACTOR = {'NPFL':'LBR','ULIMO':'LBR','LURD':'LBR','Janjaweed':'SDN','Government of Sudan':'SDN','Al-Shabaab':'SOM',
 'Government of Syria':'SYR','Government of Myanmar (Burma)':'MMR','Taleban':'AFG','LeJ':'AFG','ALiR':'COD',
 'Government of Burundi':'BDI','CNDD':'BDI','CNDD-FDD':'BDI','Palipehutu-FNL':'BDI','Government of Iraq':'IRQ',
 'Government of Uganda':'COD','ADF':'COD','FPR':'RWA','Government of DR Congo (Zaire)':'COD',
 'Serbian Republic of Bosnia-Herzegovina':'BIH','Serbian irregulars, Serbian Republic of Bosnia-Herzegovina':'BIH',
 'Government of Croatia':'BIH','Government of Russia (Soviet Union)':'UKR'}
def assign(r):
    locs = [x.strip() for x in str(r.location).split(',')]
    if len(locs) == 1: return NAME.get(locs[0])
    if r.kind == 'state-based':
        for c in ('Afghanistan','Ukraine','Iraq'):
            if c in locs: return NAME[c]
        return None
    if r.kind == 'one-sided':
        a = r.actor_name
        if a == 'Government of Rwanda': return 'RWA' if r.year <= 1994 else 'COD'   # later killings were in Zaire/DRC
        c = ACTOR.get(a)
        return c if c in {NAME.get(l) for l in locs} else None
    if 'Syria' in locs: return 'SYR'
    if 'Liberia' in locs: return 'LBR'
    if 'South Sudan' in locs: return 'SSD'
    if locs == ['Afghanistan','Pakistan']: return 'AFG'
    return None
d = pd.concat([pd.read_csv(RAW/f).assign(kind=k) for f,k in
  (('state-based-conflicts.csv','state-based'),('one-sided-violence.csv','one-sided'),('non-state-conflicts.csv','non-state'))])
d['iso'] = d.apply(assign, axis=1)
touch = d[d.location.apply(lambda l: any(x.strip() in NAME for x in str(l).split(',')))]
lost = touch[touch.iso.isna()]
print(f'deaths touching the candidates: {touch.deaths_best.sum():,}; not assignable, left out: {lost.deaths_best.sum():,} ({lost.deaths_best.sum()/touch.deaths_best.sum():.1%})')
print(lost.groupby(lost.actor_name.fillna(lost.side_a)).deaths_best.sum().sort_values(ascending=False).head(6).to_dict())
D = d.dropna(subset='iso').groupby(['iso','year'])[['deaths_low','deaths_best','deaths_high']].sum()

# ---------- UNHCR: refugee stocks by origin, destination, year ----------
p = pyreadr.read_r(str(RAW/'population.rda'))['population']
p['year'] = p.year.astype(int)
p = p[p.year.between(Y0,Y1) & (p.coo_iso != p.coa_iso)]
tot = p.groupby(['coo_iso','year']).refugees.sum().unstack(fill_value=0)
ok = [i for i in tot.index if tot.loc[i].max()>=MIN_PEAK and tot.loc[i].idxmax()>PEAK_AFTER]
print('selected by rule:', ok, '| peak too early:', [i for i in tot.index if tot.loc[i].max()>=MIN_PEAK and i not in ok])
assert set(ok)-{'UNK'} == set(NAME.values()), set(ok)^set(NAME.values())
ok = [i for i in ok if i!='UNK']

W = {c['cca3']:c for c in json.load(open(RAW/'world_countries.json')) if c['cca3']!='UNK'}   # UNK is Kosovo here but 'unknown' at UNHCR
# Distances run capital to capital (Natural Earth); country centres would put Russia 4,000 km from Ukraine.
CAP = {}
for c in sorted(json.load(open(RAW/'capitals.json')), key=lambda c: not c['main']): CAP.setdefault(c['iso'], (c['lat'], c['lon']))
def km(a,b):
    (p1,l1),(p2,l2) = [[math.radians(v) for v in CAP.get(x, W[x]['latlng'])] for x in (a,b)]
    return round(6371*2*math.asin(math.sqrt(math.sin((p2-p1)/2)**2+math.cos(p1)*math.cos(p2)*math.sin((l2-l1)/2)**2)))
LABEL = {'COD':'DR Congo','CAF':'Central African Rep.','BIH':'Bosnia & Herz.','MMR':'Myanmar'}
out, flat = [], []
for o in ok:
    q = p[p.coo_iso==o]; g = q.groupby(['coa_iso','year']).refugees.sum().unstack(fill_value=0).reindex(columns=years, fill_value=0)
    nb = set(W[o]['borders'])
    dest, small = [], [0]*len(years)
    for c,row in g.iterrows():
        v = [int(x) for x in row]
        keep = [x if x>=MIN_DEST and c in W else 0 for x in v]
        small = [s+x-k for s,x,k in zip(small,v,keep)]
        if any(keep):
            i = next(k for k,x in enumerate(keep) if x); j = max(k for k,x in enumerate(keep) if x)
            dest.append(dict(c=c, n=W[c]['name']['common'], km=km(o,c), nb=int(c in nb), s=i, v=keep[i:j+1]))
        for y,x in zip(years,v):
            if x: flat.append((o,c,y,x,int(c in nb)))
    near = [int(sum(g.loc[c,y] for c in g.index if c in nb)) for y in years]
    allr = [int(g[y].sum()) for y in years]
    dd = D.loc[o].reindex(years, fill_value=0)
    best = [int(x) for x in dd.deaths_best]
    pk = allr.index(max(allr)); win = range(max(0,pk-10), pk+1)
    dk = max(win, key=lambda k: best[k])                     # deadliest year in the decade up to the refugee peak
    half = next((k for k in range(pk+1,len(years)) if allr[k] <= allr[pk]/2), None)
    out.append(dict(iso=o, name=LABEL.get(o,W[o]['name']['common']), near=near, all=allr, d=best,
        lo=[int(x) for x in dd.deaths_low], hi=[int(x) for x in dd.deaths_high],
        pk=pk, dk=dk, half=half, small=small, ret=int(q.returned_refugees.sum()), dest=dest))
    print(f"{o} refugees peak {years[pk]} {allr[pk]:>9,} | deadliest {years[dk]} {best[dk]:>8,} | lag {pk-dk} | halved {years[half] if half else '-'} | 2025: {allr[-1]/allr[pk]:.0%} | neighbours at peak {near[pk]/allr[pk]:.0%} | biggest rise {years[max(range(1,37),key=lambda k:allr[k]-allr[k-1])]} | max deaths yr {years[best.index(max(best))]} | dest {len(dest)} folded {max(small):,}")
json.dump(dict(y0=Y0,y1=Y1,o=out), open(R/'data/data.json','w'), separators=(',',':'), ensure_ascii=False)
pd.DataFrame(flat,columns=['origin','destination','year','refugees','is_neighbour']).to_csv(R/'data/refugees_tidy.csv',index=False)
D.loc[ok].reset_index().to_csv(R/'data/deaths_tidy.csv',index=False)
print('no capital, centre used:', sorted({q['c'] for x in out for q in x['dest']}-set(CAP)))
print('pooled neighbour share at peak', sum(x['near'][x['pk']] for x in out)/sum(x['all'][x['pk']] for x in out), 'rows', len(flat), 'dest', len({f[1] for f in flat}))

# ---------- Robustness: does the lag finding survive other choices? ----------
def lag(key, win):
    r = []
    for o in out: pk=o['pk']; r.append(pk-max(range(max(0,pk-win),pk+1), key=lambda k:o[key][k]))
    return r
rob = pd.DataFrame([dict(estimate=n, window=w, crises_with_lag=sum(v>0 for v in lag(k,w)), max_lag=max(lag(k,w))) for k,n in (('lo','low'),('d','best'),('hi','high')) for w in (5,10,15)])
rob.to_csv(R/'data/robustness.csv', index=False); print(rob.to_string(index=False))
