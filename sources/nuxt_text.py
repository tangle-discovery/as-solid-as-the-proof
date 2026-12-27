"""Turn a saved Ringwatchers page (Nuxt payload) into plain text. usage: nuxt_text.py page.html > page.txt"""
import re,sys,json,html
s=open(sys.argv[1]).read()
a=json.loads(re.search(r'<script[^>]*__NUXT_DATA__[^>]*>(.*?)</script>',s,re.S).group(1))
def r(i,d=0):
    if d>14 or not isinstance(i,int) or i<0: return None
    v=a[i]
    if isinstance(v,dict): return {k:r(x,d+1) for k,x in v.items()}
    if isinstance(v,list):
        if v and isinstance(v[0],str) and v[0] in('ShallowReactive','Reactive','Ref'): return r(v[1],d+1)
        return [r(x,d+1) for x in v]
    return v
for o in a:
    if isinstance(o,dict) and 'blocks' in o and 'time' in o:
        for b in r(a.index(o))['blocks']:
            dt=b.get('data') or {}
            def w(x):
                if isinstance(x,str): 
                    if x.strip(): print(html.unescape(re.sub('<[^>]+>','',x)))
                elif isinstance(x,list): [w(y) for y in x]
                elif isinstance(x,dict): [w(x[k]) for k in x if k in('text','caption','content','items','file','url','credit','title','description')]
            print('['+str(b.get('type'))+']',end=' '); w(dt); 
        break
