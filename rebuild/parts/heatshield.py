"""The ship's heat shield, tile by tile. Hexagons stand point up in level rows; each row is shifted half a tile from the one below.
Rows live on (angle, q): q is height along the hull divided by the local radius, so a hexagon stays regular on the nose and only gets smaller; when it has shrunk by a fifth
a new tier starts with fewer, full-size tiles, and both tiers are trimmed to one level line. The measured .253 m is taken as the spacing from tile to tile; the body is that less the gap."""
import functools, math
import numpy as np
from .. import layout as L
from .. import kit as K_
from ..kit import *
H_IN, H_OUT = .006, .066                          # tile body from the felt to its outer face, above the hull
GAP, BEV = L.S_TILE_GAP, .010
Z0 = 72.3
ZA, ZB = L.S_FWD_FLAP["root"][1][1]-.25, 121.0    # the tiled side stops in front of the forward flap between these heights; above ZB the tiles go all the way round
ZBIG, ZCAP = 122.05, 123.25                       # large nose tiles from ZBIG, one cap piece from ZCAP
N0 = 113                                          # tiles in a full turn on the straight hull: spacing .2539 m
EDGE = 24.5*360/N0                                # 78.05 degrees
FK = .225+.15                                     # half a forward flap and the clear space beside it
NARROW = .085
# ---- the hull's outline as a table
_z = np.r_[np.linspace(71.8, L.S_RINGS_TOP, 400, endpoint=False), np.linspace(L.S_RINGS_TOP, 123.7, 2600)]
_r = np.array([L.nose_r(z) for z in _z]); _d = np.gradient(_r, _z); _d[_z < L.S_RINGS_TOP] = 0; _n = np.sqrt(1+_d*_d); _nr, _nz = 1/_n, -_d/_n
_rm = _r+H_OUT*_nr; _zm = _z+H_OUT*_nz; _q = np.r_[0, np.cumsum(np.hypot(np.diff(_rm), np.diff(_zm))/(.5*(_rm[1:]+_rm[:-1])))]
def q_of(z): return float(np.interp(z, _z, _q))
def at_q(q): return [np.interp(q, _q, a) for a in (_r, _z, _nr, _nz, _rm)]
@functools.lru_cache(None)
def frame(qc):                                    # local x = outward, y = round the hull, z = up along the hull; origin on the hull at angle 0
    r, z, nr, nz, _ = at_q(qc); M = np.eye(4); M[:3, 0] = nr, 0, nz; M[:3, 2] = -nz, 0, nr; M[:3, 3] = r, 0, z; return M
def surf(th, q, h):                               # th in radians
    r, z, nr, nz, _ = at_q(q); return np.stack([(r+h*nr)*np.cos(th), (r+h*nr)*np.sin(th), z+h*nz], -1)
# ---- flat polygons, anticlockwise, metres about the tile's centre
def clip(P, a, b, c):                             # keep a x + b y <= c
    out = []
    for i in range(len(P)):
        p, q = P[i], P[(i+1) % len(P)]; dp, dq = a*p[0]+b*p[1]-c, a*q[0]+b*q[1]-c
        if dp <= 0: out.append(p)
        if dp*dq < 0: t = dp/(dp-dq); out.append((p[0]+t*(q[0]-p[0]), p[1]+t*(q[1]-p[1])))
    return out
def area(P):
    if len(P) < 3: return 0.
    p = np.asarray(P); return .5*float(np.sum(p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1]))
def clean(P, d=.012):
    P = [np.asarray(p, float) for p in P]; i = 0
    while len(P) > 3 and i < len(P):
        j = (i+1) % len(P)
        if np.linalg.norm(P[i]-P[j]) < d: P[i] = (P[i]+P[j])/2; P.pop(j); i = 0
        else: i += 1
    return np.array(P)
def inset(P, d):
    P = np.asarray(P, float)
    if d == 0: return P
    e = np.roll(P, -1, 0)-P; e = e/np.linalg.norm(e, axis=1)[:, None]; n = np.stack([-e[:, 1], e[:, 0]], 1); c = np.einsum("ij,ij->i", n, P)+d; Q = np.empty_like(P)
    n0, c0_ = np.roll(n, 1, 0), np.roll(c, 1); D = n0[:, 0]*n[:, 1]-n0[:, 1]*n[:, 0]; ok = np.abs(D) > .02; D_ = np.where(ok, D, 1); Q[:, 0] = (c0_*n[:, 1]-c*n0[:, 1])/D_; Q[:, 1] = (n0[:, 0]*c-n[:, 0]*c0_)/D_; Q[~ok] = (P+n*d)[~ok]
    if (np.einsum("ij,ij->i", np.roll(Q, -1, 0)-Q, e) < .002).any(): c0 = P.mean(0); rho = np.abs(np.einsum("ij,ij->i", n, c0-P)).min(); Q = c0+(P-c0)*max(1-d/max(rho, 1e-4), .15)
    return Q
