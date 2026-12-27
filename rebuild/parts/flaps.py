"""The ship's four flaps and everything that turns them.
Every flap is built once in its own frame: x = a, out from the root line in the flap's plane; y = toward the heat-shield side; z = b, up along the root line.
The second flap of each pair is the mirror image. Outline from the layout; what is under the skins is our guess (grade D)."""
from rebuild.kit import *
from rebuild.kit import _m, _o
UP = np.array([0, 0, 1.])
def nrm(v): v = np.asarray(v, float); return v/np.linalg.norm(v)
def frame(o, z, y):                              # local z along z, local y as near to y as it can be
    z = nrm(z); y = np.asarray(y, float); y = nrm(y-z*(y@z)); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.cross(y, z), y, z, o; return M
def clip(poly, n, d):                            # convex polygon, keep n . p <= d
    out = []; n = np.asarray(n, float)
    for p, q in zip(poly, list(poly[1:])+[poly[0]]):
        p, q = np.asarray(p, float), np.asarray(q, float); a, b = n@p-d, n@q-d
        if a <= 0: out.append(p)
        if a*b < 0: out.append(p+(q-p)*a/(a-b))
    keep = [];
    for p in out:
        if not keep or np.linalg.norm(p-keep[-1]) > 1e-4: keep.append(p)
    return keep[:-1] if len(keep) > 2 and np.linalg.norm(keep[0]-keep[-1]) < 1e-4 else keep
def rect(poly, a0, a1, b0, b1): 
    for n, d in (((-1, 0), -a0), ((1, 0), a1), ((0, -1), -b0), ((0, 1), b1)): poly = clip(poly, n, d) if len(poly) > 2 else []
    return poly
def area(p): p = np.asarray(p); return .5*abs(np.sum(p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1])) if len(p) > 2 else 0.
def inset(poly, ds):                             # every edge moved in by its own distance
    out = [np.asarray(p, float) for p in poly]
    for p, q, d in zip(poly, list(poly[1:])+[poly[0]], ds): t = nrm(np.subtract(q, p)); n = np.array([t[1], -t[0]]); out = clip(out, n, n@np.asarray(p, float)-d)
    return out
def fix(m): return m if volume(m) > 0 else (m[0], m[1][:, ::-1])
def shell(secs):                                 # closed solid through sections; each section = (outer curve, inner curve), equal counts
    k = len(secs[0][0]); V = np.vstack([np.vstack([o, i[::-1]]) for o, i in secs]); n = 2*k; F = []
    for s in range(len(secs)-1):
        for j in range(n): a, b = s*n+j, s*n+(j+1) % n; F += [(a, b, b+n), (a, b+n, a+n)]
    e = (len(secs)-1)*n
    for j in range(k-1): p, q, r, t = j, j+1, n-2-j, n-1-j; F += [(p, r, q), (p, t, r), (e+p, e+q, e+r), (e+p, e+r, e+t)]
    return fix((V, np.array(F)))
def puck(poly, t, b=.004, steps=2):              # plate with a softly rounded upper edge, top face at z = 0
    p = np.asarray(poly, float); c = p.mean(0); s = max(np.linalg.norm(p-c, axis=1).min(), .02); P = [np.c_[p, np.full(len(p), -t)]]
    for i in range(steps+1): q = math.pi/2*i/steps; f = 1-b*(1-math.cos(q))/s; P.append(np.c_[c+(p-c)*f, np.full(len(p), -b+b*math.sin(q))])
    return hull(np.vstack(P))
def lug(pts, r, t, bore, b=.006):                # bevelled plate round a bore at the origin and out to pts, along z, centred
    P = np.array(circle(r, 28)+list(pts)); c = P.mean(0); s = 1-b/np.linalg.norm(P-c, axis=1).max()*1.6; h = hull(np.vstack([np.c_[P, np.full(len(P), z)] for z in (-t/2+b, t/2-b)]+[np.c_[c+(P-c)*s, np.full(len(P), z)] for z in (-t/2, t/2)])); return cut(h, cyl(bore, 2*t, 28, -t, 0))
def screw(d=.012): return rev([(0, 0), (d*.95, 0), (d*.95, d*.16), (d*.74, d*.2), (d*.68, d*.55), (d*.5, d*.66), (0, d*.66)], 8)
def weld_line(p, q, w=.022, h=.005, seed=0, step=.07):   # uneven bead along a straight line in xy at z = 0
    g = np.random.default_rng(seed); p, q = np.asarray(p, float), np.asarray(q, float); L_ = np.linalg.norm(q-p); n = max(2, int(L_/step)); d = (q-p)/L_; s = np.array([-d[1], d[0]]); V, F = [], []; sec = [(-.5, -.3), (-.32, .75), (.3, .8), (.5, -.3)]
    for i in range(n+1):
        c = p+d*L_*i/n; e, f = 1+.25*g.normal(), 1+.12*g.normal(); V += [(*(c+s*u*w*f), v*h*(e if v > 0 else 1)) for u, v in sec]
    for i in range(n):
        for j in range(4): a, b = i*4+j, i*4+(j+1) % 4; F += [(a, b, b+4), (a, b+4, a+4)]
    e = n*4; F += [(0, 2, 1), (0, 3, 2), (e, e+1, e+2), (e, e+2, e+3)]; return fix((np.array(V), np.array(F)))
