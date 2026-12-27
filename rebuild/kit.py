"""Parts kit. Every mesh is a closed solid: (V float array n x 3, F int array m x 3, outward faces). Metres. import with: from rebuild.kit import *"""
import json, math, os, pathlib, sys
import numpy as np, manifold3d as m3
from . import layout as L
OUT = pathlib.Path(os.environ.get("STARSHIP_OUT") or pathlib.Path(__file__).resolve().parent/"solids"); rad = math.radians
MATS = "skin steel weld machined cast forged tile tile_new tile_old felt paint_black paint_white paint_grey paint_tower galv rust concrete concrete_clad concrete_new asphalt soil copper brass rubber glass braid cable bell bell_hot insul plate red yellow wire lamp water plastic satellite section".split()
def _m(o): V = np.asarray(o.to_mesh().vert_properties[:, :3], float); return V, np.asarray(o.to_mesh().tri_verts, int)
def _o(m): return m3.Manifold(m3.Mesh(np.asarray(m[0], np.float32), np.asarray(m[1], np.uint32)))
# ---- placing: 4 x 4 matrices, combine with @
def T(x=0, y=0, z=0): M = np.eye(4); M[:3, 3] = x, y, z; return M
def Rot(axis, deg):
    c, s = math.cos(rad(deg)), math.sin(rad(deg)); M = np.eye(4); i, j = dict(x=(1, 2), y=(2, 0), z=(0, 1))[axis]; M[i, i] = M[j, j] = c; M[i, j] = -s; M[j, i] = s; return M
def S(x, y=None, z=None): return np.diag([x, x if y is None else y, x if z is None else z, 1.])
def ring(n, r, z=0, a0=0, span=360, ends=False): return [polar(a0+span*k/(n-1 if ends and n > 1 else n), r, z) for k in range(n)]
def polar(deg, r, z=0): return T(0, 0, z) @ Rot("z", deg) @ T(r)          # local +x points outward, local z up
def grid(nx, ny, nz, dx, dy, dz, at=(0, 0, 0)): return [T(at[0]+i*dx, at[1]+j*dy, at[2]+k*dz) for i in range(nx) for j in range(ny) for k in range(nz)]
def aim(p, q): # local z runs from p toward q, origin at p
    p, q = np.asarray(p, float), np.asarray(q, float); z = q-p; z /= np.linalg.norm(z); a = np.array([1., 0, 0]) if abs(z[0]) < .9 else np.array([0, 1., 0]); x = np.cross(a, z); x /= np.linalg.norm(x); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(z, x), z, p; return M
def move(m, M): V = m[0] @ M[:3, :3].T+M[:3, 3]; return (V, m[1][:, ::-1] if np.linalg.det(M[:3, :3]) < 0 else m[1])
def join(*ms):                                   # many closed solids as one mesh (no boolean)
    ms = [m for m in (ms[0] if len(ms) == 1 and isinstance(ms[0], list) else ms)]; o, V, F = 0, [], []
    for v, f in ms: V.append(v); F.append(np.asarray(f)+o); o += len(v)
    return np.vstack(V), np.vstack(F)
def union(*ms): return _m(m3.Manifold.batch_boolean([_o(m) for m in ms], m3.OpType.Add))
def cut(a, *bs): return _m(m3.Manifold.batch_boolean([_o(a)]+[_o(b) for b in bs], m3.OpType.Subtract))
# ---- shapes
def hull(points): return _m(m3.Manifold.hull_points(np.asarray(points, np.float32)))
def box(sx, sy, sz, c=(0, 0, 0), bevel=None):    # centred at c; every edge gets a small bevel unless bevel=0
    b = min(sx, sy, sz)*.08 if bevel is None else bevel; b = min(b, min(sx, sy, sz)*.45); h = np.array([sx, sy, sz])/2; P = []
    for i in (-1, 1):
        for j in (-1, 1):
            for k in (-1, 1):
                s = np.array([i, j, k]); 
                if b <= 0: P.append(s*h)
                else: P += [s*(h-np.array([b, b, 0])), s*(h-np.array([b, 0, b])), s*(h-np.array([0, b, b]))]
    return hull(np.array(P)+np.asarray(c, float))
