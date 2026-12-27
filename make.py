#!/usr/bin/env python3
"""One data file in, one web page out.   python3 make.py vehicles/starship.json [-o page/index.html]
Python standard library only. Everything the page shows comes from the vehicle file (format: vehicles/README.md)."""
import json,sys,re,math,base64,gzip,struct,pathlib,datetime as dt
ROOT=pathlib.Path(__file__).resolve().parent
GR='ABCD'
def worst(*g): return max((x or 'D')[0] for x in g)
class Buf:
    def __init__(s): s.b=bytearray()
    def add(s,b):
        while len(s.b)%4: s.b.append(0)
        o=len(s.b); s.b+=b; return o
def packed(buf,V,F,L):
    lo=[min(v[k] for v in V) for k in range(3)]; s=[max(max(v[k] for v in V)-lo[k],1e-6) for k in range(3)]
    q=lambda v:[min(65535,max(0,round((v[k]-lo[k])/s[k]*65535))) for k in range(3)]
    fl=[i for f in F for i in f]; ve=[x for v in V for x in q(v)]; ln=[x for v in L for x in q(v)]
    return dict(lo=[round(x,5) for x in lo],s=[round(x,5) for x in s],v=[buf.add(struct.pack(f'<{len(ve)}H',*ve)),len(V)],i=[buf.add(struct.pack(f'<{len(fl)}H',*fl)),len(fl)],l=[buf.add(struct.pack(f'<{len(ln)}H',*ln)),len(L)])
def lathe(p,seg=48):
    """profile [[radius, z], ...] turned about the z axis"""
    V=[];F=[];L=[]; ring=lambda i,k:(p[i][0]*math.cos(2*math.pi*k/seg),p[i][0]*math.sin(2*math.pi*k/seg),p[i][1])
    bend=lambda i:0 if i in(0,len(p)-1) else abs(math.atan2(p[i][0]-p[i-1][0],p[i][1]-p[i-1][1])-math.atan2(p[i+1][0]-p[i][0],p[i+1][1]-p[i][1]))
    top=None
    for i in range(len(p)-1):                        # gentle bends share points, so they shade smooth; sharp corners get their own
        if top is None or bend(i)>.45: top=len(V); V+=[ring(i,k) for k in range(seg+1)]
        a=top; top=len(V); V+=[ring(i+1,k) for k in range(seg+1)]
        for k in range(seg):
            q=[a+k,a+k+1,top+k,top+k+1]
            if p[i][0]>1e-6: F.append((q[0],q[1],q[3]))
            if p[i+1][0]>1e-6: F.append((q[0],q[3],q[2]))
        for k in range(8): L+=[ring(i,k*seg/8),ring(i+1,k*seg/8)]
    for i in range(len(p)):
        if p[i][0]>1e-6 and (i in(0,len(p)-1) or bend(i)>.45): L+=[x for k in range(seg) for x in(ring(i,k),ring(i,k+1))]
    return V,F,L
def ears(p):
    """triangles that fill an outline, inward corners included"""
    A=sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p))); ix=list(range(len(p))) if A>0 else list(range(len(p)))[::-1]; T=[]
    cr=lambda a,b,c:(p[b][0]-p[a][0])*(p[c][1]-p[a][1])-(p[b][1]-p[a][1])*(p[c][0]-p[a][0])
    while len(ix)>3:
        for i in range(len(ix)):
            a,b,c=ix[i-1],ix[i],ix[(i+1)%len(ix)]
            if cr(a,b,c)>1e-12 and not any(cr(a,b,q)>=0 and cr(b,c,q)>=0 and cr(c,a,q)>=0 for q in ix if q not in(a,b,c)): T.append((a,b,c)); ix.pop(i); break
        else: ix.pop(0)
    return T+[tuple(ix)]
def prism(pts,h):
    n=len(pts); V=[];F=[];L=[]
    for z in(0,h): V+=[(x,y,z) for x,y in pts]
    E=ears(pts); F+=[(c,b,a) for a,b,c in E]+[(n+a,n+b,n+c) for a,b,c in E]
    for i in range(n):
        j=(i+1)%n; a=len(V); V+=[(*pts[i],0),(*pts[j],0),(*pts[j],h),(*pts[i],h)]; F+=[(a,a+1,a+2),(a,a+2,a+3)]
        L+=[(*pts[i],0),(*pts[j],0),(*pts[i],h),(*pts[j],h),(*pts[i],0),(*pts[i],h)]
    return V,F,L