RINGS = [(.0012, H_IN), (0, .0575), (.0035, .0632), (BEV, H_OUT), (BEV+.007, H_OUT)]
def solid(P, qc, rings=RINGS, crown=0.):          # one tile from its outline; follows the hull's curve. 58 triangles for a hexagon
    rm = float(at_q(qc)[4]); P = np.asarray(P, float); n = len(P); V = []
    for d, h in rings: Q = inset(P, d); V.append(surf(Q[:, 0]/rm, qc+Q[:, 1]/rm, h))
    c = inset(P, rings[-1][0]).mean(0); V.append(surf(np.array([c[0]/rm]), np.array([qc+c[1]/rm]), rings[-1][1]+crown)); M = np.linalg.inv(frame(qc)); return np.vstack(V) @ M[:3, :3].T+M[:3, 3], solid_faces(n, len(rings))
@functools.lru_cache(None)
def solid_faces(n, k):
    F = [(0, i+1, i) for i in range(1, n-1)]
    for a in range(k-1):
        for i in range(n): j = (i+1) % n; p, q = a*n, (a+1)*n; F += [(p+i, p+j, q+j), (p+i, q+j, q+i)]
    return np.array(F+[(k*n, (k-1)*n+i, (k-1)*n+(i+1) % n) for i in range(n)])
def hexagon(w): s = w/math.sqrt(3); return [(-s*math.sin(math.pi/3*k), s*math.cos(math.pi/3*k)) for k in range(6)]     # point up, spacing w
def bar(p, q, w, qc, h0, h1):                     # straight strip in a gap, 12 triangles
    p, q = np.asarray(p, float), np.asarray(q, float); e = q-p; e /= np.linalg.norm(e); n = np.array([-e[1], e[0]])*w/2; rm = float(at_q(qc)[4]); c = np.array([p-n, q-n, q+n, p+n]); V = np.vstack([surf(c[:, 0]/rm, qc+c[:, 1]/rm, h) for h in (h0, h1)])
    F = np.array([(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7)]+[t for i in range(4) for j in [(i+1) % 4] for t in ((i, j, j+4), (i, j+4, i+4))]); M = np.linalg.inv(frame(qc)); return V @ M[:3, :3].T+M[:3, 3], F
def slab(a0, b0, a1, b1, z0, z1, top, h0=H_IN, bev=.006, nu=None, nv=None, gap=.003):  # curved panel; a, b = edge angles (deg from +x) at the foot and at the head; top(u, v) = height of its face
    q0, q1 = q_of(z0), q_of(z1); rm = float(at_q((q0+q1)/2)[4]); g = gap/rm; q0, q1 = q0+g, q1-g; wid = max(rad(max(b0-a0, b1-a1))*rm, .02); hi = (q1-q0)*rm; nu = nu or max(1, round(wid/.14)); nv = nv or max(1, round(hi/(.14 if z1 > L.S_RINGS_TOP else 5)))
    eu, ev = min(bev*1.3/wid, .3), min(bev*1.3/hi, .3); U = np.r_[0, np.linspace(eu, 1-eu, nu+1), 1]; W = np.r_[0, np.linspace(ev, 1-ev, nv+1), 1]; u, v = np.meshgrid(U, W, indexing="ij"); A, B = rad(a0)+(rad(a1)-rad(a0))*v+g, rad(b0)+(rad(b1)-rad(b0))*v-g; th = A+(B-A)*u; q = q0+(q1-q0)*v
    t = np.broadcast_to(top(u, v), u.shape)-bev*((u == 0) | (u == 1) | (v == 0) | (v == 1)); O, I_ = surf(th, q, t).reshape(-1, 3), surf(th, q, h0).reshape(-1, 3); return np.vstack([O, I_]), slab_faces(len(U), len(W))
@functools.lru_cache(None)
def slab_faces(m, n):
    k = m*n; F = []; X = lambda i, j: i*n+j
    for i in range(m-1):
        for j in range(n-1): a, b, c, d = X(i, j), X(i+1, j), X(i+1, j+1), X(i, j+1); F += [(a, b, c), (a, c, d), (a+k, c+k, b+k), (a+k, d+k, c+k)]
    E = [X(i, 0) for i in range(m)]+[X(m-1, j) for j in range(1, n)]+[X(i, n-1) for i in range(m-2, -1, -1)]+[X(0, j) for j in range(n-2, 0, -1)]
    for a, b in zip(E, E[1:]+E[:1]): F += [(b, a, a+k), (b, a+k, b+k)]
    return np.array(F)
def flap_edge(z): return 68-math.degrees(math.asin(min(FK/L.nose_r(z), .9)))     # last clear angle in front of the forward flap's root
STEPS = [(Z0, 24.5), (88.2, 25.5), (96.6, 24.5), (104.9, 23.5), (109.6, 24.5)]     # the tiled side widens and narrows by one whole tile at these heights (half width in tiles)
def tile_edge(z): return [e for a, e in STEPS if z >= a-1e-6 or a == Z0][-1]*360/N0
def strip_edge(z): return float(np.interp(z, [72, 91.0, 91.001, 99.7, 99.701, 107.3, 109.2, 111.75, 111.751, 112.3, ZA], [103, 103, 105.5, 105.5, 103, 103, 108, 108, 100, 100, 84]))     # leeward edge of the smooth strip: small steps, one slanted cut out as far as the hull's camera allows, one big step, one slanted cut in
class Bag:                                        # collects placed copies, one entry per name, shape and material
    def __init__(s): s.d, s.mesh = {}, {}
    def put(s, name, key, make, mat, M, grade="B"):
        if key not in s.mesh: s.mesh[key] = make()
        s.d.setdefault((name, key, mat, grade), []).append(M)
    def flush(s, m):
        for (name, key, mat, grade), at in s.d.items(): m.add(name, s.mesh[key], mat, at, grade)
