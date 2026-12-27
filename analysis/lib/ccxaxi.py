"""Code one: CalculiX 2.x, 8-node axisymmetric quads (CAX8), follower pressure, small or large displacement."""
import os, subprocess, tempfile, re
import numpy as np, gmsh, axigeo
def run(geo, args, E, nu, p, fix_z="fix", pin=("pin",), end=None, nlgeom=False, axis=None, steps=.25, preload=None):
    """end: (name, traction Pa along +z)."""
    names = geo("quad", *args); X, EL, BD = axigeo.get(); gmsh.finalize()
    # orientation: positive area
    a = X[EL[:, 0]]; bb = X[EL[:, 1]]; c = X[EL[:, 2]]
    neg = ((bb-a)[:, 0]*(c-a)[:, 1]-(bb-a)[:, 1]*(c-a)[:, 0]) < 0
    EL[neg] = EL[neg][:, [0, 3, 2, 1, 7, 6, 5, 4]]
    face = {}
    for e, n in enumerate(EL):
        for f, (i, j) in enumerate(((0, 1), (1, 2), (2, 3), (3, 0))): face[frozenset((n[i], n[j]))] = (e+1, f+1)
    d = tempfile.mkdtemp(prefix="ccx"); o = open(f"{d}/j.inp", "w"); w = lambda s: o.write(s+"\n")
    w("*NODE,NSET=NALL")
    for i, x in enumerate(X): w(f"{i+1},{max(x[0], 0):.12g},{x[1]:.12g},0")
    w("*ELEMENT,TYPE=CAX8,ELSET=EALL")
    for i, n in enumerate(EL): w(f"{i+1},"+",".join(str(k+1) for k in n))
    w(f"*MATERIAL,NAME=M\n*ELASTIC\n{E},{nu}\n*SOLID SECTION,ELSET=EALL,MATERIAL=M\n*BOUNDARY")
    for n in np.unique(BD[fix_z]): w(f"{n+1},2,2")
    if axis:
        for n in np.unique(BD[axis]): w(f"{n+1},1,1")
    w("*STEP"+(",NLGEOM,INC=200" if nlgeom else "")); w("*STATIC"+(f"\n{steps},1.,1e-6,{steps}" if nlgeom else "")); w("*DLOAD")
    for nm, ed in BD.items():
        if nm.startswith("pin") or nm == "step":
            for q in ed: e, f = face[frozenset((q[0], q[1]))]; w(f"{e},P{f},{p:.9g}")
    if end:
        for q in BD[end[0]]: e, f = face[frozenset((q[0], q[1]))]; w(f"{e},P{f},{-end[1]:.9g}")
    w("*NODE FILE,OUTPUT=2D,FREQUENCY=1000\nU\n*EL FILE,OUTPUT=2D,FREQUENCY=1000\nS\n*END STEP"); o.close()
    r = subprocess.run(["ccx", "-i", "j"], cwd=d, capture_output=True, text=True, env={**os.environ, "OMP_NUM_THREADS": os.environ.get("OMP_NUM_THREADS", "2")})
    U, S = frd(f"{d}/j.frd", len(X))
    if S is None: raise RuntimeError(r.stdout[-800:])
    subprocess.run(["rm", "-rf", d])
    return X, BD, U, S, len(EL)       # S: rr, zz, hoop, rz
def frd(fn, n):
    U = S = None; cur = None
    for l in open(fn):
        if l.startswith(" -4"):
            cur = l.split()[1]
            if cur == "DISP": U = np.zeros((n, 3)); T = U
            elif cur == "STRESS": S = np.zeros((n, 6)); T = S
            else: T = None
        elif l.startswith(" -1") and cur and T is not None:
            k = int(l[3:13])-1
            if k < n: T[k] = [float(l[13+12*i:25+12*i]) for i in range(T.shape[1])]
        elif l.startswith(" -3"): cur = None
    return U, (S[:, :4] if S is not None else None)
def edge_nodes(BD, name): return np.unique(BD[name])
def surface(X, S, ids, along="z"):
    """hoop, meridional, von Mises on a traction-free or pressurised face"""
    rr, zz, hh, rz = S[ids].T; m = (rr+zz)/2; q = np.hypot((rr-zz)/2, rz); I, II = m+q, m-q
    mer = np.where(abs(I) > abs(II), I, II); vm = np.sqrt(.5*((rr-zz)**2+(zz-hh)**2+(hh-rr)**2)+3*rz**2)
    return hh, mer, vm
