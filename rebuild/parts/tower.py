"""The tower, ground to crown. Read off public photographs of Pad 2 (rehearsal of 11 May, test of 15 April, booster lift, the dusk picture of Flight 13): pale box columns with rust-brown
rail strips, one V of two braces per bay on every face, white bolted gussets, girders with short stiffeners, stairs, a red lattice mast, a wall of cables, armour plates low down, two walkways
round the outside, a corrugated top house that overhangs the rocket. Hidden equipment is a guess (D)."""
from rebuild.kit import *
HC = .75; CX, HX, HY = 27.0, 5.47, 6.0             # half width of a column (1.5 m); tower axis; column centres at CX +- HX and +- HY. Column face on the rocket's side is x = 20.78, its rail reaches x = 20.70
G, BAY = L.GROUND, 6.0
Z = [G+BAY*k for k in range(25)]; NF = 23          # deck k stands at Z[k]; 1..23, the last one is the machinery deck inside the top house
W = .47                                            # girders and braces sit this far outside the column centre line, so that gussets lie nearly flush with the column faces
LX = np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]])         # a member drawn along z now runs along x, its height stands up
FACES = {"-x": (180, HY, HX), "-y": (270, HX, HY), "+x": (0, HY, HX), "+y": (90, HX, HY)}      # outward direction, half length between columns, distance from the axis
def face(f, z=0): a, _, d = FACES[f]; return T(CX, 0, z) @ Rot("z", a-90) @ T(0, d, 0)          # local x along the face, local y outward, z up, zero on the column centre line
def fr(o, z, y):                                   # frame with its z and y directions given
    z = np.asarray(z, float); z = z/np.linalg.norm(z); y = np.asarray(y, float); y = np.array([1., 0, 0]) if np.linalg.norm(np.cross(y, z)) < 1e-6*np.linalg.norm(y) else y; y = y-z*(y@z); y /= np.linalg.norm(y); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.cross(y, z), y, z, o; return M
def span(p, q, y=(0, 0, 1)): p, q = np.asarray(p, float), np.asarray(q, float); return fr(p, q-p, y) @ S(1, 1, np.linalg.norm(q-p))      # stretch a one-metre member from p to q
class Kinds:
    def __init__(s): s.k = {}
    def reg(s, key, name, mesh, mat, grade="B"): s.k[key] = [name, mesh, mat, grade, []]
    def put(s, key, *M): s.k[key][4].extend(M)
    def asm(s, M, items): [s.put(k, M @ q) for k, q in items]
    def flush(s, m): [m.add(n, me, ma, at, g) for n, me, ma, g, at in s.k.values() if at]
UP = Rot("x", -90)                                 # turns +z to +y (outward on a face)
_cyl = cyl
def cyl(r, h, n=24, z=0, bevel=None): return prism(circle(r, n), h, z) if bevel == 0 else _cyl(r, h, n, z, bevel)      # square-edged rounds with the fewest triangles
def lowbolt(d=.034): return join(cyl(1.02*d, .85*d, 6, 0, 0), cyl(.52*d, .75*d, 5, .85*d, 0))        # nut and stud end
def nut(d=.034): return cyl(.95*d, .9*d, 6, 0, 0)
def block(one, nx, nz, px, pz): return join([move(one, T((i-(nx-1)/2)*px, 0, (k-(nz-1)/2)*pz) @ UP) for i in range(nx) for k in range(nz)])       # bolts standing on a wall
def bar(p, q, r, n=6): p, q = np.asarray(p, float), np.asarray(q, float); return move(cyl(r, float(np.linalg.norm(q-p)), n, 0, 0), aim(p, q))
def rope_mesh(r, l, pitch=.60, per=6):             # twisted rope, one length
    n = max(2, int(l/pitch*per)); s = [(r*math.cos(2*math.pi*j/6)*(1 if j % 2 else .8), r*math.sin(2*math.pi*j/6)*(1 if j % 2 else .8)) for j in range(6)]; V = []; F = []; k = 6
    for i in range(n+1): a = 2*math.pi*i/per; c, q = math.cos(a), math.sin(a); V += [(x*c-y*q, x*q+y*c, l*i/n) for x, y in s]
    for i in range(n):
        for j in range(k): a, b = i*k+j, i*k+(j+1) % k; F += [(a, b, b+k), (a, b+k, a+k)]
    V += [(0, 0, 0), (0, 0, l)]; o = (n+1)*k; F += [(o, (j+1) % k, j) for j in range(k)]+[(o+1, n*k+j, n*k+(j+1) % k) for j in range(k)]; return np.array(V), np.array(F)
def corrugated(w, h, waves=6, d=.035, t=.006):     # sheet standing in the xz plane, proud toward +y
    p = w/waves; o = []
    for i in range(waves): o += [(i*p, 0), (i*p+.30*p, 0), (i*p+.42*p, d), (i*p+.88*p, d)]
    o += [(w, 0)]; return prism([(x-w/2, y+t) for x, y in o]+[(x-w/2, y) for x, y in o[::-1]], h)