class Flap:
    def __init__(s, m, kind):
        s.m, s.kind = m, kind; s.g = np.random.default_rng(7 if kind == "aft" else 11); A = kind == "aft"; D = L.S_AFT_FLAP if A else L.S_FWD_FLAP; s.D = D; s.tag = "aft flap" if A else "forward flap"
        lo, hi = sorted(D["root"], key=lambda p: p[1]); s.O = np.array(lo, float); s.eb = nrm(np.subtract(hi, lo)); s.ea = np.array([s.eb[1], -s.eb[0]]); s.len = np.linalg.norm(np.subtract(hi, lo)); W = lambda p: (np.subtract(p, s.O)@s.ea, np.subtract(p, s.O)@s.eb); t = sorted(D["tip"], key=lambda p: p[1]); P = [W(lo), W(t[0]), W(t[1]), W(hi)]
        s.a0, s.ax, s.rb, s.c, s.h0, s.h1 = (0., -.36, .125, .17, .30, .19) if A else (.40, .17, .095, .13, .225, .14)      # blade starts, hinge axis, barrel radius, depth of the rounded edge, half thickness at root and tip
        s.P = clip([np.array(p) for p in P], (-1, 0), -s.a0); s.P = s.P[-1:]+s.P[:-1] if s.P[0][0] > s.a0+1e-6 else s.P
        i = min(range(4), key=lambda k: (round(s.P[k][0], 6), s.P[k][1])); s.P = s.P[i:]+s.P[:i]             # edges in turn: trailing, tip, leading, root
        s.a1 = max(p[0] for p in s.P); s.b0, s.b1 = s.P[0][1], s.P[3][1]; s.k = (s.h0-s.h1)/(s.a1-s.a0); s.up = nrm([s.ea[1], s.eb[1]])           # world up in (a, b)
        s.G = [(D["at"][0], False), (D["at"][1], True)]; s.st = [.95, 4.15, 7.45, 10.7] if A else [.75, 2.85, 4.95]; s.bay = .98 if A else .74; s.DP = .086; s.ay = .06 if A else .02
    def base(s, deg): M = np.eye(4); M[:3, 0] = s.ea[0], 0, s.ea[1]; M[:3, 1] = 0, 1, 0; M[:3, 2] = s.eb[0], 0, s.eb[1]; M[:3, 3] = s.O[0], 0, s.O[1]; return Rot("z", deg) @ M
    def put(s, name, mesh, mat, at=None, grade="C", sym=False):
        at = [np.eye(4)] if at is None else at if isinstance(at, list) else [at]
        if not at: return
        mi, lm = np.diag([1., -1, 1, 1]), np.diag([-1., 1, 1, 1]); n = f"{s.tag}: {name}"
        for deg, mir in s.G:
            B = s.base(deg)
            if mir: s.m.add(n, mesh if sym else move(mesh, lm), mat, [B @ mi @ M @ lm for M in at], grade)
            else: s.m.add(n, mesh, mat, [B @ M for M in at], grade)
    def h(s, a): return s.h0-s.k*(np.asarray(a)-s.a0)
    def hull_a(s, b, y=0.):                      # where the ship's outside skin is, in the flap's plane at height b and offset y
        lo, hi = -2., 1.5
        for _ in range(26):
            a = (lo+hi)/2; r, z = s.O+a*s.ea+b*s.eb; lo, hi = (a, hi) if math.hypot(r, y) < L.nose_r(z) else (lo, a)
        return lo
    def on(s, side, a, b, off=0., up=None, tilt=(0, 0)):   # frame on a face: z out of the face, y up
        n = nrm([s.k, side, 0]); u = s.up if up is None else up; M = frame(np.array([a, side*s.h(a), b])+n*off, n, [u[0], 0, u[1]]); return M @ Rot("x", tilt[0]) @ Rot("y", tilt[1])
    def lay(s, mesh, side, off=0., wavy=0., seed=0):       # mesh in (a, b, out) laid on a face
        V = mesh[0].copy(); w = V[:, 2]+off
        if wavy: 
            g = np.random.default_rng(abs(seed)); 
            for _ in range(5): k = g.normal(0, 5, 2); w = w+wavy*.5*np.sin(V[:, 0]*k[0]+V[:, 1]*k[1]+g.uniform(0, 6))
        return fix((np.c_[V[:, 0], side*(s.h(V[:, 0])+w), V[:, 1]], mesh[1]))
    def plate(s, poly, side, t, off, holes=(), wavy=0., seed=0, fine=.22):
        o = _o(prism(poly, t, -t, holes)); return s.lay(_m(o.refine_to_length(fine)) if wavy else _m(o), side, off, wavy, seed)
    def row(s, side, p, q, pitch=.07, d=.012, off=0., name="skin screws, one row", mat="steel", grade="C", end=.03):
        p, q = np.asarray(p, float), np.asarray(q, float); l = np.linalg.norm(q-p)-2*end
        if l < pitch: return
        n = min(max(2, int(l/pitch)+1), 24); n -= n % 2; n = max(n, 2); pi = l/(n-1); key = (n, max(1, round(pi/.012)), d); pi = key[1]*.012
        if key not in s.rows: s.rows[key] = (join(*[move(screw(d), T((i-(n-1)/2)*pi)) for i in range(n)]), {})
        e = (q-p)/np.linalg.norm(q-p); c = (p+q)/2; N = nrm([s.k, side, 0]); X = np.array([e[0], 0, e[1]]); s.rows[key][1].setdefault((name, mat, grade), []).append(frame(np.array([c[0], side*s.h(c[0]), c[1]])+N*off, N, np.cross(N, X)))
    rows = None
    def span(s, poly, b):                        # interval of a inside a polygon at height b
        x = [p[0]+(q[0]-p[0])*(b-p[1])/(q[1]-p[1]) for p, q in zip(poly, list(poly[1:])+[poly[0]]) if (p[1]-b)*(q[1]-b) < 0]; return (min(x), max(x)) if len(x) > 1 else None
    # ------------------------------------------------------------------ outside
    def tiles(s, side, poly, seed, grade):
        f, p = L.S_TILE_AF, L.S_TILE_AF+L.S_TILE_GAP; R0 = f/math.sqrt(3); g = np.random.default_rng(abs(seed)); u = s.up; v = np.array([-u[1], u[0]]); hexa = np.array([(R0*math.sin(math.pi/3*k), R0*math.cos(math.pi/3*k)) for k in range(6)])[::-1]; c0 = np.mean(poly, 0); full = dict(tile=[], tile_old=[], tile_new=[]); studs = []; mesh = puck(hexa, L.S_TILE_T, .006); nt = 0
        for j in range(-40, 41):
            for i in range(-30, 31):
                c = c0+v*p*(i+.5*(j % 2))+u*p*math.sqrt(3)/2*j; q = [c+v*x+u*y for x, y in hexa]; k = q
                for a, b in zip(poly, list(poly[1:])+[poly[0]]):
                    t = nrm(np.subtract(b, a)); n = np.array([t[1], -t[0]]); k = clip(k, n, n@np.asarray(a)) if len(k) > 2 else []
                ar = area(k)/area(q)
                if ar < .06: continue
                mat = "tile_old" if g.random() < .07 else "tile"
                if ar > .995: full[mat].append(s.on(side, c[0], c[1], g.normal(0, .0012), tilt=g.normal(0, .32, 2))); studs.append(s.on(side, c[0], c[1], -L.S_TILE_T))
                else: s.put("heat-shield tile, trimmed to the edge", s.lay(puck(k, L.S_TILE_T, .005, 1), side, g.normal(0, .0012)), mat, None, grade); nt += 1
        full["tile_new"] += [full["tile"].pop(int(g.integers(len(full["tile"])))) for _ in range(2)]
        for k, at in full.items(): s.put("heat-shield tile, hexagon", mesh, k, at, grade, True)
        s.put("tile studs, set of three", join(*[move(cyl(.007, .018, 6, -.018, 0), polar(90+120*k, .07)) for k in range(3)]), "machined", studs, "D", True)
        s.put("tile plug, bright", cyl(.011, .004, 10, -.0015, .001), "tile_new", [full["tile"][int(i)] @ T(0, 0, .0005) for i in g.integers(0, len(full["tile"]), 9)], "C", True)
    def edges(s):
        g = s.g; n = 4; P = s.P; E = []; 
        for i in range(3): t = nrm(P[i+1]-P[i]); E.append((P[i], P[i+1], t, np.array([t[1], -t[0]])))
        def mitre(i, end):                       # direction in which a section runs at a corner
            a = E[i][3]; b = np.array([-1., 0]) if (i == 0 and not end) or (i == 2 and end) else E[i+1 if end else i-1][3]
            if b[0] == -1.: d = np.array([0, 1.]); return d/(d@a)
            d = a+b; return d/(d@a)
        def sec(i, x, off, ts, back=0.):
            a, b, t, nn = E[i]; l = np.linalg.norm(b-a); m0, m1 = mitre(i, 0), mitre(i, 1); f = 1-min(1, x/.5); f1 = 1-min(1, (l-x)/.5); mv = nn+(m0-nn)*f+(m1-nn)*f1; c = a+t*x; out = []
            for q in ts: e = -s.c+(s.c-off)*math.cos(q); p = c+mv*e; out.append((p[0], (s.h(p[0])-off)*math.sin(q), p[1]))
            if back: p = c-mv*(s.c+back); out.append((p[0], -(s.h(p[0])-off), p[1]))
            return np.array(out)
        names = ["trailing edge", "tip edge", "leading edge"]; tt = np.linspace(rad(90), rad(-38), 9); tl = np.linspace(rad(-41), rad(-90), 5); tn = np.linspace(rad(90), rad(-90), 11)
        for i, (a, b, t, nn) in enumerate(E):
            l = np.linalg.norm(b-a); k = round(l/.252); 
            for j in range(k):
                x0, x1 = l*j/k+(.002 if j else 0), l*(j+1)/k-(.002 if j < k-1 else 0); o = g.normal(0, .001); S_ = [(sec(i, x, q+o, tt), sec(i, x, .056, tt)) for x, q in ((x0, .004), (x0+.005, 0), (x1-.005, 0), (x1, .004))]
                s.put(f"{names[i]} block, rounded tile", shell(S_), "tile_old" if g.random() < .08 else "tile", None, "B")
            k = max(1, round(l/1.25))
            for j in range(k):
                x0, x1 = l*j/k+(.003 if j else 0), l*(j+1)/k-(.003 if j < k-1 else 0); xs = np.linspace(x0, x1, 5)
                s.put(f"{names[i]} nose skin", shell([(sec(i, x, .062, tn), sec(i, x, .070, tn)) for x in xs]), "steel", None, "D")
                s.put(f"{names[i]} strip, steel side", shell([(sec(i, x, 0, tl, .035), sec(i, x, .006, tl, .035)) for x in xs]), "steel" if s.kind == "aft" else "rust", None, "B")
                p, q = a+t*x0-nn*(s.c+.018), a+t*x1-nn*(s.c+.018); s.row(-1, p, q, .062, .011, .0, "edge strip screws, one row", grade="C")
                for x in np.arange(x0+.15, x1-.05, .30): S_ = [(sec(i, y, .070, tn), sec(i, y, .110, tn)) for y in (x, x+.005)]; s.put(f"{names[i]} nose former", shell(S_), "machined", None, "D")
    def skins(s):
        A = s.kind == "aft"; c = s.c; P = s.P; s.rows = {}; W = inset(P, [c+.004, c+.004, c+.004, .012]); s.W = W; g = s.g
        s.tiles(1, W, 3, "B")
        bs = np.arange(math.floor(min(p[1] for p in W)/s.rp)*s.rp, max(p[1] for p in W), s.rp); as_ = [s.a0-.1]+s.spars[1:]+[s.a1+.1]; I = inset(P, [c*.8]*3+[.004])
        for i, (a0, a1) in enumerate(zip(as_, as_[1:])):       # windward skin and felt, bay by bay
            for j in range(0, len(bs), 2):
                q = rect(I, a0+.002, a1-.002, bs[j]+.002, bs[j]+2*s.rp-.002)
                if area(q) > .02: s.put("inner skin, heat-shield side", s.plate(q, 1, .008, -.078, wavy=.0008, seed=i*50+j, fine=.4), "steel", None, "D")
                q = rect(W, a0+.12, a1+.115, bs[j]+.3, bs[j]+2*s.rp+.294) if i or 1 else []
                if i == 0: q = rect(W, a0, a1+.115, bs[j]+.3, bs[j]+2*s.rp+.294)
                if area(q) > .02: s.put("felt blanket under the tiles", s.plate(q, 1, .018, -.0605), "felt", None, "C")
        Z = []
        if A:                                    # steel side: frame, foot with 19 holes, tiled middle
            F0 = inset(P, [2.30, .62, .30, .05]); s.F0 = F0; full = inset(P, [c+.035, c+.035, c+.035, .004]); foot = rect(full, -1, 9, -1, 2.296)
            hs = [(.44+.50*i+(.25 if j % 2 else 0), .62+.38*j) for j in range(4) for i in range(5)]; hs = [q for q in hs if q[0] < 2.72][:19]; s.holes = hs
            for a0, a1 in ((0, 1.31), (1.31, 9)): q = rect(foot, a0+.0015, a1-.0015, -1, 9); s.put("foot panel, bare steel, round holes", s.plate(q, -1, .008, 0, [circle(.118, 28, h) for h in hs if a0 < h[0]-.12 and h[0]+.12 < a1] if a0 or True else (), .0012, 5, .3), "skin", None, "B"); Z.append(q)
            tipz = rect(full, F0[1][0]+.002, 9, 2.302, 99); 
            for b0, b1 in ((2.30, 3.75), (3.75, 5.2), (5.2, 6.4), (6.4, 9)):
                for a0, a1 in ((0, 2.66), (2.66, 9)):
                    q = rect(tipz, a0+.0015, a1-.0015, b0+.0015, b1-.0015)
                    if area(q) > .01: s.put("frame panel at the tip, bare steel", s.plate(q, -1, .008, 0, (), .001, int(b0*10+a0), .3), "skin", None, "B"); Z.append(q)
            rest = rect(full, 0, F0[1][0], 2.302, 99); t = nrm(F0[3]-F0[2]) if len(F0) > 3 else None; n = np.array([t[1], -t[0]]); lead = clip(rest, -n, -(n@F0[2])-.002)
            for b0, b1 in ((0, 8.4), (8.4, 10.1), (10.1, 13)): 
                q = rect(lead, -1, 9, b0+.0015, b1-.0015)
                if area(q) > .01: s.put("frame panel at the leading edge, bare steel", s.plate(q, -1, .008, 0, (), .0008, int(b0), .3), "skin", None, "B"); Z.append(q)
            s.tiles(-1, inset(F0, [.01]*4), 5, "B")
            for b0 in np.arange(2.3, 12, 1.5):
                q = rect(inset(P, [2.2, .55, .24, .004]), -1, 9, b0+.002, b0+1.498)
                if area(q) > .02: s.put("inner skin, steel side", s.plate(q, -1, .008, -.078, wavy=.0008, seed=int(b0*9), fine=.4), "steel", None, "D"); s.put("felt blanket under the tiles", s.plate(rect(F0, -1, 9, b0+.002, b0+1.498), -1, .018, -.0605), "felt", None, "C")
            for p, q in zip(F0, F0[1:]+F0[:1]):  # wall round the tiled pocket
                t = nrm(q-p); n = np.array([t[1], -t[0]]); w = [p+n*.000, q+n*.000, q+n*.006, p+n*.006]; s.put("edge wall of the tiled pocket", s.plate(w, -1, .082, .0035), "machined", None, "C"); s.row(-1, p+n*.03, q+n*.03, .075, .011, 0, "pocket edge screws, one row")
            tb = s.on(-1, 0, 0)[:3, :3]; at = [s.on(-1, *h) for h in hs]
            s.put("round hole, rolled rim", rev([(.098, -.05), (.118, -.05), (.120, .002), (.136, .002), (.138, .005), (.134, .009), (.112, .010), (.102, .004), (.098, -.02)], 32), "machined", at, "B", True)
            s.put("round hole, dark cup", rev([(0, -.052), (.100, -.052), (.100, -.012), (.094, -.012), (.090, -.040), (0, -.044)], 24), "paint_black", at, "C", True)
            s.put("round hole, plug stud", join(cyl(.024, .012, 12, -.045), move(bolt(.012), T(0, 0, -.034))), "machined", at, "D", True)
            s.put("round hole, rim screws", join(*[move(screw(.007), polar(60*k+30, .128, .007)) for k in range(6)]), "steel", at, "D", True)
        else:
            full = inset(P, [c+.035, c+.035, c+.035, .004]); b_ = np.arange(-1.6, 6.5, .98)
            for i, (a0, a1) in enumerate(((0, 1.35), (1.35, 2.3), (2.3, 9))):
                for b0 in b_: 
                    q = rect(full, a0+.0015, a1-.0015, b0+.0015, b0+.9785)
                    if area(q) > .01: s.put("skin panel, bare steel", s.plate(q, -1, .008, 0, (), .0011, int(b0*10+a0*7), .25), "skin", None, "B"); Z.append(q)
        for q in Z:                              # seams and screw rows round every panel
            for a, b in zip(q, q[1:]+q[:1]):
                t = nrm(b-a); n = np.array([-t[1], t[0]]); l = np.linalg.norm(b-a)
                if l < .12: continue
                k = max(1, math.ceil(l/1.5))
                for j in range(k): s.row(-1, a+t*l*j/k+n*.028, a+t*l*(j+1)/k+n*.028, .066, .010, .0, "skin screws, one row")
                if abs(t[0]) < 1e-3 and b[1] > a[1] and b[0] < s.a1-c-.06 and abs(b[0]-s.a0) > .1 or abs(t[1]) < 1e-3 and b[0] < a[0] and b[1] < max(p[1] for p in Z[-1])-.05: s.put("weld seam between skin panels", s.lay(weld_line(a-n*.0015, b-n*.0015, seed=int(l*1000)), -1), "weld", None, "C")
    # ------------------------------------------------------------------ inside
    def frames_in(s):
        A = s.kind == "aft"; I = inset(s.P, [.07, .07, .07, 0]); d = s.DP; hi = lambda a: float(s.h(a))-d; X = np.eye(4); X[:3, 0], X[:3, 1], X[:3, 2] = (0, 0, 1), (0, 1, 0), (-1, 0, 0); s.X = X; ribs = {}; clips = []; bs = []; b = math.ceil((min(p[1] for p in I)+.05)/s.rp)*s.rp
        while b < max(p[1] for p in I)-.12:
            iv = s.span(I, b); bs.append(b); e = s.spars+[9]
            for a0, a1 in zip(e, e[1:]):
                lo, up = max(a0+.012, iv[0]), min(a1-.006, iv[1])
                if up-lo > .14: ribs.setdefault((round(lo, 3), round(up, 3)), []).append(T(0, 0, b)); clips += [(lo, b)]+([(up, b)] if up > a1-.01 else [])
            b += s.rp
        s.bs = bs
        for (a0, a1), at in ribs.items():
            h0, h1 = hi(a0), hi(a1); n = max(1, int((a1-a0)/(.36 if A else .30))); H = [circle(min(.6*hi(a), .115), 20, (a, 0)) for a in (a0+(a1-a0)*(k+.5)/n for k in range(n)) if hi(a) > .045]; web = prism([(a0, -h0), (a1, -h1), (a1, h1), (a0, h0)], .005, -.0025, H); fl = [hull([(a, sg*(hi(a)-e), z) for a in (a0, a1) for e in (.0, .006) for z in (-.028, .028)]) for sg in (1, -1)]
            rims = [move(tube(np.hypot(*np.subtract(h[0], np.mean(h, 0)))-.002, np.hypot(*np.subtract(h[0], np.mean(h, 0)))+.010, .012, 20, -.006), T(*np.mean(h, 0), 0)) for h in H]; s.put("rib, flanged, with lightening holes", join(web, *fl, *rims), "machined", at, "D")
        for i, a in enumerate(s.spars):          # spars along the hinge line
            ps = [p[1]+(q[1]-p[1])*(a-p[0])/(q[0]-p[0]) for p, q in zip(I, I[1:]+I[:1]) if (p[0]-a)*(q[0]-a) < 0]; b0, b1 = (min(ps), max(ps)) if len(ps) > 1 else (s.b0+.07, s.b1-.10); h = hi(a); n = int((b1-b0)/s.rp); t = .008 if i else .016
            H = [circle(min(.55*h, .10), 22, (b, 0)) for b in (np.array(bs)+s.rp/2) if b0+.2 < b < b1-.2 and i]; web = move(prism([(b0, -h), (b1, -h), (b1, h), (b0, h)], t, -t if not i else -t/2, H), T(a) @ X); s.put("root spar, thick web" if not i else "spar, web with lightening holes", web, "machined", None, "D")
            for sg in (1, -1):
                w = .07 if i else .09; y = sg*(h-.005); s.put("spar cap, angle", union(box(w, .010, b1-b0, (a+(w/2 if i else w/2+.016), y, (b0+b1)/2), .002), box(.010, .05, b1-b0, (a+(.009 if i else .021), y-sg*.025, (b0+b1)/2), .002)), "steel", None, "D")
                if i: s.put("spar cap rivets, one row", join(*[move(screw(.010), T(k*.085)) for k in np.arange(-3.5, 4)]), "machined", [frame((a+.045, y-sg*.005, b), (0, -sg, 0), (1, 0, 0)) for b in (np.array(bs)+s.rp/2) if b0+.4 < b < b1-.4], "D", True)
        hr = hi(s.a0); s.put("root spar stiffener with bolts", join(box(.05, .007, .30, (-.040, 0, 0), .002), box(.007, .055, .30, (-.0195, .024, 0), .002), *[move(bolt(.010), T(-.022, .032, z) @ Rot("y", -90)) for z in (-.11, 0, .11)]), "machined", [T(s.a0, y, b) for b in np.arange(s.b0+.25, s.b1-.25, .37) for y in (-hr*.72, hr*.30) if min(abs(b-q) for q in s.st) > .5*s.bay+.12 and abs(b-(3.55 if A else 1.95)) > .30], "D")
        cl = join(box(.045, .004, .10, (0, 0, 0), .001), box(.004, .040, .10, (0, .020, 0), .001), move(bolt(.010), T(.012, .002, .03) @ Rot("x", -90)), move(bolt(.010), T(.012, .002, -.03) @ Rot("x", -90)))
        s.put("rib clip with bolts", cl, "galv", [T(a+(.026 if k else .014), sg*hi(a)*.55, b+sg*.004) @ (np.eye(4) if sg > 0 else Rot("x", 180)) @ Rot("x", 90) for k, (a, b) in enumerate(clips) for sg in (1, -1)], "D")
        hat = lambda l, d_=.034, w=.030: prism([(-w, 0), (-w, .003), (-w*.55, .003), (-w*.40, d_), (w*.40, d_), (w*.55, .003), (w, .003), (w, 0), (w*.52, 0), (w*.36, d_-.003), (-w*.36, d_-.003), (-w*.52, 0)], l, 0, centre=True)
        L1 = s.rp-.075; at1, at2 = [], []; pit = .20 if A else .22; J = inset(s.P, [.12, .12, .12, .05]); h1 = hat(L1); full = inset(s.P, [s.c+.04]*3+[.03])
        for a in np.arange(s.a0+.13, s.a1, pit):
            if min(abs(a-x-.03) for x in s.spars) < .06: continue
            for b in [bs[0]-s.rp]+bs:
                q = [(a-.03, b+.04), (a+.03, b+.04), (a+.03, b+s.rp-.04), (a-.03, b+s.rp-.04)]; ok = lambda R_: all(area(rect(R_, *([p[0]-.001, p[0]+.001, p[1]-.001, p[1]+.001]))) > 1e-9 for p in q)
                if ok(J): at1 += [frame((a, sg*hi(a), b+s.rp/2), (0, 0, 1), (0, -sg, 0)) for sg in (1, -1)]
        s.put("stringer, hat section", h1, "steel", at1, "D", True)
        if A:                                    # stand-off stringers lift the bare steel skins level with the tiles
            F0 = s.F0; h2 = hat(.60, .070, .036)
            for b in np.arange(.5, 2.2, .19): at2 += [frame((a, -(s.h(a)-.009), b), (1, 0, 0), (0, 1, 0)) for a in (.42, 1.06, 1.70, 2.34)] if False else []
            for a in (.18, .69, 1.19, 1.69, 2.19, 2.63): at2 += [frame((a, -(s.h(a)-.009), b), (0, 0, 1), (0, 1, 0)) for b in (.52, 1.16, 1.80)]
            at2 += [frame((a, -(s.h(a)-.009), b), (0, 0, 1), (0, 1, 0)) for a in (2.42, 2.58, 2.74) for b in np.arange(2.65, 6.8, .64)]
        else:
            h2 = hat(.60, .070, .036)
            for a in np.arange(s.a0+.2, s.a1, .24):
                for b in np.arange(-1.6, 6.2, .64):
                    if all(area(rect(full, a-.04, a+.04, z-.001, z+.001)) > 1e-6 for z in (b-.31, b+.31)): at2.append(frame((a, -(s.h(a)-.009), b), (0, 0, 1), (0, 1, 0)))
        s.put("stand-off stringer under the bare skin", h2, "steel", at2, "D", True)
        a = s.spars[1]+.10; pts = [(s.a0-.05, 0, s.st[1]+.62), (s.a0+.25, .0, s.st[1]+.62), (a, 0, s.st[1]+.7)]+[(a, .0, b) for b in np.arange(s.st[1]+1, s.st[2]+.6, .5)]; s.put("sensor cable inside the blade", pipe(pts, .012, .12, 8), "cable", None, "D"); s.put("sensor box inside the blade", join(box(.16, .07, .22), *[move(bolt(.008), T(x, .035, z) @ Rot("x", -90)) for x in (-.06, .06) for z in (-.09, .09)]), "paint_grey", T(*pts[-1]), "D")
    # ------------------------------------------------------------------ hinge
    def hinge(s):
        A = s.kind == "aft"; rb, ax = s.rb, s.ax; n = 5; seg = (s.bay-.10)/n; pr = rb*.46; ay = s.ay; H = [T(ax, ay, b) for b in s.st]; zs = [(k-2)*seg for k in range(n)]; f = rb/.125
        s.put("hinge pin", rev([(0, -.5*s.bay+.0), (pr*.8, -.5*s.bay), (pr, -.5*s.bay+.012), (pr, .5*s.bay-.012), (pr*.8, .5*s.bay), (0, .5*s.bay)], 28), "machined", H, "D", True)
        s.put("hinge pin nut, castellated", cut(prism(circle(pr*1.75, 6), .035*f+.01, 0), *[move(box(.012, .4, .018, bevel=0), T(0, 0, .045*f) @ Rot("z", 60*k)) for k in range(3)]), "forged", [h @ T(0, 0, .5*s.bay-.052) for h in H], "D", True); s.put("hinge pin head", cyl(pr*1.6, .035, 28, 0, .006), "forged", [h @ T(0, 0, -.5*s.bay+.012) for h in H], "D", True)
        s.put("hinge barrel segment", rev([(pr+.012, -seg/2+.004), (rb-.008, -seg/2+.004), (rb, -seg/2+.012), (rb, seg/2-.012), (rb-.008, seg/2-.004), (pr+.012, seg/2-.004)], 36), "machined", [h @ T(0, 0, z) for h in H for z in zs], "C", True)
        s.put("bushing", tube(pr+.0005, pr+.014, seg-.002, 28, -seg/2+.001), "brass", [h @ T(0, 0, z) for h in H for z in zs], "D", True); s.put("thrust washer", tube(pr+.001, rb*.93, .0065, 28, -.00325), "brass", [h @ T(0, 0, z+seg/2) for h in H for z in zs[:-1]], "D", True)
        s.put("grease nipple", join(cyl(.009, .010, 6, 0, 0), cyl(.005, .014, 8, .009), move(ball(.0055, 8), T(0, 0, .025))), "brass", [h @ T(0, 0, z) @ Rot("z", -100) @ T(rb-.001) @ Rot("y", 90) for h in H for z in zs], "D", True)
        fy = .125*f; lf = lug([(s.a0-ax-.016-.018, -fy), (s.a0-ax-.016-.018, fy)], rb*1.02, seg*.62, rb-.004); s.put("hinge lug on the flap", lf, "forged", [h @ T(0, 0, z) for h in H for z in (zs[1], zs[3])], "C"); tf = s.a0-ax-.016
        s.put("lug foot on the root spar", box(.022, .29*f, seg*1.25, (tf-.011, 0, 0), .005), "forged", [h @ T(0, 0, z) for h in H for z in (zs[1], zs[3])], "D"); bz = [seg*.42, -seg*.42]
        s.put("lug foot bolt", bolt(.020*f), "machined", [h @ T(tf-.022, y, z+w) @ Rot("y", -90) for h in H for z in (zs[1], zs[3]) for w in bz for y in (-.115*f, 0, .115*f)], "D", True)
        for b in s.st:                           # hull side: feet follow the hull, so each station has its own
            h = T(ax, ay, b); hy = .22*f
            for z in (zs[0], zs[2], zs[4]):
                d1 = ax-s.hull_a(b+z, ay)-.045
                if d1 > rb*.75: s.put("hinge lug on the hull", lug([(-d1, -hy*.75), (-d1, hy*.75)], rb*1.02, seg*.62, rb-.004), "forged", h @ T(0, 0, z), "C")
                y_ = .33*f; s.put("lug foot on the hull, thick plate", hull([(-(ax-s.hull_a(b+z+q, y+ay))+e, y+(-.008*np.sign(y) if e > .02 else 0), z+q*(.93 if e > .02 else 1)) for y in np.linspace(-y_, y_, 7) for q in (-seg*.62, seg*.62) for e in (-.004, .036, .044)]), "forged", h, "C")
                at = [h @ frame((-(ax-s.hull_a(b+z+w, y+ay))+.044, y, z+w), (1, y/4, 0), (0, 0, 1)) for w in bz for y in (-.29*f, -.20*f, .20*f, .29*f)]; s.put("hull lug bolt", bolt(.022*f), "machined", at, "C", True)
            Y, Z_ = .52*f+.05, s.bay/2+.12; hp = lambda u, v, e=0.: (np.array([s.hull_a(b+(2*v-1)*Z_, (2*u-1)*Y)+e, (2*u-1)*Y, b+(2*v-1)*Z_]), np.array([1., 0, 0])); s.put("hull reinforcement plate", sheet(lambda u, v: hp(u, v, .014), 9, 5, .016), "steel", None, "C")
            c = [hp(u, 0, .008)[0] for u in np.linspace(0, 1, 13)]+[hp(1, v, .008)[0] for v in np.linspace(0, 1, 13)[1:]]+[hp(u, 1, .008)[0] for u in np.linspace(1, 0, 13)[1:]]+[hp(0, v, .008)[0] for v in np.linspace(1, 0, 13)[1:-1]]; g = np.random.default_rng(int(b*100))
            for i in range(4): e = (c+c[:1])[12*i:12*i+13]; s.put("weld bead round the reinforcement plate", sweep(circle(.011, 6), [np.asarray(q)+g.normal(0, .0012, 3) for q in e]), "weld", None, "C")
        t = [(s.st[i]+.5*s.bay, s.st[i+1]-.5*s.bay) for i in range(len(s.st)-1)]
        for b0, b1 in t:
            s.put("torque tube along the hinge line", tube(pr*.62, pr*.86, b1-b0+.04, 24, -.02), "steel", T(ax, ay, b0), "D"); s.put("torque tube coupling", join(rev([(pr*.87, -.05), (pr*1.3, -.05), (pr*1.35, -.045), (pr*1.35, -.012), (pr*1.9, -.012), (pr*1.9, .012), (pr*1.35, .012), (pr*1.35, .045), (pr*1.3, .05), (pr*.87, .05)], 28), *[move(bolt(.010), polar(60*k, pr*1.62, .012)) for k in range(6)]), "machined", [T(ax, ay, z) for z in (b0+.07, b1-.07, (b0+b1)/2)], "D", True)
    # ------------------------------------------------------------------ cover along the root
    def cover(s):
        A = s.kind == "aft"; f = 1. if A else .72; yl = s.h0+.016; al = s.a0+.035; yf = yl+.11*f; s.yf = yf
        def cs(u, b, side, e=0.):                # u 0 at the hull, 1 at the lip over the blade
            a0 = s.hull_a(b, yf)+.004; q = u*math.pi/2; a = a0+(al-a0)*(.35*u+.65*math.sin(q)); y = yl+(yf-yl)*(1-u)**1.4; e_ = 1e-3; d = lambda x: (a0+(al-a0)*(.35*x+.65*math.sin(x*math.pi/2)), yl+(yf-yl)*(1-min(x, 1))**1.4); p, r = d(max(u-e_, 0)), d(min(u+e_, 1)); n = nrm([-(r[1]-p[1]), r[0]-p[0], 0]); n = n if n[1] > 0 else -n; return np.array([a, side*y, b])+np.array([n[0], side*n[1], 0])*e, np.array([n[0], side*n[1], 0])
        s.cs = cs; s.cv, sr = [], []; ends = [s.b0+.02]+[x for b in s.st for x in (b-.5*s.bay, b+.5*s.bay)]+[s.b1-.02]; R_ = np.random.default_rng(4)
        def panel(b0, b1, side, u0=0., u1=1., name="hinge cover panel", mat="skin", grade="B", e=0., t=.005):
            s.put(name, sheet(lambda u, v: cs(u0+(u1-u0)*u, b0+(b1-b0)*v, side, e+.0012*math.sin(9*u+5*v+b0)), 9, 6, t), mat, None, grade)
        def rows(b0, b1, side, us, n=None, e=0., end=.03):
            n = max(3, int((b1-b0-2*end)/.075)+1)
            for u in us: s.cv += [frame(*(lambda p, m_: (p, m_, UP))(*cs(u, z, side, e))) for z in np.linspace(b0+end, b1-end, n)]
        for i in range(0, len(ends), 2):         # long covers between the hinge stations
            b0, b1 = ends[i], ends[i+1]
            if b1-b0 < .15: continue
            k = max(1, round((b1-b0)/1.15)); z = np.linspace(b0, b1, k+1)
            for c, d in zip(z, z[1:]):
                panel(c+.0015, d-.0015, -1); rows(c, d, -1, (.10, .93)); panel(c+.0015, d-.0015, 1, name="hinge cover panel, heat-shield side", mat="steel", grade="C", e=-.052); s.tilecover(c, d, R_)
                for w in (c+.022, d-.022): s.cv += [frame(*(lambda p, m_: (p, m_, UP))(*cs(u, w, -1))) for u in np.linspace(.18, .86, 6)]
            for w in np.arange(b0+.03, b1, max(.36, (b1-b0-.06)/max(1, round((b1-b0)/.42)))):          # formers under the cover
                for side in (1, -1): e = -.007 if side < 0 else -.059; s.put("cover former, bent strip", shell([(np.array([cs(u, w+dz, side, e)[0] for u in np.linspace(.02, .97, 9)]), np.array([cs(u, w+dz, side, e-.035)[0] for u in np.linspace(.02, .97, 9)])) for dz in (-.003, .003)]), "galv", None, "D")
        for b in s.st:                           # over each hinge: a cover with a window, so the knuckles show
            b0, b1 = b-.5*s.bay, b+.5*s.bay; w = .27 if A else .22; dark = "skin" if A else "paint_black"
            for side in (-1, 1):
                e, mt, nm = (0., dark, "hinge bay cover with window") if side < 0 else (-.052, "steel", "hinge bay cover, heat-shield side")
                for c, d, u0, u1 in ((b0+.002, b-w, 0, 1), (b+w, b1-.002, 0, 1), (b-w+.001, b+w-.001, 0., .20)): panel(c, d, side, u0, u1, nm, mt, "B" if side < 0 else "C", e)
                for c, d in ((b0, b-w), (b+w, b1)):
                    if side < 0: rows(c, d, -1, (.10, .5, .93))
                    else: s.tilecover(c, d, R_)
                p = [cs(u, z, side, e+.004)[0] for u, z in [(.20, b-w), (.55, b-w), (.97, b-w)]]+[cs(u, z, side, e+.004)[0] for u, z in [(.97, b+w), (.55, b+w), (.20, b+w)]]
                for q in (p[:3], p[3:], [p[5], p[0]]): s.put("rim of the hinge window", sweep(circle(.011, 8), q), "machined", None, "C")
        for side in (-1, 1):                     # seal along the hinge line, both faces
            for z0, z1 in zip(np.linspace(s.b0+.02, s.b1-.02, 11 if A else 7), np.linspace(s.b0+.02, s.b1-.02, 11 if A else 7)[1:]):
                y = side*(s.h0+(.006 if side < 0 else .006)); s.put("seal strip along the hinge line", hull([(al+x, y+side*v, z) for z in (z0+.001, z1-.001) for x, v in ((-.02, 0), (-.018, .010), (.012, .012), (.03, .002), (.028, 0))]), "rubber", None, "C"); s.put("seal retainer strip", box(.022, .003, z1-z0-.004, (al-.006, y+side*.0125, (z0+z1)/2), .0008), "galv", None, "C"); sr += [frame((al-.006, y+side*.0139, z), (0, side, 0), UP) for z in np.linspace(z0+.03, z1-.03, 12)]
        for b, sg in ((s.b0+.02, 1), (s.b1-.02, -1)):          # block that closes each end
            ah = s.hull_a(b)+.01; w = al-ah-.05
            for k, (mt, q) in enumerate((("rubber", .03), ("felt", .02), ("steel", .008), ("rubber", .03), ("steel", .010))): z = b+sg*(.02+sum((.03, .02, .008, .03)[:k])); s.put("static seal block, "+("rubber" if mt == "rubber" else "felt" if mt == "felt" else "clamp plate"), box(w, 2*(s.h0-.03), q-.001, (ah+w/2, 0, z+sg*q/2), .003), mt, None, "D")
            s.put("static seal bolt", bolt(.012), "machined", [T(ah+w*u, y, b+sg*.118) @ (np.eye(4) if sg > 0 else Rot("x", 180)) for u in (.12, .5, .88) for y in (-.8*(s.h0-.05), 0, .8*(s.h0-.05))], "D", True)
        s.put("cover screw", screw(.010), "steel", s.cv, "C", True); s.put("seal retainer screw", screw(.008), "steel", sr, "D", True); s.cap(cs, al)
    def tilecover(s, b0, b1, g):                 # smaller tiles on the heat-shield side of the cover
        n = max(1, round((b1-b0)/.2)); us = [0, .27, .60, .985]
        for z0, z1 in zip(np.linspace(b0, b1, n+1), np.linspace(b0, b1, n+1)[1:]):
            for u0, u1 in zip(us, us[1:]): o = g.normal(0, .001); s.put("hinge cover tile, small", sheet(lambda u, v: s.cs(u0+.006+(u1-u0-.012)*u, z0+.002+(z1-z0-.004)*v, 1, o-(.004 if u in (0, 1) or v in (0, 1) else 0)), 5, 4, .044), "tile_old" if g.random() < .1 else "tile", None, "B")
    def cap(s, cs, al):                          # tiled beak above the root, and a short one below on the forward flaps
        g = np.random.default_rng(9)
        for b, sg, H in ([(s.b1-.02, 1, 1.45)] if s.kind == "aft" else [(s.b1-.02, 1, 1.0), (s.b0+.02, -1, .9)]):
            def fn(u, v, o=0.):                  # u across from the steel side to the heat-shield side, v away from the flap
                q = (u-.5)*2; z = b+sg*H*v; w = s.yf*(1-v)**.8+.02; y = q*w; hh = s.hull_a(z, y); top = (al-s.hull_a(b))*(1-v)**1.25*(1-abs(q)**2.6)+.012; return np.array([hh+top+o, y, z])
            def fv(u, v, o=0.): p = fn(u, v, o); d = fn(min(u+.01, 1), v, o)-fn(max(u-.01, 0), v, o); e = fn(u, min(v+.01, 1), o)-fn(u, max(v-.01, 0), o); n = nrm(np.cross(d, e)); return p, n if n[0] > 0 else -n
            for i in range(7):
                for j in range(6 if H > 1.2 else 4): J = 6 if H > 1.2 else 4; o = g.normal(0, .001); s.put("tile on the pointed root cap", sheet(lambda u, v: fv((i+.02+.96*u)/7, .985*(j+.015+.97*v)/J, o-(.004 if u in (0, 1) or v in (0, 1) else 0)), 4, 4, .04), "tile_old" if g.random() < .12 else "tile", None, "B")
    # ------------------------------------------------------------------ what turns it
    def drive(s):
        A = s.kind == "aft"; f = 1. if A else .8; bd = (s.st[0]+s.st[1])/2+.75 if A else (s.st[1]+s.st[0])/2+.15; bd = 3.35 if A else 1.80; hs = s.hull_a(bd)-.012; yg = -.02; ag = hs-.40*f; X = T(ag, yg, bd)       # gearbox axis runs along the hinge line
        s.put("drive base plate", box(.028, .95*f, 1.55*f, (hs-.085, 0, bd), .006), "machined", None, "D"); s.put("drive base stand-off", join(box(.075, .10, .10), move(bolt(.018), T(-.066, .03, .0) @ Rot("y", -90))), "forged", [T(hs-.036, y*f, bd+z*f) for y in (-.40, .40) for z in (-.68, -.23, .23, .68)], "D"); s.put("drive base bolt", bolt(.022), "machined", [T(hs-.099, y*f, bd+z*f) @ Rot("y", -90) for y in (-.40, -.2, .2, .40) for z in (-.70, .70, -.35, .35)], "D", True)
        rg = .235*f; hg = .13*f; s.put("gearbox housing", union(rev([(0, -hg-.05), (rg*.45, -hg-.05), (rg*.5, -hg-.01), (rg*.93, -hg), (rg, -hg+.012), (rg, -.02), (rg*1.10, -.02), (rg*1.10, .02), (rg, .02), (rg, hg-.012), (rg*.93, hg), (rg*.5, hg+.01), (rg*.45, hg+.05), (0, hg+.05)], 40), *[move(box(rg*.98, .012, 2*hg*.95, (rg*.56, 0, 0), .002), Rot("z", 30*k)) for k in range(12)]), "cast", X, "D", True)
        s.put("gearbox joint bolt", bolt(.012), "machined", [X @ polar(20*k, rg*1.05, .02) for k in range(18)], "D", True); s.put("gearbox saddle", union(*[hull([(hs-.10, yg+y0*rg, bd+z+q) for y0 in (-1.05, 1.05) for q in (-.012, .012)]+[(ag, yg+y0*rg*.98, bd+z+q) for y0 in (-1, 1) for q in (-.012, .012)]) for z in (-hg*.7, hg*.7)]), "forged", None, "D")
        rm, lm = .082*f, .36*f; prof = [(0, 0), (rm*.80, 0), (rm*.84, .01), (rm*.84, .04)]; z = .05
        while z < lm-.06: prof += [(rm, z), (rm, z+.007), (rm*.87, z+.009), (rm*.87, z+.016)]; z += .018
        prof += [(rm*.98, z), (rm*.98, lm-.02), (rm*.9, lm), (0, lm)]; can = rev(prof, 28); mt = [(k, sg, X @ Rot("z", a) @ T(rg*.56) @ T(0, 0, sg*(hg+.012)) @ (np.eye(4) if sg > 0 else Rot("x", 180))) for sg in (1, -1) for k, a in enumerate((90, 210, 330))]
        s.put("motor can, finned", can, "paint_grey", [q[2] for q in mt], "D", True); s.put("motor end cap", join(cyl(rm*.72, .035, 24, lm-.002, .006), *[move(bolt(.007), polar(60*k, rm*.84, lm-.004)) for k in range(6)]), "machined", [q[2] for q in mt], "D", True); s.put("motor flange", join(rev([(0, -.012), (rm*1.2, -.012), (rm*1.2, .004), (0, .004)], 28), *[move(bolt(.009), polar(45*k, rm*1.08, .004)) for k in range(8)]), "machined", [q[2] for q in mt], "D", True)
        s.put("motor plug", join(cyl(.022, .045, 14), cyl(.028, .012, 14, .012), cyl(.014, .03, 10, .043)), "machined", [q[2] @ T(0, 0, lm+.03) for q in mt], "D", True)
        yh = -.115 if A else -.07; bc = bd+.0; za = hg+.075; crank = (ag+.02, yg-.20*f-.02); hp = (s.ax+.02, yh)       # crank and link lie just above the gearbox
        s.put("output shaft", cyl(.045*f, .10, 24, 0, .004), "machined", T(ag, yg, bd+hg+.03), "D", True); lz = bd+hg+.105
        def arm(p, q, r0, r1, t, z, bore=.02): c = hull([(p[0]+r0*math.cos(x), p[1]+r0*math.sin(x), z+w) for x in np.linspace(0, 6.283, 20, endpoint=False) for w in (-t/2, t/2)]+[(q[0]+r1*math.cos(x), q[1]+r1*math.sin(x), z+w) for x in np.linspace(0, 6.283, 20, endpoint=False) for w in (-t/2, t/2)]); return cut(c, move(cyl(bore, 1, 16, -.5, 0), T(*q, z)))
        s.put("crank arm", arm((ag, yg), crank, .075*f, .042*f, .035, lz), "forged", None, "D"); s.put("linkage arm", between((*crank, lz+.05), (*hp, lz+.05), lambda l: rev([(0, .02), (.018, .02), (.018, .07), (.030, .10), (.030, l-.10), (.018, l-.07), (.018, l-.02), (0, l-.02)], 20)), "steel", None, "D")
        for q in (crank, hp): s.put("link rod end", move(tube(.0205, .045, .04, 24, -.02), T(*q, lz+.05)), "forged", None, "D"); s.put("link pin", join(cyl(.0198, .15, 16, -.075, .003), cyl(.030, .012, 16, .068, .002), cyl(.030, .012, 16, -.080, .002)), "machined", T(*q, lz+.05), "D", True)
        s.put("horn on the flap", union(*[move(lug([(s.a0-.03-hp[0], -.05), (s.a0-.03-hp[0], .08)], .045, .022, .0205), T(*hp, lz+.05+w)) for w in (-.036, .036)]+[box(.02, .17, .20, (s.a0-.026, yh+.02, lz+.05), .004)]), "forged", None, "D"); s.put("horn bolt", bolt(.013), "machined", [T(s.a0-.036, yh+.02+y, lz+.05+z) @ Rot("y", -90) for y in (-.062, .062) for z in (-.08, .08)], "D", True)
        t = ((hs-crank[0])/(hp[0]-crank[0])); yp = crank[1]+(hp[1]-crank[1])*t; s.put("port in the hull for the linkage", join(cut(box(.05, .24, .24, bevel=.01), box(.2, .15, .13, bevel=.01)), *[move(bolt(.011), T(.025, y, z) @ Rot("y", 90)) for y in (-.10, 0, .10) for z in (-.095, .095)]), "machined", T(hs+.012, yp, lz+.05), "D"); s.put("port gaiter", cut(box(.03, .15, .13, bevel=.02), box(.1, .072, .072, bevel=.02)), "rubber", T(hs+.012, yp, lz+.05), "D")
        # housing: side plates and a cover with slots
        w, hh, d = .92*f, 1.50*f, .62*f
        for sg in (1, -1):
            s.put("drive housing side plate", cut(box(d, .005, hh, (hs-.10-d/2, sg*w/2, bd), .001), *[box(.05, .1, .22, (hs-.10-d*u, sg*w/2, bd+z*f), .01) for u in (.3, .7) for z in (-.5, -.17, .17, .5)]), "paint_grey", None, "D"); s.put("drive housing end plate", cut(box(d, w-.02, .005, (hs-.10-d/2, 0, bd+sg*(hh/2-.004)), .001), *[move(cyl(.05, .2, 20, -.1, 0), T(hs-.10-d*.5, y, bd+sg*hh/2)) for y in (-.2, .2)]), "paint_grey", None, "D")
            s.put("drive housing corner angle", move(angle_l(.04, .004, hh-.02), T(hs-.10-d, sg*(w/2-.004), bd-hh/2+.01) @ Rot("z", 0 if sg < 0 else -90)), "galv", None, "D"); s.put("drive housing screws, one row", join(*[move(screw(.009), T(hs-.10-d+.02, sg*(w/2+.002), z) @ Rot("x", -90*sg)) for z in np.linspace(bd-hh/2+.05, bd+hh/2-.05, 14)]), "steel", None, "D")
        # looms: motors to a junction box, along the inside of the cover, with ties
        jb = np.array([hs-.16, .33*f, bd]); s.put("junction box", join(box(.10, .13, .34), *[move(bolt(.009), T(-.05, y, z) @ Rot("y", -90)) for y in (-.05, .05) for z in (-.15, .15)], *[move(cyl(.017, .03, 12, 0, .003), T(0, y, sg*.17) @ (np.eye(4) if sg > 0 else Rot("x", 180))) for y in (-.04, 0, .04) for sg in (1, -1)]), "paint_grey", T(*jb), "D")
        for k, sg, M in mt: p = (M @ np.array([0, 0, lm+.095, 1]))[:3]; e = jb+(0, (k-1)*.04, sg*.19); s.put("motor cable", pipe([p, p+(0, 0, sg*.06), (jb[0]-.10-.03*k, .30*f, p[2]+sg*.06), (e[0], e[1], e[2]+sg*.12), e], .011, .05, 8), "cable", None, "D")
        lo, hi = s.b0+.12, s.b1-.15; bl = np.arange(lo, hi, .16); ya = .22*f if A else .15; pa = lambda b: s.hull_a(b, ya)+.040
        for k, (r, mtl) in enumerate(((.017, "cable"), (.013, "cable"), (.010, "braid"), (.012, "red"))):
            y0 = ya+(k-1.5)*.030; s.put("cable loom in the hinge cover, one run", pipe([(s.hull_a(b, y0)+.050+.004*math.sin(b*3+k), y0+.004*math.sin(b*5+2*k), b) for b in bl], r, .04, 8, 3), mtl, None, "D")
        ti = []
        for b in np.arange(lo+.1, hi-.1, .22): ti.append(T(s.hull_a(b, ya)+.050, ya, b))
        s.put("cable tie", join(sweep([(-.0015, -.004), (.0015, -.004), (.0015, .004), (-.0015, .004)], [(.021*math.cos(q), .066*math.sin(q), 0) for q in np.linspace(0, 6.1, 22)]), box(.012, .010, .011, (.022, .012, 0), .002)), "plastic", ti, "D"); s.put("loom saddle on the hull", join(box(.006, .20, .035, (-.045, 0, 0), .001), box(.03, .016, .03, (-.032, .078, 0), .003), box(.03, .016, .03, (-.032, -.078, 0), .003), *[move(bolt(.009), T(-.042, y, 0) @ Rot("y", 90)) for y in (-.092, .092)]), "galv", ti[::2], "D")
        s.put("loom branch from the drive", pipe([jb+(0, 0, .19), jb+(0, .02, .32), (hs+.02, ya+.10, bd+.45*f), (pa(bd+.62)+.02, ya, bd+.70*f)], .016, .06, 8), "cable", None, "D"); s.put("grommet in the hull", move(rev([(.017, -.02), (.034, -.02), (.034, -.006), (.026, -.004), (.026, .006), (.034, .008), (.030, .02), (.017, .02)], 20), T(hs+.012, ya+.10, bd+.45*f) @ Rot("y", 90)), "rubber", None, "D")
    def extras(s):                               # what the photographs show beside the flap
        A = s.kind == "aft"; hp = lambda y, b, e=0.: np.array([s.hull_a(b, y)+e, y, b])
        if A:                                    # pair of bright bent pipes low beside the hinge cover
            for k in range(2): y0, y1, z0, z1, e = -.62-.075*k, -.86+.045*k, .95-.07*k, 2.75+.07*k, .10; y1 -= .12*k; pts = [hp(-.46, z0, e), hp(y1, z0, e), hp(y1, z1, e), hp(-.46, z1, e)]; s.put("bent pipe beside the hinge, bright", pipe(pts, .030, .16, 14, 7), "machined", None, "B"); 
            for k in range(2):
                y1 = -.86-.075*k; s.put("pipe clamp beside the hinge", clamp(.030, .03, .066), "galv", [frame(hp(y1, z, .10), UP, np.cross(UP, nrm([1, y1/4.5, 0]))) for z in (1.35, 1.85, 2.35)], "C"); s.put("pipe flange with bolts", join(*flange_pair(.030, None, 6, .008)), "machined", [frame(hp(-.50, z, .10), (0, 1, 0), (0, 0, 1)) for z in (.95-.07*k, 2.75+.07*k)], "C")
            p, q = hp(-.95, .46, .06), np.array([.10, -(s.h(.1)+.03), .40]); s.put("lock strut to the hull", between(p, q, lambda l: rev([(0, 0), (.022, 0), (.022, .06), (.034, .09), (.034, l-.09), (.022, l-.06), (.022, l), (0, l)], 16)), "machined", None, "C"); s.put("lock strut bracket", join(box(.10, .09, .14), *[move(bolt(.011), T(.05, y, z) @ Rot("y", 90)) for y in (-.03, .03) for z in (-.05, .05)]), "forged", [T(*hp(-.97, .46, .045)), T(.12, -(s.h(.12)+.03), .40)], "C")
        else:
            for b in s.st: s.put("bright pipe from the knuckle into the hull", pipe([(s.ax+.06, -.10, b), (s.ax+.10, -(s.h0+.13), b+.02), hp(-.62, b-.02, .16), hp(-.74, b-.03, .10), hp(-.76, b-.03, -.01)], .022, .09, 12), "machined", None, "B"); s.put("pipe foot flange", join(rev([(.022, 0), (.050, 0), (.050, .010), (.030, .014), (.024, .03), (.022, .03)], 20), *[move(bolt(.009), polar(90*k+45, .040, .010)) for k in range(4)]), "machined", frame(hp(-.76, b-.03, .001), nrm([1, -.2, 0]), UP), "C")
        at = [s.on(-1, a, b, .0005, (0, 1.)) for a, b in (([(.45, 2.12), (2.60, 6.9), (2.45, .45)]) if A else [(.75, 1.6), (2.75, -.7)])]; s.put("data plate", join(box(.16, .10, .0025, (0, 0, .001), .0005), *[box(.11-.02*(k % 2), .007, .0008, (-.005, .030-.015*k, .0025), 0) for k in range(5)], *[move(screw(.005), T(x, y, .002)) for x in (-.072, .072) for y in (-.042, .042)]), "plate", at, "D", True)
        g = np.random.default_rng(5)
        dr = [(s.a0+.3+.55*k, max(p[1] for p in clip(clip(s.P, (1, 0), s.a0+.3+.55*k+.01), (-1, 0), -(s.a0+.3+.55*k-.01)) if p[1] < 1)*0+s.P[0][1]+(s.P[1][1]-s.P[0][1])*(.3+.55*k)/(s.P[1][0]-s.a0)+s.c+.09) for k in range(5) if s.a0+.3+.55*k < s.P[1][0]-.2]
        s.put("drain hole with plug", join(rev([(.014, -.02), (.026, -.02), (.026, .001), (.030, .002), (.028, .005), (.014, .005)], 20), cyl(.0135, .012, 14, -.016, .001), move(screw(.008), T(0, 0, -.005))), "machined", [s.on(-1, *q) for q in dr], "D", True)
        for k in range(14):                      # scuffs: very thin marks lying on the steel
            a, b = g.uniform(s.a0+.3, s.a1-.5), g.uniform(.4, 2.1) if A else g.uniform(0, 2.5); t = g.uniform(0, 3.1); l, w = g.uniform(.04, .16), g.uniform(.003, .010); p = [(a+l*x*math.cos(t)-w*y*math.sin(t), b+l*x*math.sin(t)+w*y*math.cos(t)) for x, y in ((-1, 0), (-.5, -1), (.4, -.8), (1, .1), (.3, 1), (-.6, .7))]
            if A and any(math.hypot(a-h[0], b-h[1]) < .30 for h in s.holes): continue
            s.put("scuff on the skin", s.plate(p, -1, .0012, .0022), "paint_grey", None, "D")
    def build(s):
        A = s.kind == "aft"; s.rp = .74 if A else .60; s.spars = [0., .98, 1.98] if A else [.40, 1.35, 2.32]; s.skins(); s.edges(); s.frames_in(); s.hinge(); s.cover(); s.drive(); s.extras()
        for (n, pi, d), (mesh, use) in s.rows.items():
            for (name, mat, grade), at in use.items(): s.put(name, mesh, mat, at, grade, True)
def build(m):
    for k in ("aft", "fwd"): Flap(m, k).build()
