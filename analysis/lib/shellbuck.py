"""Buckling of a plain cylinder: hand formula with NASA SP-8007 knockdown, and CalculiX S8R shell panel (code one)."""
import math, os, subprocess, tempfile, numpy as np
def classical(E, nu, R, t): return E*t/R/math.sqrt(3*(1-nu**2))
def knock(rt): return 1-.901*(1-math.exp(-math.sqrt(rt)/16))           # SP-8007 (1968) eq 5, r/t < 1500
_P = [.015, .02, .04, .06, .1, .2, .4, .6, 1, 2, 4, 10]; _D = [.022, .030, .050, .068, .090, .135, .175, .200, .220, .245, .250, .250]   # figure 6, printed page 15, read by eye
def dgamma(p, E, rt):
    x = p/E*rt**2; return 0. if x <= 0 else (float(np.interp(math.log(max(x, 1e-9)), np.log(_P), _D)) if x > .015 else .022*x/.015)
def allowable(E, nu, R, t, p=0.): return E*t/R*(knock(R/t)/math.sqrt(3*(1-nu**2))+dgamma(p, E, R/t))
def ccx(E, nu, R, t, ne=6, waves=5, nc=None):
    """panel of whole half-waves long, same arc width, symmetry on all four edges; returns critical axial stress"""
    hw = math.pi*math.sqrt(R*t)/(12*(1-nu**2))**.25; L = waves*hw; nz = ne*waves; na = nc or nz; ph = L/R; o = []; nid = {}; w = o.append; w("*NODE,NSET=NALL")
    for j in range(2*nz+1):
        for i in range(2*na+1):
            if i % 2 and j % 2: continue
            nid[i, j] = len(nid)+1; a = ph*i/2/na; w(f"{nid[i,j]},{R*math.cos(a):.10g},{R*math.sin(a):.10g},{L*j/2/nz:.10g}")
    w("*ELEMENT,TYPE=S8R,ELSET=E"); k = 0
    for j in range(0, 2*nz, 2):
        for i in range(0, 2*na, 2): k += 1; w(f"{k},"+",".join(str(nid[a, b]) for a, b in ((i, j), (i+2, j), (i+2, j+2), (i, j+2), (i+1, j), (i+2, j+1), (i+1, j+2), (i, j+1))))
    st = lambda nm, L_: (w(f"*NSET,NSET={nm}"), [w(str(x)) for x in L_])
    st("BOT", [nid[i, 0] for i in range(2*na+1)]); st("TOP", [nid[i, 2*nz] for i in range(2*na+1)]); st("SA", [nid[0, j] for j in range(2*nz+1)]); st("SB", [nid[2*na, j] for j in range(2*nz+1)])
    w(f"*MATERIAL,NAME=M\n*ELASTIC\n{E},{nu}\n*SHELL SECTION,ELSET=E,MATERIAL=M\n{t}\n*TRANSFORM,NSET=NALL,TYPE=C\n0,0,0,0,0,1"); ref = nid[na, 2*nz] if (na, 2*nz) in nid else nid[0, 2*nz]; w("*EQUATION")
    for i in range(2*na+1):
        n = nid[i, 2*nz]
        if n != ref: w(f"2\n{n},3,1.,{ref},3,-1.")
    w("*BOUNDARY\nBOT,3,3\nBOT,4,5\nTOP,4,5\nSA,2,2\nSB,2,2\nSA,6,6\nSB,6,6")
    F = 1e6*t*L; w(f"*STEP\n*BUCKLE\n3\n*CLOAD\n{ref},3,{-F:.8g}\n*NODE FILE\nU\n*END STEP"); d = tempfile.mkdtemp(prefix="bk"); open(f"{d}/j.inp", "w").write("\n".join(o)+"\n")
    r = subprocess.run(["ccx", "-i", "j"], cwd=d, capture_output=True, text=True, env={**os.environ, "OMP_NUM_THREADS": os.environ.get("OMP_NUM_THREADS", "2")}); L_ = open(f"{d}/j.dat").read().split("\n"); v = [float(l.split()[1]) for l in L_ if len(l.split()) == 2 and l.split()[0].isdigit()]; subprocess.run(["rm", "-rf", d])
    if not v: raise RuntimeError(r.stdout[-600:])
    return v[0]*1e6, k
def fen_specs(E, nu, R, t, waves=5, ns=((2, 30), (2, 60))):
    hw = math.pi*math.sqrt(R*t)/(12*(1-nu**2))**.25; return [dict(R=R, t=t, L=waves*hw, E=E, nu=nu, nt=a, nz=b) for a, b in ns]