def strut(a,b,r,seg=10):
    """a round bar from point a to point b"""
    d=[b[k]-a[k] for k in range(3)]; h=math.sqrt(sum(x*x for x in d)) or 1e-6; w=[x/h for x in d]; u=[0,0,1] if abs(w[2])<.9 else [1,0,0]
    x=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]]; l=math.sqrt(sum(q*q for q in x)); x=[q/l for q in x]; y=[w[1]*x[2]-w[2]*x[1],w[2]*x[0]-w[0]*x[2],w[0]*x[1]-w[1]*x[0]]
    V,F,L=lathe([[0,0],[r,0],[r,h],[0,h]],seg); m=lambda A:[tuple(a[k]+p[0]*x[k]+p[1]*y[k]+p[2]*w[k] for k in range(3)) for p in A]; L=[q for i in range(0,16,2) for q in((r*math.cos(i*math.pi/4),r*math.sin(i*math.pi/4),0),(r*math.cos(i*math.pi/4),r*math.sin(i*math.pi/4),h))][:8]; return m(V),F,m(L)
def primitive(s,where):
    t=s.get('type')
    try:
        if t=='lathe': return lathe(s['profile'],int(s.get('seg',48)))
        if t=='cyl': return lathe([[0,0],[s['r'],0],[s['r'],s['h']],[0,s['h']]],int(s.get('seg',24)))
        if t=='strut': return strut(s['from'],s['to'],s['r'])
        if t=='box':
            x,y,z=[a/2 for a in s['size']]; V,F,L=prism([(-x,-y),(x,-y),(x,y),(-x,y)],2*z); m=lambda A:[(a,b,c-z) for a,b,c in A]; return m(V),F,m(L)
        if t=='prism': return prism([tuple(p) for p in s['points']],s['h'])
    except KeyError as e: raise SystemExit(f'{where}: a "{t}" shape needs {e}')
    raise SystemExit(f'{where}: unknown shape type {t!r}. Use lathe, cyl, box, prism, strut or mesh.')
