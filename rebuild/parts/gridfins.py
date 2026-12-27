"""Three grid fins of the booster with shafts, bearings, drives and catch pins.
The plan of the lattice was measured off a sharp public photograph: the blades are a square net of side C lying at 45 degrees to
the shaft; one heavy rib crosses the whole chord, and between it and the hull the net turns into a fan round two hub ribs.
Net units: s runs along the shaft (toward the hull), t across it; both in cells. Local frame of a fin: x outward from the rocket's axis, y chord, z up, 0 on the shaft."""
from rebuild.kit import *
C = L.B_FIN["chord"]/9.8995                      # side of one cell, .357 m
TIP = L.B_FIN["root_r"]+L.B_FIN["span"]; D = L.B_FIN["depth"]; ZT, ZB = D/2, -D/2; W2 = math.sqrt(2); R = L.R
X = lambda s: TIP-(s+5.657)*C
P2 = lambda s, t: np.array([X(s), t*C])
IJ = lambda i, j: P2((i-j)/W2, (i+j-10)/W2)      # net node (i, j)
FINS = [T(0, 0, L.B_FIN_Z) @ Rot("z", a) for a in L.B_FINS]; CATCH = [T(0, 0, L.B_FIN_Z) @ Rot("z", a) for a in L.B_CATCH]

def loft(sections):                              # closed skin through equal sections, ends capped from their centres
    S_ = np.asarray(sections, float); m, n = S_.shape[:2]; V = np.vstack([S_.reshape(-1, 3), S_[0].mean(0)[None], S_[-1].mean(0)[None]]); F = []
    for i in range(m-1):
        for j in range(n): a, b = i*n+j, i*n+(j+1) % n; F += [(a, b, b+n), (a, b+n, a+n)]
    F += [(m*n, (j+1) % n, j) for j in range(n)]+[(m*n+1, (m-1)*n+j, (m-1)*n+(j+1) % n) for j in range(n)]; o = (V, np.array(F)); return o if volume(o) > 0 else (V, o[1][:, ::-1])
def blade(marks, h, t0, t1, edge, zt=ZT, zb=ZB, cap=0., per=10):   # toothed blade along x; marks = positions of the tooth points, h = arch height for each span
    U, Zl = [], []; h = h if isinstance(h, (list, tuple)) else [h]*(len(marks)-1); N = len(marks)-1
    for i, (a, b, q) in enumerate(zip(marks, marks[1:], h)):
        for k in range(per+(i == N-1)): w = k/per; U.append(a+(b-a)*w); Zl.append(zb+q*max(0., 1-abs(2*min(1, max(0, (w-.02)/.96))-1)**1.55))
    U = np.array(U, float); U[0] += cap; U[-1] -= cap; S_ = []
    for u, z in zip(U, Zl): g = min(.075, (zt-z)*.4); S_.append([(u, t0*.7, zt), (u, t0, zt-.005), (u, t1, z+g), (u, edge, z), (u, -edge, z), (u, -t1, z+g), (u, -t0, zt-.005), (u, -t0*.7, zt)])
    return loft(S_)
def on(p, q, z=0):                               # placement: local x from p toward q (plan points), origin at p
    d = np.asarray(q, float)-np.asarray(p, float); return T(p[0], p[1], z) @ Rot("z", math.degrees(math.atan2(d[1], d[0])))
def dist(p, q): return float(np.hypot(*(np.asarray(q)-np.asarray(p))))
AX = np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]])          # turns z into x: rev() shapes then run along the shaft
def plate(poly, t, holes=(), axis="z"):          # flat plate, centred on its plane; axis = its normal. poly is (x, y) for z, (x, z) for y, (y, z) for x
    m = prism(poly, t, 0, holes, True)
    return m if axis == "z" else move(m, Rot("x", 90)) if axis == "y" else move(m, AX)
def along(m, x=0): return move(m, T(x) @ AX)
def bend(m, x=0): V = m[0]; a = V[:, 1]/R; r = R+x+V[:, 0]; return np.c_[r*np.cos(a), r*np.sin(a), V[:, 2]], m[1]    # lay a flat thing (x = proud) on the hull
def hullat(y, z, x=0): return Rot("z", math.degrees(y/R)) @ T(R+x, 0, z)            # placement on the hull, local x outward

def build(m):
    def put(name, mesh, mat, at=None, grade="B", where=FINS): at = [np.eye(4)] if at is None else at if isinstance(at, list) else [at]; m.add(name, mesh, mat, [f @ a for f in where for a in at], grade)
    XO = Rot("y", 90)                            # bolt head outward (+x)
    H = dict(b20=bolt(.020, .03), b14=bolt(.014, .02), b10=bolt(.010, .012), b28=bolt(.028, .04), screw=join(cyl(.011, .004, 12, 0, .0015), prism(circle(.0045, 6), .002, .004)))
    fin(m, put, H); outside(m, put, H, XO); inside(m, put, H, XO); catch(m, put, H, XO)

