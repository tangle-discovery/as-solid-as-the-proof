"""Draws the figure for the seam result from the numbers in parts/. python3 frontier/edge/figure.py out.svg"""
import json,pathlib,sys
H=pathlib.Path(__file__).resolve().parent; N=json.load(open(H/'neighbours.json'))['by_pressure']; R={(r['dent_walls'],r['bar']):-r['neighbours_pct'] for r in N if r.get('neighbours_pct') is not None}
D=[(2.,'2 walls deep','#d3e2fd'),(1.,'1 wall','#86aef2'),(.5,'half a wall','#4f7fd6')]
X=lambda b:90+b*34.5; Y=lambda p:182-p*3.55; o=[]
for p in(0,10,20,30,40): o.append(f'<path d="M90 {Y(p):.1f}H303" stroke="#ffffff{"40" if p==0 else "14"}"/><text x="337" y="{Y(p)+4:.1f}" text-anchor="end">{p}%</text>')
for b in(0,1,2,4,6): o.append(f'<text x="{X(b):.1f}" y="198" text-anchor="middle">{b}{" bar" if b==6 else ""}</text>')
o.append(f'<path d="M90 {Y(.7):.1f}H303" stroke="#ffb454" stroke-width="1.6" stroke-dasharray="5 4"/><text x="303" y="{Y(12.5):.1f}" text-anchor="end" fill="#ffcf94">we predicted 0.7% at most</text><path d="M262 {Y(11.3):.1f}V{Y(2.2):.1f}" stroke="#ffb45490"/>')
said=[]
for d,n,c in D:
    P=sorted((b,v) for (w,b),v in R.items() if w==d); said.append(f'{n}: '+', '.join(f'{v:.1f}% at {b} bar' for b,v in P if b in(0,1,2,6)))
    o.append(f'<path d="M'+'L'.join(f'{X(b):.1f} {Y(v):.1f}' for b,v in P)+f'" fill="none" stroke="{c}" stroke-width="2" stroke-linejoin="round"/>'+''.join(f'<circle cx="{X(b):.1f}" cy="{Y(v):.1f}" r="{4 if b in(0,1,2,4,6) else 2.6}" fill="{c}" stroke="#0a0e14" stroke-width="2"><title>{n}, {b} bar: {v:.1f}% weaker</title></circle>' for b,v in P))
    o.append(f'<text x="80" y="{Y(P[0][1])+4:.1f}" text-anchor="end" fill="#eef3fa">{n}</text>')
s=f'<svg viewBox="0 0 340 218" role="img" aria-label="Strength lost to the neighbouring seams, one ring apart, against gas pressure. {"; ".join(said)}. We had predicted 0.7% at most." font-family="system-ui,sans-serif" font-size="11.5" fill="#aeb9c6"><text x="2" y="12" fill="#eef3fa">Strength a dented seam loses to its neighbours</text>{"".join(o)}<text x="196" y="214" text-anchor="middle">gas pressure in the tank</text></svg>'
pathlib.Path(sys.argv[1]).write_text(s); print(len(s),'bytes;',' | '.join(said))