AX = np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]])     # a thing drawn in xy with z up, laid on the hull: its z points outward
CR = {"heat-shield tile, standard": 0, "heat-shield tile, crowned face": .0011, "heat-shield tile, dished face": -.0009, "heat-shield tile, fuller crown": .0018}
SPECIAL = [(205.3, 95.05, "gone"), (209, 95.5, "crack"), (201.6, 94.3, "chip"), (212.5, 94.5, "new"), (199.5, 95.9, "sensor"), (207.4, 94.2, "plug"), (206.5, 96.0, "chip"), (171, 80.1, "gone"), (231, 106.6, "gone"), (152, 91.4, "gone"), (188, 111.9, "gone"), (243, 77.2, "gone"), (118, 100.3, "gone"), (222, 87.7, "gone")]   # picked for a close look: degrees, z, what is there
def make_tiers():
    tiers = []; q, N, qbig = q_of(Z0), N0, q_of(ZBIG)
    while q < qbig-1e-6:
        d = 2*math.pi/N; h = d*math.sqrt(3)/2; k = 1
        while d*at_q(q+(k+1)*h)[4] > .203 and q+(k+1)*h < qbig: k += 1
        if qbig-(q+k*h) < 2.2*h: k = max(1, round((qbig-q)/h)); h = (qbig-q)/k
        tiers.append((N, q, h, k)); q += k*h; N = max(12, round(2*math.pi*float(at_q(q)[4])/.256))
    return tiers
