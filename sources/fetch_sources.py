#!/usr/bin/env python3
"""Download the page texts that check_quotes.py reads into sources/raw/ (git-ignored: most are copyrighted).
usage: python3 sources/fetch_sources.py [--force] [source_id ...]
Waits 3 s between requests and keeps files already there. PDFs need pypdf or pdftotext. Pages change:
a new hash is reported, not an error, and check_quotes.py then says which quotes are gone."""
import sys, json, re, gzip, time, html, hashlib, pathlib, subprocess, tempfile, shutil, urllib.request, urllib.parse
from html.parser import HTMLParser
H=pathlib.Path(__file__).resolve().parent; API='https://content.spacex.com/api/spacex-website/'
S=json.loads((H/'record_sources.json').read_text(encoding='utf8')); old=json.loads((H/'raw_hashes.json').read_text())
last=0; memo={}
def get(u):
    global last
    if u in memo: return memo[u]
    time.sleep(max(0,last+3-time.time()))
    try:
        with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'quote-check/1.0'}),timeout=90) as r: b=r.read(); memo[u]=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b
    finally: last=time.time()
    return memo[u]
def strings(o):
    if isinstance(o,str): yield o
    elif isinstance(o,dict):
        for v in o.values(): yield from strings(v)
    elif isinstance(o,list):
        for v in o: yield from strings(v)
plain=lambda t: html.unescape(re.sub(r'<[^>]+>','',t))
class Text(HTMLParser):
    def __init__(s): super().__init__(); s.out=[]; s.skip=0
    def handle_starttag(s,t,a): s.skip+=t in('script','style')
    def handle_endtag(s,t): s.skip-=t in('script','style') and s.skip>0
    def handle_data(s,d):
        if not s.skip and d.strip(): s.out.append(d)
def pdf(data):
    with tempfile.TemporaryDirectory() as d:
        p=pathlib.Path(d)/'a.pdf'; p.write_bytes(data)
        try:
            import pypdf; return '\n'.join(x.extract_text() or '' for x in pypdf.PdfReader(p).pages)
        except ImportError: pass
        if shutil.which('pdftotext'): return subprocess.run(['pdftotext',str(p),'-'],capture_output=True,text=True,check=True).stdout
    raise RuntimeError('install pypdf or pdftotext to read this PDF')
def vehicle_page():
    base='https://www.spacex.com/'; run=re.search(r'src="(runtime\.\w+\.js)"',get(base+'vehicles/starship').decode())[1]
    for n,h in re.findall(r'(\d+):"([0-9a-f]{16})"',get(base+run).decode()):
        if n==CHUNK: return '\n'.join(json.loads('"'+x+'"') for x in re.findall(r'"((?:[^"\\]|\\["\\/bfnrtu])*)"',get(f'{base}{n}.{h}.js').decode()))
    raise RuntimeError('the page script has moved')
CHUNK='2337'
def fetch(k,s):
    u=s['url']; t=s['text']
    if k=='sx-vehicle': return vehicle_page()
    if 'web.archive.org' in u: return '\n'.join(plain(y) for y in strings(json.loads(get(u.replace('/https','id_/https',1)))))
    if '/launches/' in u: return get(API+'missions/'+u.rsplit('/',1)[1]).decode()
    if '/updates#' in u:
        for x in json.loads(get(API+'updates')):
            if x['updateId']==u.split('#')[1]: return '\n'.join(plain(y) for y in strings(x))
        raise RuntimeError('update not found')
    if 'wikipedia.org' in u:
        q=json.loads(get('https://en.wikipedia.org/w/api.php?action=query&prop=extracts&explaintext=1&format=json&redirects=1&titles='+urllib.parse.quote(u.split('/wiki/')[1])))
        return '\n'.join(p['extract'] for p in q['query']['pages'].values())
    data=get(u)
    if data[:5]==b'%PDF-': return pdf(data)
    if 'ringwatchers.com' in u:
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/'a.html'; p.write_bytes(data)
            return subprocess.run([sys.executable,'-I',str(H/'nuxt_text.py'),str(p)],capture_output=True,text=True,check=True).stdout
    p=Text(); p.feed(data.decode('utf8','replace')); return '\n'.join(p.out)
sys.stdout.reconfigure(line_buffering=True)
force='--force' in sys.argv; want=[a for a in sys.argv[1:] if a[0]!='-']; bad=0
for k,s in S.items():
    if not s.get('text') or want and k not in want: continue
    f=H/s['text']
    if f.exists() and not force: print('have   ',k); continue
    try: t=fetch(k,s)
    except Exception as e: bad+=1; print('FAILED ',k,s['url'],'-',str(e)[:120]); continue
    f.parent.mkdir(parents=True,exist_ok=True); f.write_text(t,encoding='utf8')
    print('fetched',k,'' if hashlib.sha256(f.read_bytes()).hexdigest()==old.get(s['text'],{}).get('sha256') else '(not identical to our copy, which may be an extract)')
print(bad,'could not be fetched'); sys.exit(bool(bad))
