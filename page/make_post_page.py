#!/usr/bin/env python3
"""page/index.html in, page/starship-framed.html out: the same page for sites that show it inside a sealed frame, with no storage and no network.
python3 page/make_post_page.py
Three changes, nothing else: a line that forbids the page any network, the two calls that remember your claims between visits are gone, and it tells the frame how tall it wants to be."""
import pathlib
H = pathlib.Path(__file__).resolve().parent; t = (H/"index.html").read_text()
def swap(a, b):
    global t
    if t.count(a) != 1: raise SystemExit(f"expected once, found {t.count(a)} times: {a[:70]}")
    t = t.replace(a, b)
swap('<meta charset="utf-8">', '<meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; script-src \'unsafe-inline\'; img-src data:; font-src data:; media-src data: blob:">')
swap('JSON.parse(localStorage.getItem(ce)||"{}")', '{}')
swap('try{localStorage.setItem(ce,JSON.stringify(Ot))}catch{}', '')
swap('</body>', '<script>{const f=()=>{const w=innerWidth;if(w)parent.postMessage({type:"disco-resize",height:Math.max(200,Math.min(900,Math.round(w*(w<400?2.1:w<700?1.6:.64))))},"*")};let w0=innerWidth;f();addEventListener("load",f);setTimeout(f,1500);addEventListener("resize",()=>{if(innerWidth!==w0){w0=innerWidth;f()}})}</script></body>')
for bad in ("localStorage", "sessionStorage", "indexedDB", "fetch(", "XMLHttpRequest", "WebSocket", "EventSource", "importScripts", "import(", "<form", "<iframe", "<object", "<base", "window.open", 'src="http', 'href="http'):
    if bad in t: raise SystemExit(f"the page still holds {bad!r}")
(H/"starship-framed.html").write_text(t); print("page/starship-framed.html", len(t.encode()), "bytes")
