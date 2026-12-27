#!/usr/bin/env python3
"""Build claims.jsonl, sources.jsonl and parts.csv from record_parts.txt, record_claims.txt, record_sources.json.
A part's grades are read off its claims, never typed by hand. No claim means D."""
import json, csv, hashlib, pathlib, re
H=pathlib.Path(__file__).resolve().parent; ORDER='ABCD'
src=json.loads((H/'record_sources.json').read_text())
parts=[]
# {m1:14a} in a claim becomes that row of measure/m1.csv, value and error; {m2:7#} gives the bare value
M={m:{r['id']:r for r in csv.DictReader(open(H.parent/'measure'/f'{m}.csv',encoding='utf8'))} for m in('m1','m2')}
def fill(t):
    def f(k):
        r=M[k[1]][k[2]]; return r['value_m'] if k[3] else f"{r['value_m']} ± {r['err_m']} m"
    return re.sub(r'\{(m[12]):(\w+)(#?)\}',f,t)
OLD='Details come from earlier vehicles; V3 may differ.'
for l in (H/'record_parts.txt').read_text().splitlines():
    if l and l[0]!='#':
        f=[x.strip() for x in l.split('|')]; assert len(f)==10,l; parts.append(f)
ids={p[0] for p in parts}; claims=[]
for n,l in enumerate((H/'record_claims.txt').read_text().splitlines(),1):
    if not l or l[0]=='#': continue
    f=[fill(x.strip()) for x in l.split('|')]+['']*9
    names,kinds,val,g,label,s,q,why,alt=f[:9]
    split=set(k.strip() for k in kinds.split(','))<={'exists','count','shape','position','material'}
    for pid in names.split(','):
        assert pid in ids,(n,pid); assert s in src,(n,s)
        for k in (kinds.split(',') if split else [kinds]):
            c=dict(part_id=pid,claim=k.strip(),value=val,grade=g,label=label,source_id=s)
            photo=src[s]['kind'] in('photo','video')
            c['measurement' if photo else 'quote']=q.replace('\\n','\n')
            c['url']=src[s]['url']
            if photo: c['image_or_video']=src[s]['url'].rsplit('/',1)[-1]
            if g=='B': c['b_from']=src[s]['b_from']
            if why: c['reasoning']=why
            if g=='C': c['reasoning']=why or 'See quote.'; c['alternative']=alt or 'None we find credible.'
            claims.append(c)
rows=[]
for p in parts:
    i,name,count,mat,proc,mass,why,loc,held,acc=p
    mine=[c for c in claims if c['part_id']==i]
    def gr(k):
        gs=[c['grade'] for c in mine if c['claim']==k]
        return min(gs,key=ORDER.index) if gs else 'D'
    G={k:gr(k) for k in('exists','count','shape','position','material')}
    for k,g in G.items():
        if g=='D' and not any(c['claim']==k for c in mine):
            claims.append(dict(part_id=i,claim=k,value='unknown',grade='D',label='assumed',source_id=None,quote='',url='',reasoning='No public statement or usable photo found for V3.'))
    if G['material']=='D' and i!='ship.hs.tile-metal': mat=''
    if G['count']=='D' and count[:1].isdigit(): count=''
    def pick(k): # best grade; a photo of the real vehicle before a render
        cs=sorted((c for c in mine if c['claim']==k),key=lambda c:(ORDER.index(c['grade']),c.get('b_from')=='render')); return cs[0] if cs else None
    top={k:pick(k) for k in G}
    basis={top[k]['b_from'] for k in('exists','shape','position') if G[k]=='B'}
    ex=top['exists']
    if ex and ex['grade']=='C' and re.search('Block 2|older|Older|Booster 9|Ship 33',ex.get('reasoning','')+ex.get('alternative','')) and not re.search('[Oo]lder|[Ee]arlier|Block 2',why): why+=' '+OLD
    best=sorted((c for c in mine if c['claim'] in('exists','shape','position')),key=lambda c:(ORDER.index(c['grade']),c['claim']!='exists'))
    par='.'.join(i.split('.')[:-1])
    u=lambda x:x or 'unknown'
    rows.append(dict(id=i,name=name,count=u(count),material=u(mat),process=u(proc),supplier_part='none public',mass=u(mass),why_it_exists=why,
      located_by=u(loc),held_by=u(held),access=u(acc),vehicle={'ground':'ground'}.get(i.split('.')[0],i.split('.')[0]),parent=par if par!=i else '',
      exists_grade=G['exists'],count_grade=G['count'],shape_grade=G['shape'],position_grade=G['position'],material_grade=G['material'],
      overall_grade=max((G['exists'],G['shape'],G['position']),key=ORDER.index),source_url=best[0]['url'] if best else '',
      b_basis=' and '.join(sorted(basis)),**{k+'_url':top[k]['url'] if top[k] else '' for k in('exists','count','shape','position','material')},text_basis='our explanation'))
with open(H.parent/'parts.csv','w',newline='') as f:
    w=csv.DictWriter(f,rows[0].keys(),lineterminator='\n'); w.writeheader(); w.writerows(rows)
(H/'claims.jsonl').write_text(''.join(json.dumps(c,ensure_ascii=False)+'\n' for c in claims))
out=[]; hf=H/'raw_hashes.json'; hashes=json.loads(hf.read_text()) if hf.exists() else {}
for k,s in src.items():
    s=dict(id=k,**s); t=s.get('text')
    if t and (H/t).exists(): hashes[t]=dict(source_id=k,url=s['url'],bytes=(H/t).stat().st_size,sha256=hashlib.sha256((H/t).read_bytes()).hexdigest())
    if t in hashes: s['sha256']=hashes[t]['sha256']
    s['claims']=sum(c['source_id']==k for c in claims); out.append(s)
(H/'sources.jsonl').write_text(''.join(json.dumps(s,ensure_ascii=False)+'\n' for s in out))
hf.write_text(json.dumps({k:hashes[k] for k in sorted(hashes)},indent=1)+'\n')
from collections import Counter
print(len(rows),'parts;',len(claims),'claims')
print('claims by grade',dict(sorted(Counter(c['grade'] for c in claims).items())))
for k in('overall','exists','count','shape','position','material'): print(k,dict(sorted(Counter(r[k+'_grade'] for r in rows).items())))