def fin(m, put, H):
    Q = {k: P2(*v) for k, v in dict(a=(2.1213, -4.95), b=(-3.5355, -4.95), c=(-5.657, -2.828), d=(-5.657, 2.828), e=(-3.5355, 4.95), f=(2.1213, 4.95), g=(5.36, 1.2), h=(5.36, -1.2)).items()}
    def frame(name, p, q, marks, h): l = dist(p, q); put(name, blade([u*l for u in marks], h, .013, .017, .005), "paint_black", on(p, q))
    frame("fin frame, tip edge", Q["c"], Q["d"], np.linspace(0, 1, 5), .165)
    for a, b in ("bc", "de"): frame("fin frame, clipped corner", Q[a], Q[b], np.linspace(0, 1, 4), .115)
    for a, b in ("ab", "ef"): frame("fin frame, long side", Q[a], Q[b], np.linspace(0, 1, 5), .165)
    for a, b in ("ah", "fg"): frame("fin frame, root side", Q[a], Q[b], [0, .243, .505, .80, 1], [.10, .11, .12, .05])
    def lower(marks, h, n=10):                   # scorched lower lip that follows the teeth
        S_ = []
        for i, (a, b, q) in enumerate(zip(marks, marks[1:], h)):
            for k in range(n+(i == len(h)-1)): w = k/n; u = a+(b-a)*w; z = ZB+q*(1-abs(2*min(1, max(0, (w-.02)/.96))-1)**1.55); S_.append([(u, y, z+dz) for y, dz in ((-.0085, -.002), (.0085, -.002), (.0145, .017), (-.0145, .017))])
        return loft(S_)
    for ks, mk, hh in [("cd", np.linspace(0, 1, 5), [.165]*4)]+[(k, np.linspace(0, 1, 4), [.115]*3) for k in ("bc", "de")]+[(k, np.linspace(0, 1, 5), [.165]*4) for k in ("ab", "ef")]+[(k, np.array([0, .243, .505, .80, 1]), [.10, .11, .12, .05]) for k in ("ah", "fg")]:
        l = dist(Q[ks[0]], Q[ks[1]]); put("soot-darkened edge strip", lower([u*l for u in mk], hh), "forged", on(Q[ks[0]], Q[ks[1]]), "C")
    post = loft([[(r*math.cos(w), r*math.sin(w), z) for w in np.linspace(0, 2*math.pi, 12, endpoint=False)] for z, r in ((ZB, .006), (ZB+.07, .0185), (ZT-.004, .0185), (ZT, .015))])
    put("frame corner post", post, "paint_black", [T(*q) for k, q in Q.items() if k not in "gh"])
    # ---- the net outboard of the heavy rib
    ins = lambda i, j: i >= -1 and j <= 11 and i-j <= 3 and abs(i+j-10) <= 7 and i-j >= -8
    rim = lambda i, j: i == -1 or j == 11 or i-j == 3 or abs(i+j-10) == 7 or i-j == -8
    web = blade([0, C], .115, .0085, .0105, .0018, cap=.012); segs = []; nodes = [(i, j) for i in range(-1, 11) for j in range(12) if ins(i, j)]
    for i, j in nodes:
        if ins(i+1, j) and j != 11: segs.append(on(IJ(i, j), IJ(i+1, j)))
        if ins(i, j+1) and i != -1: segs.append(on(IJ(i, j), IJ(i, j+1)))
    put("lattice web", web, "paint_black", segs)
    star = [((.046, .024, .0165, .024)[k % 4]*math.cos(math.pi*k/8), (.046, .024, .0165, .024)[k % 4]*math.sin(math.pi*k/8)) for k in range(16)]
    knot = lambda g: loft([[(x*q*g, y*q*g, z) for x, y in star] for z, q in ((ZB-.001, .16), (ZB+.05, .55), (ZB+.12, .92), (ZT-.012, 1.), (ZT-.0015, .9))]); node = knot(1.)
    put("node weld at a crossing", node, "paint_black", [T(*IJ(i, j)) @ Rot("z", 45) for i, j in nodes if not rim(i, j)])
    put("worn top edge strip", box(C-.10, .010, .0022, (C/2, 0, ZT+.0006), .0008), "cast", segs)
    fil = loft([[(0, 0, z), (.030*q, 0, z), (.011*q, .011*q, z), (0, .030*q, z)] for z, q in ((ZB+.012, .3), (ZB+.10, 1), (ZT-.012, 1), (ZT-.006, .7))]); F_ = []
    for i, j in nodes:                           # a fillet each side of every web that lands on the rim
        tip_, side = i-j == -8, abs(i+j-10) == 7
        if not rim(i, j) or i-j == 3 or tip_ and side: continue
        p = IJ(i, j); n = np.array([-1., 0]) if tip_ else np.array([0, -np.sign(p[1])]) if side else np.array([-1, -np.sign(p[1])])/W2; a = math.degrees(math.atan2(n[1], n[0])); F_ += [T(*(p+n*.012)) @ Rot("z", a), T(*(p+n*.012)) @ Rot("z", a-90)]
    put("rim joint fillet", fil, "paint_black", F_)
    # ---- the heavy rib, the hub ribs, the fan
    l = dist(Q["a"], Q["f"]); put("heavy cross rib", blade([l*k/7 for k in range(8)], .085, .020, .026, .004), "paint_black", on(Q["a"], Q["f"])); put("heavy rib top edge strip", box(l-.08, .024, .0024, (l/2, 0, ZT+.0006), .001), "cast", on(Q["a"], Q["f"]))
    put("node weld on the heavy rib", knot(1.5), "paint_black", [T(*P2(2.1213, (2*i-13)/W2)) @ Rot("z", 45) for i in range(4, 10)])
    for sg in (1, -1):
        path = np.array([p[:2] for p in smooth([np.r_[P2(s, t*sg), 0] for s, t in ((2.1213, .30), (3.42, .60), (4.55, .78), (5.36, 1.20))], .25, 5)]); S_ = []; K = len(path)-1
        for k, p in enumerate(path):
            d = path[min(k+1, K)]-path[max(k-1, 0)]; d /= np.linalg.norm(d); n = np.array([-d[1], d[0]]); w = .026+.010*k/K; lo = ZB+.02-.02*math.sin(math.pi*k/K); S_.append([(*(p+n*a), z) for a, z in ((w*.8, ZT+.002), (w, ZT-.006), (w*.9, lo+.03), (w*.6, lo), (-w*.6, lo), (-w*.9, lo+.03), (-w, ZT-.006), (-w*.8, ZT+.002))])
        put("hub rib", loft(S_), "paint_black")
        fan = [("fan web, first row", [((2.1213, .7071), (2.93, 1.05)), ((2.93, 1.05), (3.90, 1.45)), ((3.90, 1.45), (4.72, 1.94)), ((2.1213, 2.1213), (3.13, 2.40)), ((3.13, 2.40), (3.757, 3.055)), ((2.1213, 3.5355), (2.908, 4.04))]),
               ("fan web, second row", [((2.1213, .7071), (2.62, .42)), ((2.1213, 2.1213), (2.93, 1.05)), ((2.93, 1.05), (3.42, .60)), ((2.1213, 3.5355), (3.13, 2.40)), ((3.13, 2.40), (3.90, 1.45)), ((3.90, 1.45), (4.50, .77))])]
        for nm, ps in fan:
            for a, b in ps: p, q = P2(a[0], a[1]*sg), P2(b[0], b[1]*sg); l = dist(p, q); put(nm, blade([0, l], .3*l, .010, .0125, .002, cap=.012), "paint_black", on(p, q)); put("worn top edge strip", box(l-.09, .012, .0022, (l/2, 0, ZT+.0006), .0008), "cast", on(p, q))
        put("node weld in the fan", node, "paint_black", [T(*P2(s, t*sg)) @ Rot("z", 45) for s, t in ((2.93, 1.05), (3.90, 1.45), (3.13, 2.40))])
    for s, w, t in ((2.75, .405, .014), (3.42, .52, .018), (4.62, .77, .030)):
        x, w = X(s), w*C; put("torque box cross web", cut(plate([(-w, ZB+.03), (w, ZB+.03), (w, ZT-.004), (-w, ZT-.004)], t, (), "x"), *([] if s > 4 else [along(cyl(.07, .1, 20, -.05, 0))])), "paint_black", T(x))
    def sq(w, h, r, x, n=40): q = 2/r; return [(x, w*abs(math.cos(a))**q*np.sign(math.cos(a)), h*abs(math.sin(a))**q*np.sign(math.sin(a))) for a in np.linspace(0, 2*math.pi, n, endpoint=False)]
    put("root block", loft([sq(.36, .19, 7, 5.20), sq(.385, .212, 7, 5.18), sq(.385, .212, 6, 5.02), sq(.36, .212, 4, 4.94), sq(.27, .225, 2.6, 4.87), sq(.232, .232, 2, 4.82), sq(.232, .232, 2, 4.775), sq(.225, .225, 2, 4.768)]), "forged")
    cov = [(X(5.0), .30), (X(4.55), .275), (X(3.42), .21), (X(2.35), .115)]; E_ = []
    put("torque box lower cover", plate(cov+[(x, -y) for x, y in cov[::-1]], .008, [circle(.05, 20, (5.72, 0))]), "paint_black", T(0, 0, ZB+.012)); put("inspection cap", join(cyl(.066, .006, 28), cyl(.02, .008, 6, .006)), "machined", T(5.72, 0, ZB+.008) @ Rot("x", 180))
    for a, b in zip(cov, cov[1:]): n = max(2, round((a[0]-b[0])/-.075)); E_ += [T(a[0]+(b[0]-a[0])*k/n, sg*(a[1]+(b[1]-a[1])*k/n-.018), ZB+.008) @ Rot("x", 180) for k in range(n) for sg in (1, -1)]
    put("cover screw", H["screw"], "machined", E_)
    put("lifting boss on the heavy rib", join(cyl(.030, .012, 20, 0), prism(circle(.012, 6), .006, .012)), "forged", [T(*P2(2.1213, t), ZT+.0015) for t in (4.24, 2.83, -2.83, -4.24)], "D"); put("raised part number on the rim", join(box(.12, .004, .05, bevel=.001), *[box(.08, .001, .004, (0, .0022, -.015+.010*k), 0) for k in range(4)]), "paint_black", [on(Q["f"], Q["g"]) @ T(.50, -.0185, .12) @ Rot("z", 180), on(Q["d"], Q["e"]) @ T(.30, -.0185, .13) @ Rot("z", 180)], "D")
    put("lifting notch lug", loft([[(0, -.018*q, z), (.022*q, -.012*q, z), (.022*q, .012*q, z), (0, .018*q, z)] for z, q in ((ZT-.15, .25), (ZT-.03, 1), (ZT+.004, 1))]), "cast", T(TIP+.012))

