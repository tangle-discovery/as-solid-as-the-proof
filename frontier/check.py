"""Checks frontier rows. python3 frontier/check.py [file ...]   Default: frontier.jsonl. With FRONTIER_TEXTS set to the folder of saved source texts, every quote must be found in its text."""
import json,os,re,sys,pathlib,csv
R=pathlib.Path(__file__).resolve().parent.parent; T=os.environ.get('FRONTIER_TEXTS'); norm=lambda s:re.sub(r'[\W_]+','',s,flags=re.U).lower()
parts={r['id'] for r in csv.DictReader(open(R/'parts.csv'))}; EV={'launch','maxq','engine-out','staging','boostback','ship-burn','coast','payload','entry','belly','flip','splashdown','edge'}
NEED={'craft':(),'settled':('how',),'disputed':('sides','separates'),'lost':('lost_how','looked'),'open':('tried','stopped','settles','looked')}; bad=0;quotes=0;found=0;seen=set()
def err(i,m):
    global bad; bad+=1; print(f'{i}: {m}')
def src(i,s):
    global quotes,found
    for k in('title','url','quote'):
        if not s.get(k): err(i,f'source without {k}')
    if s.get('lang','en') not in('en','') and not s.get('english'): err(i,'foreign quote without our translation')
    quotes+=1
    if T and s.get('quote'):
        f=pathlib.Path(T)/f"{s.get('text')}.txt"
        if not f.exists(): return err(i,f'no saved text for "{s.get("title")}"')
        t=norm(f.read_text(errors='ignore')); q=[norm(x) for x in re.split(r'\[?\.\.\.\]?|…',s['quote']) if norm(x)]
        if all(x in t for x in q): found+=1
        else: err(i,'quote not in saved text: '+s['quote'][:90])
for f in sys.argv[1:] or [R/'frontier.jsonl']:
    for n,l in enumerate(open(f),1):
        if not l.strip(): continue
        try: r=json.loads(l)
        except Exception as e: err(f'{f} line {n}',e); continue
        i=r.get('id') or f'line {n}'
        if i in seen: err(i,'id used twice')
        seen.add(i)
        if r.get('kind') not in NEED: err(i,'unknown kind'); continue
        for k in('claim','physics','model','source','meet','doubt')+NEED[r['kind']]:
            if not r.get(k): err(i,f'missing {k}')
        m=r.get('model') or {}
        if m.get('verdict') not in('agrees','disagrees','cannot say'): err(i,'model verdict')
        if m.get('file') and not (R/m['file'].split('#')[0].split(' ')[0].split(',')[0]).exists(): err(i,f'model file {m["file"]} not here')
        w=(r.get('meet') or {}).get('where','')
        if w not in parts|EV and not re.fullmatch(r'\d{4}-\d\d-\d\d',w): err(i,f'meet.where "{w}" is not a part, a moment or a date')
        if len((r.get('meet') or {}).get('line','').split())>22: err(i,'line too long')
        for s in [r.get('source')]+(r.get('more') or [])+[x.get('source') for x in r.get('sides') or []]:
            if s: src(i,s)
        if re.search(r'/home/|~/|[\w.]+@[\w.]+\.\w',l): err(i,'path or address in the row')
print(f'{len(seen)} rows, {quotes} quotes, {found if T else "none"} found in saved texts, {bad} problems'); sys.exit(bool(bad))
