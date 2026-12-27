"""Axisymmetric cross-sections meshed with gmsh. mismatch: two offset cylinders. dome: ellipsoidal dome lapped inside a straight hull that carries on past it.
kind 'quad' = structured 8-node quads (CalculiX); 'tri' = unstructured 6-node triangles (FEniCSx). Coordinates (r, z)."""
import gmsh, math
import numpy as np

def _setup(name):
    gmsh.initialize() if not gmsh.isInitialized() else None
    gmsh.option.setNumber("General.Verbosity", 0); gmsh.model.add(name)

class B:
    def __init__(s, kind): s.kind, s.P, s.L, s.S, s.tag = kind, {}, {}, [], {}
    def pt(s, r, z, h=0.):
        k = (round(r, 9), round(z, 9))
        if k not in s.P: s.P[k] = gmsh.model.geo.addPoint(r, z, 0, h)
        return s.P[k]
    def line(s, a, b, n=0, g=1., h=(0, 0), curve=None, name=None):
        """a->b; n elements with growth g (quads). name: boundary label."""
        pa, pb = s.pt(*a, h[0]), s.pt(*b, h[1])
        if (pa, pb) in s.L: return s.L[pa, pb]
        if (pb, pa) in s.L: return -s.L[pb, pa]
        t = gmsh.model.geo.addSpline([pa]+[gmsh.model.geo.addPoint(r, z, 0, hh) for r, z, hh in curve]+[pb]) if curve else gmsh.model.geo.addLine(pa, pb)
        s.L[pa, pb] = t
        if s.kind == "quad": gmsh.model.geo.mesh.setTransfiniteCurve(t, n+1, "Progression", g)
        if name: s.tag.setdefault(name, []).append(t)
        return t
    def surf(s, ls, corners=None):
        c = gmsh.model.geo.addCurveLoop(ls); f = gmsh.model.geo.addPlaneSurface([c]); s.S.append(f)
        if s.kind == "quad": gmsh.model.geo.mesh.setTransfiniteSurface(f, "Left", corners or []); gmsh.model.geo.mesh.setRecombine(2, f)
    def done(s):
        gmsh.model.geo.synchronize(); gmsh.model.addPhysicalGroup(2, s.S, 1, "solid"); names = {}
        for i, (k, v) in enumerate(s.tag.items()): gmsh.model.addPhysicalGroup(1, [abs(x) for x in v], 10+i, k); names[k] = 10+i
        gmsh.option.setNumber("Mesh.SecondOrderIncomplete", 1 if s.kind == "quad" else 0)
        gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 1)
        gmsh.model.mesh.generate(2); gmsh.model.mesh.setOrder(2)
        return names

def mismatch(kind, m, R, t, e, L):
    """m = elements through the thickness"""
    _setup("mm"); b = B(kind); nz = int(20*m); g = 1.15**(2/m); hs = t/m
    a0, a1, a2, a3 = R-e/2-t/2, R+e/2-t/2, R-e/2+t/2, R+e/2+t/2
    nmid = max(1, round(m*(a2-a1)/t)); nout = max(1, m-nmid); h = (hs, hs*4)
    b.surf([b.line((a1, 0), (a2, 0), nmid, h=(hs, hs)), b.line((a2, 0), (a2, -L), nz, g, h), b.line((a2, -L), (a1, -L), nmid, h=(4*hs, 4*hs), name="fix"), -b.line((a1, 0), (a1, -L), nz, g, h, name="pin")] )
    b.surf([b.line((a2, 0), (a3, 0), nout, h=(hs, hs)), b.line((a3, 0), (a3, -L), nz, g, h, name="outer_a"), b.line((a3, -L), (a2, -L), nout, h=(4*hs, 4*hs), name="fix"), -b.line((a2, 0), (a2, -L), nz, g, h)])
    b.surf([b.line((a1, 0), (a2, 0), nmid), b.line((a2, 0), (a2, L), nz, g, h, name="outer_b"), b.line((a2, L), (a1, L), nmid, h=(4*hs, 4*hs), name="end"), -b.line((a1, 0), (a1, L), nz, g, h)])
    b.surf([b.line((a0, 0), (a1, 0), nout, h=(hs, hs), name="step"), b.line((a1, 0), (a1, L), nz, g, h), b.line((a1, L), (a0, L), nout, h=(4*hs, 4*hs), name="end"), -b.line((a0, 0), (a0, L), nz, g, h, name="pin")])
    return b.done()