def build(m):
    g = np.random.default_rng(3); bag = Bag(); names = list(CR); tiers = make_tiers(); band = np.convolve(g.normal(size=400), np.ones(3)/2, "same"); qa, qb = q_of(ZA), q_of(ZB); full_tiles = []; done, gone, spots = set(), [], []; row = 0
    def place(deg, qc, tilt=.38, lift=.0012, turn=.35):  # each tile its own small tilt, height and turn
        t = rad(tilt)*math.sqrt(g.random()); f = g.random()*2*math.pi; x, y, z = rad(turn)*g.uniform(-1, 1), t*math.cos(f), t*math.sin(f); return Rot("z", deg) @ frame(qc) @ np.array([[1, -z, y, lift*g.uniform(-1, 1)], [z, 1, -x, 0], [-y, x, 1, 0], [0, 0, 0, 1.]])
    fe = lambda q: rad(flap_edge(float(at_q(q)[1])))-(NARROW+.002)/float(at_q(q)[0])
    for ti, (N, q0, h, K) in enumerate(tiers):
        d = 2*math.pi/N
        for k in range(K+1):
            qc = q0+k*h; z, rm = float(at_q(qc)[1]), float(at_q(qc)[4]); w = d*rm; H = hexagon(w); body = inset(H, GAP/2); row += 1; b = band[row]; cyl_ = z < L.S_RINGS_TOP-.2; rk = "c" if cyl_ else (ti, k); full = area(H); up = w/math.sqrt(3)/rm; allround = qc+up > qb
            f0, f1 = (fe(qc-.4*h), fe(qc+.4*h)) if qa-.1 < qc < qb+.1 else (9, 9); s = (f1-f0)/(.8*h)
            j0 = N//2 if allround else math.ceil(26*N/N0)+1
            e0, e1 = tile_edge(float(at_q(qc-up)[1])), tile_edge(float(at_q(qc+up)[1])); qs = next((q_of(a) for a, _ in STEPS if qc-up < q_of(a) < qc+up), 0)
            def side(P, sg, ad):              # trim to the upright edge; where the edge steps, to whichever of the two lines keeps more
                if e0 == e1: return clip(P, sg, 0, (rad(e0)-ad)*rm)
                y = (qs-qc)*rm; lo, hi = min(e0, e1), max(e0, e1); return max([clip(P, sg, 0, (rad(lo)-ad)*rm), clip(clip(P, 0, 1, y) if e0 > e1 else clip(P, 0, -1, -y), sg, 0, (rad(hi)-ad)*rm)], key=area)
            for j in range(-j0, j0+1):
                th = (j+.5*(k % 2))*d; deg = math.degrees(th); ad = abs(th); sg = 1 if th >= 0 else -1; P = H
                if allround and not (-math.pi+1e-9 < th <= math.pi+1e-9): continue
                if not allround and deg*sg > EDGE+6: continue
                inner = 0 < k < K and (qc-up > qb or ad+1.2*d < rad(min(e0, e1)) and (qc+up <= qa or ad+1.2*d < min(f0, f1, 9) and not qc-up < qb < qc+up))      # well away from every edge
                if k == 0: P = clip(P, 0, -1, 0)
                if k == K: P = clip(P, 0, 1, 0)
                if not inner and qc-up < qb:
                    if qc+up <= qa: P = side(P, sg, ad)
                    else:                         # beside the forward flap: the best of the lines in front of, below and above its root
                        c = [clip(P, sg, -s, ((f0+f1)/2-ad)*rm)]
                        if qc-up < qa: c.append(clip(clip(P, 0, 1, (qa-qc)*rm), sg, 0, (rad(tile_edge(ZA))-ad)*rm))
                        if qc+up > qb: c.append(clip(P, 0, -1, -(qb-qc)*rm))
                        P = max(c, key=area)
                ar = full if inner else area(P)
                if ar < .06*full: continue
                cutt = abs(ar-full) > 1e-6; what = None
                if not cutt:
                    for a, zz, v in SPECIAL:
                        if (a, zz) not in done and abs(z-zz) < .12 and abs(180+deg-a) < 1.7: what = v; done.add((a, zz)); break
                    if what is None: u = g.random(); what = "chip" if u < .0035 else "crack" if u < .005 else "new" if u < .009 else "plug" if u < .021 else "sensor" if u < .0225 else None
                M = place(180+deg, qc)
                if what == "gone": gone.append((180+deg, qc, w)); continue
                u = g.random(); mat = "tile_old" if u < .20+.10*np.clip(b, -1, 1.5) else "paint_black" if u > .78 else "tile"
                if cutt: Q = clean(P); bag.put("tier tile, trimmed to a level line" if k in (0, K) and ti else "edge tile, trimmed to the line", (rk, tuple(np.round(Q.ravel()*400).astype(int))), lambda: solid(inset(Q, GAP/2), qc), mat, M, "B")
                else:
                    v = int(g.integers(4))
                    if what in ("chip", "crack", "plug", "sensor"): spots.append((what, rk, body, qc, M))
                    else:
                        nm = "heat-shield tile, pale replacement" if what else "heat-shield tile, older and greyer" if mat == "tile_old" else names[v]
                        bag.put(nm if cyl_ else nm.replace("heat-shield", "nose"), (rk, "h", v), lambda: solid(body, qc, crown=CR[names[v]]), "tile_new" if what else mat, M, "A" if cyl_ and not what else "B"); full_tiles.append((180+deg, z, d, qc, M))
                segs = []                         # the pale seal in the three gaps this tile answers for
                if not cutt:
                    if g.random() > .03: bag.put("gap seal, three-armed", ("seal", rk), lambda: join(*[bar(H[i], H[(i+1) % 6], .0105, qc, .012, .0612) for i in (0, 4, 5)]), "rubber" if g.random() < .13+.16*max(-b, 0) else "felt", Rot("z", 180+deg) @ frame(qc) @ T(g.uniform(-.0012, .0006)), "C")
                    continue
                for i in (0, 4, 5):
                    p, e = np.array(H[i]), np.array(H[(i+1) % 6])
                    q_ = np.array(P); e2 = np.roll(q_, -1, 0)-q_; n2 = np.stack([e2[:, 1], -e2[:, 0]], 1)/np.maximum(np.linalg.norm(e2, axis=1), 1e-9)[:, None]; X = [x for x in (p+(e-p)*a for a in np.linspace(.04, .96, 24)) if ((x-q_)*n2).sum(1).max() < .0015]
                    if len(X) < 4: continue
                    p, e = X[0], X[-1]
                    segs.append((p, e))
                if segs and g.random() > .03: bag.put("gap seal, three-armed", ("seal", rk, tuple(np.round(np.array(segs).ravel()*300).astype(int))), lambda: join(*[bar(p, e, .0105, qc, .012, .0612) for p, e in segs]), "rubber" if g.random() < .13+.16*max(-b, 0) else "felt", Rot("z", 180+deg) @ frame(qc) @ T(g.uniform(-.0012, .0006)), "C")
    # ---- marked, cracked, chipped and sensor tiles
    pop = lambda s, x: move(s, T(x) @ Rot("y", 90))
    for i, (what, rk, body, qc, M) in enumerate(spots):
        if what == "plug": bag.put("tile with a round plug hole", (rk, "ph"), lambda: cut(solid(body, qc), pop(cyl(.0215, .03, 20, 0, 0), .048)), "tile", M, "C"); bag.put("round plug", "plug", lambda: pop(cyl(.0195, .022, 20, 0, .0015), .0435), "tile_old", M, "C")
        if what == "sensor":
            bag.put("sensor tile", (rk, "sh"), lambda: cut(solid(body, qc), pop(cyl(.031, .03, 24, 0, 0), .046)), "tile_new", M, "D"); bag.put("sensor collar", "sc", lambda: pop(rev([(.0165, 0), (.029, 0), (.029, .018), (.027, .020), (.0185, .020), (.0165, .018)], 24), .0455), "machined", M, "D")
            bag.put("sensor face", "sf", lambda: pop(union(cyl(.0145, .014, 20, 0, .001), cyl(.004, .017, 10, 0, .0008)), .0455), "paint_black", M, "D")
        if what == "crack":
            v = i % 3; q_ = np.random.default_rng(40+v); y = np.linspace(-.17, .17, 9); x = np.cumsum(q_.normal(0, .014, 9)); x += np.linspace(-.05, .05, 9)*(1 if v % 2 else -1)-x.mean(); poly = [(a-.0009, b) for a, b in zip(x, y)]+[(a+.0012, b) for a, b in zip(x[::-1], y[::-1])]
            bag.put("cracked tile", (rk, "cr", v), lambda: cut(solid(body, qc), move(prism(poly, .2, -.05), AX)), "tile", M, "D")
        if what == "chip":
            v = i % 4; q_ = np.random.default_rng(60+v); c = np.asarray(body)[[0, 1, 4, 2][v]]*(.98, .86, .92, 1.)[v]; rr = (.045, .034, .06, .028)[v]; p = q_.normal(size=(26, 3)); p = p/np.linalg.norm(p, axis=1)[:, None]*q_.uniform(.8, 1.1, (26, 1))*rr; blob = hull(p*[.75, 1, 1]+[H_OUT+.004, *c])
            bag.put("chipped tile", (rk, "ch", v), lambda: cut(solid(body, qc), blob), "tile", M, "C"); bag.put("chip scar, pale core", (rk, "sc", v), lambda: cut(K_._m(K_._o(solid(body, qc)) ^ K_._o(blob)), move(blob, T(.0028, *(c/np.linalg.norm(c)*.0022)))), "tile_new", M, "D")
    # ---- places where a tile is missing
    stud = lambda: move(join(rev([(0, -.0035), (.011, -.0035), (.011, .002), (.007, .005), (.0055, .007), (.0055, .034), (.0045, .036), (0, .036)], 14), prism(circle(.0105, 6), .007, .0085), tube(.0058, .016, .0011, 18, .0075)), Rot("y", 90))
    clip3 = lambda: move(join(*[move(join(box(.0016, .017, .05, (0, 0, .040), .0004), box(.0045, .017, .010, (.0015, 0, .085), .0006)), Rot("x", 120*a)) for a in range(3)]+[move(cyl(.018, .002, 18, -.001, .0004), Rot("y", 90))]), T(.0068))
    for i, (deg, qc, w) in enumerate(gone):
        F0 = Rot("z", deg) @ frame(qc) @ T(.0035); a0 = 60 if i % 2 else 0; q_ = np.random.default_rng(80+i)
        for a in range(3): bag.put("tile stud with nut and washer", "stud", stud, "machined", F0 @ Rot("x", a0+120*a) @ T(0, 0, .066), "C")
        bag.put("tile seat, three-armed clip", "clip", clip3, "machined", F0 @ Rot("x", a0), "D")
        bag.put("felt pad under one tile", ("pad", i), lambda: solid(np.asarray(hexagon(w))*.965, qc, [(0, 0), (0, .0042), (.002, .0058), (.006, .006)]), "felt", F0, "D")
        bag.put("bond residue on the felt", ("bond", i % 3), lambda: move(prism([(rr*math.cos(t), rr*math.sin(t)) for t, rr in zip(np.linspace(0, 2*math.pi, 22, endpoint=False), q_.uniform(.026, .044, 22))], .0011, H_IN-.0002), AX), "rubber", F0 @ T(0, .03*math.cos(i), .03*math.sin(i)), "D")
        if i % 2 == 0: H = np.asarray(hexagon(w-.004)); a, b = H[i % 6], H[(i+1) % 6]; bag.put("broken stump of a tile", ("stump", i), lambda: solid([a, b, b*.45+q_.normal(0, .012, 2), (a+b)*.30+q_.normal(0, .01, 2), a*.52+q_.normal(0, .012, 2)], qc, [(.0012, H_IN), (0, .035), (.006, .047), (.014, .050)]), "tile_old", F0, "D")
    furniture(m, g, bag, place, full_tiles); bag.flush(m)