# ---------------------------------------------------------------- frame
def frame(K):
    c = HC; b = .03; o = [(-c+b, -c), (c-b, -c), (c, -c+b), (c, c-b), (c-b, c), (-c+b, c), (-c, c-b), (-c, -c+b)]; i = c-.05
    K.reg("col", "column, box section 1.5 m", prism(o, 1, 0, [[(-i, -i), (i, -i), (i, i), (-i, i)]]), "paint_white"); K.reg("sp", "column splice plate", box(1.26, .03, .92, bevel=.006), "paint_white"); K.reg("spn", "column splice plate, narrow, beside the rail", box(.46, .03, .92, bevel=.006), "paint_white"); K.reg("spm", "column splice plate, set over beside the rail", box(.90, .03, .92, bevel=.006), "paint_white")
    lb = lowbolt(.034); K.reg("sb", "splice bolts, block of 2 rows by 10", block(lb, 10, 2, .115, .10), "galv"); K.reg("sbn", "splice bolts, block of 2 rows by 3", block(lb, 3, 2, .13, .10), "galv"); K.reg("sbm", "splice bolts, block of 2 rows by 7", block(lb, 7, 2, .115, .10), "galv"); K.reg("cwb", "column butt weld", prism([(-c-.007, -c-.007), (c+.007, -c-.007), (c+.007, c+.007), (-c-.007, c+.007)], .03, 0, [[(-c+.01, -c+.01), (c-.01, -c+.01), (c-.01, c-.01), (-c+.01, c-.01)]]), "weld")
    rail = prism([(-.17, 0), (.17, 0), (.17, .035), (.13, .078), (-.13, .078), (-.17, .035)], 1.99); rail = cut(rail, *[move(cyl(.045, .1, 10, .045, 0), T(0, 0, z) @ UP) for z in (.18, 1.0, 1.81)]); K.reg("rail", "carriage rail strip, 2 m length", rail, "rust"); K.reg("rb", "rail bolt in its pocket", lowbolt(.026), "galv")
    ed = [G+.10]+[Z[k]+1.5 for k in range(2, 23, 2)]+[129.60]
    for sx in (-1, 1):
        for sy in (-1, 1):
            at = T(CX+sx*HX, sy*HY)
            for a, z in zip(ed, ed[1:]): K.put("col", at @ T(0, 0, a) @ S(1, 1, z-a-.004))
            for z in ed[1:-1]:
                K.put("cwb", at @ T(0, 0, z-.017))
                for q in range(4):
                    F = at @ T(0, 0, z) @ Rot("z", 90*q) @ T(0, HC+.015, 0); out = (Rot("z", 90*q) @ [0, 1, 0, 0])[:2].round()
                    if sx < 0 and out[0] < 0:
                        for x in (-.46, .46): K.put("spn", F @ T(x)); [K.put("sbn", F @ T(x, .015, h)) for h in (-.29, .29)]
                    elif sx < 0 and out[1] == sy: x = -.24*sy; K.put("spm", F @ T(x)); [K.put("sbm", F @ T(x, .015, h)) for h in (-.29, .29)]      # away from the rail, toward the rocket
                    else: K.put("sp", F); [K.put("sb", F @ T(0, .015, h)) for h in (-.29, .29)]
    n = int((123.-G-1.2)//2)
    for sy in (-1, 1):
        for F in (T(CX-HX-HC, sy*HY) @ Rot("z", 90), T(CX-HX+.50, sy*(HY+HC)) @ Rot("z", 180 if sy < 0 else 0)):
            for j in range(n): M = F @ T(0, 0, G+1.2+2*j); K.put("rail", M); [K.put("rb", M @ T(0, .045, z) @ UP) for z in (.18, 1.0, 1.81)]
    # girders, braces, gussets
    K.reg("gir", "face girder", beam_i(.55, .36, .022, .03, 1), "galv"); K.reg("stif", "girder web stiffener", box(.014, .160, .486, bevel=0), "galv"); K.reg("br", "face brace, H section", beam_i(.36, .42, .02, .028, 1), "galv"); K.reg("brp", "brace batten plate", box(.46, .03, .30, bevel=.006), "paint_white")
    K.reg("gb", "gusset bolt", lb, "galv"); K.reg("gn", "gusset nut block, 2 by 3", block(nut(.036), 3, 2, .12, .15), "galv"); LZ = -.04-.275
    plate = lambda p, w: move(prism(p, .026), np.array([[1, 0, 0, 0], [0, 0, -1, w+.026], [0, 1, 0, 0], [0, 0, 0, 1.]]))
    for f, (ang, a, d) in FACES.items():
        half = a-HC; first = f in ("-x", "-y"); tag = "L" if a == HY else "S"
        for low in (0, 1):
            lift = .95 if low else 0.; A = np.array([half, 0, BAY-1.45]); B = np.array([.08, 0, lift+.02]); D = B-A; ln = np.linalg.norm(D); D /= ln; N = np.array([-D[2], 0, D[0]]); N = N if N[2] > 0 else -N; s0, s1 = 1.78, ln-1.66
            pt = lambda s, n: tuple((A+D*s+N*n)[[0, 2]]); key = f"{tag}{low}"
            if first:
                gp = [(half, BAY-.03), (half-1.28, BAY-.03), (half-1.28, BAY-.62), pt(s0, .27), pt(s0, -.27), (half, BAY-2.85)]; mir = [(-x, z) for x, z in gp[::-1]]
                K.reg("gpR"+key, "gusset plate at the column", join(plate(gp, .18), plate(gp, -.206)), "paint_white"); K.reg("gpL"+key, "gusset plate at the column", join(plate(mir, .18), plate(mir, -.206)), "paint_white")
                z0 = lift+LZ-.29; r = [(1.45, z0), (1.60, lift-.02), pt(s1, -.27), pt(s1, .27), (.30, lift+.66)]; K.reg("gm"+key, "gusset plate where the V meets the girder", join(*[plate(r+[(-x, z) for x, z in r[::-1]], w) for w in (.18, -.206)]), "paint_white")
            for k in ([0] if low else range(1, NF)):
                F = face(f, Z[k]) @ T(0, W, 0); [K.put(q+key, F) for q in ("gpR", "gpL", "gm")]
                for sg in (1, -1):
                    m_ = np.array([sg, 1, 1.]); y = (0, 1, 0); p, q = (A+D*(s0-.42))*m_, (A+D*(s1+.42))*m_; K.put("br", F @ span(p, q, y)); l = np.linalg.norm(q-p); e = (q-p)/l
                    if (k+sg) % 3 == 0: K.put("brp", F @ fr(p+e*1.15+np.array([0, .195, 0]), e, y), F @ fr(p+e*(l-1.15)+np.array([0, .195, 0]), e, y))
                    for base in (A+D*(s0-.66), A+D*(s1+.12)):
                        for i_ in range(6):
                            for n_ in (-.13, .13): v = (base+D*(i_*.105)+N*n_)*m_; K.put("gb", F @ T(v[0], .206, v[2]) @ UP)
                        c_ = (base+D*.26)*m_; cr = np.cross(e, (0, 1, 0)); [K.put("gn", F @ fr(c_+e*t+np.array([0, -.206, 0]), cr*sg, (0, -1, 0))) for t in (-.17, .17)]
                    for x in (1.12, .98, .84, .70, .56, .42):
                        for z in (-.18, -.32): K.put("gb", F @ T(sg*(half-x), .206, BAY+z) @ UP)
                    K.put("gn", F @ T(sg*(half-.75), -.206, BAY-.25) @ Rot("z", 180))
                for x in (-1.2, -1.05, -.9, -.75, -.3, -.1, .1, .3, .75, .9, 1.05, 1.2):
                    for z in (LZ-.13, LZ+.13): K.put("gb", F @ T(x, .206, lift+z) @ UP)
                [K.put("gn", F @ T(x, -.206, lift+LZ) @ Rot("z", 180)) for x in (-.95, 0, .95)]
        for k in range(0, NF+1):
            F = face(f, Z[k]+(.95 if k == 0 else 0)) @ T(0, W, LZ); K.put("gir", F @ T(-half) @ LX @ S(1, 1, 2*half)); us = [1.80, 2.18, 2.56, 2.94, 3.30]+([3.70] if a == HY else [])
            for u in us+[-u for u in us]: K.put("stif", F @ T(u, .092), F @ T(u, -.092))
    # feet
    K.reg("ped", "column pedestal", box(3.1, 3.1, .5, (0, 0, -.27), .05), "concrete", "D"); K.reg("bp", "column base plate", box(2.5, 2.5, .09, (0, 0, .045), .01), "paint_white", "C"); K.reg("ab", "anchor bolt with double nut", join(cyl(.075, .012, 12, 0, 0), cyl(.062, .05, 6, .012, 0), cyl(.055, .035, 6, .064, 0), cyl(.034, .20, 10, 0)), "galv", "D"); K.reg("bs", "base stiffener", prism([(0, 0), (.42, 0), (.42, .08), (.06, .75), (0, .75)], .03, 0, centre=True), "paint_white", "D")
    for sx in (-1, 1):
        for sy in (-1, 1):
            at = T(CX+sx*HX, sy*HY, G+.02); K.put("ped", at); K.put("bp", at)
            for q in range(4): [K.put("ab", at @ Rot("z", 90*q) @ T(1.1, t, .09)) for t in (-1.05, -.65, -.2, .2, .65)]; [K.put("bs", at @ Rot("z", 90*q) @ T(HC, t, .09) @ Rot("x", 90)) for t in (-.42, 0, .42)]

# ---------------------------------------------------------------- decks
XE = [21.7+1.06*i for i in range(11)]; YE = [-5.6+1.4*j for j in range(9)]
OPEN = {3, 6, 10, 13, 18}                          # lighter levels: walkways only, as the photographs show between the heavy ones
LAD1, LAD2 = range(4, 9), (9, 10, 11, 12, 16, 17)
def hole(k, i, j): return (2 <= i <= 6 and j <= 1) or (i in (5, 6, 7) and j == 4) or (i == 8 and j in (3, 4)) or (i == 9 and j in (1, 2, 5, 6)) or (i, j) == (0, 7) or ((i, j) == (8, 0) and k-1 in LAD1) or ((i, j) == (0, 0) and k-1 in LAD2)
def on(k, i, j): return not hole(k, i, j) and (k not in OPEN or i <= 1 or 2 <= j <= 3 or i >= 7 and j < 4)
def rails(K, p, q, step=1.4, toe=True, high=False, mat=""):      # hand rail along a straight edge at deck level
    p, q = np.asarray(p, float), np.asarray(q, float); l = np.linalg.norm(q-p); n = max(1, round(l/step)); e = (q-p)/l; up = np.array([0, 0, 1.])
    flat = e.copy(); flat[2] = 0; flat /= np.linalg.norm(flat); M0 = fr((0, 0, 0), up, np.cross(up, flat))
    for i in range(n+1): M = M0.copy(); M[:3, 3] = p+(q-p)*i/n; K.put("post", M); K.put("postc", M) if high else None
    for i in range(n):
        a, b = p+(q-p)*i/n, p+(q-p)*(i+1)/n
        for h in (1.07, .56)+((1.6, 2.1) if high else ()): K.put("hr", span(a+up*h, b+up*h, np.cross(e, up)))
        if toe: K.put("toe", span(a+up*.06, b+up*.06, up))
def decks(K):
    bars = [box(.007, 1.39, .034, (x, 0, -.02), 0) for x in np.linspace(-.51, .51, 17)]+[box(1.03, .008, .010, (0, y, -.008), 0) for y in (-.35, .35)]+[box(1.04, .008, .036, (0, y, -.02), 0) for y in (-.69, .69)]
    K.reg("grat", "grating panel, slats and cross rods", join(bars), "galv"); K.reg("chq", "chequer plate panel", box(1.045, 1.385, .008, (0, 0, -.01), 0), "paint_grey", "C"); K.reg("gc", "grating clip", join(box(.05, .035, .008, (0, 0, .002), 0), cyl(.012, .012, 6, .005, 0)), "galv", "D")
    K.reg("joist", "floor joist", beam_i(.25, .13, .008, .012, 1), "paint_tower"); K.reg("main", "main floor beam", beam_i(.30, .20, .012, .018, 1), "paint_tower"); K.reg("hb", "level bracing under the deck", beam_i(.24, .24, .01, .014, 1), "paint_tower"); K.reg("hbp", "level bracing plate", box(.7, .5, .02, bevel=.004), "paint_tower")
    K.reg("post", "hand rail post with foot", join(box(.045, .045, 1.07, (0, 0, .535), 0), box(.11, .09, .01, (0, 0, .005), 0), *[move(cyl(.011, .014, 6, .01, 0), T(x)) for x in (-.04, .04)]), "galv"); K.reg("postc", "cage post above the hand rail", box(.04, .04, 1.05, (0, 0, 1.59), 0), "paint_black", "C"); K.reg("hr", "hand rail tube", cyl(.0215, 1, 8, 0, 0), "galv"); K.reg("toe", "toe board", box(.11, .006, 1, (0, 0, .5), 0), "galv")
    K.reg("edg", "deck edge plate", join(box(9.4, .68, .012, bevel=0), box(9.4, .012, .06, (0, -.334, -.02), 0), box(9.4, .012, .06, (0, .334, -.02), 0)), "paint_grey", "C"); K.reg("edx", "deck edge plate", join(box(.46, 10.4, .012, bevel=0), box(.012, 10.4, .06, (.22, 0, -.02), 0)), "paint_grey", "C")
    g = np.random.default_rng(3)
    for k in range(1, NF+1):
        z = Z[k]
        for i in range(10):
            for j in range(8):
                if on(k, i, j):
                    M = T(XE[i]+.53, YE[j]+.7, z); K.put("chq" if (k in (8, 12, 15, 16, 20, 23) and j >= 3 and i < 8 and g.random() < .8) else "grat", M); K.put("gc", M @ T(.45, .66)) if (i+j+k) % 3 == 0 else None
        for y in YE:
            zj = z-.04-.125; seg = [(21.24, 23.80), (29.14, 32.76)] if abs(y+4.2) < .01 else [(21.24, 32.76)]
            for a, b in seg: K.put("joist", span((a, y, zj), (b, y, zj)))
        for x in (23.3, 29.65): K.put("main", span((x, -6.29, z-.44), (x, 6.29, z-.44)))
        zb = z-.60-.12; pts = [(21.05, 0, zb), (27, 6.45, zb), (32.95, 0, zb)]
        for p, q in zip(pts, pts[1:]): p, q = np.array(p), np.array(q); e = (q-p)/np.linalg.norm(q-p); K.put("hb", span(p+e*.2, q-e*.2))
        for p, r in zip(pts, (90, 0, 90)): K.put("hbp", T(*p) @ T(0, 0, .13) @ Rot("z", r))
        K.put("hb", span((21.3, 0, zb), (26.1, -2.1, zb))); [K.put("hb", span((CX+s*4.9, -5.4, zb), (CX+s*5.7, -2.4, zb))) for s in (1, -1)]
        for s in (1, -1): K.put("edg", T(CX, s*5.95, z-.03) @ S(9.42/9.4, 1, 1)); K.put("edx", T(CX+s*5.53, 0, z-.03))
        y0 = 5.68
        rails(K, (22.4, -y0, z), (31.6, -y0, z)); rails(K, (21.55, -5.15, z), (21.55, 5.15, z)); rails(K, (32.42, -5.15, z), (32.42, 5.15, z))
        if k not in OPEN: rails(K, (22.4, y0, z), (31.6, y0, z))
        rails(K, (23.9, -2.76, z), (29.16, -2.76, z)); rails(K, (29.16, -5.5, z), (29.16, -2.8, z)); rails(K, (28.1, -.04, z), (30.1, -.04, z)); rails(K, (30.14, 1.44, z), (27.0, 1.44, z)); rails(K, (30.16, -1.4, z), (30.16, 0, z)); rails(K, (30.2, -1.44, z), (31.2, -1.44, z))
        if k in OPEN: rails(K, (23.86, -.05, z), (26.9, -.05, z)); rails(K, (23.76, 0, z), (23.76, 5.5, z))

def walkways(K):                                   # two caged walkways round the outside, level with decks 17 and 20 (heights read off the dusk picture: 87.5 and 105)
    K.reg("wb1", "walkway bracket", join(box(.12, 1.62, .16, (0, .81, -.13), .01), bar((0, .03, -1.75), (0, 1.5, -.18), .055, 8), box(.26, .03, .5, (0, .015, -1.7), .005), box(.26, .03, .34, (0, .015, -.14), .005), bar((0, 1.55, -.2), (0, 1.55, -1.1), .035, 6), bar((0, .75, -.98), (0, 1.55, -1.1), .03, 6)), "paint_black", "C"); K.reg("we", "walkway edge channel", channel(.18, .07, .01, 1), "paint_black", "C"); K.reg("wt", "walkway lattice tube", cyl(.03, 1, 6, 0, 0), "paint_black", "C"); lb = lowbolt(.022); K.reg("wbb", "walkway bracket bolts", join(*[move(lb, T(x, .03, z) @ UP) for x in (-.09, .09) for z in (-1.88, -1.52, -.26, -.02)]), "galv", "D")
    for k in (17, 20):
        z = Z[k]+.02
        for f, a0, a1, off in (("-y", -8.2, 6.25, 0), ("+y", -6.25, 8.2, 0), ("+x", -8.3, 8.3, .33)):
            F = face(f, z) @ T(0, HC, 0); y0, y1 = .47+off, 1.55+off; n = round((a1-a0)/1.42); s = (a1-a0)/n
            P = lambda x, y, h=0: (F @ [x, y, h, 1])[:3]
            for i in range(n): K.put("grat", F @ T(a0+s*(i+.5), (y0+y1)/2, 0) @ Rot("z", 90) @ S(1.03, s/1.4, 1))
            for y in (y0, y1): K.put("we", span(P(a0, y, -.13), P(a1, y, -.13)))
            rails(K, P(a0, y1), P(a1, y1), 1.45, True, True)
            xs = [x for x in np.linspace(a0+.3, a1-.3, 7)]
            for x in xs:
                inside = abs(x) < FACES[f][1]+HC
                if inside: K.put("wb1", F @ T(x) @ S(1, y1/1.55, 1)); K.put("wbb", F @ T(x))
                K.put("wt", span(P(x, y1, -.2), P(x, y1, -1.1)))
            for x, q in zip(xs, xs[1:]): K.put("wt", span(P(x, y1, -1.1), P(q, y1, -1.1)), span(P(x, y1, -.2), P((x+q)/2, y1, -1.1)), span(P((x+q)/2, y1, -1.1), P(q, y1, -.2)))
            for x in (a0, a1):
                if f != "+x" and abs(x) < 7: rails(K, P(x, y0), P(x, y1), 1.1, True, True)
    # hung work platform outside the -y face, as in the rehearsal picture
    F = face("-y", Z[11]+3.15) @ T(0, HC, 0); P = lambda x, y, h=0: (F @ [x, y, h, 1])[:3]
    for i in range(4): K.put("grat", F @ T(-2.1+1.4*i, .72, 0) @ Rot("z", 90))
    for y in (.2, 1.24): K.put("we", span(P(-2.8, y, -.13), P(2.8, y, -.13))); rails(K, P(-2.8, y), P(2.8, y))
    for x in (-2.75, 2.75):
        rails(K, P(x, .22), P(x, 1.22), 1.1); [K.put("wt", span(P(x, y, -.1), P(x, y, 2.75))) for y in (.2, 1.24)]; K.put("wt", span(P(x, 1.24, 2.72), P(x, -.1, 2.72)), span(P(x, .2, 0), P(x, 1.24, 1.1)))

# ---------------------------------------------------------------- stairs, ladders, mast
def stairs(K):
    K.reg("tread", "stair tread, grating with nosing", join(box(.26, .98, .006, (0, 0, -.036), 0), *[box(.006, .98, .032, (x, 0, -.018), 0) for x in (-.09, -.045, 0, .045)], box(.03, .98, .04, (-.125, 0, -.02), .004), box(.26, .008, .06, (0, .488, -.03), 0), box(.26, .008, .06, (0, -.488, -.03), 0)), "galv"); K.reg("str", "stair stringer", channel(.26, .07, .01, 1), "galv"); K.reg("lf", "landing frame channel", channel(.18, .07, .01, 1), "paint_grey"); K.reg("lh", "landing hanger", angle_l(.09, .01, 1), "paint_tower", "C")
    x0, x1, H, n = 23.9, 27.8, 3.0, 15; ya, yb = -4.95, -3.49
    for k in range(0, NF):
        z = Z[k]
        for y, d, zz in ((ya, 1, z), (yb, -1, z+H)):
            sx = x0 if d > 0 else x1; run = (x1-x0)*d
            for i in range(1, n): K.put("tread", T(sx+run*i/n, y, zz+H*i/n) @ Rot("z", 0 if d > 0 else 180))
            for s in (-1, 1): yo = y+s*.495-(.07*d if s*d < 0 else 0); K.put("str", span((sx, yo, zz-.06), (sx+run, yo, zz+H-.06))); rails(K, (sx+.12*d, y+s*.535, zz+.12*H/3.9+.095), (sx+run-.05*d, y+s*.535, zz+H-.05*H/3.9+.095), 1.25, False)      # stringers outside the treads, posts on top of them
        l = z+H
        for y in (-4.86, -3.56): K.put("grat", T(28.45, y, l) @ S(1.22, .92, 1))
        for y in (-5.52, -2.9): K.put("lf", span((27.8, y, l-.13), (29.12, y, l-.13)))
        for x in (27.82, 29.08): K.put("lf", span((x, -5.5, l-.13), (x, -2.92, l-.13)))
        rails(K, (29.08, -5.5, l), (29.08, -2.92, l)); rails(K, (27.9, -5.52, l), (29.08, -5.52, l), 1.2); rails(K, (27.9, -2.9, l), (29.08, -2.9, l), 1.2)
        for x in (27.8, 29.08):
            for y in (-5.56, -2.86): K.put("lh", span((x, y, l-.2), (x, y, Z[k+1]-.2), (0, 1, 0)))
    r_ = [bar((-.2, 0, 0), (-.2, 0, 6), .02), bar((.2, 0, 0), (.2, 0, 6), .02)]+[bar((-.2, 0, .15+.3*i), (.2, 0, .15+.3*i), .011, 5) for i in range(20)]; K.reg("lad", "ladder, 6 m", join(r_), "galv", "C")
    a = np.linspace(0, math.pi, 9); hoop = sweep([(-.004, -.025), (.004, -.025), (.004, .025), (-.004, .025)], [(-.36*math.cos(t), .02+.62*math.sin(t), 0) for t in a]); K.reg("hoop", "ladder cage hoop", hoop, "galv", "C"); K.reg("cst", "ladder cage strap", box(.03, .006, 3.9, (0, 0, 1.95), 0), "galv", "C"); K.reg("lbk", "ladder bracket", join(box(.04, .16, .04, (-.2, -.09, 0), 0), box(.04, .16, .04, (.2, -.09, 0), 0), box(.5, .012, .08, (0, -.17, 0), 0)), "galv", "D")
    for x, y, r, bays in ((22.45, 5.05, 180, range(1, 23)), (30.9, -5.0, 0, LAD1), (22.45, -5.0, 0, LAD2)):
        for k in bays:
            M = T(x, y, Z[k]) @ Rot("z", r); K.put("lad", M); [K.put("hoop", M @ T(0, 0, 2.2+.95*i)) for i in range(4)]; [K.put("cst", M @ T(-.36*math.cos(t), .02+.62*math.sin(t), 2.1) @ S(1, 1, .8) @ Rot("z", 90-math.degrees(t))) for t in a[1:-1]]; [K.put("lbk", M @ T(0, 0, h)) for h in (.6, 2.6, 4.6)]
    # red lattice mast with the lift car
    q = .45; P = [(-q, -q), (q, -q), (q, q), (-q, q)]; me = [bar((x, y, 0), (x, y, 2.99), .045, 8) for x, y in P]
    for i in range(4):
        u, v = P[i], P[(i+1) % 4]
        for h in (.06, 1.5): me.append(bar((*u, h), (*v, h), .022, 5)); s, t = (u, v) if (i+int(h)) % 2 else (v, u); me.append(bar((*s, h), (*t, h+1.44), .02, 5))
    K.reg("mast", "lift mast, lattice length of 3 m", join(me), "rust"); K.reg("mrk", "lift mast rack", join(box(.05, .06, 2.98, (0, 0, 1.49), 0), *[box(.05, .03, .035, (0, .045, .05+.1*i), 0) for i in range(30)]), "forged", "D"); K.reg("mj", "lift mast joint bolts", join(*[move(join(cyl(.07, .05, 8, -.025, 0), move(lowbolt(.022), T(.055, 0, .025)), move(lowbolt(.022), T(-.055, 0, .025))), T(x, y)) for x, y in P]), "rust", "C"); K.reg("mt", "lift mast tie to the floor", join(bar((-.45, .5, 0), (-.8, 1.35, 0), .03), bar((.45, .5, 0), (.8, 1.35, 0), .03), bar((-.45, .5, 0), (.8, 1.35, 0), .02), box(2., .06, .1, (0, 1.38, 0), 0)), "rust", "D")
    c = T(27.53, .7)
    for i in range(46): K.put("mast", c @ T(0, 0, G+.1+3*i)); K.put("mj", c @ T(0, 0, G+.1+3*i)); K.put("mrk", c @ T(.50, 0, G+.1+3*i) @ Rot("z", -90))
    for k in range(1, NF+1): K.put("mt", c @ T(0, -.63, Z[k]-.15))
    fr_ = [box(.06, .06, 2.3, (x, y, 1.15), 0) for x in (-.9, .9) for y in (-.62, .62)]+[box(1.86, .06, .06, (0, y, z), 0) for y in (-.62, .62) for z in (.03, 1.1, 2.27)]+[box(.06, 1.3, .06, (x, 0, z), 0) for x in (-.9, .9) for z in (.03, 1.1, 2.27)]; K.reg("car", "lift car frame", join(fr_), "yellow", "C"); K.reg("carp", "lift car panel, meshed", join(*[box(.008, .008, 1.0, (x, 0, .5), 0) for x in np.linspace(-.85, .85, 28)], *[box(1.74, .006, .008, (0, 0, z), 0) for z in np.linspace(.02, .98, 12)]), "galv", "C"); K.reg("carf", "lift car floor and roof", join(box(1.8, 1.24, .04, (0, 0, .04), .005), box(1.84, 1.3, .04, (0, 0, 2.31), .005), box(.5, .4, .3, (-.4, 0, 2.48), .02), box(.35, .5, .35, (.4, .1, 2.5), .02)), "paint_grey", "D")
    M = T(29.09, .7, Z[10]+.2); K.put("car", M); K.put("carf", M); [K.put("carp", M @ T(0, y, h)) for y in (-.62, .62) for h in (.08, 1.14)]; K.reg("cgr", "lift car guide shoe", join(box(.24, .10, .16, (0, 0, 0), .01), move(cyl(.05, .12, 12, -.06, .005), T(-.10, 0, 0) @ Rot("x", 90))), "forged", "D"); [K.put("cgr", M @ T(-1.0, y, h)) for y in (-.40, .40) for h in (.25, 2.05)]

# ---------------------------------------------------------------- pipes and cables
def pipes(K):
    def fl(key, r, mat): f, b = flange_pair(r, n=8, d=.024); K.reg(key, f"pipe flange pair, {round(r*2000)} mm", f, mat, "C"); s = lowbolt(.022); t = .35*r; K.reg(key+"b", f"flange bolts, {round(r*2000)} mm", join([move(s, polar(45*i, r*1.48, t)) for i in range(8)]+[move(s, polar(45*i, r*1.48, -t) @ Rot("x", 180)) for i in range(8)]), "galv", "C")
    K.reg("rs", "riser pipe, 6 m length", cyl(.075, 6, 12, 0, 0), "paint_white"); K.reg("rl", "riser pipe with expansion bend", pipe([(0, 0, 0), (0, 0, 1.6), (0, -.55, 1.6), (0, -.55, 3.6), (0, 0, 3.6), (0, 0, 6)], .075, .16, 12, 5), "paint_white"); fl("rf", .075, "paint_white")
    K.reg("rb2", "riser bracket off the column", join(move(channel(.12, .06, .01, 1.25), T(-.35, .1) @ LX), box(.02, .34, .3, (-.33, .10, 0), .004), *[move(tube(.078, .092, .03, 12, -.015), T(.12+.24*i)) for i in range(4)]), "galv")
    y = -7.02
    for k in range(0, 22):
        for i in range(4):
            if i == 3 and k > 16: continue
            M = T(33.12+.24*i, y, Z[k]+.3); K.put("rl" if (k+i) % 7 == 3 and k not in (16, 17, 19, 20) else "rs", M); K.put("rf", M); K.put("rfb", M)
        for h in (1.0, 5.0): K.put("rb2", T(33.0, y, Z[k]+.3+h))
    g = np.random.default_rng(5); cs = []
    for i in range(13): x = -.40+.066*i; w = g.normal(0, .012, (2, 2)); r = [.028, .022, .032][i % 3]; cs.append(pipe([(x, 0, 0), (x+w[0, 0], w[0, 1]-.01, 1.0), (x+w[1, 0], w[1, 1]-.01, 2.0), (x, 0, 3.0)], r, .3, 6, 2))
    K.reg("cw", "cable wall, 13 cables, 3 m length", join(cs), "cable"); K.reg("cwg", "marked cable in the wall", pipe([(0, 0, 0), (.05, -.02, 1), (-.03, -.02, 2), (0, 0, 3)], .018, .3, 6, 3), "yellow", "C"); K.reg("cwl", "cable wall ladder, 3 m", join(box(.04, .10, 2.98, (-.48, .06, 1.5), 0), box(.04, .10, 2.98, (.48, .06, 1.5), 0), *[box(.92, .03, .04, (0, .06, .15+.3*i), 0) for i in range(10)]), "galv", "C"); K.reg("cwc", "cable wall clamp bar", join(box(1.0, .02, .05, (0, -.05, 0), 0), *[move(lowbolt(.012), T(x, -.06, 0) @ Rot("x", 90)) for x in (-.47, .47)], *[box(.03, .10, .04, (x, 0, 0), 0) for x in (-.47, .47)]), "galv", "C")
    K.reg("cws", "cable wall standoff", box(.05, .13, .10, bevel=0), "galv", "D")
    for i in range(44): M = T(32.42, -6.95, G+2+3*i); K.put("cws", *[M @ T(x, .145, h) for x in (-.48, .48) for h in (.1, 2.85)]); K.put("cw", M); K.put("cwg", M @ T(.31, -.045)); K.put("cwl", M); [K.put("cwc", M @ T(0, 0, h)) for h in (.45, 1.45, 2.45)]
    K.reg("cwb1", "cable wall end box", box(1.2, .4, .7, (0, 0, .35), .02), "paint_grey", "D"); K.put("cwb1", T(32.42, -6.97, G+134), T(32.42, -6.97, G+1.3))
    # large lagged risers inside on a rack, each with its own top
    big = [(-3.5, .24, "insul", 15), (-2.1, .19, "paint_black", 20), (2.1, .23, "steel", 14), (3.5, .15, "paint_white", 22)]; K.reg("pr", "riser rack post", tube_sq(.10, .008, 1), "paint_tower", "D"); K.reg("prr", "riser rack rail", channel(.12, .06, .008, 1), "paint_tower", "D")
    for n, (y, r, mat, top) in enumerate(big):
        ye = (-2.4, -1.75, 2.4, 3.2)[n]; run = [(0, 0, 0), (0, 0, 2.7), (-1.5, 0, 2.7), (-1.5, ye-y, 2.7), (-7.9, ye-y, 2.7), (-7.9, ye-y, .1)]
        K.reg(f"bp{n}", "lagged riser, 6 m length" if n < 2 else "bare riser, 6 m length", join(cyl(r, 5.99, 20, 0, 0), *[tube(r, r+.012, .05, 20, h) for h in (.9, 1.9, 3.9, 4.9)]), mat); fl(f"bf{n}", r, mat); K.reg(f"bc{n}", "riser saddle clamp", clamp(r, .08, .39-r), "galv", "C"); K.reg(f"bj{n}", "riser with offset bend", pipe([(0, 0, 0), (0, 0, 1.3), (-1.0, 0, 1.3), (-1.0, 0, 4.4), (0, 0, 4.4), (0, 0, 5.99)], r, r*1.7, 16, 6), mat); K.reg(f"be{n}", "riser top elbow and run across the floor", pipe(run, r, r*1.7, 16, 5), mat)
        for k in range(0, top):
            M = T(31.8, y, Z[k]+.35); K.put(f"bj{n}" if (k*3+n*5) % 11 == 4 and k not in OPEN else f"bp{n}", M); K.put(f"bf{n}", M); K.put(f"bf{n}b", M); [K.put(f"bc{n}", M @ T(0, 0, h) @ Rot("z", 180)) for h in (.6, 5.1)]
        M = T(31.8, y, Z[top]+.35); [K.put(q, M) for q in (f"be{n}", f"bf{n}", f"bf{n}b")]
    for k in range(0, 22):
        for y in (-4.1, -1.4, 1.45, 4.1): K.put("pr", T(32.24, y, Z[k]) @ S(1, 1, 5.7))
        for h in (.95, 5.45): K.put("prr", span((32.20, -4.1, Z[k]+h), (32.20, -1.4, Z[k]+h)), span((32.20, 1.45, Z[k]+h), (32.20, 4.1, Z[k]+h)))
    K.reg("band", "red marker band", tube(.23, .246, .12, 20), "red"); [K.put("band", T(31.8, 2.1, Z[k]+2.6), T(31.8, 2.1, Z[k]+2.85)) for k in range(1, 14, 2)]
    # runs along the -y face, just inside the braces
    yy = -5.98
    K.reg("fr1", "face pipe run, white elbows", pipe([(22.55, yy, 5.7), (22.55, yy, .95), (31.45, yy, .95), (31.45, yy, 5.7)], .15, .3, 14, 6), "insul"); K.reg("fr2", "face pipe run, bare metal", pipe([(22.4, yy, .55), (31.6, yy, .55)], .16, .3, 16), "steel"); K.reg("fr3", "face pipe run, staple bend", pipe([(22.4, yy, .7), (24.9, yy, .7), (24.9, yy, 4.6), (27.8, yy, 4.6), (27.8, yy, .75), (31.6, yy, .75)], .10, .22, 14, 6), "paint_white"); K.reg("frb", "red marker band, face run", move(tube(.16, .174, .10, 18), Rot("y", 90)), "red"); K.reg("frs", "face run stool", join(box(.10, .10, .52, (0, 0, .26), 0), box(.24, .2, .012, (0, 0, .006), 0), box(.26, .10, .02, (0, 0, .5), 0)), "galv", "D"); fl("ff", .16, "steel")
    for k in (4, 7, 11, 15, 19): K.put("fr1", T(0, 0, Z[k])); [K.put("frs", T(x, yy, Z[k]) @ S(1, 1, 1.5)) for x in (23.5, 25.6, 28.4, 30.9)]
    for k in (5, 9, 12, 17, 21): K.put("fr2", T(0, 0, Z[k])); [K.put("frb", T(x, yy, Z[k]+.55)) for x in (24.0, 28.6, 28.9)]; [K.put(q, T(x, yy, Z[k]+.55) @ Rot("y", 90)) for x in (25.2, 30.1) for q in ("ff", "ffb")]; [K.put("frs", T(x, yy, Z[k]) @ S(1, 1, .78)) for x in (23.6, 26.6, 30.4)]
    for k in (10, 14, 16, 20): K.put("fr3", T(0, 0, Z[k])); [K.put("frs", T(x, yy, Z[k]) @ S(1, 1, 1.18)) for x in (22.6, 24.2)]; [K.put("frs", T(x, yy, Z[k]) @ S(1, 1, 1.28)) for x in (28.8, 31.)]
    # vent pipe that sticks out sideways on a bracket beam
    z = Z[14]; K.reg("vp", "vent pipe that reaches out sideways", pipe([(24.6, -6.98, z+5.4), (24.6, -6.98, z+.75), (31.0, -7.32, z+.75), (38.5, -7.5, z+1.7)], .15, .4, 16, 6), "insul"); K.put("vp", np.eye(4)); K.reg("vb", "vent pipe bracket beam", beam_i(.3, .2, .012, .02, 1), "galv"); K.put("vb", span((29.5, -7.24, z+.30), (35.4, -7.43, z+1.0))); K.reg("vs", "vent pipe saddle", box(.2, .3, .20, bevel=.01), "galv", "C"); K.reg("vk", "vent pipe bracket knee", cyl(.05, 1, 8, 0, 0), "galv", "D")
    [K.put("vs", T(30.0+5.2*t, -7.26-.17*t, z+.50+.62*t)) for t in (0., .33, .66, .97)]; K.put("vk", span((32.0, -6.7, z+.45), (32.0, -7.3, z+.45)), span((33.1, -6.7, z-1.2), (34.6, -7.4, z+.78)))
    # cable trays under the decks and up one column
    K.reg("tray", "cable tray, 3 m length", join(box(2.98, .008, .09, (0, .2, 0), 0), box(2.98, .008, .09, (0, -.2, 0), 0), *[box(.03, .40, .015, (-1.35+.3*i, 0, -.03), 0) for i in range(10)]), "galv"); loom = []
    for i in range(8): w = g.normal(0, .01, 4); y_ = -.15+.043*i; loom.append(pipe([(-1.5, y_, 0), (-.5, y_+w[0], .01+w[1]*.4), (.5, y_+w[2], .01+w[3]*.4), (1.5, y_, 0)], .016+.004*(i % 3), .3, 6, 2))
    K.reg("loom", "cable loom in its tray", join(loom), "cable"); K.reg("tie", "cable tie", box(.012, .38, .05, (0, 0, .01), 0), "plastic", "D"); K.reg("thg", "cable tray hanger", join(box(.025, .025, .68, (0, .24, .29), 0), box(.025, .025, .68, (0, -.24, .29), 0), box(.04, .56, .03, (0, 0, -.06), 0), box(.05, 1.5, .03, (0, 0, .645), 0)), "galv", "D")
    for k in range(1, NF+1):
        for y in ((-2.1, 2.1) if k % 2 else (-2.1, 4.9)):
            for x in (23.1, 26.1, 29.1): M = T(x, y, Z[k]-.95); K.put("tray", M); K.put("loom", M); [K.put("tie", M @ T(t)) for t in (-1.1, 0., 1.1)]; K.put("thg", M @ T(-.9), M @ T(.9))
        for h in (0, 3): M = T(21.53, 5.17, Z[k]-6+h+1.5) @ Rot("x", 90) @ Rot("z", 90); K.put("tray", M); K.put("loom", M); [K.put("tie", M @ T(t)) for t in (-1.1, 0., 1.1)]
    K.reg("cond", "conduit with clips, 6 m", join(*[bar((x, 0, 0), (x, 0, 5.99), .017, 6) for x in (-.09, 0, .09)], *[box(.28, .05, .03, (0, -.005, .8+1.1*i), 0) for i in range(5)]), "galv", "D")
    for k in range(0, NF): K.put("cond", T(21.53, -5.222, Z[k]), T(32.47, 5.222, Z[k]) @ Rot("z", 180), T(31.69, -5.95, Z[k]) @ Rot("z", 90))

# ---------------------------------------------------------------- lamps, boxes, equipment
def fittings(K):
    K.reg("lh1", "flood lamp housing", join(rev([(0, .16), (.07, .16), (.10, .10), (.20, .02), (.20, 0), (.18, 0), (.18, .01), (.0, .03)], 16), cyl(.05, .10, 10, .15, .01), box(.03, .03, .22, (0, 0, .34), 0), box(.16, .10, .012, (0, 0, .45), 0)), "paint_grey"); K.reg("lh2", "flood lamp glass", cyl(.175, .02, 16, .004, .006), "lamp"); K.reg("lh3", "lamp guard", join(tube(.185, .195, .012, 16, -.05), box(.38, .006, .006, (0, 0, -.045), 0), box(.006, .38, .006, (0, 0, -.045), 0), *[move(box(.006, .006, .06, (0, 0, -.025), 0), polar(90*i+45, .19)) for i in range(4)]), "wire", "C"); K.reg("lc", "lamp cable loop", pipe([(0, 0, .22), (.12, 0, .30), (.20, .1, .12), (.32, .15, .30), (.34, .16, .44)], .012, .08, 6, 4), "red", "C")
    for k in range(1, NF+1):
        for i, (x, y) in enumerate(((23.75, -5.6), (28.6, -2.8), (23.3, 1.4), (29.65, 4.4), (22.2, -2.8), (30.6, -5.6))):
            if (k*5+i*3) % 7 == 0: continue
            M = T(x, y, Z[k]-(1.05 if x in (23.3, 29.65) else .75)); [K.put(q, M) for q in ("lh1", "lh2", "lh3")]; K.put("lc", M @ Rot("z", 77*i+31*k))
    K.reg("jb", "junction box", join(box(.32, .16, .42, (0, .08, 0), .012), box(.28, .02, .38, (0, .168, 0), .006), *[move(lowbolt(.010), T(x, .176, z) @ UP) for x in (-.12, .12) for z in (-.17, .17)], *[move(cyl(.022, .06, 8, 0, 0), T(x, .08, -.26)) for x in (-.08, .08)]), "paint_grey", "C"); K.reg("jbp", "data plate", box(.10, .003, .05, (0, .180, .08), 0), "plate", "D"); K.reg("jbc", "junction box cables", join(pipe([(-.08, .08, -.24), (-.08, .08, -.7), (.02, .02, -1.1), (.02, .02, -1.9)], .013, .1, 6, 4), pipe([(.08, .08, -.24), (.08, .10, -.6), (.2, .06, -.9), (.05, .02, -1.5), (.05, .02, -1.9)], .010, .1, 6, 4)), "cable", "D")
    g = np.random.default_rng(11)
    for k in range(0, NF):
        for M in (T(22.28, -5.45) @ Rot("z", -90), T(21.53, -5.25), T(21.53, 5.25) @ Rot("z", 180), T(31.72, 6.0) @ Rot("z", 90), T(32.47, -5.25)):
            if g.random() < .62: q = M @ T(g.uniform(-.2, .2), 0, Z[k]+g.uniform(2.3, 3.1)); K.put("jb", q); K.put("jbp", q); K.put("jbc", q)
    # equipment. Every item stands on the deck at (0, 0, 0)
    R = K.reg
    R("ca", "electrical cabinet", join(box(.8, .5, 1.75, (0, 0, .98), .015), box(.76, .46, .1, (0, 0, .05), 0), box(.37, .02, 1.62, (-.195, -.255, .98), .005), box(.37, .02, 1.62, (.195, -.255, .98), .005), *[box(.26, .012, .02, (sx, -.27, .35+.045*i), 0) for sx in (-.195, .195) for i in range(6)], box(.02, .03, .16, (-.03, -.275, 1.0), .004), box(.02, .03, .16, (.03, -.275, 1.0), .004), box(.86, .56, .03, (0, 0, 1.87), .006)), "paint_grey", "D"); R("cb", "cabinet conduits", join(*[bar((x, .1, 1.88), (x, .1, 5.0), .02) for x in (-.2, -.1, .1)], box(.4, .05, .04, (0, .1, 3.2), 0)), "galv", "D")
    pr = [(.42*math.sin(t), .18*(1-math.cos(t))) for t in np.linspace(.25, math.pi/2, 5)]; tk = rev([(0, 0)]+pr+[(r, 1.9-z) for r, z in pr[::-1]]+[(0, 1.9)], 24)
    R("ta", "tank on saddles", join(move(tk, T(-.95, 0, .85) @ Rot("y", 90)), *[move(tube(.42, .432, .05, 24), T(x, 0, .85) @ Rot("y", 90)) for x in (-.55, 0, .5)], move(cyl(.05, .2, 10, 0, 0), T(.3, 0, 1.25)), move(cyl(.10, .03, 12, 0, 0), T(.3, 0, 1.44)), move(cyl(.05, .25, 10, 0, 0), T(-.4, 0, 1.24))), "paint_white", "D"); R("tb", "tank saddle", join(cut(box(.10, .74, .60, (0, 0, .30), 0), move(cyl(.42, .3, 24, -.15, 0), T(0, 0, .85) @ Rot("y", 90))), box(.24, .84, .02, (0, 0, .01), 0)), "paint_tower", "D"); R("tc", "gauge", join(move(cyl(.055, .03, 14, 0, .004), T(0, 0, .16) @ Rot("x", 90)), cyl(.012, .11, 6, 0, 0)), "brass", "D"); R("td", "tank pipework", join(pipe([(-.4, 0, 1.46), (-.4, 0, 1.75), (-.4, .6, 1.75), (-.4, .6, .06)], .045, .12, 10, 4), pipe([(.3, 0, 1.46), (.3, 0, 1.62), (1.1, 0, 1.62), (1.1, 0, .05)], .03, .10, 10, 4)), "steel", "D")
    R("pa", "pump motor, finned", join(move(cyl(.17, .55, 20, 0, .02), T(-.1, 0, .42) @ Rot("y", 90)), *[move(tube(.168, .20, .008, 14), T(-.04+.06*i, 0, .42) @ Rot("y", 90)) for i in range(7)], move(cyl(.185, .1, 20, 0, .03), T(.44, 0, .42) @ Rot("y", 90)), box(.18, .14, .12, (.15, 0, .65), .01), box(.4, .3, .1, (.15, 0, .2), .01)), "paint_grey", "D"); R("pb", "pump casing", join(move(cyl(.23, .16, 24, 0, .03), T(-.42, 0, .42) @ Rot("y", 90)), move(cyl(.07, .2, 12, 0, .01), T(-.60, 0, .42) @ Rot("y", 90)), move(cyl(.12, .03, 14, 0, .004), T(-.62, 0, .42) @ Rot("y", 90)), move(cyl(.055, .3, 12, 0, 0), T(-.34, .12, .5)), move(cyl(.10, .03, 14, 0, .004), T(-.34, .12, .8)), box(.12, .3, .22, (-.34, 0, .24), .01)), "cast", "D"); R("pc", "pump base frame", join(box(1.4, .08, .14, (-.05, .24, .07), .008), box(1.4, .08, .14, (-.05, -.24, .07), .008), box(.08, .5, .12, (-.68, 0, .07), 0), box(.08, .5, .12, (.58, 0, .07), 0)), "paint_tower", "D"); R("pd", "pump pipework", join(pipe([(-.34, .12, .82), (-.34, .12, 1.5), (-.34, .6, 1.5), (-.34, .6, 5.0)], .05, .14, 10, 4), pipe([(-.64, 0, .42), (-.95, 0, .42), (-.95, 0, -.3)], .06, .14, 10, 4)), "insul", "D")
    bt = rev([(0, 0), (.10, 0), (.115, .02), (.115, 1.25), (.10, 1.36), (.05, 1.44), (.03, 1.46), (.03, 1.5), (.045, 1.5), (.045, 1.62), (0, 1.62)], 12); R("ba", "gas bottle", bt, "paint_white", "D"); R("bb", "bottle rack", join(*[box(.05, .05, 1.5, (x, y, .75), 0) for x in (-.72, .72) for y in (-.17, .17)], *[box(1.49, .04, .05, (0, y, z), 0) for y in (-.17, .17) for z in (.45, 1.1)], box(1.5, .4, .03, (0, 0, .0), 0)), "yellow", "D"); R("bh", "bottle header with hoses", join(bar((-.7, .1, 1.95), (.7, .1, 1.95), .02, 8), bar((.7, .1, 1.95), (.7, .1, .02), .02, 8), *[pipe([(-.58+.29*i, 0, 1.6), (-.58+.29*i, -.1, 1.75), (-.52+.29*i, .0, 1.88), (-.52+.29*i, .1, 1.95)], .010, .05, 6, 3) for i in range(5)]), "steel", "D")
    dr = rev([(0, 0), (.20, 0), (.26, .03), (.26, .10), (.30, .10), (.30, .15), (.27, .15), (.27, 1.25), (.30, 1.25), (.30, 1.30), (.26, 1.30), (.26, 1.36), (.19, 1.40), (0, 1.40)], 20)      # red drums on frosted pipework, as on the levels near the ship arm
    R("va", "valve actuator drum", join(move(dr, T(-.7, 0, 1.12) @ Rot("y", 90)), box(.34, .34, .3, (0, 0, .82), .03), *[move(lowbolt(.02), T(.60, .285*math.cos(t), 1.12+.285*math.sin(t)) @ Rot("y", 90)) for t in np.linspace(0, 6.283, 9)[:-1]]), "red"); R("vb1", "frosted valve body", join(move(cyl(.20, .8, 16, -.4, .04), T(0, 0, .45) @ Rot("x", 90)), move(ball(.27, 14), T(0, 0, .45)), *[move(cyl(.27, .05, 16, y, .006), T(0, 0, .45) @ Rot("x", 90)) for y in (-.42, .37)], cyl(.10, .3, 12, .55, .01)), "insul", "C"); R("vc", "valve pipe with elbow", pipe([(0, -.4, .45), (0, -.72, .45), (0, -.72, -.55)], .13, .24, 14, 6), "insul", "C"); R("vd", "valve stand", join(box(.5, .12, .22, (0, .25, .11), .008), box(.5, .12, .22, (0, -.25, .11), .008)), "paint_tower", "D"); R("ve", "actuator air lines", join(pipe([(-.5, 0, 1.40), (-.5, 0, 1.6), (.2, .1, 1.6), (.2, .45, 1.2), (.2, .45, .05)], .010, .08, 6, 4), pipe([(.5, 0, 1.40), (.5, 0, 1.52), (.35, .12, 1.52), (.35, .5, 1.0), (.35, .5, .05)], .010, .08, 6, 4)), "copper", "D")
    R("oa", "orange drum pair", join(*[move(rev([(0, 0), (.24, 0), (.26, .03), (.26, .25), (.275, .27), (.26, .29), (.26, .5), (.24, .53), (0, .53)], 20), T(x, .27, .55) @ Rot("x", 90)) for x in (-.33, .33)]), "yellow"); R("ob", "drum cradle", join(box(1.3, .06, .3, (0, .15, .15), 0), box(1.3, .06, .3, (0, -.15, .15), 0), box(.06, .5, .05, (-.6, 0, .03), 0), box(.06, .5, .05, (.6, 0, .03), 0)), "paint_tower", "D")
    R("xa", "transformer", join(box(.9, .55, 1.0, (0, 0, .62), .02), box(1., .65, .04, (0, 0, 1.14), .008), *[box(.03, .16, .8, (-.4+.08*i, y, .6), 0) for i in range(11) for y in (-.35, .35)], box(1.0, .6, .1, (0, 0, .06), .01), *[move(cyl(.035, .16, 8, 1.16, .008), T(x)) for x in (-.25, 0, .25)]), "paint_grey", "D"); R("xb", "transformer cables", join(*[pipe([(x, 0, 1.3), (x, 0, 1.6), (x*.4, .5, 1.9), (x*.4, .5, 5.0)], .018, .15, 6, 4) for x in (-.25, 0, .25)]), "cable", "D")
    R("ha", "hose reel", join(*[move(tube(.10, .36, .015, 24, y), T(0, 0, .6) @ Rot("x", 90)) for y in (-.17, .155)], move(cyl(.12, .34, 16, -.17, 0), T(0, 0, .6) @ Rot("x", 90)), box(.5, .05, .05, (0, .20, .03), 0), box(.5, .05, .05, (0, -.20, .03), 0), box(.05, .04, .62, (0, .2, .31), 0), box(.05, .04, .62, (0, -.2, .31), 0)), "red", "D"); R("hb1", "hose on its reel", move(join(*[move(torus(.27, .026, 14, 5), T(0, 0, -.13+.052*j)) for j in range(6)]), T(0, 0, .6) @ Rot("x", 90)), "rubber", "D")
    vs = rev([(0, .55), (.16, .56), (.32, .62), (.40, .75), (.40, 2.2), (.32, 2.34), (.16, 2.40), (0, 2.41)], 20); R("wa", "upright vessel", join(vs, *[tube(.40, .412, .05, 20, z) for z in (.9, 1.5, 2.1)], cyl(.05, .15, 10, 2.38, 0), cyl(.09, .025, 12, 2.52, 0)), "insul", "D"); R("wb", "vessel legs", join(*[move(box(.07, .07, .85, (0, 0, .43), 0), polar(90*i+45, .37)) for i in range(4)], tube(.36, .43, .06, 16, .75)), "galv", "D"); R("wc", "vessel pipework with valve", join(pipe([(0, 0, 2.5), (0, 0, 2.8), (.7, 0, 2.8), (.7, 0, .9), (.7, .5, .9), (.7, .5, .02)], .04, .1, 10, 4), move(ball(.075, 10), T(.7, 0, 1.6)), box(.02, .28, .03, (.7, .1, 1.7), 0), pipe([(0, 0, .58), (0, 0, .25), (0, -.6, .25), (0, -.6, -.3)], .035, .1, 10, 4)), "steel", "D")
    R("ma", "valve manifold pipes", join(*[bar((-.6+.3*i, 0, .1), (-.6+.3*i, 0, 1.75), .03, 8) for i in range(5)], bar((-.8, 0, 1.5), (.8, 0, 1.5), .05, 10), bar((-.8, 0, .4), (.8, 0, .4), .05, 10), *[move(ball(.065, 10), T(-.6+.3*i, 0, .95)) for i in range(5)], bar((.8, 0, 1.5), (.8, 0, 5.0), .035, 8)), "steel", "D"); R("mb", "manifold hand wheels", join(*[move(join(torus(.08, .010, 14, 5), box(.16, .012, .008, bevel=0), box(.012, .16, .008, bevel=0), cyl(.012, .12, 6, -.12, 0)), T(-.6+.3*i, -.17, .95) @ Rot("x", 90)) for i in range(5)]), "red", "D"); R("mc", "manifold frame", join(*[box(.06, .06, 1.8, (x, .1, .9), 0) for x in (-.75, .75)], *[box(1.56, .05, .06, (0, .08, z), 0) for z in (.6, 1.3, 1.78)]), "paint_tower", "D"); R("md", "gauge board", join(box(.7, .02, .3, (0, .05, 1.92), .004), *[move(cyl(.05, .03, 12, 0, .004), T(-.24+.16*i, .03, 1.95) @ Rot("x", 90)) for i in range(4)]), "paint_white", "D")
    R("ra1", "cable drum, timber", join(*[move(cyl(.45, .05, 20, y, .005), T(0, 0, .46) @ Rot("x", 90)) for y in (-.32, .27)], move(cyl(.2, .56, 14, -.28, 0), T(0, 0, .46) @ Rot("x", 90))), "concrete_clad", "D"); R("rc", "cable on the drum", move(join(*[move(torus(.30, .035, 14, 5), T(0, 0, -.23+.066*j)) for j in range(8)]), T(0, 0, .46) @ Rot("x", 90)), "cable", "D"); R("tx", "tool chest", join(box(.9, .45, .5, (0, 0, .30), .015), box(.92, .47, .07, (0, 0, .58), .012), *[box(.1, .03, .03, (x, -.24, .42), 0) for x in (-.28, .28)], *[box(.08, .4, .05, (x, 0, .025), 0) for x in (-.35, .35)]), "red", "D"); R("ex", "fire extinguisher on its post", join(rev([(0, .55), (.07, .55), (.08, .58), (.08, .98), (.05, 1.05), (.02, 1.07), (.02, 1.14), (0, 1.14)], 12), box(.05, .05, 1.5, (0, .10, .75), 0), box(.16, .02, .22, (0, .08, 1.4), 0)), "red", "D")
    R("ac", "air cooler", join(box(1.1, .5, .8, (0, 0, .75), .02), *[move(tube(.17, .20, .03, 20), T(x, -.24, .75) @ Rot("x", 90)) for x in (-.27, .27)], *[box(.36, .006, .008, (x, -.268, .60+.05*i), 0) for x in (-.27, .27) for i in range(7)], *[box(.05, .05, .36, (x, y, .18), 0) for x in (-.5, .5) for y in (-.2, .2)], *[box(1.0, .012, .01, (0, .255, .42+.06*i), 0) for i in range(12)]), "paint_white", "D")
    sets = dict(cab=[("ca", T(-.42)), ("ca", T(.42)), ("cb", T(-.42))], tank=[("ta", T()), ("tb", T(-.6)), ("tb", T(.6)), ("tc", T(-.1, 0, 1.27)), ("td", T())], pump=[("pa", T()), ("pb", T()), ("pc", T()), ("pd", T())], bottles=[("ba", T(-.58+.29*i, 0, .02)) for i in range(5)]+[("bb", T()), ("bh", T())], valve=[("va", T()), ("vb1", T()), ("vc", T()), ("vd", T()), ("ve", T())], drums=[("oa", T()), ("ob", T())], trafo=[("xa", T()), ("xb", T())], reel=[("ha", T()), ("hb1", T())], vessel=[("wa", T()), ("wb", T()), ("wc", T())], mani=[("ma", T()), ("mb", T()), ("mc", T()), ("md", T())], drum=[("ra1", T()), ("rc", T())], chest=[("tx", T()), ("ex", T(.7, .1))], cool=[("ac", T()), ("jbp", T(0, -.43, 1.0))], cab1=[("ca", T()), ("cb", T()), ("ex", T(-.65))])
    slots = [(22.65, -1.5, 90), (22.7, 1.2, 90), (22.75, 3.4, 90), (24.9, -1.85, 0), (26.6, -1.85, 0), (28.5, -1.85, 0), (24.6, 4.7, 0), (26.6, 4.7, 0), (28.7, 4.7, 0), (25.2, 2.9, 0), (28.0, 2.9, 0), (22.75, -3.7, 90)]; names = list(sets)
    for k in range(1, NF):
        order = g.permutation(len(slots)); take = 6 if k in OPEN else 11
        for s in order[:take]:
            x, y, r = slots[s]
            if k in OPEN and (y > 0 and x > 23.5): continue
            n = names[int(g.integers(len(names)))]
            if y == -1.85 and k in (9, 11, 14, 15): n = "drums" if x == 26.6 and k in (11, 15) else "valve"
            t = g.random() < .3; K.asm(T(x, y, Z[k]) @ Rot("z", r+(180 if r and (t or n == "valve") else 0)), sets[n])       # a valve's elbow goes down on the side away from the floor beam

def seen(K):                                       # small things the photographs show: a loose rope down the -y face, frosted pots hung under decks, cameras, wind sheets on the rails, flood lamps
    K.reg("lr", "loose rope down the face, 3 m length", rope_mesh(.018, 3.0, .5, 5), "wire"); K.reg("lrb", "rope davit", join(box(.10, .75, .10, (0, -.28, 0), .01), box(.10, .10, .5, (0, .05, -.2), .01), move(tube(.05, .13, .06, 16, -.03), T(0, -.62, 0) @ Rot("y", 90))), "yellow", "C"); x = 30.9; y = -6.94; zt = Z[23]-.45; n = 38; dz = (zt-(Z[4]+1))/n; [K.put("lr", T(x, y, Z[4]+1+dz*i) @ S(1, 1, dz/3.)) for i in range(n)]; K.put("lrb", T(x, y+.49, zt+.12)); K.reg("lrw", "rope end weight", rev([(0, 0), (.09, .02), (.10, .10), (.10, .34), (.05, .42), (0, .43)], 14), "yellow", "D"); K.put("lrw", T(x, y, Z[4]+.6))
    pot = rev([(0, 0), (.14, .03), (.26, .14), (.30, .30), (.30, .72), (.27, .80), (.10, .84), (.10, 1.0), (0, 1.0)], 18); K.reg("pot", "frosted pot hung under the deck", join(pot, *[tube(.30, .315, .05, 18, z) for z in (.34, .62)]), "insul"); K.reg("poh", "pot hanger", join(*[box(.05, .02, .70, (a, 0, .33), 0) for a in (-.32, .32)], box(.72, .06, .05, (0, 0, .66), 0), box(.05, 1.46, .06, (0, 0, .71), 0)), "galv", "D"); K.reg("pop", "pot pipe", pipe([(0, 0, 0), (0, 0, -.35), (.9, 0, -.35), (.9, 0, 1.6)], .05, .13, 10, 4), "insul", "C")
    for k in (6, 8, 10, 12, 14, 15, 19):
        for x in (24.6, 25.5) if k % 2 else (26.0,): M = T(x, -2.1, Z[k]-2.05); K.put("pot", M); K.put("poh", M @ T(0, 0, 1.02)); K.put("pop", M)
    K.reg("camm", "camera mast", join(cyl(.03, 1.5, 10, 0, 0), box(.16, .16, .015, (0, 0, .008), 0), box(.5, .04, .04, (0, 0, 1.45), 0)), "paint_white", "C"); K.reg("cam", "camera in its housing", join(box(.30, .11, .12, bevel=.012), box(.34, .13, .012, (.02, 0, .068), 0), move(cyl(.04, .04, 12, .15, .004), Rot("y", 90)), box(.03, .03, .12, (0, 0, -.11), 0)), "paint_white", "C"); K.reg("caml", "camera glass", move(cyl(.032, .006, 12, .19, 0), Rot("y", 90)), "glass", "C")
    for k in (3, 7, 10, 13, 18, 21):
        M = T(21.42, -4.4 if k % 2 else 4.2, Z[k]); K.put("camm", M)
        for t, a in ((-.2, 200), (.2, 160)): q = M @ Rot("z", 90) @ T(t, 0, 1.64) @ Rot("z", a-90) @ Rot("y", 14); K.put("cam", q); K.put("caml", q)
    v = lambda a, b: (np.array([-1.35+2.7*a, .02*math.sin(17*a+3*b)+.03*math.sin(b*3.1), .10+.92*b+.02*math.sin(9*a)*b]), np.array([0, 1., 0])); K.reg("wsh", "wind sheet tied to the rail", sheet(v, 14, 5, .006), "paint_white"); K.reg("wst", "wind sheet tie", tube(.026, .034, .02, 8, -.01), "plastic", "D")
    for k, x in ((3, 24.2), (9, 29.6), (11, 24.6), (14, 27.2), (19, 25.0)): K.put("wsh", T(x, -5.74, Z[k])); [K.put("wst", T(x+t, -5.68, Z[k]+1.07) @ Rot("y", 90)) for t in (-1.2, -.4, .4, 1.2)]
    K.reg("fl1", "strip flood lamp housing", join(box(.55, .12, .34, bevel=.02), *[box(.02, .05, .30, (-.24+.08*i, .08, 0), 0) for i in range(7)], box(.62, .03, .03, (0, .05, .22), 0), box(.05, .20, .05, (0, .14, .22), 0)), "paint_grey", "C"); K.reg("fl2", "strip flood lamp glass", box(.48, .01, .27, (0, -.064, 0), 0), "lamp", "C")
    for k in (14, 16, 18, 20, 21, 22):               # bright lamps on the girders of the upper levels, as in the dusk picture
        for f in ("-y", "+y", "-x"):
            for u in (-2.75, 2.75): M = face(f, Z[k]-.62) @ T(u, W+.22, 0) @ Rot("z", 180) @ Rot("x", -18); K.put("fl1", M); K.put("fl2", M)

# ---------------------------------------------------------------- armour, winch house
def shell(K):
    ds = cyl(.024, .018, 6, 0, 0); ap = [(x, z) for x in (-.70, -.23, .23, .70) for z in (.10, 2.84)]+[(x, z) for x in (-.70, .70) for z in (.78, 1.47, 2.16)]
    K.reg("cp", "armour plate, 1.55 by 3 m", box(1.535, .025, 2.95, (0, 0, 1.475), .004), "concrete_clad"); K.reg("cpg", "armour plate, newer", box(1.535, .025, 2.95, (0, 0, 1.475), .004), "paint_grey", "C"); K.reg("cpb", "armour plate bolts, 14", join(*[move(ds, T(x, .0125, z) @ UP) for x, z in ap]), "galv", "C"); K.reg("gt", "armour girt", channel(.14, .06, .008, 1), "galv", "D"); K.reg("mul", "armour mullion", box(.10, .02, 2.95, (0, 0, 1.475), 0), "galv", "D"); K.reg("cpt", "armour stiffening rib", box(1.40, .05, .012, (0, -.035, 0), 0), "galv", "D")
    g = np.random.default_rng(8); plan = {"-y": [9, 10, 12, 12, 11, 14], "+y": [17, 17, 17, 12, 13, 13], "-x": [15, 15, 14, 12, 15, 15, 13], "+x": [13, 15, 15, 14, 11, 12, 12]}      # courses of 3 m in each column of plates, uneven as in the dusk picture (its +y side is the one seen: 24 m and 36 m)
    for f, col in plan.items():
        half = FACES[f][1]-HC+.10; n = len(col); w = 2*half/n; sx = w/1.55
        for i, c in enumerate(col):
            cx = -half+w*(i+.5)
            for h in range(c):
                if f == "-y" and (i, h) in ((1, 6), (4, 8), (2, 10)): continue
                F = face(f, G+.35+3*h) @ T(cx, HC+.035, 0) @ S(sx, 1, 1); K.put("cpg" if g.random() < .22 else "cp", F); K.put("cpb", F); K.put("mul", F @ T(-.775, -.025)); [K.put("cpt", F @ T(0, 0, z)) for z in (.75, 2.2)]
        for h in range(max(col)):
            on_ = [i for i, c in enumerate(col) if c > h]; a, b = min(on_), max(on_)+1
            for z in (.10, 1.5): F = face(f, G+.35+3*h+z) @ T(0, HC-.045, 0); K.put("gt", span((F @ [-half+w*a, 0, 0, 1])[:3], (F @ [-half+w*b, 0, 0, 1])[:3]))
    x0, hx, hy, hz = 29.78, 1.5, 1.62, G+.27; K.reg("wh", "winch house wall panel", corrugated(1.0, 4.0, 5, .03), "paint_white", "D"); K.reg("whl", "winch house louvre", join(box(.9, .06, .04, (0, 0, .02), 0), box(.9, .06, .04, (0, 0, 1.18), 0), box(.04, .06, 1.2, (-.43, 0, .6), 0), box(.04, .06, 1.2, (.43, 0, .6), 0), *[move(box(.84, .10, .008, bevel=0), T(0, 0, .10+.09*i) @ Rot("x", -40)) for i in range(12)]), "galv", "D"); K.reg("whr", "winch house roof", box(2*hx+.3, 2*hy+.3, .10, (0, 0, .05), .02), "paint_grey", "D"); K.reg("whp", "winch house post", tube_sq(.12, .008, 4.), "paint_tower", "D"); K.reg("whb", "winch house foundation", box(2*hx+.4, 2*hy+.4, .3, (0, 0, .12), .03), "concrete", "D")
    K.put("whb", T(x0, 0, G)); K.put("whr", T(x0, 0, hz+4.0)); [K.put("whp", T(x0+a*hx, b*hy, hz)) for a in (-1, 1) for b in (-1, 1)]
    for s in (-1, 1):
        for i in range(3): K.put("wh", T(x0+s*(hx+.06), 1.08*(i-1), hz) @ Rot("z", -90*s) @ S(1.08, 1, 1), T(x0+1.0*(i-1), s*(hy+.06), hz) @ Rot("z", 0 if s > 0 else 180)); K.put("whl", T(x0+s*(hx+.13), 1.08*(i-1), hz+2.4) @ Rot("z", -90*s)) if i != 1 else K.put("whl", T(x0, s*(hy+.13), hz+2.4) @ Rot("z", 0 if s > 0 else 180))
    # winches stand on the roof of their house, ropes leave upward
    K.reg("wd", "winch drum", rev([(0, 0), (.62, 0), (.62, .05), (.42, .05), (.42, 1.15), (.62, 1.15), (.62, 1.2), (0, 1.2)], 28), "cast", "C"); K.reg("wr", "rope wound on the drum", join(*[move(torus(.445, .03, 24, 6), T(0, 0, .0605*i)) for i in range(3)]), "wire", "C"); K.reg("wm", "winch motor and gear case", join(box(.6, .3, .8, (0, 0, .4), .04), move(cyl(.20, .5, 18, .1, .03), T(0, 0, .45) @ Rot("x", -90)), *[move(tube(.20, .23, .01, 18), T(0, .2+.04*i, .45) @ Rot("x", -90)) for i in range(8)]), "paint_grey", "D"); K.reg("wf", "winch bed frame", join(box(1.1, .1, .16, (0, -.68, .08), .01), box(1.1, .1, .16, (0, .68, .08), .01), box(.12, .1, .75, (0, -.68, .5), 0), box(.12, .1, .75, (0, .68, .5), 0)), "paint_tower", "D")
    for y in (-.72, .72):
        M = T(30.865, y, hz+4.1); K.put("wd", M @ T(0, .6, .78) @ Rot("x", 90)); [K.put("wr", M @ T(0, .51-.182*i, .78) @ Rot("x", 90)) for i in range(6)]; K.put("wf", M); K.put("wm", M @ T(0, 1.0 if y > 0 else -1.0, 0) @ Rot("z", 0 if y > 0 else 180))
    return hz

# ---------------------------------------------------------------- hoist and top house
def crown(K, hz):
    ys = (-1.5, -.5, .5, 1.5); yb = (-1.05, -.35, .35, 1.05); zc = 125.05; r = .60; xf, xr = 20.10+r, 30.42-r
    K.reg("rope", "hoist rope, 3 m length", rope_mesh(.030, 3.0), "wire"); K.reg("ropeh", "hoist rope, level run", rope_mesh(.030, 1.0), "wire", "C"); K.reg("rs1", "rope end socket", join(rev([(0, 0), (.05, 0), (.075, .05), (.075, .16), (.04, .42), (0, .42)], 14), box(.03, .12, .12, (0, 0, -.03), .005)), "forged", "D")
    sv = rev([(.09, -.09), (.20, -.09), (.20, -.035), (.46, -.035), (.52, -.09), (.66, -.09), (.66, -.065), (r-.03, 0), (.66, .065), (.66, .09), (.52, .09), (.46, .035), (.20, .035), (.20, .09), (.09, .09)], 28); sv = cut(sv, *[move(cyl(.075, .2, 8, -.1, 0), polar(60*i, .33)) for i in range(6)]); K.reg("sv", "sheave", sv, "cast", "C"); K.reg("svp", "sheave side plate with bearing", join(prism([(-.45, 1.35), (.45, 1.35), (.30, -.25), (.12, -.38), (-.12, -.38), (-.30, -.25)], .03), cyl(.16, .10, 16, 0, .01), *[move(lowbolt(.022), polar(60*i, .12, .10)) for i in range(6)]), "paint_tower", "D"); K.reg("svx", "sheave shaft", cyl(.085, .5, 14, -.25, .01), "machined", "D")
    for n_, (y, b) in enumerate(zip(ys, yb)):
        z_ = 115.0; dz = (zc-z_)/4; [K.put("rope", T(20.10, y, z_+dz*i) @ S(1, 1, dz/3)) for i in range(4)]; K.put("rs1", T(20.10, y, z_))
        z_ = hz+4.1+.78; dz = (zc-z_)/45; [K.put("rope", T(30.42, b, z_+dz*i) @ S(1, 1, dz/3)) for i in range(45)]
        p, q = np.array([xf, y, zc+r]), np.array([xr, b, zc+r]); [K.put("ropeh", span(p+(q-p)*i/9, p+(q-p)*(i+1)/9)) for i in range(9)]
        K.reg(f"wrap{n_}", "rope over the sheaves", join(pipe([(xf-r*math.cos(t), y, zc+r*math.sin(t)) for t in np.linspace(0, math.pi/2, 10)], .030, .05, 8, 2), pipe([(xr+r*math.sin(t), b, zc+r*math.cos(t)) for t in np.linspace(0, math.pi/2, 10)], .030, .05, 8, 2)), "wire", "C"); K.put(f"wrap{n_}", np.eye(4))
        for x, yy in ((xf, y), (xr, b)): K.put("sv", T(x, yy, zc) @ Rot("x", 90)); K.put("svx", T(x, yy, zc) @ Rot("x", 90)); [K.put("svp", T(x, yy+s*.12, zc) @ Rot("x", 90) @ (np.eye(4) if s < 0 else np.diag([1., 1, -1, 1]))) for s in (-1, 1)]
    K.reg("cb1", "crown beam", beam_i(.7, .36, .025, .04, 1), "paint_tower", "C"); K.reg("cb2", "crown cross beam", beam_i(.45, .25, .016, .025, 1), "paint_tower", "C"); K.reg("cs", "crown beam stiffener", box(.02, .165, .61, bevel=0), "paint_tower", "D")
    zh, zr, xa, xb, yh, xk, zk = 123.45, 131.25, 16.9, 33.4, 6.95, 20.70, 126.9; zt = zc+1.35+.45+.35
    for y in (-6.0, -2.0, -1.0, 0., 1.0, 2.0, 6.0): K.put("cb1", span((xa+.1, y, zt), (xb-.1, y, zt))); [K.put("cs", T(x, y+s*.095, zt)) for x in np.arange(17.8, 33.2, 1.3) for s in (-1, 1)]
    for x in (xf, xr): K.put("cb2", span((x, -6.6, zc+1.575), (x, 6.6, zc+1.575)))
    for x in (17.2, 23.5, 26.5, 33.1): K.put("cb2", span((x, -6.8, zt+.575), (x, 6.8, zt+.575)))
    hp = corrugated(1.0, 3.9, 5, .05); K.reg("hp", "top house wall panel", hp, "paint_white"); K.reg("hpf", "top house frame post", tube_sq(.16, .01, 1), "paint_tower", "D"); K.reg("hw", "top house light opening", join(box(.72, .03, .05, (0, 0, .25), 0), box(.72, .03, .05, (0, 0, -.25), 0), box(.05, .03, .5, (-.34, 0, 0), 0), box(.05, .03, .5, (.34, 0, 0), 0), *[move(box(.64, .05, .006, bevel=0), T(0, .02, -.16+.08*i) @ Rot("x", -35)) for i in range(5)]), "galv", "C"); K.reg("hwl", "top house strip light", box(.60, .016, .40, (0, .0, 0), .004), "lamp", "C"); K.reg("hgt", "top house girt trim", box(.10, .05, 1, (0, 0, .5), 0), "paint_grey", "C")
    def wall(M, w, lo, hi, lit):                   # panels one above the other between two heights
        h = hi-lo; n = max(1, round(h/3.9)); [K.put("hp", M @ T(0, 0, lo+h*i/n) @ S(w, 1, h/n/3.9)) for i in range(n)]
        if lit: [K.put(q, M @ T(0, .062, z)) for z in (lo+.55, hi-.5) for q in ("hw", "hwl")]
    for s in (-1, 1):
        R_ = Rot("z", 0 if s > 0 else 180); w = (xb-xk)/12
        for i in range(12): wall(T(xk+w*(i+.5), s*yh) @ R_, w, zh, zr, i % 2)
        w = (xk-xa)/4
        for i in range(4):
            x = xa+w*(i+.5); za = lambda t: zk+(zh-zk)*(t-xa)/(xk-xa); hi_, lo_ = za(x-w/2), za(x+w/2); wall(T(x, s*yh) @ R_, w, hi_, zr, i % 2 == 0); key = f"hpc{i}{s}"
            c0 = cut(move(corrugated(w, hi_-lo_, 5, .05), T(x, s*yh, lo_) @ R_), prism([(0, 0), (-9, 0), (-9, -9*(zh-zk)/(xk-xa)), (0, 0)][:3] if 0 else [(x-w/2-.1, za(x-w/2-.1)), (x+w/2+.1, za(x+w/2+.1)), (x+w/2+.1, zh-3), (x-w/2-.1, zh-3)], 20, -10) if 0 else move(prism([(x-w/2-.1, za(x-w/2-.1)), (x+w/2+.1, za(x+w/2+.1)), (x+w/2+.1, zh-3), (x-w/2-.1, zh-3)], 20, -10), Rot("x", 90))); K.reg(key, "top house wall panel, cut to the slope", c0, "paint_white"); K.put(key, np.eye(4))
        for x in np.linspace(xk+.12, xb-.12, 5): K.put("hpf", T(x, s*(yh-.10), zh) @ S(1, 1, zr-zh))
        for z in (zh+.05, zh+3.9, zr-.05): K.put("hgt", span((xk if z < zk else xa, s*(yh+.065), z), (xb, s*(yh+.065), z)))
        K.put("hgt", span((xa, s*(yh+.065), zk), (xk, s*(yh+.065), zh)))
    w = 2*yh/13
    for i in range(13): y = -yh+w*(i+.5); wall(T(xa, y) @ Rot("z", 90), w, zk, zr, i % 2); wall(T(xb, y) @ Rot("z", -90), w, zh, zr, i % 2)
    for x, l in ((xa-.065, zk), (xb+.065, zh)): [K.put("hgt", span((x, -yh, z), (x, yh, z))) for z in (l+.05, zr-.05)]
    K.reg("so", "top house sloping soffit panel", box(1.05, .03, 1, (0, 0, .5), 0), "paint_white", "C"); nv = (zh-zk, 0, -(xk-xa)); K.reg("sor", "soffit rib", box(.08, .12, 1, (0, 0, .5), 0), "paint_tower", "D")
    for i in range(13):
        y = -yh+w*(i+.5)
        if abs(y) > 2.2: K.put("so", span((xa, y, zk), (xk, y, zh), nv))
        K.put("sor", span((xa, y-w/2, zk+.08), (xk, y-w/2, zh+.08), nv))
    K.reg("roof", "roof panel with seams", join(box(1.48, 14.0, .05, bevel=.004), *[box(.05, 14.0, .05, (x, 0, .04), 0) for x in (-.7, 0, .7)]), "paint_grey", "D"); [K.put("roof", T(xa+.75+1.5*i, 0, zr+.03)) for i in range(11)]; z = zr+.08
    for a, b in (((xa+.1, -6.9), (xb-.1, -6.9)), ((xa+.1, 6.9), (xb-.1, 6.9)), ((xa+.1, -6.9), (xa+.1, 6.9)), ((xb-.1, -6.9), (xb-.1, 6.9))): rails(K, (*a, z), (*b, z), 1.5)
    K.reg("lm", "lightning mast", rev([(0, 0), (.16, 0), (.16, .02), (.09, .03), (.09, 3), (.06, 3.05), (.06, 6), (.025, 6.05), (.012, 9), (0, 9.05)], 12), "galv", "C"); K.reg("lmg", "mast guy wire", cyl(.008, 1, 5, 0, 0), "wire", "D"); K.reg("wv", "wind sensor", join(cyl(.02, .5, 8, 0, 0), bar((-.3, 0, .5), (.3, 0, .5), .015), *[move(cyl(.05, .08, 10, 0, .01), T(-.3+.11*math.cos(t), .11*math.sin(t), .53)) for t in (0, 2.09, 4.19)], cyl(.13, .012, 10, .52, 0) if 0 else box(.3, .008, .12, (.35, 0, .55), 0), move(cyl(.03, .12, 8, .45, 0), T(-.3))), "paint_white", "D"); K.reg("obs", "red warning lamp", join(cyl(.10, .06, 14, 0, .01), cyl(.085, .22, 14, .06, .03)), "red", "C"); K.reg("obm", "lamp and sensor pole", join(cyl(.035, 2.2, 10, 0, .003), cyl(.12, .015, 10, 0, 0)), "galv", "D"); K.reg("rt", "roof cooling unit", join(box(1.4, 1.1, 1.0, (0, 0, .6), .03), tube(.30, .38, .10, 20, 1.08), *[box(1.2, .02, .03, (0, -.56, .25+.1*i), 0) for i in range(8)], *[box(.1, 1., .1, (x, 0, .05), 0) for x in (-.5, .5)], *[move(box(.6, .02, .01, bevel=0), T(0, 0, 1.17) @ Rot("z", 30*i)) for i in range(6)]), "paint_grey", "D"); K.reg("rh", "roof hatch", join(box(1., 1., .35, (0, 0, .17), .02), box(1.08, 1.08, .06, (0, 0, .38), .01), box(.2, .04, .04, (0, -.5, .44), 0)), "galv", "D")
    for x, y in ((17.6, 6.4), (32.8, -6.4)):
        K.put("lm", T(x, y, z)); [K.put("lmg", span((x, y, z+5.9), (x+a, y+b, z), (0, 1, .1))) for a, b in ((2.6 if x < 27 else -2.6, 0), (0, -2.6 if y > 0 else 2.6))]
    for x, y in ((17.4, -6.5), (33.0, 6.5), (26, -6.6)): K.put("obm", T(x, y, z)); K.put("obs" if x < 30 else "wv", T(x, y, z+2.2))
    K.put("rt", T(24, 2.5, z), T(26.4, 2.5, z), T(30.5, -3, z) @ Rot("z", 90)); K.put("rh", T(20, -3, z)); K.reg("cc", "column cap plate", box(1.7, 1.7, .06, bevel=.01), "paint_white", "C"); [K.put("cc", T(CX+sx*HX, sy*HY, 129.63)) for sx in (-1, 1) for sy in (-1, 1)]

def build(m):
    K = Kinds(); frame(K); decks(K); walkways(K); stairs(K); pipes(K); fittings(K); seen(K); crown(K, shell(K)); K.flush(m)