def dome_curve(a, b, off, n=160):
    ph = np.linspace(0, math.pi/2, n+1); r, z = a*np.cos(ph), b*np.sin(ph); nr, nz = np.cos(ph)/a, np.sin(ph)/b; q = np.hypot(nr, nz)
    return r+off*nr/q, z+off*nz/q

def dome(kind, m, R, t, td, depth, lap, L, S):
    """hull mid radius R wall t; dome wall td, mid-surface ellipse (R-t/2-td/2, depth) from z=0 up; lap joint fused over -lap<z<0."""
    _setup("dome"); b = B(kind); ri, ro = R-t/2, R+t/2; di = ri-td; hs = t/m; h = (hs, 12*hs)
    # quad element sizes grow by g from the joint
    def nz(len_, h0, g): return max(2, int(math.log(1+len_*(g-1)/h0)/math.log(g)))
    g = 1.18**(2/m); n1, n2 = nz(L-lap, hs, g), nz(S, hs, g); nl = max(2, int(round(lap/hs)))
    b.surf([b.line((ri, -lap), (ro, -lap), m, h=(hs, hs)), b.line((ro, -lap), (ro, -L), n1, g, h, name="hull_out"), b.line((ro, -L), (ri, -L), m, h=(12*hs, 12*hs), name="fix"), -b.line((ri, -lap), (ri, -L), n1, g, h, name="pin_hull")])
    b.surf([b.line((ri, -lap), (ro, -lap), m), b.line((ro, -lap), (ro, 0), nl, h=(hs, hs), name="hull_out"), b.line((ro, 0), (ri, 0), m, h=(hs, hs)), -b.line((ri, -lap), (ri, 0), nl, h=(hs, hs))])
    b.surf([b.line((ri, 0), (ro, 0), m), b.line((ro, 0), (ro, S), n2, g, h, name="hull_out"), b.line((ro, S), (ri, S), m, h=(12*hs, 12*hs), name="top"), -b.line((ri, 0), (ri, S), n2, g, h, name="skirt_in")])
    b.surf([b.line((di, -lap), (ri, -lap), m, h=(hs, hs), name="pin_lapend"), b.line((ri, -lap), (ri, 0), nl), b.line((ri, 0), (di, 0), m, h=(hs, hs)), -b.line((di, -lap), (di, 0), nl, h=(hs, hs), name="pin_dome")])
    am = ri-td/2; ro_, zo_ = dome_curve(am, depth, td/2); ri_, zi_ = dome_curve(am, depth, -td/2)
    hh = lambda z, r: min(40*hs, hs+.08*math.hypot(z, ri-r)); arc = depth+R
    hm = .1/m; arc = np.hypot(np.diff(ro_), np.diff(zo_)).sum(); gg = 1+(hm-hs)/arc; nd = max(4, int(round(math.log(hm/hs)/math.log(gg))))   # keep each element's sagitta well under its thickness
    cO = [(r, z, hh(z, r)) for r, z in zip(ro_[1:-1], zo_[1:-1])]; cI = [(r, z, hh(z, r)) for r, z in zip(ri_[1:-1], zi_[1:-1])]
    b.surf([b.line((di, 0), (ri, 0), m), b.line((ri, 0), (0, depth+td/2), nd, gg, h, cO, name="dome_out"), b.line((0, depth+td/2), (0, depth-td/2), m, h=(12*hs, 12*hs), name="axis"), -b.line((di, 0), (0, depth-td/2), nd, gg, h, cI, name="pin_dome")])
    return b.done()

def get():
    """nodes, element connectivity, boundary edges per physical name"""
    tag, X, _ = gmsh.model.mesh.getNodes(); X = X.reshape(-1, 3)[:, :2]; idx = {int(t): i for i, t in enumerate(tag)}
    et, _, en = gmsh.model.mesh.getElements(2); ne = {9: 6, 16: 8}[int(et[0])]
    EL = np.vectorize(idx.get)(en[0].astype(int)).reshape(-1, ne); BD = {}
    for d, p in gmsh.model.getPhysicalGroups(1):
        L = []
        for c in gmsh.model.getEntitiesForPhysicalGroup(1, p):
            _, _, n = gmsh.model.mesh.getElements(1, c); L.append(np.vectorize(idx.get)(n[0].astype(int)).reshape(-1, 3))
        BD[gmsh.model.getPhysicalName(1, p)] = np.vstack(L)
    return X, EL, BD