PORTS = [(-48, 102.9), (-33, 102.9)]              # two hull ports that look out through the upper patch
def patch(bag, g, place, at, half, z0, z1):       # a square-cut field of the same tiles on the steel side
    d = 2*math.pi/N0; q0, q1 = q_of(z0), q_of(z1); K = round((q1-q0)/(d*math.sqrt(3)/2)); h = (q1-q0)/K; w = d*(L.R+H_OUT); H = hexagon(w); s = half*w
    for k in range(K+1):
        qc = q0+k*h; js = [j+.5*(k % 2) for j in range(-6, 7)]
        for j in js:
            P = clip(clip(H, 1, 0, s-j*w), -1, 0, s+j*w); P = clip(P, 0, -1, 0) if k == 0 else clip(P, 0, 1, 0) if k == K else P
            if area(P) < .06*area(H) or any(math.hypot(rad(at+math.degrees(j*d)-pa)*L.R, float(at_q(qc)[1])-pz) < .19 for pa, pz in PORTS): continue
            Q = clean(P); cutt = abs(area(P)-area(H)) > 1e-6; u = g.random(); bag.put("leeward patch tile, trimmed square" if cutt else "leeward patch tile", ("c", tuple(np.round(Q.ravel()*400).astype(int))), lambda: solid(inset(Q, GAP/2), qc), "tile_old" if u < .25 else "paint_black" if u > .8 else "tile", place(at+math.degrees(j*d), qc), "B")
            if not cutt: bag.put("gap seal, three-armed", "patchseal", lambda: join(*[bar(H[i], H[(i+1) % 6], .0105, qc, .012, .0612) for i in (0, 4, 5)]), "felt", Rot("z", at+math.degrees(j*d)) @ frame(qc), "C")
    e = math.degrees(half*d); r = .62; ramp = lambda u: .058-.036*u
    for sg in (1, -1):
        for a, b in zip(np.linspace(z0, z1, 6), np.linspace(z0, z1, 6)[1:]): bag.put("patch edge ramp", ("pr", at, sg, a), lambda: _side(sg, e, e+r, e, e+r, a, b, lambda u, v: ramp(u), at=at), "paint_black", np.eye(4), "C")
    for a, b in zip(np.linspace(at-e, at+e, 5), np.linspace(at-e, at+e, 5)[1:]):
        bag.put("patch edge ramp", ("pt", at, a), lambda: slab(a, b, a, b, z1, z1+.05, lambda u, v: ramp(v)), "paint_black", np.eye(4), "C"); bag.put("patch edge ramp", ("pb", at, a), lambda: slab(a, b, a, b, z0-.05, z0, lambda u, v: ramp(1-v)), "paint_black", np.eye(4), "C")
    bag.put("felt blanket panel", ("pf", at, z0), lambda: slab(at-e-r-.12, at+e+r+.12, at-e-r-.12, at+e+r+.12, z0-.058, z1+.058, lambda u, v: .0055, .0003, .001), "felt", np.eye(4), "D")
