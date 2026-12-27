"""Two AI agents, m1 and m2, measured the same list without seeing each other's numbers. How far apart were they? Writes comparison.json and comparison.md."""
import csv,json,re,pathlib
H=pathlib.Path(__file__).parent
def load(n):
    d={}
    for r in csv.DictReader(open(H/f'{n}.csv')):
        try: v=float(r['value_m'])
        except (TypeError,ValueError):
            m=re.match(r'[\d.]+',r['value_m'] or ''); v=float(m.group()) if m else None
        if v is not None: d.setdefault(r['id'],dict(name=r['name'],v=v,e=float(re.findall(r'[\d.]+',r['err_m'] or '0')[0]) if re.findall(r'[\d.]+',r['err_m'] or '') else 0.,src=r['image_or_video'],render='.mp4' in r['image_or_video'] or 'RENDER' in (r['method_note'] or '')))
    return d
a,b=load('m1'),load('m2'); rows=[]
# same id, different thing: m1's 5b is a second reading of the truss height, m2's 5b is the ring band; m1's 23 is the full tiled angle, m2's the half;
# m1's 14c is how high a chine reaches above the mount, m2's 14c the length of a long chine; m1's 30 is the tower above the mount ring, m2's 30 the tower from its base to the roof edge
for old,new in (('5b','5c'),('14c','14c above mount'),('30','30 above mount')):
    if old in a: a[new]=a.pop(old)
if '23' in a and a['23']['v']>120: a['23'].update(v=a['23']['v']/2,e=a['23']['e']/2)
for k in sorted(set(a)&set(b),key=lambda x:(int(re.match(r'\d+',x).group()),x)):
    x,y=a[k],b[k]; d=y['v']-x['v']; c=(x['e']**2+y['e']**2)**.5
    rows.append(dict(id=k,name=y['name'],m1=x['v'],e1=x['e'],m2=y['v'],e2=y['e'],diff=round(d,3),pct=round(100*d/x['v'],1) if x['v'] else None,within=abs(d)<=max(c*2,1e-9),m1_from='render' if x['render'] else 'photo',m2_from='render' if y['render'] else 'photo'))
only={n:[dict(id=k,**v) for k,v in s.items() if k not in o] for n,s,o in (('m1',a,b),('m2',b,a))}
json.dump(dict(rows=rows,only=only,n=len(rows),within=sum(r['within'] for r in rows)),open(H/'comparison.json','w'),indent=1)
with open(H/'comparison.md','w') as f:
    f.write(f"# Two AI agents, same list, no peeking\n\n{len(rows)} shared rows; {sum(r['within'] for r in rows)} agree within twice their combined stated error. Values in metres unless the name says otherwise.\n\n| id | what | m1 | m2 | apart | % | agree |\n|---|---|---|---|---|---|---|\n")
    for r in rows: f.write(f"| {r['id']} | {r['name']} | {r['m1']} ± {r['e1']} ({r['m1_from']}) | {r['m2']} ± {r['e2']} ({r['m2_from']}) | {r['diff']} | {r['pct']} | {'yes' if r['within'] else '**no**'} |\n")
    f.write('\nWeak rows: m2 distrusts its own row 4, because nobody knows which vehicle that picture shows. m1 calls its rows 28 and 29 low trust, because the distance to the tower is not known. Rows that only one of them measured are in `comparison.json` under `only`.\n')
print(len(rows),'shared,',sum(r['within'] for r in rows),'agree'); [print(r['id'],r['name'][:50],r['m1'],r['m2'],r['pct'],r['within']) for r in rows]
