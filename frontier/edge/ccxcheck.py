"""Second method: CalculiX. A curved panel of C3D20R solids, one through the wall, from one seam to the next, one half wave wide, built with the dent in it. Step 1 is a large-displacement
solution under pressure and most of the squeeze; step 2 asks how much more squeeze it takes to buckle. Repeated until the extra is under 1 percent."""
import json, math, os, re, subprocess, sys, tempfile, shutil, numpy as np; H = os.path.dirname(os.path.abspath(__file__))
E, NU, R, t = 200e9, .3, 4.5, .00397; NCL = E*t*t/R/math.sqrt(3*(1-NU**2))
def g(x, L, width=1.):                         # dent, summed over the seams at 0, L, 2L ...
    b = math.pi/(2.44*math.sqrt(R*t))/width; o = 0.
    for m in (range(-6, 8) if L else (0,)): y = b*abs(x-m*(L or 0)); o = o+np.exp(-y)*(np.cos(y)+np.sin(y))
    return o
def solve(d, p, L, n, s0, nz, na, length=None):
    H_ = L or length; ph = math.pi/n; o = []; w = o.append; nid = {}; w("*NODE,NSET=NALL")
    zs = np.linspace(0, 1, 2*nz+1); zs = zs*H_ if L else H_*(.35*zs+.65*zs**3); zs[1::2] = (zs[:-1:2]+zs[2::2])/2; r = R-d*t*np.array([g(z, L) for z in zs])
    for j in range(2*nz+1):
        for i in range(2*na+1):
            for m in range(3):
                if (i % 2)+(j % 2)+(m % 2) > 1: continue
                nid[i, j, m] = len(nid)+1; a = ph*i/2/na; rr = r[j]+t*(m-1)/2; w(f"{nid[i,j,m]},{rr*math.cos(a):.12g},{rr*math.sin(a):.12g},{zs[j]:.12g}")
    w("*ELEMENT,TYPE=C3D20R,ELSET=E"); k = 0; c8 = ((0, 0, 0), (2, 0, 0), (2, 2, 0), (0, 2, 0)); up = lambda c: tuple((x[0], x[1], 2) for x in c); mid = lambda a, b: tuple((x+y)//2 for x, y in zip(a, b))
    lo = ((0, 0, 0), (0, 2, 0), (2, 2, 0), (2, 0, 0)) ; hi = up(lo); order = list(lo)+list(hi)+[mid(lo[x], lo[(x+1) % 4]) for x in range(4)]+[mid(hi[x], hi[(x+1) % 4]) for x in range(4)]+[mid(lo[x], hi[x]) for x in range(4)]
    flip = np.linalg.det(np.array([np.subtract(lo[1], lo[0]), np.subtract(lo[2], lo[1]), np.subtract(hi[0], lo[0])]) @ np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]])) < 0
    if flip: lo = (lo[0], lo[3], lo[2], lo[1]); hi = up(lo); order = list(lo)+list(hi)+[mid(lo[x], lo[(x+1) % 4]) for x in range(4)]+[mid(hi[x], hi[(x+1) % 4]) for x in range(4)]+[mid(lo[x], hi[x]) for x in range(4)]
    for j in range(0, 2*nz, 2):
        for i in range(0, 2*na, 2):
            k += 1; L20 = [str(nid[i+a, j+b_, m]) for a, b_, m in order]; w(f"{k},"+",".join(L20[:10])+","); w(",".join(L20[10:]))
    def st(nm, L_): w(f"*NSET,NSET={nm}"); [w(str(x)) for x in L_]
    st("BOT", [v for (i, j, m), v in nid.items() if j == 0]); top = [v for (i, j, m), v in nid.items() if j == 2*nz]; st("SA", [v for (i, j, m), v in nid.items() if i == 0]); st("SB", [v for (i, j, m), v in nid.items() if i == 2*na]); ref = nid[0, 2*nz, 0]
    w(f"*MATERIAL,NAME=M\n*ELASTIC\n{E},{NU}\n*SOLID SECTION,ELSET=E,MATERIAL=M\n*TRANSFORM,NSET=NALL,TYPE=C\n0,0,0,0,0,1\n*EQUATION")
    for v in top:
        if v != ref: w(f"2\n{v},3,1.,{ref},3,-1.")
    w("*BOUNDARY\nBOT,3,3\nSA,2,2\nSB,2,2"); F = NCL*R*ph
    w(f"*STEP,NLGEOM,INC=60\n*STATIC\n.5,1.\n"+(f"*DLOAD\nE,P1,{p*1e5:.8g}\n" if p else "")+f"*CLOAD\n{ref},3,{-F*s0:.10g}\n*NODE FILE\nU\n*END STEP\n*STEP,PERTURBATION\n*BUCKLE\n4\n*CLOAD\n{ref},3,{-F*.01:.10g}\n*NODE FILE\nU\n*END STEP")
    T = tempfile.mkdtemp(prefix="edge"); open(f"{T}/j.inp", "w").write("\n".join(o)+"\n"); q = subprocess.run(["ccx", "-i", "j"], cwd=T, capture_output=True, text=True, env={**os.environ, "OMP_NUM_THREADS": os.environ.get("OMP_NUM_THREADS", "1")})
    v = [float(l.split()[1]) for l in open(f"{T}/j.dat") if len(l.split()) == 2 and l.split()[0].isdigit()] if os.path.exists(f"{T}/j.dat") else []; shutil.rmtree(T)
    if not v: raise RuntimeError(q.stdout[-700:])
    return s0+.01*min((x for x in v), key=lambda x: (x < 0, abs(x))), v, k
def strength(d, p, L, n, start, nz, na, length=None, thinner=1.):
    global t, NCL
    if thinner != 1: t = .00397/thinner; NCL = E*t*t/R/math.sqrt(3*(1-NU**2)); p, L, n, length = p/thinner**2, L and L/thinner**.5, n*thinner**.5, length and length/thinner**.5   # same shell equation, thinner wall
    """climb from below. Each solve gives s0 and how much more squeeze (gap) it needs. CalculiX does not say when s0 is already past buckling: the gap then stops
    shrinking (it sits near 0.0098, or jumps). So a gap that fails to shrink as it should closes the bracket. Answer: straight line through the last two good points."""
    good, s0, log, hi = [], start, [], None
    for _ in range(14):
        try: s, v, k = solve(d, p, L, n, s0, nz, na, length); g = min((x for x in v if x > 0), default=99.)*.01
        except RuntimeError: g, k = 99., None
        log.append([round(s0, 5), round(g, 5)]); print(d, p, L, n, log[-1], file=sys.stderr, flush=True)
        if good and (g > good[-1][1]-.9*(s0-good[-1][0]) or g > 1): hi = s0; s0 = (good[-1][0]+hi)/2
        else: good.append((s0, g)); s0 = min(s0+.35*g, (s0+hi)/2 if hi else 9)
        if good[-1][1] < .003 or (hi and hi-good[-1][0] < .003): break
    (a, ga), (b, gb) = good[-2] if len(good) > 1 else good[-1], good[-1]; r = b+gb*(b-a)/(ga-gb) if ga > gb else b+gb
    return dict(depth=d, thinner=thinner, bar=p, spacing_m=L, waves_round=n, strength=round(min(r, hi or 9), 4), bracket=[round(b, 4), hi and round(hi, 4)], elements=nz*na, solves=len(log), log=log)
if __name__ == "__main__":
    out = []
    for a in json.load(open(sys.argv[1])): r = strength(**a); out.append(r); print(json.dumps(r), flush=True); json.dump(out, open(sys.argv[2], "w"))
