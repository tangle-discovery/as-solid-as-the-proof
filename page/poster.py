"""The picture shown while the 3D loads, taken from the page itself. A vehicle with a flight gets a moving one: ten seconds of its climb. Needs playwright + chromium. usage: poster.py [vehicle id] [wide|tall]"""
import sys,io,base64,pathlib,shutil
from playwright.sync_api import sync_playwright; from PIL import Image
H=pathlib.Path(__file__).parent; a=[x for x in sys.argv[1:] if x not in('wide','tall')]; v=a[0] if a else 'starship'; only=[x for x in sys.argv[1:] if x in('wide','tall')]
pg=H/('index.html' if v=='starship' else v+'.html'); (H/'poster').mkdir(exist_ok=True); FPS,SEC=8,10
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for n,w,h in(('tall',420,908),('wide',1000,625)):
        if only and n not in only: continue
        p=b.new_page(viewport=dict(width=w,height=h)); p.add_init_script('window.__hold=1'); p.goto(pg.as_uri()); p.wait_for_function('window.__ship&&window.__ship.text',timeout=90000)
        moves=p.evaluate('!!__ship.FL'); F=[]
        for k in range(FPS*SEC if moves else 1):
            u=p.evaluate(f"(()=>{{__ship.step(1,{1/FPS if k else .001});return document.querySelector('#c').toDataURL('image/png')}})()"); F.append(Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB'))
            if F[-1].convert('L').getextrema()[1]<120: raise SystemExit(f'{n} frame {k} came out blank. Run it again.')
        f=H/f'poster/{v}-{n}.webp'
        if moves: i=F[0].copy(); i.thumbnail((640,640)); i.save(H/f'poster/{v}-{n}-still.webp',quality=70,method=6)   # painted first
        if moves: F[0].save(f,save_all=True,append_images=F[1:],duration=1000//FPS,loop=0,quality=46,method=4,minimize_size=False)
        else: F[0].save(f,quality=68,method=6)
        print(f.name,len(F),'frames',f.stat().st_size); p.close()
    b.close()