def outside(m, put, H, XO):
    put("shaft tube", along(rev([(.160, 2.14), (.198, 2.14), (.200, 2.145), (.200, 2.62), (.210, 2.64), (.210, 4.76), (.205, 4.775), (.160, 4.775)], 48)), "machined", None, "D")
    put("shaft collar", along(rev([(.211, 4.60), (.262, 4.60), (.268, 4.606), (.268, 4.70), (.262, 4.706), (.232, 4.72), (.211, 4.72)], 40)), "forged", None, "C")
    put("shaft collar bolt", H["b14"], "machined", [Rot("x", 22.5*k) @ T(4.706, 0, .249) @ XO for k in range(16)]+[Rot("x", 22.5*k+11.25) @ T(4.655, 0, .268) for k in range(16)], "D")
    put("hull hole collar", along(rev([(.372, 4.40), (.396, 4.40), (.398, 4.505), (.440, 4.512), (.445, 4.518), (.445, 4.534), (.438, 4.542), (.418, 4.548), (.412, 4.575), (.410, 4.625), (.402, 4.640), (.386, 4.644), (.375, 4.636), (.372, 4.622)], 72)), "machined", None, "B")
    put("ribbed disc in the hole", along(rev([(.216, 4.40), (.372, 4.40), (.372, 4.512), (.245, 4.512), (.240, 4.570), (.234, 4.576), (.216, 4.576)], 60)), "cast", None, "C"); ribs = []     # stands just proud of the hull skin, so it shows whether or not the skin is cut
    for k in range(-11, 12):
        y = k*.031; o = math.sqrt(.371**2-y*y); i_ = math.sqrt(max(.243**2-y*y, 0)); ribs += [(y, (o+i_)/2, o-i_), (y, -(o+i_)/2, o-i_)] if i_ else [(y, 0, 2*o)]
    put("upright rib in the hole", box(.060, .007, 1., bevel=.0015), "steel", [T(4.541, y, z) @ S(1, 1, h) for y, z, h in ribs], "B")
    put("hole gasket", along(torus(.3655, .0075, 72, 8), 4.5185), "rubber", None, "C")
    put("hull reinforcement plate", bend(move(rev([(.400, 0), (.548, 0), (.548, .007), (.542, .012), (.400, .012)], 96), AX)), "steel", None, "B")
    put("collar bolt", H["b14"], "machined", [hullat(.468*math.cos(a), .468*math.sin(a), .012) @ XO for a in np.linspace(0, 2*math.pi, 48, endpoint=False)], "C")
    tooth = sweep([(-.005, 0), (-.0025, .005), (.0025, .005), (.005, 0), (0, -.003)], [(.012, -.027, .492), (.014, -.014, .535), (.005, 0, .574), (.014, .014, .535), (.012, .027, .492)])
    put("zigzag weld tooth", tooth, "weld", [T(R-.0005-(.53*math.sin(rad(6*k)))**2/(2*R)) @ Rot("x", 6*k) for k in range(60)], "B")
    put("collar weld bead", bend(move(torus(.437, .0065, 90, 7), AX), .012), "weld", None, "C"); put("plate edge weld bead", bend(move(torus(.550, .006, 90, 7), AX), .001), "weld", None, "C"); dd = []
    for y, n0, n1 in ((.66, -8, 8), (.77, -9, 9), (.88, -8, 9), (.99, -6, 7)):
        for sg in (1, -1): dd += [hullat(sg*y, k*.092) for k in range(n0, n1+1)]
    put("heavy weld dash", box(.0045, .052, .017, (.001, 0, 0), .0018), "weld", dd, "B")
    put("M-shaped weld mark", sweep([(-.0065, 0), (0, .005), (.0065, 0), (0, -.002)], [(.001, -.05, -.04), (.001, -.035, .04), (.001, 0, -.01), (.001, .035, .04), (.001, .05, -.04)]), "weld", [hullat(y, z) for z in (.80, -.80) for y in np.linspace(-.42, .42, 6)], "B")

