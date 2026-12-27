#!/usr/bin/env python3
"""Write dossier.json: for every part, the proof behind each grade, what would settle it, and what else it could be.
settle and alt are written by hand in record_dossier.txt; proof is read from claims.jsonl.
usage: python3 sources/build_dossier.py [--check]     --check only tests the file on disk against a fresh build"""
import csv, json, pathlib, re, sys
H=pathlib.Path(__file__).resolve().parent; ORDER='ABCD'; ROWS=('exists','count','shape','position','material')
J=lambda n:[json.loads(l) for l in open(H/n,encoding='utf8')]
src={s['id']:s for s in J('sources.jsonl')}; urls={s['url'] for s in src.values()}; bypart={}
for c in J('claims.jsonl'): bypart.setdefault(c['part_id'],[]).append(c)
parts=list(csv.DictReader(open(H.parent/'parts.csv',encoding='utf8'))); bad=[]
text={}
for n,l in enumerate(open(H/'record_dossier.txt',encoding='utf8'),1):
    if l[0]=='#' or not l.strip(): continue
    f=[x.strip() for x in l.split('|')]
    if len(f)!=3 or f[0] in text: bad.append(f'record_dossier.txt line {n}: wrong shape or repeated id'); continue
    text[f[0]]=f[1:]
WHO={'older vehicles, not V3':'about older vehicles','all versions':'about all versions','later V3 vehicle':'about a later V3 vehicle','Starship in general':'about Starship in general','Block 2 ship, not V3':'about the previous version','a planned later vehicle':'about a planned later vehicle'}
def cap(t): return t[:1].upper()+t[1:]
def says(c,s):
    v=c['value']; k=c['claim']
    if s['kind'] in('photo','video'):
        m=re.sub(r',?\s*(11 May 2026 photo)?;? ?scale:.*','',c['measurement']).strip(' ;,.')
        m=re.sub(r'\s*\(m[12] rows? [^)]*\)','',m)
        m=re.sub(r'\bm[12] rows? [\w, ]+?(?: and \w+| to \w+)?(?=[.,;]|$)[.,;]?\s*|,? at 1\.0 s|, perspective corrected by m2 and recounted by the skeptic','',m).strip(' ;,.')
        same=v=='yes' or c['claim']=='exists' and len(m)>12
        t='. '.join(cap(x) for x in ([] if same else [v])+([m] if m else [])) or cap(v)
        if s.get('b_from')=='render': t+=" (SpaceX's computer image, not a photo)"
        return t+'.'
    who=s['publisher']; about=WHO.get(s.get('about','')); q=re.sub(r'\s+',' ',c['quote']).strip().rstrip('.,;')
    if re.search(r'\d+ (m|t) / ',q): return f'{who} gives these figures: {v}.'
    t=f"{who}{', '+about+',' if about else ''} writes: \"{q}\"."
    if k!='exists' and c['grade']=='C' and v not in('yes',): t+=f' We read this as: {v}.'
    return t
def build():
    out={}
    for p in parts:
        i=p['id']; settle,alt=text.get(i,['','']); proof=[]
        for k in ROWS:
            cs=sorted((c for c in bypart.get(i,[]) if c['claim']==k and c['source_id']),key=lambda c:(ORDER.index(c['grade']),c.get('b_from')=='render'))
            if not cs: continue
            c=cs[0]; s=src[c['source_id']]
            kind='photo' if s['kind']=='photo' else 'measurement' if s['kind']=='video' else 'filing' if s['publisher']=='FAA' or s['id']=='sx-prospectus' else 'statement' if s.get('official') else 'report'
            proof.append({'for':k,'kind':kind,'title':s['title'],'url':s['url'],'date':s.get('date'),'says':says(c,s)})
        out[i]=dict(settle=settle,alt=alt,proof=proof)
    # the hull skin, ring by ring: number 1 is the lowest; heights in metres above the engine exits
    M={r['id']:float(r['value_m']) for r in csv.DictReader(open(H.parent/'measure'/'m2.csv',encoding='utf8')) if r['id'] in('3','6')}
    z=72-M['6']; R=[]
    for n in range(35,0,-1):
        h=1.81 if n==35 else M['3']; R.append(dict(n=n,z0=round(z-h,2),z1=round(z,2),seen=n>=2,grade='B' if n>=2 else 'C')); z-=h
    out['booster.skin.ring']['rings']=R[::-1]
    out['ship.skin.ring']['rings']=[dict(n=n,z0=round(72+(n-1)*M['3'],2),z1=round(72+n*M['3'],2),seen=n==1,grade='B' if n==1 else 'C') for n in range(1,22)]
    return out
def check(d):
    P={p['id']:p for p in parts}
    bad.extend(f'{i}: missing from the dossier' for i in P.keys()-d.keys()); bad.extend(f'{i}: not in parts.csv' for i in (d.keys()|text.keys())-P.keys())
    for i in P.keys()&d.keys():
        g=P[i]['overall_grade']; e=d[i]
        if not e['settle']: bad.append(f'{i}: settle is empty')
        if g in 'CD' and not e['alt']: bad.append(f'{i}: grade {g} needs an alternative')
        if g in 'AB' and e['alt']: bad.append(f'{i}: grade {g} should have no alternative')
        have={x['for'] for x in e['proof']}
        for k in ROWS:
            if P[i][k+'_grade']!='D' and k not in have: bad.append(f'{i}: {k} is graded {P[i][k+"_grade"]} without proof')
        for x in e['proof']:
            if x['url'] not in urls: bad.append(f'{i}: {x["url"]} is not in sources.jsonl')
            if x['date'] and not re.fullmatch(r'\d{4}-\d\d-\d\d',x['date']): bad.append(f'{i}: bad date {x["date"]}')
            if not x['says'] or '{' in x['says']: bad.append(f'{i}: bad text for {x["for"]}')
        if re.search(r'leak|trespass|insider|confidential',e['settle'],re.I): bad.append(f'{i}: asks for something we must not ask for')
new=build(); f=H/'dossier.json'
if '--check' in sys.argv:
    d=json.loads(f.read_text(encoding='utf8')) if f.exists() else {}
    if d!=new: bad.append('dossier.json is out of date: run build_dossier.py')
else: d=new; f.write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
check(d); print(len(d),'parts,',sum(len(e['proof']) for e in d.values()),'proofs,',sum(not e['proof'] for e in d.values()),'parts without any;',len(bad),'problems')
for b in bad: print('  '+b)
sys.exit(bool(bad))
