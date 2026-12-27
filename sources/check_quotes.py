#!/usr/bin/env python3
"""Check the evidence record. Exits 1 if any quote is not in its saved source text, a claim breaks the grading rules,
or a grade in parts.csv is not backed by claims.jsonl. Page texts are copyrighted and not in the repository: without them
the quotes are skipped and counted, and the other checks still run. fetch_sources.py downloads them.   usage: python3 sources/check_quotes.py"""
import json, csv, re, sys, html, pathlib
H=pathlib.Path(__file__).resolve().parent; ORDER='ABCD'
J=lambda p:[json.loads(l) for l in open(p,encoding='utf8') if l.strip()]
src={s['id']:s for s in J(H/'sources.jsonl')}; claims=J(H/'claims.jsonl'); bad=[]; cache={}; OK=('V3','S39/B19')
for k,s in src.items():
    if s.get('official') and not s.get('about'): bad.append(f'source {k}: official, but does not say which vehicle it is about')
    if s['kind'] in('photo','video') and s.get('b_from') not in('photo','render'): bad.append(f'source {k}: must say photo or render')
def norm(t):
    t=html.unescape(t).replace('\\u2019','’')
    t=re.sub(r'<[^>]+>','',t).translate(str.maketrans('’‘“”–\u00a0','\'\'""- '))
    return re.sub(r'\s+',' ',t).strip()
def strings(o):
    if isinstance(o,str): yield o
    elif isinstance(o,dict):
        for v in o.values(): yield from strings(v)
    elif isinstance(o,list):
        for v in o: yield from strings(v)
def text(s):
    if s not in cache:
        p=H/src[s]['text']; raw=p.read_text(encoding='utf8',errors='replace') if p.exists() else None
        if raw is None: cache[s]=None; return None
        if p.suffix=='.json': raw='\n'.join(strings(json.loads(raw)))
        cache[s]=norm(raw or '')
    return cache[s]
n=skipped=0
for i,c in enumerate(claims,1):
    w=f"claim {i} {c['part_id']}/{c['claim']}"; g=c['grade']; s=c.get('source_id')
    if g not in ORDER: bad.append(w+': bad grade'); continue
    if g=='D' and not s: continue
    if s not in src: bad.append(w+': unknown source'); continue
    k=src[s]['kind']
    if k in('photo','video'):
        if g=='A': bad.append(w+': a photo cannot give A')
        if g=='B' and c.get('b_from')!=src[s].get('b_from'): bad.append(w+': b_from must match the source')
        if g=='B' and not re.search(r'scale: .*error',c.get('measurement','')): bad.append(w+': B needs a scale and an error')
    else:
        if not c.get('quote'): bad.append(w+': no quote'); continue
        n+=1
        body=text(s)
        if body is None: skipped+=1; n-=1
        elif norm(c['quote']) not in body: bad.append(w+f": quote not in {src[s]['text']}: {c['quote'][:90]!r}")
        if g=='B': bad.append(w+': B needs a photo or video')
        if g=='A' and not src[s].get('official'): bad.append(w+': A needs an official source')
    if g=='A' and src[s].get('about') not in OK: bad.append(w+': A needs a source about V3 or S39/B19')
    if g=='C' and not(c.get('reasoning') and c.get('alternative')): bad.append(w+': C needs reasoning and an alternative')
for r in csv.DictReader(open(H.parent/'parts.csv',encoding='utf8')):
    G={}; near=set()
    for k in('exists','count','shape','position','material'):
        gs=[c['grade'] for c in claims if c['part_id']==r['id'] and c['claim']==k]
        G[k]=min(gs,key=ORDER.index) if gs else 'D'
        if r[k+'_grade']!=G[k]: bad.append(f"parts.csv {r['id']}: {k} is {r[k+'_grade']}, claims say {G[k]}")
    for k in('exists','shape','position'):
        if G[k]=='B':
            f={c['b_from'] for c in claims if c['part_id']==r['id'] and c['claim']==k and c['grade']=='B'}; near.add('photo' if 'photo' in f else 'render')
    if r['b_basis']!=' and '.join(sorted(near)): bad.append(f"parts.csv {r['id']}: b_basis wrong")
    if r['overall_grade']!=max((G['exists'],G['shape'],G['position']),key=ORDER.index): bad.append(f"parts.csv {r['id']}: overall grade wrong")
have=sum(v is not None for v in cache.values())
if skipped: print(f"skipped: {'no saved texts' if not have else str(len(cache)-have)+' saved texts missing'}, run fetch_sources.py ({skipped} quotes not checked)")
print(f'{n} quotes checked against {have} saved texts; {len(claims)} claims; {len(bad)} problems')
for b in bad: print('  '+b)
sys.exit(1 if bad else 0)