def _side(sg, i0, o0, i1, o1, z0, z1, top, at=180, **k):  # a slab given by angles from the middle line at `at`, on one side; u runs from the inner edge to the outer
    return slab(at+i0, at+o0, at+i1, at+o1, z0, z1, top, **k) if sg > 0 else slab(at-o0, at-i0, at-o1, at-i1, z0, z1, lambda u, v: top(1-u, v), **k)
def furniture(m, g, bag, place, tiles):
    I = np.eye(4); one = lambda name, key, make, mat, grade="C": bag.put(name, key, make, mat, I, grade); RAMP = .62; FZ = 84.55; screw = lambda: move(cut(cyl(.009, .0045, 14, -.0035, .0007), prism(circle(.0036, 6), .004, -.001)), Rot("y", 90))
    def screws(sg, i0, o0, i1, o1, z0, z1, h):    # heads all round one panel, 26 mm in from its edges
        hi = z1-z0; nv, nu = max(2, round(hi/.21)), max(2, round(rad(o0-i0)*L.R/.21)); t = .026/hi; ue = math.degrees(.026/float(L.nose_r(z0)))
        for a, v in [(x, v) for v in (t, 1-t) for x in np.linspace(0, 1, nu)]+[(x, v) for x in (0, 1) for v in np.linspace(t, 1-t, nv)[1:-1]]:
            i, o = i0+(i1-i0)*v+ue, o0+(o1-o0)*v-ue; bag.put("strip panel screw, sunk head", "screw", screw, "machined" if g.random() < .12 else "paint_black", Rot("z", 180+sg*(i+(o-i)*a)) @ frame(q_of(z0+hi*v)) @ T(h), "D")
    # ---- bands between ring welds and steps
    hard = [Z0, FZ, 91.0, 99.7, 107.3, 109.2, 110.2, 111.75, 112.3, ZA]+[a for a, _ in STEPS[1:]]; zs = sorted(hard+[z for k in range(1, 23) for z in [L.S_BOT+k*L.RING] if z < ZA and min(abs(z-a) for a in hard) > .4])
    for z0, z1 in zip(zs, zs[1:]):
        zm = (z0+z1)/2; e = tile_edge(zm); o0, o1 = strip_edge(z0+.002), strip_edge(z1-.002)
        for c in range(6): a, b = 180-e+2*e*c/6, 180-e+2*e*(c+1)/6; one("felt blanket panel", ("f", z0, c), lambda: slab(a, b, a, b, z0+.012, z1-.012, lambda u, v: .0055, .0003, .001), "felt", "D")
        for sg in (1, -1):
            if z1 < FZ+.01: spans = [(96.1, o0, 96.1, o1)]
            elif 110.1 < zm < 111.8: spans = [(e+RAMP, 82.4, e+RAMP, 82.4), (97.7, o0, 97.7, o1)]
            else: spans = [(e+RAMP, o0, e+RAMP, o1)]
            for i0, p0, i1, p1 in spans:
                n = max(1, round((max(p0-i0, p1-i1))/12.5)); one("felt blanket panel", ("fs", z0, sg, i0), lambda: _side(sg, i0-RAMP*(i0 < 90), p0+.12, i1-RAMP*(i0 < 90), p1+.12, z0+.004, z1-.004, lambda u, v: .0055, h0=.0003, bev=.001), "felt", "D")
                for c in range(n):
                    a0, b0, a1, b1 = i0+(p0-i0)*c/n, i0+(p0-i0)*(c+1)/n, i1+(p1-i1)*c/n, i1+(p1-i1)*(c+1)/n; hh = .030+g.uniform(-.001, .001); bow = g.uniform(-.0015, .002)
                    one("smooth strip panel, curved", ("p", z0, sg, i0, c), lambda: _side(sg, a0, b0, a1, b1, z0, z1, lambda u, v: hh+bow*4*u*(1-u), bev=.005), "paint_black" if g.random() < .7 else "tile", "B"); screws(sg, a0, b0, a1, b1, z0, z1, hh)
            if z0 > FZ-.01:
                k = max(1, round((z1-z0)/.6))
                for a, b in zip(np.linspace(z0, z1, k+1), np.linspace(z0, z1, k+1)[1:]): one("tile edge ramp, tapered bar", ("er", a, sg), lambda: _side(sg, e, e+RAMP, e, e+RAMP, a, b, lambda u, v: .060-.027*u, bev=.004), "tile_old" if g.random() < .3 else "tile", "C")
    # ---- narrow tiles beside the aft flap's root and in front of the forward flap's root
    dc = (83.95-EDGE)/4; wn = rad(dc)*(L.R+H_OUT); nz_ = 50; hz = (FZ-Z0)/nz_
    for c in range(4):
        for k in range(nz_+(c % 2)):
            z0, z1 = max(Z0, Z0+(k-.5*(c % 2))*hz), min(FZ, Z0+(k+1-.5*(c % 2))*hz); qc = q_of((z0+z1)/2); y = (z1-z0)/2
            for sg in (1, -1): u = g.random(); bag.put("narrow tile beside the aft flap root", ("n", round(y, 3)), lambda: solid(inset([(-wn/2, -y), (wn/2, -y), (wn/2, y), (-wn/2, y)], GAP/2), qc), "tile_old" if u < .22 else "paint_black" if u > .8 else "tile", place(180+sg*(EDGE+(c+.5)*dc), qc), "C")
    for sg in (1, -1): one("felt blanket panel", ("fn", sg), lambda: _side(sg, EDGE, 84.0, EDGE, 84.0, Z0, FZ, lambda u, v: .0055, h0=.0003, bev=.001), "felt", "D")
    qa, qb = q_of(ZA), q_of(ZB); qs = [qa]
    while qs[-1] < qb-1e-9: qs.append(qs[-1]+.19/float(at_q(qs[-1])[4]))
    qs = qa+(np.array(qs)-qa)*(qb-qa)/(qs[-1]-qa)
    for a, b in zip(qs, qs[1:]):
        qc = (a+b)/2; rm = float(at_q(qc)[4]); f = [rad(flap_edge(float(at_q(q)[1]))) for q in (a, b)]; fc = (f[0]+f[1])/2; y = (b-a)*rm/2; x0, x1 = (f[0]-fc)*rm, (f[1]-fc)*rm
        for sg in (1, -1): P = [(x0-NARROW, -y), (x0, -y), (x1, y), (x1-NARROW, y)]; P = P if sg > 0 else [(-x, yy) for x, yy in P][::-1]; bag.put("narrow tile beside the forward flap root", ("nf", round(qc, 5), sg), lambda: solid(inset(P, GAP/2), qc), "tile_old" if g.random() < .25 else "tile", place(180+sg*math.degrees(fc), qc, .3, .001, .1), "C")
    # ---- felt under the nose
    nb = 7; ze = np.linspace(ZA, ZB, nb+1)
    for z0, z1 in zip(ze, ze[1:]):
        f0, f1 = flap_edge(z0)+.15, flap_edge(z1)+.15
        for c in range(6): t0, t1 = -1+c/3, -1+(c+1)/3; one("felt blanket panel", ("fz", z0, c), lambda: slab(180+t0*f0, 180+t1*f0, 180+t0*f1, 180+t1*f1, z0, z1, lambda u, v: .0055, .0003, .001), "felt", "D")
    for z0, z1 in zip([ZB-.055, 121.7, 122.5], [121.7, 122.5, ZCAP]):
        for c in range(8): one("felt blanket panel", ("fc", z0, c), lambda: slab(45*c, 45*c+45, 45*c, 45*c+45, z0, z1, lambda u, v: .0055, .0003, .001), "felt", "D")
    # ---- level closing bars: top of the side field, foot of the all-round cap, aft edge
    for sg in (1, -1):
        for a, b in zip(np.linspace(flap_edge(ZA)+.1, tile_edge(ZA), 5), np.linspace(flap_edge(ZA)+.1, tile_edge(ZA), 5)[1:]): one("level closing bar, tapered", ("lt", sg, a), lambda: _side(sg, a, b, a, b, ZA, ZA+.05, lambda u, v: .060-.034*v, bev=.004), "tile", "C")
    fb = flap_edge(ZB)
    for a, b in zip(np.linspace(fb, 360-fb, 25), np.linspace(fb, 360-fb, 25)[1:]): one("level closing bar, tapered", ("lc", a), lambda: slab(180+a, 180+b, 180+a, 180+b, ZB-.05, ZB, lambda u, v: .026+.034*v, bev=.004), "tile_old" if g.random() < .3 else "tile", "C")
    for a, b in zip(np.linspace(180-83.95, 180+83.95, 29), np.linspace(180-83.95, 180+83.95, 29)[1:]): one("aft edge bar, rounded lip", ("ab", a), lambda: slab(a, b, a, b, Z0-.09, Z0, lambda u, v: .052+.008*v, h0=.0135, bev=.012), "tile_old" if g.random() < .4 else "tile", "C")
    # ---- large nose tiles, the cap piece and its plugs
    q0, q1 = q_of(ZBIG), q_of(ZCAP); kb = 4; qq = [q0+(q1-q0)*(1-(1-i/kb)**.8) for i in range(kb+1)]
    for i, (a, b) in enumerate(zip(qq, qq[1:])):
        z0, z1 = float(at_q(a)[1]), float(at_q(b)[1]); n = max(8, round(2*math.pi*float(at_q((a+b)/2)[4])/.40)); w = np.ones(n); w[int(g.integers(n))] = .55; A = np.r_[0, np.cumsum(w)/w.sum()*360]+(17*i)
        for c in range(n): u = g.random(); hh = H_OUT+g.uniform(-.001, .001); one("large nose tile, narrow gore edge" if w[c] < 1 else "large nose tile", ("big", i, c), lambda: slab(A[c], A[c+1], A[c], A[c+1], z0, z1, lambda u, v: hh, bev=.008, nu=5, nv=4, gap=.003), "tile_old" if u < .3 else "paint_black" if u > .8 else "tile", "C"); one("large nose tile seam seal", ("bs", i, c), lambda: slab(A[c]-.3, A[c]+.3, A[c]-.3, A[c]+.3, z0, z1, lambda u, v: .058, bev=.001, nu=1, nv=4, gap=0), "felt", "D")
        one("large nose tile seam seal, level", ("bl", i), lambda: rev([(float(at_q(a)[0])+x*float(at_q(a)[2])+y*float(at_q(a)[3])*-1, float(at_q(a)[1])+x*float(at_q(a)[3])+y*float(at_q(a)[2])) for x, y in [(H_IN, -.005), (.058, -.005), (.058, .005), (H_IN, .005)]], 72), "felt", "D")
    zc = np.linspace(ZCAP+.004, 123.50, 7); hl = [at_q(q_of(z)) for z in zc]; O = [(float(a[0]+(H_OUT-(.008 if i == 0 else 0))*a[2]), float(a[1]+(H_OUT-(.008 if i == 0 else 0))*a[3])) for i, a in enumerate(hl)]; O.insert(1, (float(hl[0][0]+H_OUT*hl[0][2])-.004, float(hl[0][1]+H_OUT*hl[0][3])+.006)); In = [(float(a[0]+.004*a[2]), float(a[1]+.004*a[3])) for a in hl]
    p, c, top = np.array(O[-1]), np.array([.30, 124.066]), 124.066; O += [tuple((1-s)**2*p+2*s*(1-s)*c+s*s*np.array([0, top])) for s in np.linspace(0, 1, 11)[1:]]; In += [(.246, 123.905), (.152, 123.99)]     # blunt, so that it clears the hull's own tip
    one("nose cap piece", "cap", lambda: rev(O+[(0, 124.004)]+In[::-1], 96), "tile", "C"); plug = lambda x: move(cyl(.0195, .022, 20, 0, .0015), T(x) @ Rot("y", 90))
    for k in range(8): bag.put("nose cap fixing plug", "cplug", lambda: plug(.0452), "tile_old", Rot("z", 45*k+20) @ frame(q_of(123.36)), "D")
    # ---- pale dots inside the edge: one column of sixteen on each side, in ones and twos, then four up the nose
    dot = lambda: move(join(cyl(.060, .012, 28, 0, .003), tube(.060, .066, .0105, 28, 0)), T(.0565) @ Rot("y", 90)); ts = [(a, z, M) for a, z, _, _, M in tiles]; ta = np.array([(a, z) for a, z, _ in ts])
    for sg in (1, -1):
        for z in [86.0, 87.9, 88.35, 90.4, 92.6, 93.05, 95.2, 97.3, 99.4, 99.85, 101.8, 103.6, 105.4, 107.2, 107.65, 109.4, 112.9, 116.2, 116.65, 119.3]:
            aim_ = 180+sg*(71.5 if z < ZA else flap_edge(z)-9); i = int(np.argmin(((ta-[aim_, z])*[.0797, 1])[:, 0]**2+(ta[:, 1]-z)**2)); bag.put("pale round dot inside the edge", "dot", dot, "tile_new", ts[i][2], "B")
    # ---- small plates with a number, and gap-filler strips that stand a little proud
    for i in g.choice(len(tiles), 420, replace=False): a, z, d, qc, M = tiles[i]; w = d*float(at_q(qc)[4]); bag.put("tile number plate", "num", lambda: box(.0013, .040, .011, (.0661, 0, 0), .0003), "tile_old", M @ T(0, .15*w*(1 if i % 2 else -1), -.33*w), "D")
    for i in g.choice(len(tiles), 260, replace=False): a, z, d, qc, M = tiles[i]; w = d*float(at_q(qc)[4]); l = round(.42*w, 2); bag.put("gap-filler strip, standing proud", ("gf", l), lambda: box(.034, .0036, l, (.0515, 0, 0), .0012), "rubber" if i % 3 else "felt", Rot("z", a) @ frame(qc) @ Rot("x", 60*(i % 3)) @ T(0, w/2, .02*(i % 5-2)*.5), "C")
    for a in L.S_PATCH_UP["at"]: patch(bag, g, place, a, 4, L.S_PATCH_UP["z"][0], 103.44)     # stops under the hull's outside stringers
    for a in L.S_PATCH_LOW["at"]: patch(bag, g, place, a*1.015, 4.5, *L.S_PATCH_LOW["z"])     # clear of the tube clamps beside the raceway
