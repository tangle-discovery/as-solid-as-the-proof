"""Visits every caption, story and open question at each screen size with the drawing switched off, and reports words over words or off the screen. Needs playwright + chromium. usage: check_words.py [page.html] 390x844 1440x900 ..."""
import sys,os,pathlib,shutil
HERE=pathlib.Path(__file__).resolve().parent; pg=next((a for a in sys.argv[1:] if a.endswith(".html")),"index.html"); sizes=[a for a in sys.argv[1:] if not a.endswith(".html")] or ["390x844","1440x900"]; bad=0
from playwright.sync_api import sync_playwright
JS="""(()=>{const S=__ship,out=[],T=[];for(const c of S.captions)T.push(['record '+c.name.slice(0,30),c.s+.1]);for(const v of S.past)T.push(['story '+(v.year||'')+' '+v.line.slice(0,24),v.s+.3]);if(S.FL)for(const e of S.FL.EVT)T.push(['flight '+e[1],S.REC+S.PRE+S.FL.inv(e[0])+.15]);if(S.EDGE)for(let j=-1;j<=S.ASK.length+1;j++)T.push(['edge '+j,S.FEND+4+j*S.QS+.5]);
 const vis=e=>{let v=e,o=1;while(v&&v!==document.body){const c=getComputedStyle(v);o*=+c.opacity;if(c.visibility==='hidden'||c.display==='none'||v.hidden)o=0;v=v.parentElement}return o>.3};
 for(const[n,t]of T){S.jump(Math.min(t,S.TOTAL));S.step(1,.001);const R=[];for(const q of['#date','#say','#sub','#flt div','#flt p','#flt svg','#voice','#key button','#more','#play','#ticks span'])for(const e of document.querySelectorAll(q)){if(!vis(e))continue;let r=e.getBoundingClientRect();if(q!=='#flt svg'&&q!=='#play'&&q!=='#voice'){const g=document.createRange();g.selectNodeContents(e);r=g.getBoundingClientRect()}if(r.width>2&&r.height>2)R.push([q,r,e])}
  for(let i=0;i<R.length;i++){const a=R[i][1];if(a.left<-1||a.right>innerWidth+1||a.top<-1||a.bottom>innerHeight+1)out.push([n,R[i][0]+' off screen']);for(let j=i+1;j<R.length;j++){if(R[i][0]===R[j][0]&&R[i][0]==='#ticks span')continue;const b=R[j][1],x=Math.min(a.right,b.right)-Math.max(a.left,b.left),y=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top),slack=(R[i][0]==='#date')?9:3;if(x>3&&y>slack&&!R[i][2].contains(R[j][2]))out.push([n,`${R[i][0]} over ${R[j][0]} ${Math.round(x)}x${Math.round(y)}`])}}}
 return [T.length,out]})()"""
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for a in sizes:
        W,H=map(int,a.split('x')); p=b.new_page(viewport=dict(width=W,height=H))
        p.add_init_script("window.__hold=1;for(const n of['drawElementsInstanced','drawArraysInstanced','drawElements','drawArrays'])WebGL2RenderingContext.prototype[n]=()=>{}")
        p.goto((HERE/pg).as_uri()); p.wait_for_function('window.__ship&&window.__ship.text',timeout=60000); p.add_style_tag(content='*{transition:none!important;animation:none!important}')
        n,o=p.evaluate(JS); G={}; bad+=len(o)
        for t,w in o: G.setdefault(w.rsplit(' ',1)[0],[]).append(t+' '+w.rsplit(' ',1)[1])
        print(f'== {a}: {n} moments, {len(o)} touches',flush=True)
        for k,v in G.items(): print('  ',k,len(v),v[:3],flush=True)
        p.close()
    sys.stdout.flush(); os._exit(bool(bad))