def inside(m, put, H, XO):                       # all of this is behind the hull wall: our guess, grade D
    XI = Rot("y", -90); D_ = "D"; ringat = lambda n, r, x, B, a0=0: [Rot("x", a0+360*k/n) @ T(x, 0, r) @ B for k in range(n)]; hz = lambda x: .40+(x-2.62)*.2577
    def P(name, mesh, mat, at=None): put(name, mesh, mat, at, D_)
    # ---- outer bearing, bolted to a ring that is welded to the hull
    V, Fc = along(rev([(.545, 4.33), (.62, 4.33), (.62, 4.345), (.585, 4.35), (.580, 4.452), (.560, 4.452), (.555, 4.35), (.545, 4.345)], 72)); V = V.copy(); far = V[:, 0] > 4.44; V[far, 0] = np.sqrt(4.4945**2-V[far, 1]**2)     # its outer end is cut to the curve of the hull
    P("bearing seat ring", (V, Fc), "steel"); P("shaft wiper seal", along(torus(.2125, .0055, 48, 8), 4.560), "rubber")
    P("outer bearing housing", along(rev([(.212, 3.88), (.300, 3.88), (.312, 3.892), (.312, 3.96), (.345, 3.975), (.345, 4.26), (.375, 4.298), (.612, 4.300), (.618, 4.306), (.618, 4.326), (.612, 4.330), (.212, 4.330)], 72)), "forged")
    P("bearing housing bolt", H["b20"], "machined", ringat(36, .583, 4.300, XI)); P("bearing housing gusset", plate([(4.298, .37), (4.298, .555), (4.285, .555), (4.05, .352), (4.05, .335), (4.25, .335)], .014, (), "y"), "forged", [Rot("x", 22.5*k) for k in range(16)])
    P("bearing retainer ring", along(rev([(.213, 3.862), (.292, 3.862), (.296, 3.866), (.296, 3.880), (.213, 3.880)], 60)), "machined"); P("bearing retainer bolt", H["b14"], "machined", ringat(18, .268, 3.862, XI)); P("shaft seal ring", along(torus(.216, .011, 48, 8), 3.858), "rubber")
    P("outer bearing seal ring", along(torus(.222, .012, 48, 8), 4.335), "rubber"); P("grease fitting", join(cyl(.008, .02, 8), cyl(.012, .008, 6, 0, 0), ball(.0065, 8)), "brass", [Rot("x", a) @ T(4.12, 0, .345) for a in (30, 150, 210, 330)])
    # ---- box frame that carries the inner end
    side = [(4.468, -.84), (4.468, -.435), (4.285, -.435), (4.285, .435), (4.468, .435), (4.468, .84), (4.27, .84), (2.62, .415), (2.48, .36), (2.48, -.36), (2.62, -.415), (4.27, -.84)]; hs = [(4.06, 0, .21), (3.84, .44, .075), (3.84, -.44, .075), (3.34, 0, .155), (2.86, 0, .12), (4.20, .55, .085), (4.20, -.55, .085)]
    P("frame side plate", plate(side, .014, [circle(r, 28, (x, z)) for x, z, r in hs], "y"), "steel", [T(0, y) for y in (.46, -.46)])
    for r in sorted({h[2] for h in hs}): P("rim of a lightening hole", move(rev([(r-.004, -.016), (r+.010, -.016), (r+.016, -.007), (r+.016, .007), (r+.010, .016), (r-.004, .016)], 32), Rot("x", 90)), "steel", [T(x, y, z) for x, z, q in hs if q == r for y in (.46, -.46)])
    a_, b_ = np.array([2.60, .41]), np.array([4.28, .843]); l = float(np.hypot(*(b_-a_))); tilt = math.degrees(math.atan2(*(b_-a_)[::-1])); F = [M @ T(a_[0], y, a_[1]) @ Rot("y", -tilt) for y in (.46, -.46) for M in (np.eye(4), Rot("x", 180))]
    P("frame edge flange", box(l, .10, .012, (l/2, 0, .006), .002), "steel", F); P("frame edge flange bolt", H["b14"], "machined", [f @ T(.08+k*(l-.16)/13, y, .012) for f in F for k in range(14) for y in (.032, -.032)])
    P("weld bead, frame to hull", sweep([(-.010, 0), (0, .010), (.010, 0), (0, -.010)], [(4.466, 0, z+.002*(i % 2)) for i, z in enumerate(np.linspace(.445, .835, 12))]), "weld", [T(0, y) @ Rot("x", q) for y in (.46, -.46) for q in (0, 180)]); P("weld bead on the frame edge", loft([[(x, y*q, z*q) for y, z in ((-.013, 0), (0, -.013), (.013, 0), (0, .004))] for x, q in ((.02, .6), (l*.33, 1.05), (l*.66, .92), (l-.02, .7))]), "weld", F)
    for x in (2.62, 3.10, 3.60):
        h = hz(x)-.012; q = .33; P("frame cross rib", plate([(-.45, -h), (.45, -h), (.45, h), (-.45, h)], .012, [circle(.235 if x > 3 else .245, 40)]+[circle(.05 if x < 3.5 else .075, 20, (sy*q, sz*(h-.12))) for sy in (1, -1) for sz in (1, -1)]+([circle(.05, 18, (0, sz*(h-.09))) for sz in (1, -1)] if x > 3.5 else []), "x"), "steel", T(x))
        P("rib hole rim", along(rev([(.232, -.03), (.246, -.03), (.252, -.02), (.252, .02), (.246, .03), (.232, .03)], 48), x), "steel") if x > 3 else None
        P("rib corner angle", angle_l(.05, .006, 2*h-.10), "steel", [T(x+.006, .453, -h+.05) @ Rot("z", -90), T(x-.006, -.453, -h+.05) @ Rot("z", 90)]); n = 6
        P("rib corner angle bolt", H["b10"], "machined", [T(x+.012, .418, -h+.09+k*(2*h-.18)/(n-1)) @ XO for k in range(n)]+[T(x-.012, -.418, -h+.09+k*(2*h-.18)/(n-1)) @ XI for k in range(n)]+[T(x+.03, .467, -h+.09+k*(2*h-.18)/(n-1)) @ Rot("x", -90) for k in range(n)]+[T(x-.03, -.467, -h+.09+k*(2*h-.18)/(n-1)) @ Rot("x", 90) for k in range(n)])
    # ---- inner bearing
    P("inner bearing housing", along(rev([(.202, 2.52), (.285, 2.52), (.290, 2.525), (.290, 2.590), (.345, 2.594), (.350, 2.599), (.350, 2.614), (.202, 2.614)], 60)), "forged"); P("inner bearing housing", along(rev([(.202, 2.626), (.340, 2.626), (.345, 2.631), (.345, 2.646), (.285, 2.652), (.275, 2.72), (.202, 2.72)], 60)), "forged"); P("inner bearing bolt", H["b14"], "machined", ringat(20, .318, 2.646, XO)); P("shaft seal ring", along(torus(.208, .010, 48, 8), 2.725), "rubber")
    # ---- gearbox on the inner end of the shaft, with four motors
    mot = [(y, z) for y in (.625, -.625) for z in (.165, -.165)]; CS = m3.CrossSection; dsc = lambda r, y, z, n=40: CS([circle(r, n, (y, z))]); lobe = lambda e: CS.batch_hull([dsc(.135, e*.625, .165), dsc(.135, e*.625, -.165), dsc(.20, e*.18, 0)])
    outl = dsc(.375, 0, 0, 72)+lobe(1)+lobe(-1); off = lambda d: max((np.asarray(q, float) for q in outl.offset(d, m3.JoinType.Round, 2., 48).to_polygons()), key=len)
    def fl(x0, x1, g, hole=None): return move(prism(off(g), x1-x0, x0, [off(hole)] if hole is not None else ()), AX)
    P("gearbox case, front half", join(fl(2.30, 2.440, 0.), fl(2.439, 2.455, -.012)), "cast"); P("gearbox case, back half", join(fl(2.150, 2.27, -.004), fl(2.138, 2.151, -.016)), "cast"); P("gearbox split flange", fl(2.268, 2.284, .032), "cast"); P("gearbox split flange", fl(2.286, 2.302, .032), "cast"); P("raised rim of the gearbox", fl(2.120, 2.139, -.020, -.042), "cast")
    V = off(.016); V = np.vstack([V, V[:1]]); cum = np.r_[0, np.cumsum(np.linalg.norm(np.diff(V, axis=0), axis=1))]; U = [(np.interp(u, cum, V[:, 0]), np.interp(u, cum, V[:, 1])) for u in np.linspace(0, cum[-1], 53)[:-1]]
    P("gearbox flange bolt", H["b14"], "machined", [T(2.268, y, z) @ XI for y, z in U]); P("gearbox flange nut", join(prism(circle(.0125, 6), .012), cyl(.007, .018, 8)), "machined", [T(2.302, y, z) @ XO for y, z in U])
    caps = mot+[(.42, 0), (-.42, 0)]; P("gear bearing cap", along(rev([(0, 2.092), (.030, 2.092), (.036, 2.098), (.040, 2.112), (.068, 2.114), (.072, 2.118), (.072, 2.140), (0, 2.140)], 32)), "machined", [T(0, y, z) for y, z in caps]); P("gear bearing cap bolt", H["b10"], "machined", [T(0, y, z) @ q for y, z in caps for q in ringat(8, .056, 2.113, XI)])
    webs = [((.40, 0), (.24, 0))]+[((.625, sz*.165), (.42, 0)) for sz in (1, -1)]+[((.625, .165), (.625, -.165))]+[((.625, sz*.165), (.20, sz*.20)) for sz in (1, -1)]
    for (y0, z0), (y1, z1) in webs:
        for sy in (1, -1): p, q = np.array([2.138, sy*y0, z0]), np.array([2.138, sy*y1, z1]); l = float(np.linalg.norm(q-p)); P("cast web on the gearbox", loft([[(-.007, 0, z), (-.004, -g, z), (.004, -g, z), (.007, 0, z), (.007, .01, z), (-.007, .01, z)] for z, g in ((.05, .008), (.075, .022), (l-.05, .022), (l-.02, .008))]) if l > .16 else box(.02, .01, .05), "cast", np.block([[np.array([np.cross([1., 0, 0], (q-p)/l), [1., 0, 0], (q-p)/l]).T, p[:, None]], [np.zeros((1, 3)), np.ones((1, 1))]]))
    P("gearbox inspection cover", box(.010, .13, .10, bevel=.003), "machined", [T(2.133, y, z) for y, z in ((.305, .200), (-.305, -.200))]); P("inspection cover screw", H["screw"], "machined", [T(2.128, y+dy, z+dz) @ XI for y, z in ((.305, .200), (-.305, -.200)) for dy in (.052, 0, -.052) for dz in (.038, -.038)])
    P("lubrication pipe", pipe([(2.095, .42, 0), (2.055, .42, 0), (2.055, .42, -.255), (2.055, 0, -.300), (2.055, -.42, -.255), (2.055, -.42, 0), (2.095, -.42, 0)], .009, .04, 10), "copper"); P("pipe union nut", join(prism(circle(.016, 6), .018), cyl(.012, .010, 12, .018)), "brass", [T(2.092, y, 0) @ XI for y in (.42, -.42)]); P("lubrication pipe clip", join(box(.085, .014, .006, (.0405, 0, -.012), .001), tube(.009, .013, .012, 14, -.006)), "galv", [T(2.055, y, z) @ Rot("y", 0) for y, z in ((.24, -.2745), (-.24, -.2745))])
    P("gearbox stiffening rib", plate([(2.136, 0), (2.136, .165), (2.105, .150), (2.085, .02), (2.085, 0)], .012, (), "y"), "cast", [Rot("x", 30*k) @ T(0, 0, .20) for k in range(12)])
    P("gearbox end cover", along(rev([(0, 2.055), (.120, 2.055), (.185, 2.075), (.200, 2.10), (.232, 2.104), (.236, 2.108), (.236, 2.128), (.0, 2.13)], 48)), "cast"); P("gearbox end cover bolt", H["b14"], "machined", ringat(16, .218, 2.104, XI, 11.25))
    P("shaft position sensor", join(along(rev([(0, 1.955), (.05, 1.955), (.056, 1.961), (.056, 2.03), (.080, 2.034), (.080, 2.05), (0, 2.056)], 28)), box(.045, .05, .035, (1.99, 0, .07))), "paint_black"); P("sensor bolt", H["b10"], "machined", ringat(6, .069, 2.036, XI))
    can = [(0, 0), (.112, 0), (.116, .004), (.116, .016), (.092, .020)]
    for k in range(9): z = .06+k*.047; can += [(.092, z), (.104, z+.003), (.104, z+.016), (.092, z+.019)]
    can += [(.092, .50), (.099, .505), (.099, .545), (.088, .565), (.045, .572), (0, .572)]; motor = move(rev(can, 32), AX); P("motor", motor, "paint_grey", [T(2.456, y, z) for y, z in mot]); P("motor flange bolt", H["b10"], "machined", [T(2.472, y, z) @ Rot("x", 60*k+30) @ T(0, 0, .104) @ XO for y, z in mot for k in range(6)])
    P("motor terminal box", join(box(.12, .085, .05, (0, 0, .025)), box(.13, .095, .008, (0, 0, .054))), "paint_black", [T(2.75, y, z+math.copysign(.092, z)) @ Rot("x", 0 if z > 0 else 180) for y, z in mot]); P("terminal box screw", H["screw"], "machined", [T(2.75+dx, y+dy, z+math.copysign(.150, z)) @ Rot("x", 0 if z > 0 else 180) for y, z in mot for dx in (.055, -.055) for dy in (.038, -.038)])
    P("cable socket", join(cyl(.017, .03, 16), cyl(.021, .012, 8, .008), cyl(.013, .05, 12)), "machined", [T(2.81, y, z+math.copysign(.117, z)) @ XO for y, z in mot])
    P("lifting eye", join(cyl(.016, .012, 12), move(torus(.018, .006, 16, 8), T(0, 0, .034) @ Rot("x", 90))), "galv", [T(2.38, y, .337) for y in (.16, -.16)])
    P("oil level glass", join(move(cyl(.022, .012, 16), XI), move(cyl(.016, .015, 16), XI)), "brass", [T(2.141, .53, 0)]); P("drain plug", join(cyl(.022, .008, 16), prism(circle(.015, 6), .014, .008)), "brass", [T(2.20, y, -.357) @ Rot("x", 180) for y in (.1, -.1)])
    # ---- struts from the gearbox back to the hull
    ear, pins, pads, bolts_, forks = [], [], [], [], []
    for sy in (1, -1):
        for sz in (1, -1):
            p = np.array([2.40, sy*.60, sz*.36]); th = math.asin(1.62/4.47)*sy; q = np.array([4.40*math.cos(th), 4.40*math.sin(th), sz*1.02]); u = (q-p)/np.linalg.norm(q-p); a, b = p+u*.045, q-u*.045; l = float(np.linalg.norm(b-a)); A_ = aim(a, b)
            P("strut", rev([(0, .02), (.014, .02), (.018, .05), (.018, .07), (.034, .16), (.034, l-.16), (.018, l-.07), (.018, l-.05), (.014, l-.02), (0, l-.02)], 20), "steel", A_); P("strut lock nut", join(prism(circle(.026, 6), .018), cyl(.030, .004, 16, .018)), "machined", [A_ @ T(0, 0, .055), A_ @ T(0, 0, l-.075)])
            P("strut rod end", join(move(rev([(.016, -.014), (.032, -.012), (.034, 0), (.032, .012), (.016, .014)], 20), Rot("x", 90)), box(.026, .020, .05, (0, 0, .047))), "forged", [A_ @ T(0, 0, -.045), A_ @ T(0, 0, l+.045) @ Rot("x", 180)]); pins += [A_ @ T(0, 0, -.045) @ Rot("x", 90), A_ @ T(0, 0, l+.045) @ Rot("x", 90)]
            forks += [A_ @ T(0, 0, -.045), A_ @ T(0, 0, l+.045) @ Rot("x", 180)]; pd = Rot("z", math.degrees(th)) @ T(4.472, 0, sz*1.02); pads.append(pd); bolts_ += [pd @ T(-.016, y, z) @ XI for y in (.075, -.075) for z in (.075, 0, -.075)]
    P("strut fork", join(box(.05, .012, .085, (0, .024, -.012)), box(.05, .012, .085, (0, -.024, -.012)), box(.06, .062, .022, (0, 0, -.055))), "forged", forks); P("strut pin", join(cyl(.0155, .076, 16, -.038), cyl(.022, .006, 16, .034), cyl(.022, .006, 16, -.040)), "machined", pins)
    P("strut pad on the hull", box(.016, .21, .21, (-.008, 0, 0), .004), "steel", pads); P("strut pad bolt", H["b14"], "machined", bolts_); P("strut ear on the gearbox", hull([(2.43, .52, .27), (2.33, .52, .27), (2.43, .68, .27), (2.33, .68, .27), (2.43, .565, .345), (2.35, .565, .345), (2.43, .635, .345), (2.35, .635, .345)]), "cast", [S(1, sy, sz) for sy in (1, -1) for sz in (1, -1)])
    # ---- curved frames on the hull above and below, tie rods
    fr = rev([(4.30, -.05), (4.312, -.05), (4.312, -.006), (4.492, -.006), (4.492, .006), (4.312, .006), (4.312, .05), (4.30, .05)], 180, -19, 19); P("hull ring frame segment", fr, "steel", [T(0, 0, z) for z in (.862, -.862)])
    P("frame clip", join(box(.12, .006, .09, (4.40, 0, .05)), box(.12, .05, .006, (4.40, .022, .009))), "steel", [Rot("z", a) @ S(1, 1, s) @ T(0, 0, .862) for a in (-17, -8.5, -4.25, 0, 4.25, 8.5, 17) for s in (1, -1)]); P("frame clip bolt", H["b10"], "machined", [Rot("z", a) @ T(x, .03, s*.874) @ Rot("x", 0 if s > 0 else 180) for a in (-17, -8.5, -4.25, 0, 4.25, 8.5, 17) for s in (1, -1) for x in (4.36, 4.43)])
    for s in (1, -1):
        for y in (.2, -.2): p, q = np.array([2.62, y, s*.402]), np.array([4.30, y*3.2, s*1.42]); l = float(np.linalg.norm(q-p)); A_ = aim(p, q); P("tie rod", join(cyl(.012, l, 12), cyl(.020, .10, 12, .12), cyl(.020, .10, 12, l-.22), prism(circle(.022, 6), .09, l*.5), cyl(.018, .02, 12, l*.5-.02), cyl(.018, .02, 12, l*.5+.09)), "machined", A_); P("tie rod foot", box(.05, .07, .040, (0, 0, 0)), "forged", T(*p)); P("tie rod foot", box(.018, .11, .11), "forged", Rot("z", math.degrees(math.atan2(q[1], q[0]))) @ T(np.hypot(q[0], q[1])+.004, 0, q[2])); P("tie rod bracket on the hull", box(.145, .012, .12), "steel", [Rot("z", math.degrees(math.atan2(q[1], q[0]))) @ T(np.hypot(q[0], q[1])+.074, dy, q[2]) for dy in (.045, -.045)])
    # ---- stops: an arm clamped on the shaft between two padded blocks
    P("stop arm on the shaft", union(along(rev([(.2095, 3.70), (.262, 3.70), (.268, 3.706), (.268, 3.774), (.262, 3.78), (.2095, 3.78)], 48)), box(.07, .10, .16, (3.74, 0, .325), .01)), "forged"); P("stop arm bolt", H["b14"], "machined", [Rot("x", a) @ T(3.74, 0, .268) for a in (60, 120, 180, 240, 300)])
    P("stop block", join(box(.13, .09, .15, (3.675, 0, .335), .008), box(.012, .15, .20, (3.612, 0, .335), .003)), "forged", [Rot("x", a) for a in (48, -48)]); P("stop pad", box(.08, .018, .11, bevel=.004), "rubber", [Rot("x", a) @ T(3.70, -math.copysign(.053, -a), .335) for a in (48, -48)]); P("stop block bolt", H["b14"], "machined", [Rot("x", a) @ T(3.618, y, z) @ XO for a in (48, -48) for y in (.06, -.06) for z in (.255, .415)])
    # ---- control boxes on the outer faces of the frame, cables, pipes, plates
    ctl = [T(3.34, .467) , T(3.34, -.467) @ Rot("z", 180)]
    P("motor controller box", join(box(.40, .11, .27, (0, .068, 0), .008), box(.42, .012, .29, (0, .128, 0), .003)), "paint_grey", ctl); P("controller cooling fin", box(.36, .022, .004, (0, .144, 0), .001), "paint_grey", [c @ T(0, 0, -.10+.0135*k) for c in ctl for k in range(9)]); P("controller lid screw", H["screw"], "machined", [c @ T(x, .134, z) @ Rot("x", -90) for c in ctl for x in np.linspace(-.195, .195, 6) for z in (.132, -.132)])
    P("controller foot", box(.05, .012, .06), "steel", [c @ T(x, .006, z) for c in ctl for x in (-.15, .15) for z in (.155, -.155)]); P("data plate", join(box(.11, .0015, .06, (.10, .1350, .085), .0004), *[box(.07, .0008, .004, (.10, .1360, .066+.012*k), 0) for k in range(4)]), "plate", ctl); P("cable socket", join(cyl(.017, .03, 16), cyl(.021, .012, 8, .008), cyl(.013, .05, 12)), "machined", [c @ T(x, .07, -.135) @ Rot("x", 180) for c in ctl for x in np.linspace(-.15, .15, 5)]); ties, saddles = [], []
    P("data plate", join(box(.0025, .11, .06, bevel=.0004), *[box(.001, .06, .004, (-.0015, 0, -.02+.012*k), 0) for k in range(4)]), "plate", [T(2.137, -.305, .19), T(2.137, .305, -.19)])
    def run(name, pts, r, mat, step, bend=.06):
        path = smooth(pts, bend, 6); P(name, sweep(circle(r, 10), path), mat); Pt = np.array(path); c = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Pt, axis=0), axis=1))]
        for u in np.arange(step*.6, c[-1]-.05, step):
            if abs(abs(np.interp(u, c, Pt[:, 2]))-.862) < .05: continue
            a, b = [np.array([np.interp(v, c, Pt[:, k]) for k in range(3)]) for v in (u, u+.01)]; ties.append((aim(a, b), r))
    for sy in (1, -1):
        for z in (.165, -.165):
            e = math.copysign(1, z); y0 = sy*.625
            for k, dx in enumerate((-.15, -.075)): run("motor cable", [(2.86, y0+sy*.012*k, z+e*.117), (2.95+.03*k, y0, z+e*.117), (3.05+.03*k, sy*(.60-.03*k), z+e*.05), (3.12+.02*k, sy*.56, -.23-.02*k), (3.34+sy*dx*1.0, sy*.537, -.25-.02*k), (3.34+sy*dx*1.0, sy*.537, -.185)] if e > 0 else [(2.86, y0+sy*.012*k, z+e*.117), (3.02, y0, z+e*.117-.02*k), (3.34+sy*(dx+.2), sy*.56, -.33-.02*k), (3.34+sy*(dx+.2), sy*.537, -.185)], .011, "cable", .16)
        for k in range(3): w = 1.02+.035*k; h_ = math.sqrt(4.44**2-w*w); run("cable to the hull top", [(3.34+sy*(.15 if k == 0 else .02*k), sy*.537, -.185), (3.36+.02*k, sy*.537, -.30-.03*k), (3.75, sy*(.56+.03*k), -.38-.03*k), (4.05, sy*(.80+.03*k), -.38-.03*k), (h_-.03, sy*w, -.30), (h_-.03, sy*w, 1.95)], .012, "cable", .18, .09)
    for r in sorted({t[1] for t in ties}): P("cable tie", join(rev([(r-.001, -.004), (r+.0025, -.004), (r+.0025, .004), (r-.001, .004)], 12), box(.010, .008, .009, (r+.004, 0, 0), .001)), "plastic", [t[0] for t in ties if t[1] == r])
    dr, nr = np.array([math.cos(rad(tilt)), math.sin(rad(tilt))]), np.array([-math.sin(rad(tilt)), math.cos(rad(tilt))]); h0 = .046; ln = lambda u, y: np.array([a_[0]+u*dr[0]+(.012+h0)*nr[0], y, a_[1]+u*dr[1]+(.012+h0)*nr[1]])
    for sy in (1, -1):
        for k, (y, yh, r, mat) in enumerate(((.432, .60, .017, "steel"), (.488, .72, .012, "copper"))):
            pts = [(2.40-.05*k, sy*y, .22), (2.40-.05*k, sy*y, ln(-.18, 0)[2]+.03*k), ln(.02, sy*y), ln(1.60, sy*y), (4.30, sy*yh, 1.08), (4.30, sy*yh, 1.95)]; P("grease pipe" if k else "vent pipe", pipe(pts, r, .08), mat); rp = math.hypot(4.30, yh); az = sy*math.degrees(math.atan2(yh, 4.30))
            P("pipe clamp", clamp(r, .024, 4.490-rp-r), "galv", [Rot("z", az) @ T(rp, 0, z) @ Rot("z", 180) for z in (1.16, 1.42, 1.68, 1.90)]); P("pipe union nut", join(prism(circle(.016*r/.0095, 6), .020), cyl(1.35*r, .012, 16, .020)), "brass", T(2.40-.05*k, sy*y, .268+.018*(1-k)))
            P("pipe saddle on the frame", join(tube(r-.0005, r+.005, .024, 20, -.012), box(h0-r, .012, .020, (-(r+h0)/2, 0, 0), .001), box(.004, .040, .020, (-h0+.002, 0, 0), .001)), "galv", [T(*ln(u, sy*y)) @ Rot("y", 90-tilt) @ Rot("z", 180) for u in (.14, .43, .73, 1.03, 1.33)])
    hb = lambda sy, w: Rot("z", math.degrees(math.asin(w/4.44))*sy); zs = (0., .42, .84, 1.26, 1.68)
    P("cable bracket on the hull", join(box(.030, .16, .045, (.035, 0, 0), .003), box(.095, .012, .045, (.028, .074, 0), .002), box(.095, .012, .045, (.028, -.074, 0), .002), box(.012, .15, .028, (-.030, 0, 0), .002)), "galv", [hb(sy, 1.055) @ T(4.417, 0, z) for sy in (1, -1) for z in zs]); P("cable bracket screw", H["b10"], "machined", [hb(sy, 1.055) @ T(4.381, y, z) @ XI for sy in (1, -1) for z in zs for y in (.066, -.066)])
    P("cable pass-through grommet", join(box(.075, .15, .040, bevel=.010), box(.095, .17, .008, (0, 0, .010), .002), box(.095, .17, .008, (0, 0, -.010), .002)), "rubber", [hb(sy, 1.055) @ T(4.410, 0, .862) for sy in (1, -1)])
    for x in (2.98, 3.72): h = hz(x)-.03; P("side plate stiffener", join(angle_l(.045, .005, 2*h), box(.012, .05, .006, (0, .02, 2*h), 0)), "steel", [T(x, .467, -h) @ Rot("z", 0), T(x, -.467, -h) @ Rot("z", -90)]); P("side plate stiffener rivet", join(cyl(.008, .003, 10), ball(.0065, 8)), "machined", [T(x+.026, sy*.472, -h+.05+k*(2*h-.10)/8) @ Rot("x", -90*sy) for sy in (1, -1) for k in range(9)])
    P("shaft angle scale", along(rev([(.2095, 3.36), (.2125, 3.36), (.2125, 3.42), (.2095, 3.42)], 48)), "yellow"); P("shaft angle mark", box(.045, .003, .002, (3.39, 0, .2132), 0), "paint_black", [Rot("x", 10*k) for k in range(36)])
    P("angle sensor on the frame", join(box(.08, .05, .06, (3.39, 0, .275), .004), move(cyl(.012, .05, 12, .213), T(3.39)), box(.10, .03, .010, (3.44, 0, .306), .001), box(.12, .03, .010, (3.54, 0, .306), .001)), "paint_black", [Rot("x", a) for a in (20, 200)])
