"""Everything inside the tanks that a cutaway shows: domes, the booster's transfer tube, landing tanks, the ship's downcomer, header lines and header balls, baffles, braces, probes and runs.
Sizes come from the layout. The tube's hoops, dot welds and bellows follow the public Booster 18 photograph; nearly all else inside a tank is our guess (grade D).
Sectors are 20 degrees with centres at 0, 20, 40 ... so that a slice from 88 to 212 leaves clean edges at 90 and 210. Parts that stay whole in a slice carry spare points on their +x side."""
import functools
from ..kit import *
RI, DB = 4.48, 2.36                              # hull inside, dome depth
def rw(z): return 4.440 if z < 110.5 else L.nose_r(z+.12)-.07                    # what a wall bracket lands on: the crowns of the hull's ribs
SEC = [20*k for k in range(18)]
def keep(m):                                     # whole parts on the axis: spare points at +x put the part's middle at angle 0
    V, F = m; i = int(np.argmax(V[:, 0])); return np.vstack([V, np.repeat(V[i:i+1], max(4, len(V)//12), 0)]), F
def arc(profile, n=6, a=20): return rev(profile, n, -a/2, a/2)
@functools.lru_cache(None)
def hb(d): p = [(d*.95*math.cos(math.pi/3*k), d*.95*math.sin(math.pi/3*k)) for k in range(6)]; q = [(x*.8, y*.8, .72*d) for x, y in p]; return join(prism(circle(1.3*d, 8), .14*d), hull([(x, y, .1*d) for x, y in p]+q), prism(circle(.5*d, 5), .3*d, .68*d))
@functools.lru_cache(None)
def lb(d): return hull([(d*.95*q*math.cos(math.pi/3*k), d*.95*q*math.sin(math.pi/3*k), z) for q, z in ((1, -.02*d), (.82, .7*d)) for k in range(6)])   # plain bolt head for the many small ones
def boltring(n, r, d, a0=0): return join(*[move(lb(1.2*d), polar(a0+360*k/n, r)) for k in range(n)])
def oval(w, h, n=6): return [(w/2*math.cos(2*math.pi*k/n), h/2*math.sin(2*math.pi*k/n)) for k in range(n)]
def dot(r=.011, h=.004): return hull([(r*math.cos(math.pi*.4*k), r*math.sin(math.pi*.4*k), -.001) for k in range(5)]+[(0, 0, h)])
def lip(r, w=.012, t=.008, n=20): return rev([(r, -t), (r+w, -t), (r+w, t), (r, t)], n)
def rr(w, h, r=.02, n=4): return [(sx*(w/2-r)+r*math.cos(rad(a+90*i/n)), sy*(h/2-r)+r*math.sin(rad(a+90*i/n))) for sx, sy, a in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for i in range(n+1)]
# ---------------------------------------------------------------- struts with fork ends
@functools.lru_cache(None)
def fork(r): # pin at the origin, member goes off along +z
    e = [(1.15*r*math.cos(t), 1.15*r*math.sin(t)) for t in np.linspace(math.pi, 2*math.pi, 5)]+[(1.15*r, 2.6*r), (-1.15*r, 2.6*r)]
    ear = move(prism(e, .42*r, centre=True), Rot("x", 90)); return join(move(ear, T(0, .55*r, 0)), move(ear, T(0, -.55*r, 0)), rev([(0, 2.3*r), (1.1*r, 2.3*r), (1.2*r, 2.7*r), (.8*r, 3.4*r), (.8*r, 3.8*r), (1.12*r, 4.2*r), (1.12*r, 4.8*r), (0, 4.8*r)], 9))
@functools.lru_cache(None)
def pin(r): return move(join(cyl(.42*r, 2.3*r, 7, -1.15*r, 0), move(lb(.62*r), T(0, 0, .95*r)), move(lb(.62*r), T(0, 0, -.95*r) @ Rot("x", 180))), Rot("x", 90))
@functools.lru_cache(None)
def pad(r): # wall pad: face at x = 0 outward, ears reach inward to a pin at x = -2.4 r
    e = [(0, -1.6*r), (0, 1.6*r), (-2.4*r, 1.1*r)]+[(-2.4*r+1.1*r*math.cos(t), 1.1*r*math.sin(t)) for t in np.linspace(math.pi/2, 1.5*math.pi, 5)[1:-1]]+[(-2.4*r, -1.1*r)]
    ear = move(prism(e, .5*r, centre=True), Rot("x", 90)); pl = move(prism(rr(4.6*r, 7*r, .8*r, 2), .3*r), Rot("y", -90)); return join(pl, ear, *[move(lb(.55*r), T(-.3*r, y*1.7*r, z*2.6*r) @ Rot("y", -90)) for y in (-1, 1) for z in (-1, 0, 1)])
class Struts:                                    # collects members and places each distinct length once
    def __init__(s, m, name, r, mat="steel", band=True): s.m, s.name, s.r, s.mat, s.band, s.L = m, name, r, mat, band, {}; s.f = []; s.p = []
    def add(s, p, q, wall=None): # wall = (deg) if q ends on a wall pad
        d = float(np.linalg.norm(np.subtract(q, p))); s.L.setdefault(round(d, 3), []).append(aim(p, q)); s.f += [aim(p, q), aim(q, p)]
    def done(s):
        r = s.r
        for d, at in s.L.items():
            a, b = 4.5*r, d-4.5*r; s.m.add(s.name+" barrel", rev([(0, a), (.8*r, a), (r, a+.6*r), (r, b-.6*r), (.8*r, b), (0, b)], 14), s.mat, at, "D")
            if s.band: s.m.add(s.name+" end weld", torus(r, .12*r, 11, 4), "weld", [M @ T(0, 0, z) for M in at for z in (a+.7*r, b-.7*r)], "D")
        s.m.add(s.name+" fork end", fork(r), "forged", s.f, "D"); s.m.add(s.name+" pin with nuts", pin(r), "machined", s.f, "D")
        if s.p: s.m.add(s.name+" wall pad", pad(r), "steel", s.p, "D")
    def wall(s, deg, r, z): s.p.append(polar(deg, r, z)); a = rad(deg); q = r-2.4*s.r; return (q*math.cos(a), q*math.sin(a), z)
def pt(deg, r, z): a = rad(deg); return (r*math.cos(a), r*math.sin(a), z)
# ---------------------------------------------------------------- domes (built bulging up, joint plane at z = 0)
def dp(t, ph, d=0., a=RI, b=DB):
    ct, st, cp, sp = math.cos(t), math.sin(t), math.cos(ph), math.sin(ph); n = np.array([ct*cp/a, ct*sp/a, st/b]); n /= np.linalg.norm(n); return np.array([a*ct*cp, a*ct*sp, b*st])+n*d, n
def dframe(t, deg, d=0.): p, n = dp(t, rad(deg), d); x = np.array([-math.sin(t)*math.cos(rad(deg)), -math.sin(t)*math.sin(rad(deg)), .5*math.cos(t)]); x -= n*(x@n); x /= np.linalg.norm(x); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(n, x), n, p; return M
def gore(t0, t1, nt, na=7, th=.010, d=0., a=RI, b=DB, half=10., amp=.0025): return sheet(lambda u, v: dp(t0+(t1-t0)*u, rad(half)*(2*v-1), d+amp*math.sin(math.pi*u)*math.cos(math.pi*(v-.5)), a, b), nt, na, th)
def zigzag(t0, t1, pitch=.11, amp=.03, w=.018, h=.022, a=RI, b=DB):   # stitched seam up a dome at angle 10
    P = [dp(t, rad(10), -.005, a, b)[0] for t in np.linspace(t0, t1, 200)]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(6, int(s[-1]/pitch*2)); Q = []; lat = np.array([-math.sin(rad(10)), math.cos(rad(10)), 0])
    for k in range(n+1): t = np.interp(s[-1]*k/n, s, np.linspace(t0, t1, 200)); Q.append(dp(t, rad(10), -.005, a, b)[0]+lat*amp*(1 if k % 2 else -1))
    return sweep(oval(w, h), Q)
def hoopbead(t, w=.03, h=.024, a=RI, b=DB): p, _ = dp(t, 0, -.005, a, b); return arc([(p[0]+x, p[2]+y) for x, y in oval(w, h, 6)])
class Dome:
    def __init__(s, m, who, z, up, mode, manways=(), t_in=None):
        D = T(0, 0, z) @ (np.eye(4) if up else Rot("x", 180)); s.D = D; at = [D @ Rot("z", a) for a in SEC]; sg = 1 if up else -1
        T1, T2, T3 = rad(27), rad(52), rad(76)
        if mode == "tube": T3 = math.acos(1.56/RI)
        if mode == "flat": T3 = T2 = math.asin(1.84/DB)
        g = "D" if mode == "flat" else "C"
        m.add(who+" dome knuckle gore", gore(rad(1.2), T1, 9), "steel", at, g); m.add(who+" dome crown gore", gore(T1, T2, 7), "steel", [M @ Rot("z", 0) for M in at], g)
        m.add(who+" dome stitched seam, knuckle", zigzag(rad(3), T1-.01), "weld", at, g); m.add(who+" dome stitched seam, crown", zigzag(T1+.01, T2-.01), "weld", at, g)
        if T3 > T2: m.add(who+" dome inner gore", gore(T2, T3, 7), "steel", at, g); m.add(who+" dome stitched seam, inner", zigzag(T2+.01, T3-.02), "weld", at, g)
        m.add(who+" dome row weld", join(hoopbead(T1), hoopbead(T2)), "weld", at, g); m.add(who+" dome rim weld", hoopbead(T3), "weld", at, g)
        # joint ring: a Y-shaped machined ring that carries the dome's edge on the hull
        m.add(who+" dome joint ring", arc([(4.40, -.10), (4.412, -.115), (4.478, -.115), (4.478, .055), (4.462, .055), (4.462, .02), (4.450, .03), (4.440, .09), (4.428, .088), (4.43, 0), (4.40, -.02)]), "machined", at, "D")
        m.add(who+" dome joint ring bolt", hb(.016), "machined", [D @ polar(a+b, 4.40, -.06) @ Rot("y", -90) for a in SEC for b in (-7.5, -2.5, 2.5, 7.5)], "D")
        # flower-shaped doubler on the inner side, one petal a sector, with rows of dashes
        t0 = T3-.02 if mode != "flat" else T2-.01; t1 = lambda v: t0-(.13+.16*math.sin(math.pi*v)**.7); m.add(who+" dome petal doubler", sheet(lambda u, v: dp(t0+(t1(v)-t0)*u, rad(9.8)*(2*v-1), .008), 5, 13, .008), "skin", at, "C")
        m.add(who+" dome petal doubler, tank side", sheet(lambda u, v: dp(t0+(t1(v)-t0)*u, rad(9.8)*(2*v-1), -.0101), 5, 13, .008), "skin", at, "D")
        dash = box(.045, .010, .008, bevel=0); m.add(who+" petal dash welds", join(*[move(dash, dframe(t0+(t1(v)-t0)*u, 19.6*(v-.5), d)) for u in (.3, .6, .88) for v in np.linspace(.12, .88, 6) for d in (.009, -.019)]), "weld", at, "C")
        # short ribs on the knuckle, both faces seen in a cut
        rib = sheet(lambda u, v: (dp(rad(5)+rad(18)*u, 0, -.011-.055*v*math.sin(math.pi*min(1, max(.12, u*1.0+.06))))[0]+np.array([0, .003, 0]), np.array([0, 1., 0])), 8, 2, .006); m.add(who+" dome knuckle rib", rib, "steel", [M @ Rot("z", b) for M in at for b in (-6.7, 0, 6.7)], "D")
        for i, (t, deg) in enumerate(manways): s.manway(m, who, D @ dframe(rad(t), deg*sg, 0))
        if mode == "plate": s.plate(m, who, D, at)
    def manway(s, m, who, M):
        fr = join(tube(.27, .40, .035, 40, -.012), tube(.27, .295, .10, 40, -.05)); lid = rev([(0, .045), (.05, .06), (.33, .032), (.375, .028), (.375, .046), (.33, .052), (.06, .078), (0, .078)], 40)
        for side, n in ((1, "outer"),): m.add("manway frame", fr, "machined", [M], "C"); m.add("manway hatch cover", lid, "steel", [M], "C"); m.add("manway bolt", hb(.016), "machined", [M @ polar(15*k, .352, .044) for k in range(24)], "C")
        m.add("manway stitched doubler", prism(circle(.56, 8, a0=22.5), .008, .001, [circle(.40, 32)]), "skin", [M], "B"); m.add("manway doubler dash weld", box(.05, .012, .008, bevel=0), "weld", [M @ polar(12*k, .47, .010) @ Rot("z", 90) for k in range(30)], "B")
        h = pipe([(0, -.09, .07), (0, -.09, .14), (0, .09, .14), (0, .09, .07)], .010, .03, 8, 4); m.add("manway lift handle", h, "steel", [M, M @ T(.2, 0, -.012), M @ T(-.2, 0, -.012)], "D"); m.add("manway inner clamp dog", box(.12, .03, .025, (0, 0, 0)), "forged", [M @ polar(45*k, .27, -.062) for k in range(8)], "D")
    def plate(s, m, who, D, at):
        r0 = RI*math.cos(rad(76)); z0 = DB*math.sin(rad(76)); cp = arc([(.03, z0-.03), (r0+.06, z0-.03), (r0+.06, z0-.008), (r0-.05, z0+.022), (.30, z0+.03), (.26, z0+.06), (.03, z0+.06)], 6); port = who == "ship common"      # header line B goes through this one's first sector
        m.add(who+" dome centre plate", cp, "machined", at[1:] if port else at, "D")
        if port: m.add(who+" dome centre plate, line port", cut(cp, move(cyl(.0925, .4, 28, z0-.2, 0), T(.70))), "machined", at[:1], "D")
        m.add(who+" dome centre plate bolt", hb(.02), "machined", [D @ polar(a+b, r0-.02, z0-.03) @ Rot("x", 180) for a in SEC for b in (-5, 5)]+[D @ polar(a, .55, z0+.025) for a in SEC], "D"); m.add(who+" dome centre plate rib", box(.52, .012, .07, (.62, 0, z0-.065)), "steel", at[1:] if port else at, "D")
# ---------------------------------------------------------------- small runs up the wall
CL = {}
def saddle(r, stand, w=.04): # pipe along z at the origin, foot out at x = +(r+stand)
    k = (r, stand, w)
    if k not in CL: x = r+stand; CL[k] = join(tube(r, r+.010, w, 10 if r < .05 else 16, -w/2), box(stand, .7*r+.012, w*.6, (r+stand/2, 0, 0), 0), box(.010, 2.4*r+.09, w*1.6, (x-.005, 0, 0), 0), *[move(lb(.011), T(x-.010, s*(1.2*r+.028), 0) @ Rot("y", -90)) for s in (-1, 1)], *[box(.03, .02, w, (0, s*(r+.012), 0), 0) for s in (-1, 1)])
    return CL[k]
def spans(z0, z1, step): n = max(1, round((z1-z0)/step)); h = (z1-z0)/n; return [z0+h*k for k in range(n)], h
class Runs:
    def __init__(s): s.q = {}
    def put(s, key, at): s.q.setdefault(key, []).extend(at)
    def conduit(s, deg, z0, z1):
        zz, h = spans(z0, z1, 1.834); key = round(h, 3); s.put(("cond", key), [polar(deg+d, 4.20, z) for z in zz for d in (-1.6, 1.6)]); s.put(("coup",), [polar(deg+d, 4.20, z) for z in zz+[z1] for d in (-1.6, 1.6)]); s.put(("csad", rw(z0)), [polar(deg+d, 4.20, z+h*f) for z in zz for d in (-1.6, 1.6) for f in (.25, .75)])
        s.put(("cable", key), [polar(deg, 4.27, z) for z in zz]); s.put(("tie",), [polar(deg, 4.27, z+h*f) for z in zz for f in (.125, .375, .625, .875)]); s.put(("cclip", rw(z0)), [polar(deg, 4.27, z+h*f) for z in zz for f in (.0, .5)])
    def pipe(s, deg, z0, z1, r=.065):
        zz, h = spans(z0, z1, 1.834); key = round(h, 3); s.put(("pipe", key, r), [polar(deg, 4.18, z) for z in zz]); s.put(("pfl", r), [polar(deg, 4.18, z) for z in zz[1::2]]); s.put(("pbo", r), [polar(deg, 4.18, z) for z in zz[1::2]]); s.put(("pw", r), [polar(deg, 4.18, z) for z in zz[::2]]); s.put(("psad", rw(z0), r), [polar(deg, 4.18, z+h*f) for z in zz for f in (.3, .8)])
    def ladder(s, deg, z0, z1): n = int((z1-z0)/.3057); s.put(("rung",), [polar(deg, rw(z0), z0-.03+.3057*k) for k in range(n)])
    def probe(s, deg, z0, z1):
        zz, h = spans(z0, z1, 1.834); key = round(h, 3); s.put(("mast", key), [polar(deg, 4.16, z) for z in zz]); s.put(("mcol",), [polar(deg, 4.16, z) for z in zz+[z1]]); s.put(("sens",), [polar(deg, 4.16, z+h*f) for z in zz for f in (.17, .5, .83)]); s.put(("marm", rw(z0)), [polar(deg, 4.16, z+h*f) for z in zz for f in (.33, .67)]); s.put(("mwire", key), [polar(deg, 4.16, z) for z in zz])
    def done(s, m):
        for k, at in s.q.items():
            t = k[0]
            if t == "cond": m.add("cable conduit length", tube(.022, .028, k[1]-.004, 12, .002), "galv", at, "D")
            if t == "coup": m.add("conduit coupling", rev([(.026, -.04), (.036, -.04), (.038, -.034), (.038, .034), (.036, .04), (.026, .04)], 12), "galv", at, "D")
            if t == "csad": m.add("conduit stand-off clip", saddle(.028, k[1]-4.20-.028, .03), "steel", at, "D")
            if t == "cable": L_ = k[1]; m.add("cable bundle", join(*[pipe([(.012*math.cos(a+2.2*z)+.004*math.sin(9*z+a), .012*math.sin(a+2.2*z), z*L_) for z in np.linspace(0, 1, 9)], .0085, .01, 6, 2) for a in (0, 2.1, 4.2)]), "cable", at, "D")
            if t == "tie": m.add("cable tie", join(tube(.020, .024, .008, 12, -.004), box(.012, .010, .012, (-.026, 0, 0), .002)), "plastic", at, "D")
            if t == "cclip": m.add("cable clip", join(tube(.021, .025, .02, 12, -.01), box(k[1]-4.27-.023, .02, .018, ((k[1]-4.27+.023)/2, 0, 0), 0)), "steel", at, "D")
            if t == "pipe": m.add("wall line length", tube(k[-1]-.004, k[-1], k[1], 18), "skin", at, "D")
            if t == "pfl": m.add("wall line flange pair", join(rev([(k[-1], .001), (k[-1]*1.75, .001), (k[-1]*1.75, .018), (k[-1]*1.2, .020), (k[-1]*1.02, .05), (k[-1], .05)], 20), rev([(k[-1], -.001), (k[-1]*1.75, -.001), (k[-1]*1.75, -.018), (k[-1]*1.2, -.020), (k[-1]*1.02, -.05), (k[-1], -.05)], 20)), "machined", at, "D")
            if t == "pbo": m.add("wall line flange bolts", join(*[move(lb(.010), polar(45*j, k[-1]*1.48, z) @ Rot("x", 0 if z > 0 else 180)) for j in range(8) for z in (.018, -.018)]), "machined", at, "D")
            if t == "pw": m.add("wall line butt weld", torus(k[-1], .005, 18, 6), "weld", at, "D")
            if t == "psad": m.add("wall line saddle", saddle(k[-1], k[1]-4.18-k[-1], .045), "steel", at, "D")
            if t == "rung": m.add("inspection rung", join(pipe([(0, -.17, 0), (-.13, -.17, 0), (-.13, .17, 0), (0, .17, 0)], .011, .03, 6, 3), *[box(.008, .05, .07, (-.004, y, 0), 0) for y in (-.17, .17)]), "steel", at, "D")
            if t == "mast": m.add("level probe mast", cut(tube(.032, .038, k[1], 16), *[move(box(.09, .016, .10, bevel=0), T(0, 0, z) @ Rot("z", 45*j)) for j, z in enumerate(np.linspace(.15, k[1]-.15, 9))]), "machined", at, "D")
            if t == "mcol": m.add("probe mast collar", join(rev([(.036, -.03), (.055, -.03), (.055, -.004), (.046, 0), (.055, .004), (.055, .03), (.036, .03)], 16), *[move(lb(.007), polar(90*j, .055, z) @ Rot("y", 90)) for j in range(4) for z in (-.017, .017)]), "machined", at, "D")
            if t == "sens": m.add("level sensor", join(box(.05, .045, .07, (-.060, 0, 0)), cyl(.013, .05, 10, .03), move(cyl(.010, .05, 10), T(-.085, 0, 0) @ Rot("y", -90)), tube(.036, .042, .03, 14, -.015)), "brass", at, "D")
            if t == "marm": m.add("probe mast stand-off", saddle(.038, k[1]-4.16-.038, .035), "steel", at, "D")
            if t == "mwire": m.add("probe wire", pipe([(.0, .044+.004*math.sin(6*z), z*k[1]) for z in np.linspace(0, 1, 7)], .005, .01, 6, 2), "cable", at, "D")
# ---------------------------------------------------------------- baffles
def baffles(m, levels, ro, W, tag):              # levels = [(z, angles of the notched panels)]; ro = outer edge, W = wall the brackets land on
    ri, h = 3.66, rad(9.96); A = np.linspace(-h, h, 7)
    def panel(notch):
        P = [(ri*math.cos(a), ri*math.sin(a)) for a in A]; O = [(ro*math.cos(a), ro*math.sin(a)) for a in A[::-1]]
        if notch: O = [p for p in O if p[1] > .30]+[(ro*.998, .27), (4.03, .25), (4.0, .22), (4.0, -.22), (4.03, -.25), (ro*.998, -.27)]+[p for p in O if p[1] < -.30]
        H = [(4.0*math.cos(rad(a)), 4.0*math.sin(rad(a)), .15) for a in (-6.6, 6.6)]+([(3.835, 0, .10)] if notch else [(4.0, 0, .15)]); s = prism([(x, y) for x, y in P+O], .006, -.003, [circle(r+.004, 12, (x, y)) for x, y, r in H]); L_ = [move(rev([(r, -.016), (r+.008, -.016), (r+.014, .004), (r, .004)], 12), T(x, y, 0)) for x, y, r in H]
        roll = sweep(circle(.020, 5), [(ri*math.cos(a), ri*math.sin(a), 0) for a in A]); return join(s, roll, *L_)
    seg = lambda b0, b1: rev([(ro-.006, .003), (ro-.006, .05), (ro, .05), (ro, .003)], 3, b0, b1)
    full = [T(0, 0, z) @ Rot("z", a) for z, N in levels for a in SEC if a not in N]; notched = [T(0, 0, z) @ Rot("z", a) for z, N in levels for a in N]
    m.add("slosh baffle panel"+tag, panel(False), "steel", full, "D"); m.add("slosh baffle panel, notched for wall runs"+tag, panel(True), "steel", notched, "D"); m.add("baffle edge angle"+tag, join(seg(-9.9, -4.2), seg(4.2, 9.9)), "steel", full+notched, "D")
    sp = join(box(.58, .16, .006, (4.0, 0, .0065), 0), *[move(lb(.013), T(x, y, .009)) for x in (3.78, 3.92, 4.08, 4.22) for y in (-.045, .045)]); m.add("baffle splice plate with bolts", sp, "skin", [M @ Rot("z", 10) for M in full+notched], "D")
    g = cut(move(prism([(-.10, 0), (-.72, 0), (-.72, -.03), (-.05, -.60), (0, -.60), (0, -.11), (-.10, -.11)], .007, centre=True), Rot("x", 90)), *[move(cyl(r, .1, 8, -.05, 0), T(x, 0, z) @ Rot("x", 90)) for x, z, r in ((-.23, -.13, .07), (-.12, -.33, .055))]); fl = join(g, box(.007, .06, .48, (-.004, 0, -.36), 0), box(.60, .06, .006, (-.42, 0, -.0065), 0), between((-.72, 0, -.03), (-.05, 0, -.60), lambda l: box(.006, .045, l, (0, 0, l/2), 0)), *[move(lb(.012), T(-.0075, y, z) @ Rot("y", -90)) for y in (-.018, .018) for z in (-.16, -.54)])
    m.add("baffle bracket", fl, "steel", [M @ polar(b, W, -.004) for M in full+notched for b in (-9.0, 3.9)], "D"); m.add("baffle dot welds", join(*[move(dot(), T(r*math.cos(rad(a)), r*math.sin(rad(a)), .003)) for r in (3.72, 4.30) for a in np.arange(-9, 9.1, 2.) if r < 4 or abs(a) > 4.5]), "weld", full+notched, "D")
def standing_baffles(m, a0, z0, z1, r0, r1, n, tag, W): # upright radial plates that stop the contents turning
    H = (z1-z0)/n; ho = [(r0+(r1-r0)*fx, H*fz, q) for fx, fz, q in ((.30, .20, .20), (.70, .20, .20), (.30, .5, .20), (.70, .5, .20), (.30, .80, .20), (.70, .80, .20))]; q = min(.36*(r1-r0)/2, .17); ho = [(x, z, q) for x, z, _ in ho]
    pl = move(prism([(r0, .02), (r1-.04, .02), (r1, .10), (r1, H-.10), (r1-.04, H-.02), (r0, H-.02)], .006, centre=True, holes=[circle(q, 18, (x, z)) for x, z, q in ho]), Rot("x", 90)); lips = [move(rev([(q-.004, -.012), (q+.006, -.012), (q+.006, .012), (q-.004, .012)], 18), T(x, 0, z) @ Rot("x", 90)) for x, z, q in ho]
    edge = [move(sweep(circle(.016, 6), [(0, 0, .10), (0, 0, H-.10)]), T(x)) for x in (r1,)]; at = [T(0, 0, z0+H*k) @ Rot("z", a) for k in range(n) for a in a0]; m.add("standing baffle plate"+tag, join(pl, *lips, *edge), "steel", at, "D")
    m.add("standing baffle edge angle"+tag, join(box(.05, .006, H-.10, (r0+.025, .006, H/2), 0), box(.006, .05, H-.10, (r0+.003, .028, H/2), 0), *[move(lb(.012), T(r0+.03, .009, z) @ Rot("x", -90)) for z in np.linspace(.12, H-.12, 7)]), "steel", at, "D")
    s = Struts(m, "standing baffle tie", .018, band=False)
    for k in range(n):
        for a in a0: s.add(pt(a, r1+.06, z0+H*(k+.5)), s.wall(a, W, z0+H*(k+.5)+.12))
    m.add("standing baffle tie lug", join(box(.10, .010, .07, (.04, .008, 0), 0), *[move(lb(.012), T(x, .013, 0) @ Rot("x", -90)) for x in (0, .03)]), "forged", [polar(a, r1, z0+H*(k+.5)) for k in range(n) for a in a0], "D"); s.done()
# ---------------------------------------------------------------- the booster's transfer tube
def tube_parts(m):
    z0, z1, R = L.B_TUBE; zb, zt = z0+.86, z1-1.20; n = 21; h = (zt-zb)/n; NC = 72
    wall = lambda a0, a1, nu, seed: sheet(lambda u, v: ((lambda a: (np.array([(R+.0035*abs(math.sin(NC/2*a))*math.sin(math.pi*((3*v) % 1 if v < 1 else 1))**2+.0012*math.sin(5*a+seed)+.001*math.sin(3*a+7*v+seed))*math.cos(a), (R+.0035*abs(math.sin(NC/2*a))*math.sin(math.pi*((3*v) % 1 if v < 1 else 1))**2+.0012*math.sin(5*a+seed)+.001*math.sin(3*a+7*v+seed))*math.sin(a), h*v]), np.array([math.cos(a), math.sin(a), 0])))(rad(a0+(a1-a0)*u))), nu, 7, .008)
    whole = [k for k in range(n) if zb+h*(k+1) < 36.5]; opened = [k for k in range(n) if k not in whole]
    for s in (0, 1): m.add("transfer tube barrel", keep(wall(0, 360, 217, s*2.1)), "skin", [T(0, 0, zb+h*k) for k in whole if k % 2 == s], "A")
    m.add("transfer tube barrel sector", wall(-10, 10, 17, 1.), "skin", [T(0, 0, zb+h*k) @ Rot("z", a) for k in opened for a in SEC], "A")
    zs = [h/3*(b+(i+.5)/5) for b in range(3) for i in range(5)]; col = lambda a: [move(dot(.010, .004), polar(a, R+.0002, z) @ Rot("y", 90)) for z in zs]
    m.add("transfer tube dot-weld field", keep(join(*[d for c in range(NC) for d in col(c*5+2.5)])), "weld", [T(0, 0, zb+h*k) for k in whole], "B"); m.add("transfer tube dot-weld field sector", join(*[d for c in (-7.5, -2.5, 2.5, 7.5) for d in col(c)]), "weld", [T(0, 0, zb+h*k) @ Rot("z", a) for k in opened for a in SEC], "B")
    P = [(R, -.032), (R+.007, -.032), (R+.008, -.004), (R+.060, -.004), (R+.060, -.016), (R+.068, -.014), (R+.068, .014), (R+.060, .016), (R+.060, .004), (R+.008, .004), (R+.007, .032), (R, .032)]
    lug = join(box(.05, .16, .10, (R+.040, 0, 0), .006), *[move(lb(.012), T(R+.065, y, zz) @ Rot("y", 90)) for y in (-.05, .05) for zz in (-.03, .03)]); H = lambda K: [zb+h*(k+j/3+1/6) for k in K for j in range(3)]
    m.add("transfer tube hoop stiffener", keep(rev(P, 90)), "steel", [T(0, 0, z) for z in H(whole)], "B"); m.add("transfer tube hoop sector", arc(P, 8), "steel", [T(0, 0, z) @ Rot("z", a) for z in H(opened) for a in SEC], "B")
    m.add("hoop joint clamp", lug, "forged", [T(0, 0, z) @ Rot("z", a) for i, z in enumerate(H(range(n))) for a in ((0, 220) if i % 2 else (40, 280))], "D")
    dash = box(.012, .010, .05, bevel=0); m.add("transfer tube barrel joint dashes", keep(join(*[move(dash, polar(2.5*k, R+.001, s*.045)) for k in range(144) for s in (-1, 1)], rev([(R-.010, -.006), (R+.004, -.007), (R+.004, .007), (R-.010, .006)], 144))), "weld", [T(0, 0, zb+h*k) for k in whole], "B")
    m.add("transfer tube barrel joint dashes, sector", join(*[move(dash, polar(2.5*k-8.75, R+.001, s*.045)) for k in range(8) for s in (-1, 1)], arc([(R-.010, -.006), (R+.004, -.007), (R+.004, .007), (R-.010, .006)], 8)), "weld", [T(0, 0, zb+h*k) @ Rot("z", a) for k in opened for a in SEC], "B")
    seam = join(box(.006, .05, h-.02, (R+.003, 0, h/2), .001), *[box(.010, .012, .05, (R+.006, s*.02, h*(i+.5)/16), 0) for i in range(16) for s in (-1, 1)]); m.add("transfer tube upright seam strip", seam, "weld", [T(0, 0, zb+h*k) @ Rot("z", a) for k in range(n) for a in ((36, 245) if k % 2 else (318, 66))], "B")
    # two bellows stacks and the end collar at the top
    def bell(zz, c, p, rr0, rr1, th=.006): # wavy wall
        o = [(rr0 if (i//2) % 2 == 0 else rr1, zz+p*(i/4)+(p*.09 if i % 2 else -p*.09)*(1 if (i//2) % 2 == 0 else 1)) for i in range(4*c+2)]; return o+[(r-th, z) for r, z in o[::-1]]
    for i, zz in enumerate((zt+.07, zt+.60)): m.add("transfer tube bellows stack sector", arc(bell(0, 9, .047, R+.004, R+.052), 8), "machined", [T(0, 0, zz) @ Rot("z", a) for a in SEC], "B")
    m.add("transfer tube bellows collar sector", join(*[arc([(R-.012, z-.05), (R+.014, z-.05), (R+.03, z-.02), (R+.03, z+.02), (R+.014, z+.05), (R-.012, z+.05)], 8) for z in (zt+.02, zt+.55, zt+1.07)]), "machined", [Rot("z", a) for a in SEC], "B")
    m.add("transfer tube end collar sector", arc([(R-.012, zt+1.11), (R+.10, zt+1.11), (R+.10, zt+1.145), (R+.05, zt+1.16), (1.60, z1+.12), (1.585, z1+.13), (R-.012, zt+1.18)], 8), "machined", [Rot("z", a) for a in SEC], "B"); m.add("end collar bolt", hb(.018), "machined", [polar(5*k, R+.078, zt+1.11) @ Rot("x", 180) for k in range(72)], "D")
    m.add("bellows limit rod", join(cyl(.012, 1.12, 10, zt+.0), *[box(.09, .06, .03, (-.03, 0, z), .004) for z in (zt+.02, zt+1.09)], *[move(hb(.02), T(0, 0, z) @ Rot("x", x)) for z, x in ((zt+.0, 180), (zt+1.12, 0))]), "machined", [polar(a, R+.075, 0) for a in SEC], "D")
    # lower end: bell-mouthed flare on gusset feet
    fl = [(R-.008, 6.0), (R, 6.0), (R+.004, 5.7), (R+.04, 5.45), (R+.12, 5.26), (R+.26, 5.15), (R+.28, 5.14), (R+.285, 5.155), (R+.265, 5.17), (R+.13, 5.28), (R+.05, 5.46), (R-.004, 5.7)]; m.add("transfer tube end flare sector", arc([(r-.0, z) for r, z in fl], 8), "skin", [Rot("z", a) for a in SEC], "D")
    m.add("end flare weld", arc([(R+x, 6.0+y) for x, y in oval(.03, .03)], 8), "weld", [Rot("z", a) for a in SEC], "D"); ft = cut(move(prism([(R+.05, 5.40), (R+.20, 5.21), (2.15, 5.21), (2.35, 4.60), (R+.10, 4.60), (R+.02, 4.95), (R+.02, 5.3)], .014, centre=True), Rot("x", 90)), move(cyl(.11, .1, 20, -.05, 0), T(1.86, 0, 4.92) @ Rot("x", 90))); m.add("end flare foot vane", ft, "steel", [Rot("z", a) for a in SEC], "D")
# ---------------------------------------------------------------- landing tanks
def landing(m):
    z0, z1, R = L.B_LOX_LANDING; ri = 1.56; zb, zt = z0+.75, z1-.75; n = 4; h = (zt-zb)/n; at = [Rot("z", a) for a in SEC]
    m.add("oxygen landing tank barrel panel", sheet(lambda u, v: ((lambda a, q: (np.array([(R-.06+q)*math.cos(a), (R-.06+q)*math.sin(a), h*v]), np.array([math.cos(a), math.sin(a), 0])))(rad(20*u-10), .003*math.sin(math.pi*u)*math.sin(math.pi*v))), 9, 7, .008), "skin", [T(0, 0, zb+h*k) @ M for k in range(n) for M in at], "D")
    c = lambda t: (ri+(R-.06-ri)*math.cos(t)**.8 if t < 1.57 else ri, .70*math.sin(t)); prof = [c(t) for t in np.linspace(0, math.pi/2, 9)]; P = prof+[(r-.008*math.cos(i/8*1.57), z-.010*math.sin(i/8*1.57)-.0) for i, (r, z) in list(enumerate(prof))[::-1]]
    P = [(max(r, ri), z) for r, z in P]; m.add("oxygen landing tank end gore", arc(P, 7), "steel", [T(0, 0, zt) @ M for M in at]+[T(0, 0, zb) @ M @ Rot("x", 180) for M in at], "D")
    hp = [(R-.06, -.03), (R-.052, -.03), (R-.050, -.005), (R-.008, -.005), (R-.008, -.02), (R, -.02), (R, .02), (R-.008, .02), (R-.008, .005), (R-.050, .005), (R-.052, .03), (R-.06, .03)]; m.add("oxygen landing tank hoop", arc(hp, 7), "steel", [T(0, 0, zb+h*k/3) @ M for k in range(3*n+1) for M in at], "D")
    m.add("oxygen landing tank upright seam", sweep(oval(.02, .02), [(R-.063, 0, .02), (R-.063, 0, h-.02)]), "weld", [T(0, 0, zb+h*k) @ Rot("z", a+10) for k in range(n) for a in SEC], "D"); m.add("oxygen landing tank collar on the tube", arc([(1.475, -.05), (ri+.05, -.05), (ri+.05, .02), (ri, .05), (1.475, .05)], 7), "machined", [T(0, 0, z) @ M for z in (z0+.02, z1-.02) for M in at], "D"); m.add("landing tank collar bolt", hb(.014), "machined", [polar(a+b, ri+.05, z) @ Rot("y", 90) for z in (z0+.0, z1-.035) for a in SEC for b in (-5, 5)], "D")
    dots = join(*[move(dot(), polar(a, R-.0595, z) @ Rot("y", 90)) for a in (-8, -4, 0, 4, 8) for z in np.linspace(.08, h-.08, 14)]); m.add("oxygen landing tank dot-weld field", dots, "weld", [T(0, 0, zb+h*k) @ M for k in range(n) for M in at], "D")
    # inner rib rows seen when the slice is left out
    m.add("oxygen landing tank inner rib", join(prism([(0, -.03), (-.05, -.022), (-.05, .022), (0, .03), (0, .022), (-.043, .016), (-.043, -.016), (0, -.022)], h-.06, .03)), "steel", [T(0, 0, zb+h*k) @ polar(a+b, R-.069) for k in range(n) for a in SEC for b in (-5, 5)], "D")
    ib = prism([(1.62*math.cos(a), 1.62*math.sin(a)) for a in np.linspace(-.174, .174, 8)]+[(2.13*math.cos(a), 2.13*math.sin(a)) for a in np.linspace(.174, -.174, 8)], .006, 0, [circle(.09, 18, (1.86, y)) for y in (-.17, .0+.02, .20)]); m.add("oxygen landing tank inner baffle", ib, "steel", [T(0, 0, zb+h*k) @ M for k in range(1, n) for M in at], "D")
    s = Struts(m, "oxygen landing tank strut", .035)
    for z in (zb+h/3, zt-h/3):
        for k in range(9):
            q = s.wall(40*k, rw(z), z+.55)
            for d in (-13, 13): s.add(pt(40*k+d, R+.09, z), q)
    lugs = [polar(40*k+d, R, z) for z in (zb+h/3, zt-h/3) for k in range(9) for d in (-13, 13)]; m.add("landing tank strut lug", join(box(.03, .20, .14, (.012, 0, 0), .006), box(.12, .018, .08, (.07, 0, 0), .004), *[move(lb(.011), T(.027, y, zz) @ Rot("y", 90)) for y in (-.075, .075) for zz in (-.045, .045)]), "forged", lugs, "D"); s.done()
    # methane landing tank, inside the tube's upper end: stays whole
    z0, z1, R = L.B_CH4_LANDING; e = .45; zb, zt = z0+e, z1-e; h = (zt-zb)/4; q = [(R*math.cos(t), e*math.sin(t)) for t in np.linspace(0, math.pi/2, 10)]; dm = q+[(max(0, r-.008), z*.98-.004) for r, z in q[::-1]]; dm[9] = (0, e); dm[10] = (0, e-.01)
    m.add("methane landing tank barrel", keep(tube(R-.008, R, h, 72)), "skin", [T(0, 0, zb+h*k) for k in range(4)], "D"); m.add("methane landing tank end dome", keep(rev(dm, 72)), "steel", [T(0, 0, zt)], "D"); m.add("methane landing tank end dome, lower", keep(move(rev(dm, 72), Rot("x", 180))), "steel", [T(0, 0, zb)], "D")
    m.add("methane landing tank hoop", keep(rev([(R, -.03), (R+.006, -.03), (R+.008, -.004), (R+.045, -.004), (R+.045, -.014), (R+.052, -.014), (R+.052, .014), (R+.045, .014), (R+.045, .004), (R+.008, .004), (R+.006, .03), (R, .03)], 72)), "steel", [T(0, 0, zb+h*k/2) for k in range(9)], "D"); m.add("methane landing tank stitched seam", keep(join(*[move(box(.010, .012, .05, bevel=0), polar(5*k, R+.001, s*.03)) for k in range(72) for s in (-1, 1)])), "weld", [T(0, 0, zb+h*k+.12) for k in range(4)], "D")
    m.add("methane landing tank dot-weld field", keep(join(*[move(dot(), polar(10*k, R, z) @ Rot("y", 90)) for k in range(36) for z in np.linspace(.22, h-.08, 10)])), "weld", [T(0, 0, zb+h*k) for k in range(4)], "D")
    gs = [sweep(oval(.02, .014), [(R*math.cos(t)*math.cos(rad(a)), R*math.cos(t)*math.sin(rad(a)), e*math.sin(t)) for t in np.linspace(.05, 1.35, 9)]) for a in range(0, 360, 30)]; m.add("methane landing tank dome gore weld", keep(join(*gs)), "weld", [T(0, 0, zt)], "D"); m.add("methane landing tank dome gore weld, lower", keep(join(*[move(g, Rot("x", 180)) for g in gs])), "weld", [T(0, 0, zb)], "D")
    m.add("methane landing tank port flange", keep(join(rev([(.12, 0), (.26, 0), (.26, .03), (.16, .04), (.14, .10), (.12, .10)], 32), boltring(12, .22, .012))), "machined", [T(0, 0, zt+e-.035), T(0, 0, zb-e+.035) @ Rot("x", 180) @ Rot("z", 0)], "D")
    m.add("methane landing tank outlet line", keep(tube(.112, .12, 1.834, 28)), "skin", [T(0, 0, zb-e-.05-1.834*(k+1)) for k in range(16)], "D"); m.add("outlet line joint sleeve", keep(join(rev([(.12, -.05), (.135, -.05), (.14, -.04), (.14, .04), (.135, .05), (.12, .05)], 28), *[torus(.12, .006, 28, 6)])), "machined", [T(0, 0, zb-e-.05-1.834*k) for k in range(1, 17)], "D")
    s = Struts(m, "methane landing tank strut", .022)
    for z in (zb+.0, zb+h*1.5, zt-h/2, ):
        for k in range(9): s.add(pt(40*k, R+.05, z), pt(40*k+14, 1.475-.055, z-.28))
    m.add("methane landing tank strut lug", join(box(.012, .10, .12, (-.006, 0, 0), .003), box(.07, .012, .06, (-.04, 0, 0), .003)), "forged", [polar(40*k+14, 1.467, z-.28) for z in (zb, zb+h*1.5, zt-h/2) for k in range(9)], "D"); s.done()
# ---------------------------------------------------------------- outlets with screens and vanes
def outlet(m, at, r, nm):
    m.add(nm+" outlet collar", rev([(r, -.05), (r+.03, -.05), (r+.10, -.01), (r+.10, .015), (r+.03, .03), (r+.015, .07), (r, .07)], 24), "machined", at, "D"); m.add(nm+" outlet collar bolts", boltring(10, r+.075, .012), "machined", [M @ T(0, 0, .014) for M in at], "D")
    van = move(prism([(-r-.05, .0), (r+.05, .0), (r+.05, .10), (.03, .26), (-.03, .26), (-r-.05, .10)], .008, centre=True), Rot("x", 90)); m.add(nm+" outlet swirl-stopping vanes", join(*[move(van, T(0, 0, .02) @ Rot("z", 60*k)) for k in range(3)], cyl(.016, .30, 10, .0)), "steel", at, "D")
    bars = [torus(r+.05, .006, 18, 4)]+[move(torus(q, .005, 18, 4), T(0, 0, z)) for q, z in ((r+.055, .07), (r+.03, .16), (r*.62, .23), (r*.25, .272))]+[pipe([((r+.05)*math.cos(a), (r+.05)*math.sin(a), 0), ((r+.055)*math.cos(a), (r+.055)*math.sin(a), .07), ((r+.03)*math.cos(a), (r+.03)*math.sin(a), .16), (r*.62*math.cos(a), r*.62*math.sin(a), .23), (.02*math.cos(a), .02*math.sin(a), .28)], .004, .02, 5, 3) for a in np.arange(0, 2*math.pi, math.pi/6)]; m.add(nm+" outlet screen cage", join(*bars), "wire", [M @ T(0, 0, .02) for M in at], "D")
def booster_floor(m):
    zp = 4.60; at = [Rot("z", a) for a in SEC]; r1 = RI*math.cos(math.asin(1.84/DB)); m.add("booster lowest plate sector", arc([(.03, 4.53), (r1-.03, 4.53), (r1+.02, 4.56), (r1-.01, zp), (.03, zp)], 7), "machined", at, "D")
    m.add("lowest plate rib", cut(move(prism([(.35, zp), (r1-.05, zp), (r1-.05, zp+.03), (r1-.4, zp+.10), (.35, zp+.10)], .012, centre=True), Rot("x", 90)), *[move(cyl(.028, .1, 12, -.05, 0), T(x, 0, zp+.05) @ Rot("x", 90)) for x in (.6, 1.0, 1.4)]), "steel", [Rot("z", a+10) for a in SEC], "D"); m.add("lowest plate edge bolt", hb(.02), "machined", [polar(4*k, r1-.10, zp) for k in range(90)], "D")
    E = L.B_ENGINES; outlet(m, [T(x, y, zp) for x, y in E[3:13]], .13, "inner row"); outlet(m, [T(x, y, L.B_AFT_DOME-DB*math.sqrt(1-(x*x+y*y)/RI**2)+.02) for x, y in E[13:]], .13, "outer row")
def common_screen(m):                            # over the opening of the booster's common dome
    z = L.B_COMMON-DB*math.sin(math.acos(1.56/RI)); at = [Rot("z", a) for a in SEC]; r, H = 1.62, .75
    m.add("dome opening curb ring", arc([(1.50, z-.03), (1.72, z+.03), (1.72, z+.06), (1.64, z+.09), (1.56, z+.09), (1.50, z+.04)], 7), "machined", at, "D"); m.add("curb ring bolt", hb(.016), "machined", [polar(5*k, 1.68, z+.055) for k in range(72)], "D")
    van = cut(move(prism([(.10, z+.10), (1.60, z+.10), (1.60, z+.40), (.35, z+H), (.10, z+H)], .010, centre=True), Rot("x", 90)), *[move(cyl(q, .1, 18, -.05, 0), T(x, 0, z+zz) @ Rot("x", 90)) for x, zz, q in ((.45, .36, .13), (.85, .33, .12), (1.22, .28, .09))]); m.add("dome opening swirl-stopping vane", van, "steel", at, "D")
    wires = [arc([(1.61+x, z+.10+.05*k+y) for x, y in oval(.010, .010)], 7) for k in range(7)]+[arc([(1.61-(1.25)*k/12+x, z+.42+(H-.40)*k/12+y) for x, y in oval(.010, .010)], 7) for k in range(1, 13)]+[pipe([pt(b, 1.61, z+.09), pt(b, 1.61, z+.42), pt(b, .36, z+H+.02)], .005, .05, 5, 3) for b in (-8, -4, 0, 4, 8)]; m.add("dome opening screen sector", join(*wires), "wire", at, "D"); m.add("screen top cap", keep(join(rev([(0, z+H), (.40, z+H), (.40, z+H+.03), (.2, z+H+.07), (0, z+H+.07)], 32), move(boltring(8, .33, .014), T(0, 0, z+H+.04)))), "machined", None, "D")
# ---------------------------------------------------------------- braces from the tube to the hull
def braces(m, levels):
    s = Struts(m, "transfer tube brace", .032); lugs = []
    for i, z in enumerate(levels):
        for k in range(9):
            q = s.wall(40*k, rw(z), z+.55)
            for d in (-16, 16): s.add(pt(40*k+d, 1.475+.14, z), q); lugs.append(polar(40*k+d, 1.475, z))
    m.add("transfer tube brace lug", join(box(.02, .22, .16, (.012, 0, 0), .006), box(.17, .016, .07, (.09, 0, 0), .004), *[move(lb(.012), T(.022, y, zz) @ Rot("y", 90)) for y in (-.08, .08) for zz in (-.055, .055)]), "forged", lugs, "D"); s.done()
def mast(m, z0, z1, levels):                     # slim lattice mast on the methane tank's axis: carries probes and vent bars
    zz, h = spans(z0, z1, 1.834); r = .20; legs = [(r*math.cos(rad(a)), r*math.sin(rad(a))) for a in (0, 120, 240)]
    lat = join(*[pipe([(x, y, 0), (x, y, h)], .018, .01, 8, 2) for x, y in legs], *[between((*legs[i], h*k/6), (*legs[(i+1) % 3], h*(k+1)/6), lambda l: cyl(.008, l, 6, 0, 0)) for i in range(3) for k in range(6)], *[between((*legs[i], h*k/6), (*legs[(i+1) % 3], h*k/6), lambda l: cyl(.008, l, 6, 0, 0)) for i in range(3) for k in range(0, 6)]); m.add("sensor mast lattice section", keep(lat), "steel", [T(0, 0, z) for z in zz], "D")
    m.add("sensor mast joint plate", keep(join(prism(circle(.27, 24), .012, -.006, [circle(.13, 20)]), boltring(9, .235, .012, 20))), "machined", [T(0, 0, z) for z in zz+[z1]], "D"); m.add("mast sensor pod", keep(join(box(.09, .07, .13, (.25, 0, .4)), box(.09, .07, .13, (-.12, .21, .9)), box(.09, .07, .13, (-.12, -.21, 1.4)))), "brass", [T(0, 0, z) for z in zz], "D"); m.add("mast cable", keep(join(*[pipe([(.05*math.cos(a), .05*math.sin(a), z*h) if z in (0, 1) else (.07*math.cos(a+z), .07*math.sin(a+z), z*h) for z in np.linspace(0, 1, 7)], .010, .02, 6, 2) for a in (0, 1.3, 2.4, 4)])), "cable", [T(0, 0, z) for z in zz], "D")
    s = Struts(m, "sensor mast stay", .020)
    for z in levels:
        for k in range(9): s.add(pt(40*k, .30, z), s.wall(40*k, rw(z), z+.9))
    m.add("sensor mast stay collar", keep(join(tube(.21, .235, .10, 24, -.05), *[move(box(.09, .012, .06, (.275, 0, 0), .003), Rot("z", 40*k)) for k in range(9)])), "forged", [T(0, 0, z) for z in levels], "D"); s.done()
def vent_ring(m, z, r=3.2):                      # ring line with short nozzles
    at = [T(0, 0, z) @ Rot("z", a) for a in SEC]; m.add("ring spray bar", sweep(circle(.035, 10), [(r*math.cos(a), r*math.sin(a), 0) for a in np.linspace(-.1745, .1745, 8)]), "skin", at, "D"); m.add("ring spray bar union", rev([(.034, -.05), (.052, -.05), (.052, .05), (.034, .05)], 6), "machined", [M @ Rot("z", 10) @ T(r) @ Rot("x", 90) for M in at], "D"); m.add("spray bar nozzle", join(cyl(.012, .06, 7, .03, 0), rev([(0, .085), (.012, .085), (.028, .13), (0, .12)], 9)), "brass", [M @ polar(b, r) @ Rot("y", 130) for M in at for b in (-7.5, -2.5, 2.5, 7.5)], "D")
    s = Struts(m, "ring spray bar hanger", .014)
    for k in range(18): s.add(pt(20*k, r+.055, z), s.wall(20*k, rw(z), z+.35))
    m.add("ring spray bar clip", join(tube(.035, .043, .05, 14, -.025), box(.05, .012, .05, (.062, 0, 0), .002)), "steel", [M @ T(r) @ Rot("x", 90) for M in at], "D"); s.done()
# ---------------------------------------------------------------- ship
def downcomer(m):
    R, z0, z1 = .43, L.S_AFT_DOME-DB+.03, 92.3; B = (z1-z0-1.5)/8; edges = [z0]; bel = []; bar = []
    for i in range(11): (bel if i % 3 == 2 else bar).append(edges[-1]); edges.append(edges[-1]+(.5 if i % 3 == 2 else B))
    J = [T(0, 0, z) for z in edges[1:-1]]; PB = [T(0, 0, z) for z in bar]; PL = [T(0, 0, z) for z in bel]
    o = [(R+.004 if (i//2) % 2 == 0 else R+.045, .055*(i/4)+(.005 if i % 2 else -.005)) for i in range(4*8+2)]; m.add("downcomer bellows section", keep(rev([(r, z+.03) for r, z in o]+[(r-.005, z+.03) for r, z in o[::-1]], 48)), "machined", PL, "D")
    m.add("downcomer bellows tie rod", join(cyl(.012, .62, 10, -.06), *[move(hb(.018), T(0, 0, z) @ Rot("x", x)) for z, x in ((-.06, 180), (.56, 0))]), "machined", [polar(40*k, R+.068, a) for k in range(9) for a in bel], "D")
    m.add("downcomer barrel", keep(join(tube(R-.006, R, B, 56), *[box(.008, .02, B-.16, (R+.001, 0, B/2), .002)])), "skin", PB, "C"); m.add("downcomer dot-weld field", keep(join(*[move(dot(.009), polar(15*k, R, z) @ Rot("y", 90)) for k in range(24) for z in np.arange(.12, B-.10, .10)])), "weld", PB, "D")
    m.add("downcomer flange pair", keep(join(rev([(R, .002), (R+.085, .002), (R+.085, .022), (R+.02, .026), (R+.006, .07), (R, .07)], 56), rev([(R, -.002), (R+.085, -.002), (R+.085, -.022), (R+.02, -.026), (R+.006, -.07), (R, -.07)], 56))), "machined", J, "D"); m.add("downcomer flange bolts", keep(join(*[move(lb(.013), polar(15*k+7.5, R+.055, s*.022) @ Rot("x", 0 if s > 0 else 180)) for k in range(24) for s in (1, -1)])), "machined", J, "D")
    hz = [z+B*f for z in bar[1:] for f in (.33, .67)]; m.add("downcomer hoop stiffener", keep(rev([(R, -.03), (R+.006, -.03), (R+.008, -.004), (R+.045, -.004), (R+.045, -.012), (R+.052, -.012), (R+.052, .012), (R+.045, .012), (R+.045, .004), (R+.008, .004), (R+.006, .03), (R, .03)], 56)), "steel", [T(0, 0, z) for z in hz], "D")
    s = Struts(m, "downcomer brace", .028); Z = [bar[i]+B*.5 for i in (2, 3, 4, 5, 6)]
    for z in Z:
        for k in range(9):
            if k*40 == 0: s.add(pt(-14, R+.17, z), s.wall(-14, rw(z), z+.7)); continue
            s.add(pt(40*k, R+.17, z), s.wall(40*k, rw(z), z+.7))
    m.add("downcomer brace collar", keep(join(tube(R, R+.014, .12, 56, -.06), *[move(join(box(.12, .012, .07, (R+.07, 0, 0), .003), box(.03, .06, .10, (R+.02, 0, 0), .004)), Rot("z", 40*k if k else -14)) for k in range(9)])), "forged", [T(0, 0, z) for z in Z], "D"); s.done()
    # foot manifold and three slimmer pipes to the large bells
    zf = 77.12; r = .15; m.add("downcomer foot manifold", keep(join(rev([(R+.001, -.55), (R+.03, -.55), (R+.05, -.2), (R+.075, 0), (R+.05, .2), (R+.02, .30), (R+.001, .30)], 56))), "cast", [T(0, 0, zf)], "D")
    for i, (x, y) in enumerate(L.S_ENG_VAC):
        a = math.degrees(math.atan2(y, x)); q = math.hypot(x, y); zd = L.S_AFT_DOME-DB*math.sqrt(1-(q/RI)**2); M = Rot("z", a); path = [(R+.07, 0, zf), (q, 0, zf), (q, 0, 76.47)]; cen = .45
        P = smooth(path, cen, 9); m.add("large-bell feed line", sweep(circle(r, 20), P), "skin", [M], "C"); m.add("feed line flange pair", *(flange_pair(r, .03, 10, .016)[:1]), "machined", [M @ T(x_, 0, zf) @ Rot("y", 90) for x_ in (.72, 1.75)], "D"); m.add("feed line flange bolts", join(*[move(lb(.018), polar(36*k, r*1.48, .03*s_) @ Rot("x", 0 if s_ > 0 else 180)) for k in range(10) for s_ in (1, -1)]), "machined", [M @ T(x_, 0, zf) @ Rot("y", 90) for x_ in (.72, 1.75)], "D")
        o = [(r+.003 if (j//2) % 2 == 0 else r+.03, .036*(j/4)+(.003 if j % 2 else -.003)) for j in range(4*7+2)]; m.add("feed line bellows", rev(o+[(u-.004, z) for u, z in o[::-1]], 28), "machined", [M @ T(1.10, 0, zf) @ Rot("y", 90)], "D"); m.add("feed line dome collar", join(rev([(r, -.05), (r+.03, -.05), (r+.14, -.015), (r+.14, .015), (r+.04, .03), (r+.015, .10), (r, .10)], 28), boltring(12, r+.105, .014)), "machined", [M @ T(q, 0, zd+.02)], "D"); m.add("feed line hanger clamp", join(tube(r, r+.012, .06, 24, -.03), box(.10, .05, .05, (-r-.05, 0, 0)), box(.10, .05, .05, (r+.05, 0, 0))), "forged", [M @ T(x_, 0, zf) @ Rot("y", 90) for x_ in (1.55, 2.3)], "D")
        leg = Struts(m, "feed line prop", .018)
        for x_ in (1.55, 2.3):
            c, s_ = math.cos(rad(a)), math.sin(rad(a)); w = .32; zz = lambda q2: L.S_AFT_DOME-DB*math.sqrt(1-(q2/RI)**2)+.05
            for sg in (-1, 1): leg.add((x_*c, x_*s_, zf-r-.09), (x_*c-sg*w*s_, x_*s_+sg*w*c, zz(math.hypot(x_, w))))
        leg.done()
    outlet(m, [T(x, y, L.S_AFT_DOME-DB*math.sqrt(1-(x*x+y*y)/RI**2)+.02) for x, y in [pt(a, 2.0, 0)[:2] for a in (30, 90, 150, 210, 270, 330)]], .14, "ship")
def line(m, nm, P, r, clamps, joints, mat="skin"):   # a header line: lengths, welds, flange joints
    P = [np.asarray(p, float) for p in P]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(1, round(s[-1]/1.834))
    at = lambda d: np.array([np.interp(d, s, [p[i] for p in P]) for i in range(3)])
    for k in range(n):
        a, b = s[-1]*k/n, s[-1]*(k+1)/n; Q = [at(a)]+[P[i] for i in range(len(P)) if a+1e-4 < s[i] < b-1e-4]+[at(b)]; m.add(nm+" length", sweep(circle(r, 14), Q), mat, None, "D")
        d = at(b)-at(b-.02) if k == n-1 else at(b+.02)-at(b-.02); F = aim(at(b), at(b)+d); f, bo = FL(r); (m.add(nm+" flange pair", f, "machined", [F], "D"), m.add(nm+" flange bolts", bo, "machined", [F], "D")) if k % 2 else m.add(nm+" butt weld", torus(r, .006, 16, 6), "weld", [F], "D")
@functools.lru_cache(None)
def FL(r): return flange_pair(r, .018, 8, .011)[0], join(*[move(lb(.012), polar(45*k, r*1.48, .018*s) @ Rot("x", 0 if s > 0 else 180)) for k in range(8) for s in (1, -1)])
def through(m, nm, who, x, y, r):                 # where a line goes through a dome: doubler, hub, bolts
    (zj, sg) = dict(aft=(L.S_AFT_DOME, -1), common=(L.S_COMMON, -1), forward=(L.S_FWD_DOME, 1))[who]; q = math.hypot(x, y); t = math.acos(min(1, q/RI)); d = math.degrees(math.atan2(y, x)); D = T(0, 0, zj) @ (np.eye(4) if sg > 0 else Rot("x", 180)); M = D @ dframe(t, d*sg, 0.); z = zj+sg*DB*math.sin(t); hh = .10+.16*q/RI
    m.add(nm+" pass-through hub", rev([(r, -hh), (r+.012, -hh), (r+.022, -hh*.6), (r+.022, hh*.6), (r+.012, hh), (r, hh)], 20), "machined", [T(x, y, z)], "D"); m.add(nm+" pass-through doubler", prism(circle(r+.17, 8, a0=22.5), .010, .002, [circle(r+.02+.05*q/RI, 24)]), "skin", [M], "D"); m.add(nm+" pass-through bolts", hb(.012), "machined", [M @ polar(30*k, r+.13, .012) for k in range(12)], "D")
def headers(m):
    X, r, XB, YB = -4.1, .085, -4.12, .42; e = np.array([-math.cos(rad(25)), 0, -math.sin(rad(25))]); E = np.array([0, 0, L.S_LOX_HEADER[2]])+e*L.S_LOX_HEADER[3]
    up = smooth([(X, 0, 77.35), (X, 0, 111.35), (-2.45, 0, 113.4), tuple(E+e*.75), tuple(E)], .55, 8); line(m, "header line A", up, r, 0, 0)
    W = rw(90); m.add("header line stand-off clamp", saddle(r, W+X-r, .05), "steel", [T(X, 0, z) @ Rot("z", 180) for z in np.arange(78.4, 102.8, 1.8) if abs(z-93.6) > .3], "D")
    X2, r2 = .70, .07; b = L.S_CH4_HEADER; e = np.array([-math.cos(rad(68)), 0, -math.sin(rad(68))]); F = np.array([0, 0, b[2]])+e*b[3]
    a = smooth([(.49, 0, 77.12), (X2, 0, 77.12), (X2, 0, 99.6), (-3.76, .40, 102.6), (XB, YB, 103.3), (XB, YB, 111.3), (-2.3, .25, 112.6), tuple(F+e*.45), tuple(F)], .45, 7); line(m, "header line B", a, r2, 0, 0)
    m.add("header line stand-off clamp, inner line", saddle(r2, X2-.43-r2, .05), "steel", [T(X2, 0, z) @ Rot("z", 180) for z in np.arange(78.6, 92.0, 1.8)], "D")
    zz = [105.6, 107.3, 109.1, 110.1]
    for nm, rr_, x, y in (("header line A", r, X, 0), ("header line B", r2, XB, YB)): q = math.hypot(x, y); m.add(nm+" stand-off arm in the bay", saddle(rr_, 4.436-q-rr_, .05), "steel", [polar(math.degrees(math.atan2(y, x)), q, z) for z in zz], "D")
    for who, x, y in (("aft", X, 0), ("common", X, 0), ("forward", X, 0)): through(m, "header line A", who, x, y, r)
    for who, x, y in (("common", X2, 0), ("forward", XB, YB)): through(m, "header line B", who, x, y, r2)
    for P, e_, rr_ in ((E, up[-1]-up[-2], r), (F, a[-1]-a[-2], r2)): m.add("header line end boss with bolts", join(rev([(rr_, -.10), (rr_+.015, -.10), (rr_+.03, -.04), (rr_+.09, -.035), (rr_+.09, .012), (rr_, .02)], 24), *[move(hb(.011), polar(45*k, rr_+.065, -.036) @ Rot("x", 180)) for k in range(8)]), "machined", [aim(P, P+e_)], "D")
    s = Struts(m, "header line stay", .018)
    for z in (95.9, 97.7, 99.2):
        m.add("header line stay collar", join(tube(r2, r2+.012, .07, 18, -.035), *[move(box(.10, .012, .05, (r2+.05, 0, 0), .003), Rot("z", d)) for d in (0, 120, 240)]), "forged", [T(X2, 0, z)], "D")
        for d in (0, 120, 240): s.add(np.array([X2+(r2+.10)*math.cos(rad(d)), (r2+.10)*math.sin(rad(d)), z]), s.wall({0: 0, 120: 130, 240: 230}[d], rw(z), z+.5))
    s.done()
def header_ball(m, nm, c, vents=True):
    x, y, z, r = c; at = [T(0, 0, z) @ Rot("z", a) for a in SEC]; g = lambda t0, t1, n: gore(rad(t0), rad(t1), n, 7, .008, 0, r, r); G = "D"
    m.add(nm+" header ball gore, belt", g(-32, 32, 11), "skin", at, G); m.add(nm+" header ball gore, cap", g(32, 78, 8), "skin", at+[M @ Rot("x", 180) for M in at], G); m.add(nm+" header ball stitched seam", zigzag(rad(-30), rad(30), .07, .015, .012, .016, r, r), "weld", at, G); m.add(nm+" header ball stitched seam, cap", zigzag(rad(34), rad(76), .07, .012, .012, .016, r, r), "weld", at+[M @ Rot("x", 180) for M in at], G)
    m.add(nm+" header ball row weld", hoopbead(rad(32), .024, .018, r, r), "weld", at+[M @ Rot("x", 180) for M in at], G); m.add(nm+" header ball girth ring", arc([(r-.004, -.07), (r+.01, -.07), (r+.02, -.01), (r+.07, -.01), (r+.07, .01), (r+.02, .01), (r+.01, .07), (r-.004, .07)], 7), "machined", at, G)
    e = r*math.cos(rad(78)); zz = r*math.sin(rad(78)); m.add(nm+" header ball pole flange", join(arc([(.03, zz), (e+.05, zz-.02), (e+.05, zz+.012), (e-.02, zz+.03), (.03, zz+.035)], 6)), "machined", at+[M @ Rot("x", 180) for M in at], G); m.add(nm+" pole flange bolt", hb(.012), "machined", [T(0, 0, z+s*(zz+.022)) @ polar(20*k, e-.03) @ Rot("x", 0 if s > 0 else 180) for k in range(18) for s in (1, -1)], G)
    m.add(nm+" header ball inner vane", cut(move(prism([(.10, -.9*r), (.35*r, -.9*r)]+[((r-.03)*math.cos(t), (r-.03)*math.sin(t)) for t in np.linspace(rad(-60), rad(35), 12)]+[(.55*r, .25*r), (.10, -.2*r)], .006, centre=True), Rot("x", 90)), *[move(cyl(.085*r, .1, 16, -.05, 0), T(a*r, 0, b*r) @ Rot("x", 90)) for a, b in ((.35, -.6), (.62, -.45), (.78, -.1), (.45, -.25))]), "steel", [M for M in at[::2]], G)
def nose_struts(m):
    s = Struts(m, "header ball strut", .034); lug = []
    for (x, y, z, r), dz, up in ((L.S_CH4_HEADER, -1.15, .0), (L.S_CH4_HEADER, .9, .0), (L.S_LOX_HEADER, -.8, 0), (L.S_LOX_HEADER, .95, 0)):
        for k in range(9):
            zz = z+dz; q = s.wall(40*k, rw(zz), zz)
            for d in (-15, 15): s.add(pt(40*k+d, r+.13, z), q); lug.append(polar(40*k+d, r+.02, z))
    m.add("header ball strut lug", join(box(.07, .10, .16, (.02, 0, 0), .008), box(.11, .016, .08, (.08, 0, 0), .004), move(lb(.012), T(.055, .035, .05) @ Rot("y", 90)), move(lb(.012), T(.055, -.035, -.05) @ Rot("y", 90))), "forged", lug[::1], "D"); s.done()
    a, b = L.S_CH4_HEADER, L.S_LOX_HEADER; r0, r1 = .92, 1.12; z0, z1 = a[2]+math.sqrt(a[3]**2-r0*r0), b[2]-math.sqrt(b[3]**2-r1*r1); at = [Rot("z", k) for k in SEC]
    f = lambda u, v: ((lambda q, t: (np.array([q*math.cos(t), q*math.sin(t), z0+(z1-z0)*u]), np.array([math.cos(t), math.sin(t), -.1])))(r0+(r1-r0)*u, rad(20*v-10))); sk = cut(sheet(f, 5, 7, .008), *[move(cyl(q, .3, 20, -.15, 0), polar(0, r0+(r1-r0)*u, z0+(z1-z0)*u) @ Rot("y", 90)) for u, q in ((.28, .10), (.68, .115))]); m.add("header ball support cone sector", sk, "steel", at, "D"); m.add("support cone rib", sweep(rr(.012, .06, .004, 1), [(r0+.028, 0, z0+.04), (r1+.028, 0, z1-.04)]), "steel", [M @ Rot("z", 10) for M in at], "D"); m.add("support cone edge ring", join(arc([(r0-.01, z0-.03), (r0+.06, z0-.03), (r0+.06, z0+.01), (r0-.01, z0+.02)], 6), arc([(r1-.01, z1-.02), (r1+.06, z1-.01), (r1+.06, z1+.03), (r1-.01, z1+.03)], 6)), "machined", at, "D"); m.add("support cone bolt", hb(.012), "machined", [polar(10*k+5, r0+.04, z0+.01) for k in range(36)]+[polar(10*k+5, r1+.04, z1-.012) @ Rot("x", 180) for k in range(36)], "D"); m.add("support cone hole lip", lip(.115, .010, .012), "steel", [polar(k, r0+(r1-r0)*.68, z0+(z1-z0)*.68) @ Rot("y", 84) for k in SEC], "D")
def data_plate(m, at): m.add("data plate", join(box(.004, .22, .14, (-.002, 0, 0), .001), *[box(.002, w, .010, (-.005, y, z), .0005) for w, y, z in ((.16, 0, .045), (.12, -.02, .02), (.15, -.005, -.005), (.09, -.035, -.03))], *[move(hb(.005), T(-.004, y, z) @ Rot("y", -90)) for y in (-.095, .095) for z in (-.055, .055)]), "plate", at, "D")
def build(m):
    Dome(m, "booster aft", L.B_AFT_DOME, False, "flat", [(14, 50), (14, 290)]); Dome(m, "booster common", L.B_COMMON, False, "tube", [(40, 20), (40, 250), (40, 310)]); Dome(m, "ship aft", L.S_AFT_DOME, False, "plate", [(37, 0), (37, 240)]); Dome(m, "ship common", L.S_COMMON, False, "plate", [(40, 40), (40, 300)]); Dome(m, "ship forward", L.S_FWD_DOME, True, "plate", [(45, 60), (45, 320)])
    tube_parts(m); landing(m); booster_floor(m); common_screen(m); downcomer(m); headers(m); header_ball(m, "oxygen", L.S_LOX_HEADER); header_ball(m, "methane", L.S_CH4_HEADER); nose_struts(m)
    NB, NS = [20, 60, 240, 300, 340], [20, 60, 180, 240, 300, 340]; fr = lambda k: 7.52+1.8344*k+.037      # booster ring frames, one a hull ring
    b1 = [fr(k) for k in (6, 8, 10, 12, 14, 16, 18, 20)]; b2 = [fr(k) for k in (23, 25, 27, 29)]; b3 = [80.3, 82.1, 84.0, 85.8, 87.6, 89.5, 91.3]; b4 = [96.8, 98.6, 100.4, 102.2]
    baffles(m, [(z, NB) for z in b1+b2], 4.352, 4.440, ""); baffles(m, [(z, NS) for z in b3+b4], 4.438, 4.440, ", ship"); braces(m, [z+.12 for z in b1])
    K9 = [0, 40, 80, 220, 260, 280, 320, 120, 160, 180]; standing_baffles(m, K9, 9.55, 15.05, 2.20, 3.45, 3, "", 4.440)
    mast(m, 45.45, 68.0, [z+.4 for z in b2]); vent_ring(m, 66.97); vent_ring(m, 42.7, 3.3); vent_ring(m, 93.0, 3.2); vent_ring(m, 103.2, 3.1)
    r = Runs()
    for z0, z1 in ((7.72, 7.72+20*1.8344), (48.07, 48.07+9*1.8344), (79.2, 93.6), (95.6, 103.4)): r.conduit(20, z0, z1); r.pipe(60, z0, z1); r.ladder(340, z0, z1); r.probe(300, z0, z1); r.conduit(240, z0, z1)
    r.done(m); data_plate(m, [polar(a, rw(z), z) for a, z in ((330, 20), (250, 23.5), (350, 30), (10, 52), (290, 56.5), (350, 82.5), (290, 86), (10, 98.6), (50, 40))])