def main():
    a=[x for x in sys.argv[1:] if x!='-o']
    if not a: raise SystemExit(__doc__)
    src=pathlib.Path(a[0]).resolve(); out=pathlib.Path(a[1]).resolve() if len(a)>1 else ROOT/'page'/('index.html' if src.stem=='starship' else src.stem+'.html')
    try: v=json.loads(src.read_text())
    except json.JSONDecodeError as e: raise SystemExit(f'{src.name} is not valid JSON: line {e.lineno}, {e.msg}')
    
    for k in('flight','numbers'):
        if isinstance(v.get(k),dict) and 'file' in v[k]: v[k]=v[k]['file']
    side=lambda k:(json.loads((src.parent/v[k]).read_text()) if isinstance(v.get(k),str) and (src.parent/v[k]).exists() else v.get(k) if not isinstance(v.get(k),str) else None)
    buf=Buf(); lib=side('meshes'); M=[];mi={}; raw=base64.b64decode(lib['data']) if lib else b''
    def mesh(s,where):
        k=s['name'] if s['type']=='mesh' else json.dumps({x:s[x] for x in s if x in('type','profile','seg','r','h','size','points','from','to')})
        if k not in mi:
            if s['type']=='mesh':
                if not lib or k not in lib['meshes']: raise SystemExit(f'{where}: mesh "{k}" is not in the mesh file')
                m=lib['meshes'][k]; m=dict(lo=m['lo'],s=m['s'],v=[buf.add(raw[m['v'][0]:m['v'][0]+m['v'][1]*6]),m['v'][1]],i=[buf.add(raw[m['i'][0]:m['i'][0]+m['i'][1]*2]),m['i'][1]],l=[buf.add(raw[m['l'][0]:m['l'][0]+m['l'][1]*6]),m['l'][1]],n=k)
            else: m=packed(buf,*primitive(s,where))
            mi[k]=len(M); M.append(m)
        return mi[k]
    veh=[];fin=[];objs=[];core=[];text=[];steps=v.get('steps',[]); sid={s['id']:i for i,s in enumerate(steps)}
    ix=lambda l,x:(l.index(x) if x in l else (l.append(x) or len(l)-1))
    for n,p in enumerate(v['parts']):
        q=p.get('grades',{}); dg=worst(q.get('exists'),q.get('shape'),q.get('position')); core.append([p['name'],dg])
        text.append({k:x for k,x in p.items() if k not in('shapes','name')})
        for j,s in enumerate(p.get('shapes',[])):
            w=f'part "{p["id"]}", shape {j+1}'; m=mesh(s,w); day=s.get('appears') or p.get('appears') or v['start']; r=s.get('ring'); at=s.get('at',[0,0,0]); rot=s.get('rot',[0,0,0])
            if r: c=[(at[0]+r['r']*math.cos(t),at[1]+r['r']*math.sin(t),at[2],math.degrees(t),1) for t in(math.radians(r.get('start_deg',0)+360*i/r['n']) for i in range(r['n']))]
            else: c=[(*at,0,0)]
            for i,(x,y,z,t,_) in enumerate(c): objs.append([n,m,round(x,4),round(y,4),round(z,4),rot[0],rot[1],rot[2],ix(veh,s.get('on','vehicle')),ix(fin,s.get('finish',p.get('finish','steel'))),GR.index(s.get('draw',dg)),(1 if s.get('skin') else 0)+(2 if s.get('seam')=='inferred' else 0),day,sid.get(s.get('step') or p.get('step'),-1),s.get('id',''),round(t,3)])
    last=max([o[12] for o in objs]+[s.get('end') or s['start'] for s in steps]+[v['start']]); v.setdefault('launch',last+'T12:00:00Z'); v.setdefault('disclaimer',''); v.setdefault('tagline','')
    tr=side('flight'); rd=lambda o:{k:rd(x) for k,x in o.items()} if isinstance(o,dict) else [rd(x) for x in o] if isinstance(o,list) else float('%.5g'%o) if isinstance(o,float) else o
    if tr:
        sf=src.parent/str(v.get('flight') if isinstance(v.get('flight'),str) else '')
        sf=sf.parent/'seen.json'; sj=json.loads(sf.read_text()) if sf.is_file() else {}; seen=sj.get('intervals')
        if seen is not None:   # the pictures carry the broadcast's clock; the model may still run on planned times, so pin the two together where both show the same event
            E=tr['events']; pin=[(-99,-99),(45,45),(sj.get('separation_s',E.get('separation',0)),E.get('separation',0)),(600,600),(3000,3000),(sj.get('splash_s') or E.get('splashdown',1e6),E.get('splashdown',1e6))]
            def at(t):
                for (a,b),(c,d) in zip(pin,pin[1:]):
                    if t<=c: return round(b+(d-b)*(t-a)/(c-a),2)
                return pin[-1][1]
            tr['seen']=[[at(x['best_s']-1.5 if x.get('best_s') and x['grade']=='C' else x['from_s']),at(x['best_s']+1.5 if x.get('best_s') and x['grade']=='C' else x['to_s']),x['what'],x.get('camera',''),x.get('url',''),x.get('says',''),x.get('grade','')] for x in seen]
            tf=sf.parent/'telemetry_f12.json' if sf.is_file() else None   # figures read off those pictures; only the fully legible ones are shown
            if tf and tf.is_file(): tr['read']=[[at(p['clock_s']+.5),p['speed_kmh'],p['altitude_km'],p['url'],p['vehicle']] for p in json.loads(tf.read_text())['points'] if p.get('legible')=='clear' and p.get('speed_kmh') is not None and p['clock_s']>=0]
    if tr: tr=rd({k:tr[k] for k in('events','t_s','alt_km','speed_mps','downrange_km','accel_g','engines_booster','engines_ship','tile_surface_K','booster','seen','read') if k in tr})
    meta={k:v.get(k) for k in('id','name','tagline','disclaimer','height_m','start','launch','launch_words','tiles','critical_path','flight_shape','record_seconds','grade_words','cutaway')}
    fr=v.get('frontier') or []
    if isinstance(fr,str):
        f=src.parent/fr; fr=[json.loads(l) for l in f.read_text().splitlines() if l.strip()] if f.exists() else []
    fr=[r for r in fr if (r.get('meet') or {}).get('line')]; pid={p['id']:i for i,p in enumerate(v['parts'])}
    fd=ROOT/'frontier'/'figures' if isinstance(v.get('frontier'),str) else src.parent
    for r in fr:
        f=fd/f"{r.get('id')}.svg"
        if f.exists(): r['figure']=f.read_text().strip()
    voices=[dict(fig=r.get('figure') or '',kind=r['kind'],line=r['meet']['line'],head=r['meet'].get('head') or '',where=r['meet']['where'],year=r['meet'].get('year') or ''.join(re.findall(r'\d{4}',str(r.get('when') or ''))[:1]),part=pid.get(r['meet'].get('part') or r['meet']['where'],-1),moved=int(bool(r.get('moved'))),quiet=int(bool(r['meet'].get('quiet')))) for r in fr]
    head=dict(voices=voices,meta=meta,veh=veh,fin=fin,meshes=M,objs=objs,parts=core,ids=[p['id'] for p in v['parts']],steps=[[s['name'],s['start'],s.get('end') or s['start'],s.get('grade','D'),int(bool(s.get('guessed'))),s.get('url') or '',s.get('source') or '',int(bool(s.get('key')))] for s in steps],flight=tr)
    body=dict(parts=text,numbers=side('numbers'),measured=side('measured'),frontier=fr)
    z=lambda b:base64.b64encode(gzip.compress(b,9,mtime=0)).decode(); js=lambda o:json.dumps(o,separators=(',',':'),ensure_ascii=False).encode()
    h=(ROOT/'page/shell.html').read_text()
    for k,x in(('%%HEAD%%',z(js(head))),('%%MESH%%',z(bytes(buf.b))),('%%TEXT%%',z(js(body)))): h=h.replace(k,x)
    hero=ROOT/f'page/poster/{src.stem}-hero.webp'; h=h.replace('%%HERO%%','data:image/webp;base64,'+base64.b64encode(hero.read_bytes()).decode() if hero.exists() else 'data:,')   # a rendered picture of the whole machine to open on, if there is one
    h=h.replace('%%BODY%%',' class="'+' '.join((['day'] if head.get('flight') else [])+(['hero'] if hero.exists() else []))+'"')   # daylight before the script runs
    esc=lambda s:str(s or '').replace('&','&amp;').replace('<','&lt;')
    for k in('name','tagline','disclaimer'): h=h.replace('%%'+k.upper()+'%%',esc(v.get(k)))
    for w in(('tall','wide') if not hero.exists() else ()):   # a film (or one picture) of the opening, and a small still of its first moment that is painted before anything else is read
        f=ROOT/f'page/poster/{src.stem}-{w}-still.webp'; f=f if f.exists() else ROOT/f'page/poster/{src.stem}-{w}.webp'; h=h.replace(f'%%STILL_{w.upper()}%%','data:image/webp;base64,'+base64.b64encode(f.read_bytes()).decode() if f.exists() else 'data:,')
        f=ROOT/f'page/poster/{src.stem}-{w}.webp'; h=h.replace(f'%%POSTER_{w.upper()}%%','data:image/webp;base64,'+base64.b64encode(f.read_bytes()).decode() if f.exists() and f.with_name(f.stem+'-still.webp').exists() else '')
    for k in('STILL_WIDE','STILL_TALL','POSTER_WIDE','POSTER_TALL'): h=h.replace(f'%%{k}%%','data:,' if k[0]=='S' else '')
    out.write_text(h); tri=sum(M[o[1]]['i'][1]//3 for o in objs if o[10]<2); print(f'{out.name}: {len(h)/1e6:.2f} MB, {len(core)} parts, {len(objs)} pieces, {tri:,} triangles of steel, {sum(M[o[1]]["l"][1]//2 for o in objs):,} lines')
if __name__=='__main__': main()