def catch(m, put, H, XO):                        # hangs under the heavy rib of the two fins beside the arms
    P = lambda name, mesh, mat, at=None, grade="C": put(name, mesh, mat, at, grade, CATCH); zc = -.285; r = .10
    P("catch pin", move(along(rev([(0, 5.90), (.080, 5.90), (r, 5.92), (r, 6.38), (.080, 6.40), (0, 6.40)], 40)), T(0, 0, zc)), "machined")
    arc = [(.150*math.cos(t), zc+.150*math.sin(t)) for t in np.linspace(math.pi, 2*math.pi, 17)]; cheek = arc+[(.150, -.16), (.21, -.02), (.21, .10), (-.21, .10), (-.21, -.02), (-.150, -.16)]; hole = circle(.101, 32, (0, zc))
    arc2 = [(y, max(z, -.383)) for y, z in arc]; P("catch pin bracket", plate(arc2+cheek[17:], .034, [hole], "x"), "forged", [T(x) for x in (5.955, 6.345)])
    P("catch pin saddle", plate([(-.21, .098), (-.21, .112), (.21, .112), (.21, .098)], .42, (), "x"), "forged", T(6.15)); P("catch pin wear sleeve", move(along(rev([(.099, 5.98), (.106, 5.98), (.106, 6.32), (.099, 6.32)], 40)), T(0, 0, zc+.001)), "brass")
    P("catch bracket web", plate([(5.965, -.15), (6.335, -.15), (6.335, .10), (5.965, .10)], .022, [circle(.06, 20, (6.15, -.03))], "y"), "forged", [T(0, y) for y in (.13, -.13)]); P("catch bracket gusset", plate([(0, 0), (.11, .20), (0, .20)], .014, (), "y"), "forged", [T(6.362, y, -.10) for y in (.17, -.17)]+[T(5.938, y, -.10) @ Rot("z", 180) for y in (.196, -.196)])
    P("catch bracket bolt", H["b20"], "machined", [T(6.362, y, z) @ XO for y in (.12, -.12, .185, -.185) for z in (.03, -.02)]+[T(5.938, y, z) @ Rot("y", -90) for y in (.06, -.06) for z in (.03, -.02)]); P("catch pin keeper", join(box(.010, .11, .035, bevel=.002), *[move(H["b14"], T(.005, y, 0) @ XO) for y in (.04, -.04)]), "machined", [T(6.405, 0, zc), T(5.895, 0, zc) @ Rot("z", 180)])