def prism(poly, h, z=0, holes=(), centre=False):  # polygon in xy pulled up z by h; holes = list of polygons
    def ccw(p, up): p = np.asarray(p, float); a = np.sum(p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1]); return p if (a > 0) == up else p[::-1]
    c = m3.CrossSection([ccw(poly, True)]+[ccw(q, False) for q in holes]); m = _m(m3.Manifold.extrude(c, h)); return move(m, T(0, 0, z-(h/2 if centre else 0)))
def circle(r, n=24, c=(0, 0), a0=0): return [(c[0]+r*math.cos(2*math.pi*k/n+rad(a0)), c[1]+r*math.sin(2*math.pi*k/n+rad(a0))) for k in range(n)]
def rev(profile, n=48, a0=0, a1=360):            # closed profile [(r, z), ...] turned about z, whole or part turn
    p = np.asarray(profile, float); a = np.sum(p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1]); p = p if a > 0 else p[::-1]; m = _m(m3.Manifold.revolve(m3.CrossSection([p]), n, a1-a0)); return move(m, Rot("z", a0))
def cyl(r, h, n=24, z=0, bevel=None): b = min(r, h)*.1 if bevel is None else bevel; return rev([(0, z), (r-b, z), (r, z+b), (r, z+h-b), (r-b, z+h), (0, z+h)] if b > 0 else [(0, z), (r, z), (r, z+h), (0, z+h)], n)
def tube(r0, r1, h, n=32, z=0): return rev([(r0, z), (r1, z), (r1, z+h), (r0, z+h)], n)
def ball(r, n=24): return rev([(0, -r)]+[(r*math.cos(t), r*math.sin(t)) for t in np.linspace(-math.pi/2, math.pi/2, n//2+1)[1:-1]]+[(0, r)], n)
def torus(R_, r, n=48, k=10, a0=0, a1=360): return rev([(R_+r*math.cos(2*math.pi*i/k), r*math.sin(2*math.pi*i/k)) for i in range(k)], n, a0, a1)
def smooth(points, bend=.1, k=6):                # round every corner of a path with a bend of this radius
    P = [np.asarray(p, float) for p in points]; Q = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, w = a-b, c-b; lu, lw = np.linalg.norm(u), np.linalg.norm(w); u, w = u/lu, w/lw; ang = math.acos(np.clip(u@w, -1, 1))
        if ang > math.pi-.02: Q.append(b); continue
        t = min(bend/math.tan(ang/2), .48*lu, .48*lw); p, q = b+u*t, b+w*t; Q += [(1-s)**2*p+2*s*(1-s)*b+s*s*q for s in np.linspace(0, 1, k)]
    return Q+[P[-1]]
def sweep(section, path):                        # closed section [(u, v)] carried along a path of 3D points, ends capped
    P = np.asarray(path, float); keep = np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-6]; P = P[keep]; t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; s = np.asarray(section, float); a = np.sum(s[:, 0]*np.roll(s[:, 1], -1)-np.roll(s[:, 0], -1)*s[:, 1]); s = s if a > 0 else s[::-1]
    u = np.cross([0, 0, 1.] if abs(t[0][2]) < .9 else [1., 0, 0], t[0]); u /= np.linalg.norm(u); n = len(s); V = []
    for p, d in zip(P, t): u = u-d*(u@d); u /= np.linalg.norm(u); w = np.cross(d, u); V.append(p+s[:, :1]*u+s[:, 1:]*w)
    m = len(P); F = [];
    for i in range(m-1):
        for j in range(n): a_, b_ = i*n+j, i*n+(j+1) % n; F += [(a_, b_, b_+n), (a_, b_+n, a_+n)]
    V = np.vstack(V+[P[:1], P[-1:]]); c0, c1 = m*n, m*n+1; F += [(c0, (j+1) % n, j) for j in range(n)]+[(c1, (m-1)*n+j, (m-1)*n+(j+1) % n) for j in range(n)]; return V, np.array(F)      # sections should be star-shaped about (0, 0)
def pipe(points, r, bend=None, n=12, k=6): return sweep(circle(r, n), smooth(points, bend if bend is not None else 3*r, k))
def sheet(fn, nu, nv, t):                        # closed thin sheet: fn(u, v) -> (point, outward normal), u and v in 0..1; t = thickness inward
    A = [[fn(u, v) for v in np.linspace(0, 1, nv)] for u in np.linspace(0, 1, nu)]; O = np.array([[np.asarray(p, float) for p, _ in q] for q in A]).reshape(-1, 3); N = np.array([[np.asarray(m, float) for _, m in q] for q in A]).reshape(-1, 3); V = np.vstack([O, O-N*t]); F = []; k = nu*nv; I = lambda i, j: i*nv+j
    for i in range(nu-1):
        for j in range(nv-1): a, b, c, d = I(i, j), I(i+1, j), I(i+1, j+1), I(i, j+1); F += [(a, b, c), (a, c, d), (a+k, c+k, b+k), (a+k, d+k, c+k)]
    E = [I(i, 0) for i in range(nu)]+[I(nu-1, j) for j in range(1, nv)]+[I(i, nv-1) for i in range(nu-2, -1, -1)]+[I(0, j) for j in range(nv-2, 0, -1)]
    for a, b in zip(E, E[1:]+E[:1]): F += [(b, a, a+k), (b, a+k, b+k)]
    m = (V, np.array(F)); return m if volume(m) > 0 else (V, m[1][:, ::-1])
def volume(m): a, b, c = (m[0][m[1][:, i]] for i in range(3)); return float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum()/6)
# ---- hardware (build once, place many times)
def bolt(d=.02, l=.0): h = .65*d; q = [(d*.95*math.cos(math.pi/3*k), d*.95*math.sin(math.pi/3*k)) for k in range(6)]; return join(cyl(1.25*d, .12*d, 16), prism(q, h, .12*d), cyl(.5*d, .5*d, 10, .1*d+h), *( [cyl(.5*d, l, 10, -l)] if l else []))      # washer face on z = 0, head outward along +z
def flange_pair(r, t=None, n=8, d=None, bolts=True):   # two flanges face to face at z = 0 on a pipe of radius r along z; returns (flanges, bolts)
    t = t or .35*r; d = d or .16*r; R1 = r*1.75; f = join(rev([(r*.98, .002), (R1, .002), (R1, t), (r*1.25, t), (r*1.08, t*2.2), (r*.98, t*2.2)], 32), rev([(r*.98, -.002), (R1, -.002), (R1, -t), (r*1.25, -t), (r*1.08, -t*2.2), (r*.98, -t*2.2)], 32)); b = bolt(d); s = join(*[join(move(b, polar(360*k/n, r*1.48, t)), move(b, polar(360*k/n, r*1.48, -t) @ Rot("x", 180))) for k in range(n)]); return f, s
def clamp(r, w=.03, stand=.05):                  # saddle that holds a pipe of radius r running along z, foot at x = -(r+stand)
    return join(tube(r, r+.006+.06*r, w, 24, -w/2), box(stand+.01, 1.2*r+.02, w, (-(r+stand/2+.003), 0, 0)), box(.008, 2.6*r+.05, w*1.4, (-(r+stand), 0, 0)), move(bolt(.010), T(-(r+stand)+.004, 1.05*r+.012, 0) @ Rot("y", 90)), move(bolt(.010), T(-(r+stand)+.004, -(1.05*r+.012), 0) @ Rot("y", 90)))
def bead(R_, w=.03, h=.006, n=180, seed=0):      # weld bead all round a hull of radius R_ at z = 0, slightly uneven
    g = np.random.default_rng(seed); V, F = [], []; a = np.linspace(0, 2*math.pi, n, endpoint=False); sec = [(-.004, -.5), (.3, -.42), (.9, -.15), (1., .1), (.6, .35), (-.004, .5), (-.6, 0)]; k = len(sec)
    for i, t in enumerate(a): e = 1+.22*g.normal(); q = w*(1+.10*g.normal()); V += [((R_+u*h*(e if u > 0 else 1))*math.cos(t), (R_+u*h*(e if u > 0 else 1))*math.sin(t), v*q) for u, v in sec]
    for i in range(n):
        for j in range(k): p, q = i*k+j, i*k+(j+1) % k; r, s = ((i+1) % n)*k+j, ((i+1) % n)*k+(j+1) % k; F += [(p, r, s), (p, s, q)]
    m = (np.array(V), np.array(F)); return m if volume(m) > 0 else (m[0], m[1][:, ::-1])
def beam_i(h, w, tw, tf, l): p = [(-w/2, -h/2), (w/2, -h/2), (w/2, -h/2+tf), (tw/2, -h/2+tf), (tw/2, h/2-tf), (w/2, h/2-tf), (w/2, h/2), (-w/2, h/2), (-w/2, h/2-tf), (-tw/2, h/2-tf), (-tw/2, -h/2+tf), (-w/2, -h/2+tf)]; return prism(p, l)     # along z
def angle_l(a, t, l): return prism([(0, 0), (a, 0), (a, t), (t, t), (t, a), (0, a)], l)
def channel(h, w, t, l): return prism([(0, -h/2), (w, -h/2), (w, -h/2+t), (t, -h/2+t), (t, h/2-t), (w, h/2-t), (w, h/2), (0, h/2)], l)
def tube_sq(a, t, l): q = lambda s: [(-s, -s), (s, -s), (s, s), (-s, s)]; return prism(q(a/2), l, 0, [q(a/2-t)])
def between(p, q, make): p, q = np.asarray(p, float), np.asarray(q, float); return move(make(float(np.linalg.norm(q-p))), aim(p, q))   # make(length) gives a member along z
# ---- the module a builder fills
class Module:
    def __init__(s, name): s.name, s.parts = name, []
    def add(s, name, mesh, mat, at=None, grade="A"):     # name = what the part is called; at = list of 4 x 4 placements (None = one, where it stands); grade A measured .. D guessed
        assert mat in MATS, f"{name}: no material {mat}. Use one of {MATS}"; at = [np.eye(4)] if at is None else at if isinstance(at, (list, tuple)) else [at]; at = np.array(at, float); assert at.ndim == 3 and at.shape[1:] == (4, 4), name
        s.parts.append(dict(name=name, v=np.asarray(mesh[0], np.float32), f=np.asarray(mesh[1], np.int32), mat=mat, at=at.astype(np.float32), grade=grade))
    def save(s):
        d = OUT/"mod"; d.mkdir(parents=True, exist_ok=True); A = {}; J = []
        for i, p in enumerate(s.parts): A[f"{i}v"], A[f"{i}f"], A[f"{i}a"] = p["v"], p["f"], p["at"]; J.append(dict(name=p["name"], mat=p["mat"], grade=p["grade"], n=len(p["at"]), tri=len(p["f"])))
        np.savez(d/(s.name+".tmp.npz"), **A); (d/(s.name+".tmp.npz")).replace(d/(s.name+".npz")); (d/(s.name+".json")).write_text(json.dumps(J, indent=0)); return J
def closed(f): e = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1); _, c = np.unique(e, axis=0, return_counts=True); return bool((c % 2 == 0).all())
