"""The two catch arms, the carriage that rides the tower, and the ship's service arm.
Shape of the trusses after SpaceX's public pictures of 11 May 2026 and the lift of Booster 19; everything small is our guess (grade D).
Each arm is drawn once on the +y side and mirrored. World axes throughout: x 19.5 is the hinge, the arm reaches toward -x."""
from collections import defaultdict
from rebuild.kit import *
MY = np.diag([1., -1, 1, 1]); V = lambda *a: np.array(a, float)
unit = lambda v: np.asarray(v, float)/np.linalg.norm(v)
HX, HY = L.ARM["hinge_x"], L.ARM["hinge_y"]
UP = L.CARRIAGE["z"][1]-66.6; OPEN = 17.              # everything of arms and carriage is drawn round z 47 to 66.6, then lifted by UP; each arm is swung open about its hinge
C0, C1 = 47.0, 66.6                                   # carriage bottom (low foot, seen in the May picture) and top, before lifting
LIFT = T(0, 0, UP); SWING = LIFT@T(HX, HY)@Rot("z", -OPEN)@T(-HX, -HY); armp = lambda p: (np.linalg.inv(LIFT)@SWING@np.r_[np.asarray(p, float), 1])[:3]      # armp: where a point of the arm ends up, before lifting
FOOT = V(18.93, 5.52, C0+.95)                         # where the three long struts of an arm meet
COLF, RAILF = 20.78, 20.70                            # front face of the tower's column and of its rail, as the tower's builder drew them

class Bag:
    """Collects placements. lib() names a repeated part, put() places it, one() adds a part drawn where it stands. both=True adds the mirrored copy for the other arm."""
    def __init__(s, m): s.m, s.lib_, s.F, s.P = m, {}, np.eye(4), defaultdict(lambda: ([], []))
    def lib(s, key, name, mesh, mat, grade="D", sym=True): s.lib_[key] = (name, mesh, mat, grade, sym)
    def put(s, key, Ms, both=True): Ms = Ms if isinstance(Ms, list) else [Ms]; assert key in s.lib_, key; s.P[key][0 if both else 1].extend([s.F@M for M in Ms])
    def one(s, name, mesh, mat, grade="D", both=True):
        mesh = move(mesh, s.F); s.m.add(name, mesh, mat, None, grade)
        if both: s.m.add(name, move(mesh, MY), mat, None, grade)
    def flush(s):
        for k, (b, o) in s.P.items():
            n, me, mat, g, sym = s.lib_[k]; mm = [MY@a@MY for a in b]
            if sym: s.m.add(n, me, mat, b+mm+o, g)
            else:
                s.m.add(n, me, mat, b+o, g)
                if mm: s.m.add(n, move(me, MY), mat, mm, g)

def fr(p, z, x=None):                                 # frame at p: local z along z, local x as near as possible to x (default up)
    z = unit(z); x = V(0, 0, 1) if x is None else np.asarray(x, float); x = x-z*(x@z)
    if np.linalg.norm(x) < 1e-6: x = V(1, 0, 0)-z*z[0]
    x = unit(x); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(z, x), z, p; return M
def bar(p, q, w, h, up=(0, 0, 1), bev=None):          # square bar from p to q: h along 'up', w across
    p, q = np.asarray(p, float), np.asarray(q, float); l = np.linalg.norm(q-p); return move(box(h, w, l, (0, 0, l/2), min(w, h)*.10 if bev is None else bev), fr(p, q-p, up))
def rod(p, q, r, n=24, bev=None): p, q = np.asarray(p, float), np.asarray(q, float); return move(cyl(r, float(np.linalg.norm(q-p)), n, 0, r*.08 if bev is None else bev), aim(p, q))
def loop(points, normals, sec):                       # small section carried round a closed curve
    P = np.asarray(points); N = np.asarray(normals); n = len(P); t = np.roll(P, -1, 0)-np.roll(P, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]; W = np.cross(t, N); k = len(sec); W /= np.linalg.norm(W, axis=1)[:, None]; N = np.cross(W, t)
    v = np.vstack([P[i]+u*N[i]+w*W[i] for i in range(n) for u, w in sec]); f = []
    for i in range(n):
        for j in range(k): a, b, c, d = i*k+j, i*k+(j+1) % k, ((i+1) % n)*k+j, ((i+1) % n)*k+(j+1) % k; f += [(a, b, d), (a, d, c)]
    m = (v, np.array(f)); return m if volume(m) > 0 else (v, m[1][:, ::-1])
def seat(p, d, r, tgt, w=.030, n=30):                 # weld where a tube (axis through p, running along d INTO the target) meets a round chord ("c", point, dir, R) or a flat face ("f", point, normal)
    d = unit(d); a = V(0, 0, 1) if abs(d[2]) < .9 else V(1, 0, 0); u = unit(np.cross(a, d)); v = np.cross(d, u); P, N = [], []
    for t in np.linspace(0, 2*math.pi, n, endpoint=False):
        o = u*math.cos(t)+v*math.sin(t); s = np.asarray(p, float)+o*r
        if tgt[0] == "f": k = ((np.asarray(tgt[1])-s)@np.asarray(tgt[2]))/(d@np.asarray(tgt[2]))
        else:
            c, e, R = np.asarray(tgt[1], float), unit(tgt[2]), tgt[3]; g = s-c; g = g-e*(g@e); h = d-e*(d@e); A, B, C = h@h, g@h, g@g-R*R; k = (-B-math.sqrt(max(B*B-A*C, 0)))/A
        P.append(s+d*k); N.append(o)
    return loop(P, N, [(w*math.cos(q), w*math.sin(q)) for q in np.linspace(0, 2*math.pi, 6)[:-1]])
def droop(p, q, sag, k=14): p, q = np.asarray(p, float), np.asarray(q, float); return [p+(q-p)*s-V(0, 0, 4*sag*s*(1-s)) for s in np.linspace(0, 1, k)]
def march(path, step, start=0., side=None):           # frames along a path every step metres, local z along it
    P = np.asarray(path, float); d = np.linalg.norm(np.diff(P, axis=0), axis=1); s = np.r_[0, np.cumsum(d)]; out = []
    for a in np.arange(start, s[-1]-1e-6, step): i = min(np.searchsorted(s, a, "right")-1, len(d)-1); out.append(fr(P[i]+(P[i+1]-P[i])*(a-s[i])/d[i], P[i+1]-P[i], side))
    return out
def plate(w, h, t, c=.12): return prism([(-w/2+c*w, -h/2), (w/2-c*w, -h/2), (w/2, -h/2+c*h), (w/2, h/2-c*h), (w/2-c*w, h/2), (-w/2+c*w, h/2), (-w/2, h/2-c*h), (-w/2, -h/2+c*h)], t)
def stadium(l, r, t, n=8): a = np.linspace(-math.pi/2, math.pi/2, n); return prism([(l/2+r*math.cos(q), r*math.sin(q)) for q in a]+[(-l/2-r*math.cos(q), -r*math.sin(q)) for q in a], t)

def library(b):
    lib = b.lib
    for d, n in ((.016, "small bolt"), (.024, "gusset bolt"), (.036, "main joint bolt")): lib(f"b{d}", n, bolt(d), "galv" if d < .03 else "machined")
    G = [box(.005, .8, .032, (x, 0, -.016), 0) for x in np.linspace(-.48, .48, 25)]+[box(1., .006, .008, (0, y, -.004), 0) for y in np.linspace(-.35, .35, 8)]+[box(1., .006, .04, (0, y, -.02), 0) for y in (-.4, .4)]+[box(.006, .8, .04, (x, 0, -.02), 0) for x in (-.497, .497)]
    lib("grate", "walkway grating panel", join(*G), "galv")
    c = lambda p, q, r: rod(p, q, r, 8, 0); H = [c((0, 0, 0), (0, 0, 1.05), .021), c((-.75, 0, 1.05), (.75, 0, 1.05), .021), c((-.75, 0, .55), (.75, 0, .55), .017), box(1.5, .006, .10, (0, 0, .07), 0), box(.12, .09, .012, (0, 0, .006), .002)]
    lib("railing", "handrail with kick plate", join(*H), "galv", "B"); lib("railing_w", "white handrail with kick plate", join(*H), "paint_white", "B")
    lib("tread", "saw-tooth grating step", join(*[box(.006, .74, .030, (x, 0, .10+.36*(x+.14)), 0) for x in np.linspace(-.12, .12, 7)], *[move(prism([(-.14, 0), (.14, 0), (.14, .20), (-.14, .10)], .01), T(0, y, 0)@Rot("x", 90)) for y in (-.37, .38)], box(.012, .76, .05, (.14, 0, .18), 0), box(.05, .76, .04, (0, 0, .02), 0)), "galv", "B")
    lib("link", "cable chain link", join(*[move(stadium(.11, .038, .008), T(0, 0, z)) for z in (-.13, .122)], *[box(.02, .05, .25, (x, 0, 0), .003) for x in (-.03, .03)], *[cyl(.013, .012, 8, z, 0) for z in (-.142, .13)]), "plastic")
    lib("clip", "pipe clamp bar", join(box(.50, .03, .012, (0, 0, .055), .002), box(.50, .03, .012, (0, 0, -.06), .002), *[move(cyl(.007, .15, 8, -.075, 0), T(x, 0, 0)) for x in (-.23, 0, .23)]), "galv")
    lib("fit", "hose end fitting", join(cyl(.046, .05, 14, .06), prism(circle(.052, 6), .045, .015), cyl(.036, .10, 14, .10), cyl(.03, .03, 12, -.012)), "steel")
    lib("fitbig", "big hose collar", join(cyl(.17, .10, 24, 0), cyl(.145, .24, 24, .08), *[move(bolt(.018), polar(45*k, .148, .10)) for k in range(8)]), "steel")
    for r in (.36, .27, .25): lib(f"ring{r}", "tube splice weld", rev([(r-.004, -.022), (r+.006, -.018), (r+.010, 0), (r+.006, .018), (r-.004, .022)], 36), "weld")
    lib("strap", "half-round joint strap", rev([(.355, -.06), (.385, -.06), (.385, .06), (.355, .06)], 28, 15, 165), "paint_black", "B")
    lib("lamp", "floodlight", join(box(.16, .30, .22, (0, 0, .04), .02), *[box(.02, .28, .008, (-.09, 0, z), 0) for z in (-.02, .02, .06, .10)], box(.03, .34, .02, (0, 0, -.11), .003), box(.02, .012, .20, (0, .165, -.02), 0), box(.02, .012, .20, (0, -.165, -.02), 0)), "paint_grey"); lib("lens", "floodlight glass", box(.012, .26, .18, (.083, 0, .04), .003), "lamp")
    lib("cam", "camera in its housing", join(box(.26, .11, .11, (0, 0, 0), .012), box(.32, .13, .012, (.02, 0, .066), .002), cyl(.02, .09, 8, -.14), move(cyl(.045, .04, 16), T(.13, 0, 0)@Rot("y", 90))), "paint_white", "B"); lib("camlens", "camera window", move(cyl(.036, .008, 16), T(.168, 0, 0)@Rot("y", 90)), "glass")
    lib("jbox", "junction box", join(box(.12, .42, .52, (.06, 0, 0), .012), box(.012, .44, .54, (.126, 0, 0), .003), *[move(cyl(.018, .05, 10), T(.06, y, -.31)) for y in (-.13, -.04, .05, .14)], *[move(bolt(.008), T(.132, sy*.19, sz*.24)@Rot("y", 90)) for sy in (-1, 1) for sz in (-1, 1)], box(.02, .03, .10, (.14, .15, 0), .004)), "paint_grey"); lib("label", "data plate", box(.004, .16, .09, (.002, 0, 0), 0), "plate"); lib("sign", "warning plate", box(.005, .24, .24, (.002, 0, 0), 0), "yellow")
    lib("valve", "valve block with solenoids", join(box(.16, .62, .16, (.08, 0, 0), .012), *[box(.09, .07, .11, (.08, y, .13), .008) for y in np.linspace(-.24, .24, 6)], *[move(cyl(.024, .12, 10), T(.08, y, .18)) for y in np.linspace(-.24, .24, 6)], *[move(cyl(.018, .06, 10), T(.08, y, -.14)) for y in np.linspace(-.26, .26, 8)]), "machined")
    lib("gus", "gusset plate", plate(.62, .46, .022), "paint_black"); lib("gus_c", "carriage gusset plate", plate(.80, .62, .025), "paint_tower"); lib("rung", "ladder rung", move(cyl(.013, .40, 8, -.2, 0), Rot("x", 90)), "galv")
    lib("tie", "cable tie", torus(.055, .006, 14, 5), "cable")

def hose(b, name, pts, r, mat="rubber", both=True, n=10):
    b.one(name, sweep(circle(r, n), pts), mat, "D", both); P = np.asarray(pts, float); k = "fit" if r < .08 else "fitbig"
    b.put(k, [fr(P[0], P[1]-P[0]), fr(P[-1], P[-2]-P[-1])], both)

RB = dict(y=6.15, w=.80, z0=63.20, z1=64.20, x0=-5.2, x1=17.3)         # box beam that carries the catch rail
TCY, TCZ, CR = 9.5, 65.70, .36; TC = [V(-2.9, TCY, TCZ), V(14.6, TCY, TCZ), V(17.75, 6.75, 63.9)]        # outer top chord: beyond the fins' tips (r 8.87)
BCY, BCZ = 8.0, 59.6; BC = [V(-1.9, BCY, BCZ), V(10., BCY, BCZ), V(13.4, 7.4, 57.7), FOOT]              # bottom chord, its bend down, and the long strut it runs into

def arm(b):
    w, z0, z1, y0 = RB["w"], RB["z0"], RB["z1"], RB["y"]; yi, yo = y0-w/2, y0+w/2; zm = (z0+z1)/2
    b.one("outer top chord", pipe(TC, CR, .8, 32, 5), "paint_black", "B"); b.one("bottom chord", pipe(BC, CR, .5, 32, 5), "paint_black", "B")
    for p in (TC[0], BC[0]): b.one("chord end plate", move(join(cyl(CR+.035, .05, 36), torus(CR+.004, .016, 36, 6)), aim(p, p+V(-1, 0, 0))), "paint_black", "B")
    b.put("ring0.36", [fr((x, TCY, TCZ), (1, 0, 0)) for x in np.arange(-.5, 14, 3.05)]+[fr((x, BCY, BCZ), (1, 0, 0)) for x in (.9, 3.1, 7.2, 9.4)]+[fr(BC[2]+(BC[3]-BC[2])*t, BC[3]-BC[2]) for t in (.06, .3, .55, .8)])
    b.put("strap", [fr((x, BCY, BCZ), (1, 0, 0), (0, 1, 0)) for x in (3.4, 3.75, 9.1, 9.6)]+[fr((x, TCY, TCZ), (1, 0, 0), (0, -1, 0)) for x in (2.0, 2.8, 6.9, 7.7)])
    # rail beam: four plates, ribs, flanges
    lx = RB["x1"]-RB["x0"]; xc = (RB["x1"]+RB["x0"])/2
    for n_, me in (("rail beam web", box(lx, .035, z1-z0-.08, (xc, yi+.05, zm), .004)), ("rail beam web", box(lx, .035, z1-z0-.08, (xc, yo-.05, zm), .004)), ("rail beam flange", box(lx, w+.16, .04, (xc, y0, z0+.02), .006)), ("rail beam flange", box(lx, w+.16, .04, (xc, y0, z1-.02), .006))): b.one(n_, me, "paint_black", "B")
    xs = np.arange(RB["x0"]+.25, RB["x1"], .62); hh = (z1-z0)/2
    b.lib("rib", "rail beam rib", prism([(-hh+.04, 0), (-hh+.04, .10), (-hh+.10, .10), (0, .075), (hh-.10, .10), (hh-.04, .10), (hh-.04, 0)], .018, 0, (), True), "paint_black", "C", False)
    b.put("rib", [fr((x, yo-.034, zm), (-1, 0, 0)) for x in xs]+[fr((x, yi+.034, zm), (1, 0, 0)) for x in xs])
    b.lib("diaph", "rail beam diaphragm", prism([(-.46, -w/2+.07), (.46, -w/2+.07), (.46, w/2-.07), (-.46, w/2-.07)], .02, 0, [circle(.22, 20)]), "paint_black", "D"); b.put("diaph", [fr((x, y0, zm), (1, 0, 0)) for x in (RB["x0"]+.12, 4., 9., 14.)])
    for z in (63.42, 63.70, 63.98): b.one("bright strap across the beam's end", box(.03, w+.10, .09, (RB["x0"]-.012, y0, z), .008), "steel", "B")
    b.put("b0.024", [fr((RB["x0"]-.027, y0+s*.40, z), (-1, 0, 0)) for s in (-1, 1) for z in (63.42, 63.70, 63.98)])
    b.lib("cover", "access cover with screws", join(plate(.34, .42, .012, .1), *[move(bolt(.010), T(sx*.13, sy*.17, .012)) for sx in (-1, 1) for sy in (-1, 0, 1)]), "paint_black"); b.put("cover", [fr((x+.31, yo-.032, 63.72), (0, 1, 0)) for x in xs[2::4]])
    # catch rail on damped carriers
    n = 17; pit = 1.30; X = [RB["x0"]+.75+pit*i for i in range(n)]
    b.lib("rail", "catch rail length", box(pit-.012, .50, .14, (0, 0, .07), .018), "steel", "B"); b.put("rail", [T(x, y0, 64.56) for x in X]); b.lib("railf", "catch rail side bar", box(pit-.03, .07, .04, (0, 0, .02), .005), "machined"); b.put("railf", [T(x, y0+s*.285, 64.56) for x in X for s in (-1, 1)]); b.put("b0.016", [T(x+d, y0+s*.285, 64.60) for x in X for d in (-.5, -.17, .17, .5) for s in (-1, 1)])
    b.lib("carrier", "rail carrier", join(box(.46, .56, .05, (0, 0, .335), .008), box(.50, .66, .03, (0, 0, .015), .006), *[box(.03, .5, .10, (x, 0, .27), .004) for x in (-.16, .16)]), "cast"); b.lib("damp", "damper pad stack", join(*[box(.36, .46, .028, (0, 0, .05+.045*i), .006) for i in range(5)]), "rubber"); b.lib("shim", "damper steel plate", join(*[box(.40, .50, .012, (0, 0, .073+.045*i), .002) for i in range(4)]), "steel")
    cx = [x+d for x in X for d in (-.33, .33)]; b.put("carrier", [T(x, y0, 64.20) for x in cx]); b.put("damp", [T(x, y0, 64.20) for x in cx]); b.put("shim", [T(x, y0, 64.20) for x in cx]); b.put("b0.024", [T(x+dx, y0+s*.29, 64.23) for x in cx for dx in (-.2, .2) for s in (-1, 1)])
    # drive screw along the outer top edge, motor and belt cover
    ys = yo+.14; bxs = np.arange(-3.5, 15.7, 1.6); b.one("rail drive screw", move(rev([(0, 0)]+[(.036+.010*(i % 2), .06*i) for i in range(1, 320)]+[(0, 19.2)], 10), fr((-3.6, ys, 64.34), (1, 0, 0))), "machined"); b.lib("bear", "drive screw bearing block", join(box(.12, .16, .16, (0, 0, 0), .02), box(.16, .20, .03, (0, 0, -.09), .004), move(cyl(.075, .16, 18, -.08), Rot("y", 90))), "cast"); b.put("bear", [T(x, ys, 64.34) for x in bxs]); b.put("b0.016", [T(x+.065*s, ys+.085*t, 64.265) for x in bxs for s in (-1, 1) for t in (-1, 1)])
    b.lib("sbr", "drive screw bracket", prism([(0, 0), (0, .26), (-.05, .26), (-.34, 0)], .03, 0, (), True), "paint_black", "D", False); b.put("sbr", [fr((x, yo-.034, 64.235), (-1, 0, 0)) for x in bxs])
    b.one("rail drive motor", join(move(cyl(.16, .50, 28, 0, .02), fr((15.7, ys, 64.36), (1, 0, 0))), move(cyl(.20, .05, 28), fr((15.65, ys, 64.36), (1, 0, 0))), *[move(tube(.158, .185, .012, 28), fr((15.8+.045*i, ys, 64.36), (1, 0, 0))) for i in range(8)], box(.18, .16, .12, (15.95, ys, 64.58), .02)), "paint_grey"); b.one("belt cover", box(.10, .46, .42, (15.55, ys-.03, 64.38), .03), "yellow")
    b.one("tip drum drive", join(move(cyl(.20, .62, 28, -.31, .02), fr((-4.55, y0+.1, 64.92), (0, 1, 0))), move(cyl(.25, .04, 28, -.33), fr((-4.55, y0+.1, 64.92), (0, 1, 0))), move(cyl(.25, .04, 28, .29), fr((-4.55, y0+.1, 64.92), (0, 1, 0))), *[box(.34, .04, .30, (-4.55, y0+.1+s*.36, 64.82), .01) for s in (-1, 1)]), "paint_black", "C")
    # bumper pads facing the hull
    b.lib("pad", "bumper pad", join(box(.90, .16, .60, (0, -.44, 0), .03), *[box(.90, .02, .05, (0, -.525, z), .006) for z in np.linspace(-.24, .24, 6)]), "rubber", "C", False); b.lib("padb", "bumper back frame", join(box(.96, .03, .66, (0, -.345, 0), .006), *[box(.04, .30, .5, (x, -.18, 0), .006) for x in (-.36, .36)], *[move(cyl(.055, .30, 14), T(x, -.03, z)@Rot("x", 90)) for x in (-.18, .18) for z in (-.16, .16)]), "paint_black", "C", False)
    bx = [-3.9, -2.75, -1.6, -.45, .7, 1.85, 3.0, 4.15]; b.put("pad", [T(x, yi+.035, 63.7) for x in bx]); b.put("padb", [T(x, yi+.035, 63.7) for x in bx]); b.put("b0.016", [fr((x+sx*.44, yi+.035-.36, 63.7+sz*.315), (0, -1, 0)) for x in bx for sx in (-1, 0, 1) for sz in (-1, 1)])
    # web members
    rbn = [-3.7, 1.7, 7.2, 11.6, 15.4]; tcn = [-2.45, 2.45, 7.3, 11.2, 14.2]; bcn = [V(-1.2, BCY, BCZ), V(4.6, BCY, BCZ), V(9.9, BCY, BCZ), BC[2]]; bd = [V(1, 0, 0)]*3+[unit(BC[2]-BC[1])]
    face = ("f", V(0, 0, z0), V(0, 0, 1)); web = ("f", V(0, yo-.03, 0), V(0, 1, 0)); tcc = ("c", V(0, TCY, TCZ), V(1, 0, 0), CR); fc = ("c", FOOT, V(0, 0, 1), .32); zig = lambda A: [(A[0], 0), (A[1], 0), (A[1], 1), (A[2], 1), (A[2], 2), (A[3], 2), (A[3], 3), (A[4], 3)]
    def member(name, p, q, r, tp, tq):
        d = unit(q-p); b.one(name, rod(p+d*.12, q-d*.12, r, 28), "paint_black", "B"); b.one("brace end weld", join(seat((p+q)/2, -d, r, tp), seat((p+q)/2, d, r, tq)), "weld", "C"); l = np.linalg.norm(q-p)
        if f"ring{r}" in b.lib_: b.put(f"ring{r}", [fr(p+d*l*t, d) for t in (.33, .66)])
    b.lib("pad_rb", "brace seat plate", plate(.74, .95, .03), "paint_black"); b.put("pad_rb", [fr((x, y0+.05, z0-.030), (0, 0, 1), (0, 1, 0)) for x in rbn])
    for x, k in zig(rbn): member("inner brace", bcn[k], V(x, y0+.05, z0+.12), .27, ("c", bcn[k], bd[k], CR), face)
    for x, k in zig(tcn): member("outer brace", bcn[k], V(x, TCY, TCZ), .25, ("c", bcn[k], bd[k], CR), tcc)
    for x in tcn: member("top cross tube", V(x, yo-.15, 63.62), V(x, TCY, TCZ), .16, web, tcc)
    for a, c in ((2.75, 6.9), (10.8, 7.7), (11.6, 13.9)): member("top plane diagonal", V(a, yo-.15, 63.62), V(c, TCY, TCZ), .13, web, tcc)
    member("tip raker", TC[0]+V(.3, 0, 0), V(-4.6, yo-.2, 63.75), .22, tcc, web); member("tip raker", BC[0]+V(.6, 0, 0), V(-4.75, y0, z0+.12), .22, ("c", bcn[0], bd[0], CR), face)
    member("long strut", FOOT+V(0, 0, .15), V(14.6, y0, z0+.12), .27, fc, face); member("long strut", FOOT+V(0, 0, .25), TC[2]+V(-.2, .1, 0), .27, fc, ("c", TC[2], TC[2]-TC[1], CR))
    # hinge castings: a big one at the top, the struts' foot below
    knuckle(b, 63.70, 1.0); knuckle(b, FOOT[2]-.05, .9)
    ho = [(HX+.42*math.cos(rad(t)), HY+.42*math.sin(rad(t))) for t in range(-90, 91, 15)]; pl = lambda t0, t1: prism([(17.1, yo), (17.1, yi), (HX-.1, HY-.42)]+ho+[(HX-.1, HY+.42)], t1-t0, t0, [circle(.19, 24, (HX, HY))])
    b.one("hinge casting plate", join(pl(64.13, 64.20), pl(63.20, 63.27)), "paint_black", "C"); b.one("hinge casting web", join(bar((17.1, yi+.05, 63.7), (HX-.3, HY-.32, 63.7), .05, .88), bar((17.1, yo-.05, 63.7), (HX-.3, HY+.34, 63.7), .05, .88), bar((17.1, y0, 63.7), (HX-.35, HY, 63.7), .04, .88)), "paint_black", "C"); b.put("b0.036", [T(x, HY+(y0-HY)*(HX-x)/2.4+s*(.10+.08*(HX-x)), 64.20) for x in np.arange(17.3, 18.8, .25) for s in (-1, 1)])
    b.one("strut foot casting", move(rev([(0, -.62), (.32, -.62), (.52, -.52), (.52, -.43), (.34, -.25), (.34, .50), (.28, .56), (0, .56)], 32), T(*FOOT)), "paint_black", "B"); b.put("b0.036", [T(*(FOOT-V(0, 0, .43)))@polar(30*k+15, .43) for k in range(12)]); b.one("foot link plate", join(*[box(.5, .5, .07, (19.2, HY+.04, FOOT[2]-.05+s*.30), .01) for s in (-1, 1)]), "paint_black", "C")
def knuckle(b, z, h):
    b.one("hinge knuckle", move(rev([(.185, -h/2), (.40, -h/2), (.43, -h/2+.04), (.43, h/2-.04), (.40, h/2), (.185, h/2)], 40), T(HX, HY, z)), "cast", "C"); b.one("hinge pin", move(cyl(.18, h+.62, 32, -h/2-.31, .02), T(HX, HY, z)), "machined"); b.one("hinge bearing plate", join(move(tube(.19, .40, .03, 36, h/2+.004), T(HX, HY, z)), move(tube(.19, .40, .03, 36, -h/2-.034), T(HX, HY, z))), "brass")
    b.one("hinge pin cap", join(move(cyl(.27, .06, 32, h/2+.20), T(HX, HY, z)), move(cyl(.27, .06, 32, -h/2-.26), T(HX, HY, z))), "steel"); b.put("b0.024", [T(HX, HY, z+h/2+.26)@polar(45*k, .22) for k in range(8)]+[T(HX, HY, z-h/2-.26)@Rot("x", 180)@polar(45*k, .22) for k in range(8)]); b.one("grease nipple", move(join(cyl(.012, .05, 8), move(ball(.016, 8), T(0, 0, .055))), T(HX, HY, z+h/2+.26)), "brass")

def carriage(b):
    for z, h in ((63.70, 1.0), (FOOT[2]-.05, .9)):
        for s in (-1, 1): b.one("carriage hinge lug", prism([(18.95, 4.62), (20.0, 4.62)]+[(HX+.42*math.cos(rad(t)), HY+.42*math.sin(rad(t))) for t in range(0, 181, 15)], .14, z+s*(h/2+.12)-.07, [circle(.185, 24, (HX, HY))]), "cast", "D")
    XF, XB = 19.05, 20.42; YP = 4.45; b.lib("stiff", "girder stiffener", box(.012, .135, 1.04, (0, 0, 0), .002), "paint_tower", "C")
    # deep girders across at five levels
    for z, h in ((C0+.6, 1.2), (52.0, .7), (57.0, .7), (61.6, .7), (C1-.62, 1.2)):
        for x in (XF, XB): b.one("carriage girder", move(beam_i(h, .30, .022, .035, 2*YP-.4), fr((x, -YP+.2, z), (0, 1, 0), (1, 0, 0))), "paint_tower", "C", False)
        b.put("stiff", [T(x+s*.08, y, z)@S(1, 1, 1)@np.diag([1, 1, (h-.09)/1.04, 1])@Rot("z", 90) for x in (XF, XB) for s in (-1, 1) for y in np.arange(-3.9, 4.0, .65)], False)
    for x in (XF, XB):                                # posts, X braces, gussets with blocks of bolts
        b.one("carriage post", box(.42, .42, C1-C0-.1, (x, YP, (C0+C1)/2), .03), "paint_tower", "C")
        b.one("carriage middle post", box(.24, .24, C1-C0-2.4, (x, 1.5, (C0+C1)/2), .02), "paint_tower", "C")
        for za, zc in ((48.3, 51.6), (52.4, 56.6), (57.4, 61.2), (62.0, 65.3)):
            for ya, yc in ((1.65, 4.2), (4.2, 1.65)): b.one("carriage diagonal", bar((x+(.02 if ya < yc else -.10), ya, za), (x+(.02 if ya < yc else -.10), yc, zc), .16, .10, (1, 0, 0)), "paint_tower", "C")
            s = -1 if x == XF else 1
            for y, z in ((4.2, za+.12), (4.2, zc-.12), (1.62, za+.12), (1.62, zc-.12)): M = fr((x+s*.215, y, z), (s, 0, 0)); b.put("gus_c", M@Rot("z", 90)); blk = [M@T(i*.085, j*.085+d, .025) for i in (-2, -1, 0, 1, 2) for j in (-.5, .5) for d in (-.2, .2)]; b.put("b0.024", blk)
            b.one("carriage centre diagonal", bar((x, -1.4, za), (x, 1.4, zc), .14, .10, (1, 0, 0)), "paint_tower", "C", False)
    for z in np.arange(C0+.35, C1, 2.7):
        for y in (YP, 1.5): b.one("carriage tie beam", box(XB-XF-.22, .16, .20, ((XF+XB)/2, y, z), .015), "paint_tower", "D")
    # roller sets on the tower's rails
    b.lib("roller", "guide roller", rev([(.05, -.14), (.17, -.14), (.185, -.125), (.185, .125), (.17, .14), (.05, .14)], 28), "machined", "D"); b.lib("rpin", "roller pin", join(cyl(.05, .46, 16, -.23), cyl(.08, .03, 12, .20), cyl(.08, .03, 12, -.23)), "steel"); b.lib("rside", "roller side plate", prism([(-.62, -.10), (-.50, -.16), (.50, -.16), (.62, -.10), (.62, .08), (.3, .22), (-.3, .22), (-.62, .08)], .035, 0, [circle(.052, 14, (-.40, 0)), circle(.052, 14, (.40, 0))]), "cast")
    b.lib("rside2", "edge roller", rev([(.03, -.05), (.10, -.05), (.10, .05), (.03, .05)], 20), "machined")
    for z in (48.6, 51.0, 56.2, 60.2, 65.6):
        xr = RAILF-.187
        for dz in (-.40, .40): b.put("roller", fr((xr, 6., z+dz), (0, 1, 0))); b.put("rpin", fr((xr, 6., z+dz), (0, 1, 0)))
        b.put("rside", [fr((xr, 6.-.20, z), (0, 1, 0)), fr((xr, 6.+.165, z), (0, 1, 0))]); b.put("b0.036", [fr((xr-.13, 6.2, z+d), (0, 1, 0)) for d in (-.12, .12)])
        b.one("roller bracket", join(bar((19.95, YP+.15, z), (xr-.24, 5.78, z), .10, .34), box(.10, .50, .40, (xr-.26, 6.0, z), .012), bar((19.95, YP+.15, z-.75), (xr-.26, 5.85, z-.14), .08, .10), bar((19.2, YP+.15, z), (xr-.26, 5.80, z+.05), .08, .10)), "paint_tower", "D"); b.put("b0.024", [fr((xr-.315, 6.+dy, z+dz), (-1, 0, 0)) for dy in (-.17, 0, .17) for dz in (-.14, .14)])
    # rope sheave blocks at the top: a rope comes down at y .5, round the sheave and up at y 1.5
    b.lib("sheave", "rope sheave", rev([(.07, -.05), (.12, -.055), (.13, -.02), (.40, -.02), (.42, -.055), (.54, -.055), (.53, -.03), (.487, -.012), (.487, .012), (.53, .03), (.54, .055), (.42, .055), (.40, .02), (.13, .02), (.12, .055), (.07, .05)], 44), "cast", "C"); zs = C1-.75
    for s in (-1, 1):
        y = s*1.0; b.put("sheave", fr((20.1, y, zs), (1, 0, 0)), False); b.one("sheave block cheek", join(*[move(prism([(-.62, -.16), (-.62, .16), (-.1, .40), (.14, .40), (.36, .16), (.36, -.16), (.14, -.40), (-.1, -.40)], .03), fr((20.1+d, y, zs), (1, 0, 0))) for d in (-.12, .09)]), "yellow", "D", False); b.one("sheave pin", move(join(cyl(.07, .40, 20, -.20), cyl(.11, .03, 20, .17), cyl(.11, .03, 20, -.20)), fr((20.1, y, zs), (1, 0, 0))), "machined", "D", False)
        b.one("hoist rope", pipe([(20.1, y-.5, 67.0), (20.1, y-.5, zs)]+[(20.1, y-.5*math.cos(t), zs-.5*math.sin(t)) for t in np.linspace(.15, math.pi-.15, 14)]+[(20.1, y+.5, zs), (20.1, y+.5, 67.0)], .022, .01, 10, 2), "wire", "C", False); b.one("sheave block hanger", join(bar((20.1, y-.0, zs-.55), (20.1, y, zs-.95), .20, .20), bar((XF, y, zs-.95), (XB, y, zs-.95), .22, .26)), "paint_tower", "D", False); b.put("b0.036", [fr((20.1-.12, y+dy, zs-.5), (-1, 0, 0)) for dy in (-.1, .1)], False)

def run(b, name, pts, r, mat, step=1., both=True, up=(0, 0, 1), start=.3, bend=None, clampmat="galv", n=12):      # a pipe on saddles; the saddles' feet stand away from 'up'
    key = f"cl{r}"; b.lib_.get(key) or b.lib(key, "pipe saddle", clamp(r, .03+.1*r, .04), clampmat); path = smooth(pts, bend or max(.12, 3*r)); b.one(name, sweep(circle(r, n), path), mat, "D", both); b.put(key, march(path, step, start, up), both)
def deck(b, p, q, key="railing", sides=(-1, 1), z=0., both=True, wide=.8, rows=1, rail=True):      # grating between p and q, handrails along its edges
    p, q = np.asarray(p, float), np.asarray(q, float); d = q-p; l = np.linalg.norm(d); n = max(1, round(l/1.)); up = unit(np.cross(d, np.cross(V(0, 0, 1), d))); k = max(1, round(l/1.5))
    F = [fr(p+d*(i+.5)/n, up, d)@T(0, (j-(rows-1)/2)*.81, 0)@np.diag([l/n/1.004, 1, 1, 1]) for i in range(n) for j in range(rows)]; b.put("grate", F, both)
    if rail: b.put(key, [fr(p+d*(i+.5)/k, V(0, 0, 1), d)@T(0, s*(wide*rows/2+.01), 0)@np.diag([l/k/1.5, 1, 1, 1]) for i in range(k) for s in sides], both)
def ladder(b, x, y, z0, z1, d=(1, 0, 0), both=True):    # rungs, side rails, hoops; d = which way the climber faces
    F = fr((x, y, 0), (0, 0, 1), d); b.put("rung", [F@T(0, 0, z) for z in np.arange(z0+.15, z1, .30)], both); b.one("ladder side rail", join(*[move(box(.06, .012, z1-z0, (0, s*.20, (z0+z1)/2), .002), F) for s in (-1, 1)]), "galv", "D", both)
    if "hoop" not in b.lib_: b.lib("hoop", "ladder safety hoop", rev([(.34, -.025), (.348, -.025), (.348, .025), (.34, .025)], 28, -125, 250), "galv")
    b.put("hoop", [F@T(-.22, 0, z)@Rot("z", 180) for z in np.arange(z0+2.1, z1, .75)], both)
def lampset(b, M, both=True): b.put("lamp", M, both); b.put("lens", M, both)
def camset(b, M, both=True): b.put("cam", M, both); b.put("camlens", M, both)
def cylinder(b, name, p, q, r, both=True, ext=.42, mat="paint_grey"):     # swing cylinder with rod, end lugs, ports and hoses
    p, q = np.asarray(p, float), np.asarray(q, float); l = np.linalg.norm(q-p); A = fr(p, q-p); body = l*(1-ext); b.one(name, move(join(cyl(r, body-.35, 32, .30, .015), cyl(r*1.22, .10, 32, .28), cyl(r*1.22, .16, 32, body-.10), *[cyl(r*1.08, .03, 32, .30+(body-.4)*t) for t in (.33, .66)], box(.12, .12, .10, (r+.04, 0, .5), .01), box(.12, .12, .10, (r+.04, 0, body-.25), .01)), A), mat, "C", both)
    b.one(name+", polished rod", move(cyl(r*.55, l-body-.12, 28, body, .01), A), "machined", "C", both); eye = lambda z: join(move(tube(.075, .17, .14, 28, -.07), T(0, 0, z)@Rot("y", 90)), box(.12, .22, .22, (0, 0, z+(.18 if z < .1 else -.18)), .02)); b.one(name+", end eye", move(join(eye(0), eye(l)), A), "cast", "D", both); b.one(name+", clevis pin", move(join(*[move(cyl(.073, .46, 20, -.23), T(0, 0, z)@Rot("y", 90)) for z in (0, l)]), A), "steel", "D", both)
    b.one(name+", clevis", move(join(*[move(prism([(-.17, -.05), (-.17, -.36), (.17, -.36), (.17, -.05), (.10, .13), (-.10, .13)], .05), T(s*.115-.025, 0, 0)@Rot("y", 90)@Rot("z", 90)) for s in (-1, 1)]), A), "cast", "D", both); b.one(name+", clevis", move(join(*[move(prism([(-.17, .05), (-.10, -.13), (.10, -.13), (.17, .05), (.17, .36), (-.17, .36)], .05), T(s*.115-.025, 0, l)@Rot("y", 90)@Rot("z", 90)) for s in (-1, 1)]), A), "cast", "D", both)
    b.one(name+", oil pipe", move(pipe([(r+.10, 0, .5), (r+.17, 0, .5), (r+.17, 0, body-.25), (r+.10, 0, body-.25)], .016, .05, 8), A), "steel", "D", both); b.put("b0.024", [A@T(0, 0, body+.06)@polar(45*k, r*1.03) for k in range(8)], both)

def arm_dress(b):
    y0 = RB["y"]; yi, yo = y0-RB["w"]/2, y0+RB["w"]/2; u = unit(TC[2]-TC[1])
    # saw-tooth steps, posts and lifeline on the outer top chord
    top = TCZ+CR; stp = [T(x, TCY, top-.02) for x in np.arange(-2.4, 14.2, .40)]+[fr(TC[1]+u*s+unit(np.cross(u, np.cross(V(0, 0, 1), u)))*CR*.95, unit(np.cross(u, np.cross(V(0, 0, 1), u))), u) for s in np.arange(.5, 3.6, .40)]; b.put("tread", stp)
    b.lib("post", "lifeline post", join(cyl(.022, 1.1, 10, 0, 0), box(.14, .14, .014, (0, 0, .007), .002), *[move(torus(.03, .006, 12, 5), T(0, 0, z)) for z in (.58, 1.06)]), "galv", "C"); px = np.arange(-2.6, 14.4, 1.55); b.put("post", [T(x, TCY+.30, top-.165) for x in px])
    for z in (.58, 1.06): b.one("lifeline", sweep(circle(.007, 6), sum([droop((x, TCY+.30, top-.165+z), (x+1.55, TCY+.30, top-.165+z), .025, 5) for x in px[:-1]], [])), "wire", "C")
    # inner walkway toward the root
    deck(b, (5.6, yi-.50, 63.75), (16.6, yi-.50, 63.75), sides=(-1,)); b.lib("wbr", "walkway bracket", prism([(0, 0), (0, .92), (-.08, .92), (-.42, 0)], .03, 0, (), True), "paint_black"); b.put("wbr", [fr((x, yi+.034, 63.71), (1, 0, 0)) for x in np.arange(5.7, 16.7, 1.24)])
    # pipe ladders on two outer braces
    b.lib("stand", "pipe ladder bracket", join(box(.56, .035, .035, (0, 0, .17), .004), box(.03, .03, .20, (-.20, 0, .07), .003), box(.03, .03, .20, (.20, 0, .07), .003), *[move(torus(.022, .005, 10, 5), T(x, 0, .20)@Rot("x", 90)) for x in np.linspace(-.22, .10, 5)]), "galv", "B")
    for p, q in ((V(-1.2, BCY, BCZ), V(2.45, TCY, TCZ)), (V(4.6, BCY, BCZ), V(7.3, TCY, TCZ)), (V(-3.7, y0, 63.2), V(-1.2, BCY, BCZ))):
        d = unit(q-p); l = np.linalg.norm(q-p); s = unit(np.cross(d, V(0, 1, 0))); o = unit(np.cross(s, d)); o = o if o[1] > 0 else -o; g = lambda a, e, h: p+d*a+s*e+o*(.25+h)
        for i, e in enumerate(np.linspace(-.22, .10, 5)): b.one("small pipe up the brace", pipe([g(.25, e+.3, -.1+.02*i), g(.42+.05*i, e, .10), g(.55+.05*i, e, .20), g(l-.55-.05*i, e, .20), g(l-.40-.04*i, e, .10), g(l-.30, e-.3, -.02)], .014, .10, 8, 5), "steel", "B")
        b.one("tan pipe up the brace", pipe([g(.35, .5, .02), g(.50, .19, .22), g(l-.60, .19, .22), g(l-.45, .45, .06)], .034, .15, 12), "brass", "B"); b.put("stand", [fr(p+d*a+o*.25, o, s) for a in np.arange(.75, l-.5, .78)])
    # pipes and cable tray along the beam's outer side
    for z, rr, i in zip((63.32, 63.42, 63.52, 63.62), (.028, .028, .020, .036), range(4)): run(b, "hydraulic pipe on the beam", [(16.6, yo+.112+rr, z), (-3.9+.3*i, yo+.112+rr, z), (-3.9+.3*i, yo-.02, z)], rr, "steel", 1.24, up=(0, 1, 0), start=.45)
    b.one("cable tray under the beam", join(box(18.9, .30, .012, (6.15, y0-.50, 63.08), 0), box(18.9, .010, .09, (6.15, y0-.65, 63.115), 0), box(18.9, .010, .09, (6.15, y0-.35, 63.115), 0)), "galv", "D"); g = np.random.default_rng(4)
    for i in range(7): b.one("cable in the tray", sweep(circle((.018, .024, .014)[i % 3], 7), [(x, y0-.62+.038*i+.008*g.normal(), 63.108+.006*abs(g.normal())) for x in np.linspace(-3.2, 15.5, 34)]), ("cable", "cable", "red", "cable", "rubber", "cable", "paint_grey")[i], "D")
    b.lib("trayh", "cable tray hanger", join(box(.03, .34, .02, (0, 0, -.018), .002), *[box(.03, .012, .15, (0, s*.17, .055), 0) for s in (-1, 1)]), "galv"); b.put("trayh", [T(x, y0-.50, 63.085) for x in np.arange(-2.8, 15.5, 1.1)])
    # boxes, valves, plates and lamps along the beam
    F = lambda x, z, off=.10: fr((x, yo+off, z), (0, 0, 1), (0, 1, 0)); b.lib("bkt", "equipment backing plate", box(.012, .5, .62, (0, 0, 0), .002), "galv"); jx = [-2.0, .5, 3.6, 6.0, 9.0, 12.4]; b.put("jbox", [F(x, 62.72, -.1) for x in jx]); b.put("bkt", [F(x, 62.86, -.108)@S(1, 1, 1.3) for x in jx]); b.put("label", [F(x, 62.78, .034) for x in jx]); b.put("valve", [F(x, 62.80, -.1) for x in (1.5, 8.0, 13.4)]); b.put("bkt", [F(x, 62.92, -.108)@S(1, 1.4, 1.1) for x in (1.5, 8.0, 13.4)]); b.put("sign", [F(x, 63.85, .012) for x in (-4.3, 5.3, 10.5)])
    for x in (1.5, 8.0, 13.4):
        for k, y in enumerate(np.linspace(-.26, .26, 8)): b.one("control pipe", pipe([(x-y, yo-.01, 62.60), (x-y, yo-.01, 62.45-.02*k), (x-y+.9, yo+.02+.02*k, 62.42-.02*k), (x-y+1.1, yo+.20, 63.30)], .010, .07, 7, 4), "steel", "D")
    for x0 in (RB["x0"]+.27, RB["x0"]+.89, RB["x0"]+1.51): b.one("warning stripe", join(*[move(prism([(0, 0), (.09, 0), (.27, .62), (.18, .62)], .005), T(x0+.02+.16*i, yo-.033, 63.40)@Rot("x", 90)@T(0, 0, -.005)) for i in range(2)]), "yellow", "C")
    lampset(b, [fr((x, yi+.10, 63.06), (0, -.35, 1), (0, -1, -.35)) for x in (-3., 5.2, 11.)]+[fr((x, TCY, TCZ-CR-.12), (0, .3, 1), (0, 1, -.3)) for x in (.2, 5.2, 9.4)])
    # camera masts
    for x in (3.1, 12.8):
        b.one("camera mast", join(box(.34, .30, .03, (x, TCY-.05, top), .004), move(cyl(.055, 2.3, 16), T(x, TCY-.05, top)), move(cyl(.035, .5, 12), T(x, TCY-.05, top+2.25)), *[box(.36, .05, .05, (x-.12, TCY-.05, top+z), .006) for z in (1.35, 1.75, 2.15)]), "paint_white", "B"); camset(b, [T(x-.30, TCY-.05, top+z+.16)@Rot("z", a) for z, a in ((1.35, 200), (1.75, 250), (2.15, 170))]); lampset(b, T(x+.05, TCY+.10, top+2.62)@Rot("z", -120)); b.put("b0.024", [T(x+sx*.13, TCY-.05+sy*.11, top+.015) for sx in (-1, 1) for sy in (-1, 1)]); b.put("jbox", fr((x+.06, TCY-.05, top+.75), (0, 0, 1), (1, 0, 0))@S(.7)); b.one("mast cable", pipe([(x+.075, TCY+.02, top+2.2), (x+.075, TCY+.02, top+.1), (x+.4, TCY+.2, top-.12)], .014, .1, 7), "cable")
    # caged platform hanging in the truss, a pale cylinder under it
    P = V(7.3, 7.74, 61.95); deck(b, P-V(.75, 0, 0), P+V(.75, 0, 0)); b.put("railing", [fr(P+V(s*.76, 0, 0), (0, 0, 1), (0, 1, 0))@np.diag([.80/1.5, 1, 1, 1]) for s in (-1, 1)]); b.one("platform frame", join(*[bar(P+V(-.78, s*.42, -.07), P+V(.78, s*.42, -.07), .06, .10) for s in (-1, 1)], *[bar(P+V(x, -.42, -.07), P+V(x, .42, -.07), .06, .10) for x in (-.76, 0, .76)], *[bar(P+V(sx*.74, sy*.40, -.05), V(7.3+sx*.10, 7.74+sy*.05, 64.52), .05, .05) for sx in (-1, 1) for sy in (-1, 1)]), "paint_white", "B")
    b.one("pale cylinder under the platform", move(join(cyl(.24, 1.45, 32, -1.60, .02), cyl(.27, .06, 32, -.16), cyl(.27, .05, 32, -1.0), cyl(.10, .5, 20, -2.08), move(tube(.05, .11, .10, 20, -.05), T(0, 0, -2.16)@Rot("y", 90))), T(*P)), "paint_white", "B"); b.put("jbox", fr(P+V(-.2, -.33, .5), (0, 0, 1), (0, 1, 0))); hose(b, "platform hose", droop(P+V(.3, .2, -.2), (8.9, 8.1, 60.05), .5), .03)
    # hinged stabiliser link under the tip, with its long black strut
    a, e = V(-1.45, BCY, BCZ-.62), V(-1.0, 5.9, 55.6); d = unit(e-a); A = fr(a, e-a, (-1, 0, 0)); l = np.linalg.norm(e-a); b.one("stabiliser link", move(join(*[box(.05, .05, l, (sx*.15, sy*.15, l/2), .006) for sx in (-1, 1) for sy in (-1, 1)], *[box(.34, .34, .05, (0, 0, z), .006) for z in np.linspace(.05, l-.05, 9)], box(.20, .20, l-.1, (0, 0, l/2), .02)), A), "paint_black", "B"); b.put("jbox", [A@T(.16, 0, z)@S(.8) for z in (.8, 1.7, 3.2)]+[A@Rot("z", 90)@T(.16, 0, z)@S(.7) for z in (1.2, 2.6)])
    b.one("link hinge", join(box(.5, .5, .20, tuple(a+V(0, 0, .22)), .02), move(cyl(.09, .62, 20, -.31), fr(a, (0, 1, 0))), *[box(.34, .05, .36, (a[0], a[1]+s*.23, a[2]+.02), .01) for s in (-1, 1)]), "cast", "C"); b.one("link foot", join(move(join(box(.46, .46, .10, (0, 0, .03), .015), cyl(.10, .30, 18, .05), box(.30, .60, .10, (0, 0, .36), .02), *[cyl(.05, .20, 12, .36) for _ in range(1)]), A@T(0, 0, l))), "cast", "C"); f = V(3.6, BCY, BCZ-.48); m_ = a+d*2.9; cylinder(b, "link strut", f, m_+V(.24, 0, 0), .15, ext=.25, mat="paint_black"); b.one("strut saddle", box(.7, .5, .12, (3.6, BCY, BCZ-.36), .02), "cast", "D"); b.put("b0.036", [T(3.6+sx*.28, BCY+sy*.19, BCZ-.30) for sx in (-1, 1) for sy in (-1, 1)])
    for k in range(4): b.one("red cable at the link" if k % 2 else "black cable at the link", pipe([a+V(.6, .2+.06*k, .35), a+V(.42, .28, -.05-.1*k), a+d*.7+V(.24, .10+.04*k, 0), a+d*(2.2+.4*k)+V(.24, .10-.05*k, 0)], .017, .2, 8), "red" if k % 2 else "cable", "B")
    for k in range(5): b.one("pipe loop under the chord", pipe([(4.9+.08*k, BCY+.30, BCZ-.12), (5.3+.08*k, BCY+.33, BCZ-.36-.03*k), (5.9+.06*k, BCY+.12, BCZ-.52-.03*k), (6.4+.1*k, BCY-.1, BCZ-.42), (6.7+.1*k, BCY-.25, BCZ-.28)], .014, .2, 8), "steel", "B")
    b.lib("lug", "lifting lug", prism([(-.16, 0), (.16, 0), (.09, .22), (-.09, .22)], .035, 0, [circle(.045, 14, (0, .13))], True), "paint_black"); b.put("lug", [T(x, TCY-.18, top-.10)@Rot("x", 90) for x in (-1.6, 4.9, 9.4)])
    # splice plates of the beam, cross ties between the two faces, cable bundle along the bottom chord
    b.lib("splice", "beam splice plate with bolts", join(plate(.70, .50, .022, .06), *[move(bolt(.022), T(i*.085, s*(.07+.075*j), .022)) for i in range(-3, 4) for j in (0, 1) for s in (-1, 1)]), "paint_black", "C"); xs = np.arange(RB["x0"]+.25, RB["x1"], .62)+.31; b.put("splice", [fr((x, yo-.034, 63.70), (0, 1, 0)) for x in (xs[8], xs[18], xs[28])]+[fr((x, yi+.034, 63.70), (0, -1, 0)) for x in (xs[19], xs[29])])
    zz = lambda A: [(A[0], 0), (A[1], 0), (A[1], 1), (A[2], 1), (A[2], 2), (A[3], 2), (A[3], 3), (A[4], 3)]; bn = [V(-1.2, BCY, BCZ), V(4.6, BCY, BCZ), V(9.9, BCY, BCZ), BC[2]]; Mi = [bn[k]+(V(x, y0, 63.2)-bn[k])*.62 for x, k in zz([-3.7, 1.7, 7.2, 11.6, 15.4])]; Mo = [bn[k]+(V(x, TCY, TCZ)-bn[k])*.50 for x, k in zz([-2.45, 2.45, 7.3, 11.2, 14.2])]; b.lib("epl", "tie end plate", join(cyl(.20, .03, 24), *[move(bolt(.022), polar(60*k, .155, .03)) for k in range(6)]), "paint_black", "C")
    for i in (0, 1, 2, 5, 6, 7): d = unit(Mo[i]-Mi[i]); b.one("cross tie tube", rod(Mi[i], Mo[i], .10, 20), "paint_black", "B"); b.put("epl", [fr(Mi[i]+d*.30, d), fr(Mo[i]-d*.30, -d)])
    for i, j in ((0, 1), (1, 2), (5, 6), (6, 7)): b.one("cross tie diagonal", rod(Mi[i], Mo[j], .07, 16), "paint_black", "C")
    g = np.random.default_rng(12); bx_ = np.arange(-1.2, 9.6, .54); b.put("tie", [fr((x, BCY+.12, BCZ+CR+.045), (1, 0, 0)) for x in bx_])
    for i in range(6): b.one("cable along the bottom chord", sweep(circle(.013+.003*(i % 2), 7), [(x, BCY+.12+.026*math.cos(i*1.05)+.006*g.normal(), BCZ+CR+.045+.026*math.sin(i*1.05)+(.02 if k % 2 else 0)) for k, x in enumerate(np.linspace(-1.4, 9.7, 42))]), ("cable", "rubber", "cable", "red", "cable", "plastic")[i])
    for x0, y_ in ((1.0, TCY+.2), (6.4, TCY+.2), (-1.8, y0+.42)): b.one("loose cable under the top", sweep(circle(.014, 7), droop((x0, y_, TCZ-.32 if y_ > 9 else 63.25), (x0+2.3, y_-.1, TCZ-.33 if y_ > 9 else 63.25), .45, 16)), "cable", "C")

def carriage_dress(b):
    X0, X1 = 19.05, 20.42; xm = (X0+X1)/2; lv = [C0+1.28, 52.42, 57.42, 62.02]
    for z in lv:                                      # decks between the two frames
        b.put("grate", [T(xm, y, z)@Rot("z", 90)@np.diag([1, 1.35, 1, 1]) for y in np.arange(-3.5, 3.6, 1.0)], False); b.put("railing", [T(X0+.20, y, z)@Rot("z", 90) for y in (-3.0, -1.5, 0, 1.5, 3.0)], False)
        lampset(b, [T(xm, y, z-.32)@Rot("y", 80) for y in (.85, 3.0)])
    for z0_, z1_, y in ((lv[0], lv[1], 3.1), (lv[1], lv[2], 2.2), (lv[2], lv[3], 3.1), (lv[3], C1, 2.2)): ladder(b, 20.12, y, z0_, z1_+.2, both=False)
    # swing cylinders, two per arm, from the carriage to a lug under the rail beam and to the long strut's foot
    q = armp((13.1, 5.95, 62.66)); p = V(18.80, 1.5, 62.66); cylinder(b, "arm swing cylinder", p, q, .17); b.one("cylinder trunnion block", box(.34, .62, .62, (18.90, 1.5, 62.66), .03), "paint_tower", "D"); b.put("b0.036", [T(18.73, 1.5+sy*.24, 62.66+sz*.24)@Rot("y", -90) for sy in (-1, 1) for sz in (-1, 1)])
    lug = join(*[prism([(12.75, 5.70), (13.45, 5.70), (13.45, 6.2), (12.75, 6.2)], .04, 63.16), *[box(.05, .42, .62, (13.1+s*.20, 5.95, 62.86), .01) for s in (-1, 1)]]); b.one("cylinder lug under the beam", move(lug, np.linalg.inv(LIFT)@SWING), "paint_black", "D")
    q2 = armp(FOOT+(V(14.6, 6.15, 63.3)-FOOT)*.22+V(.1, -.25, 0)); p2 = V(18.85, 1.5, q2[2]-.1); cylinder(b, "lower swing cylinder", p2, q2, .12); b.one("cylinder trunnion block", box(.30, .5, .5, (18.93, 1.5, q2[2]-.1), .03), "paint_tower", "D")
    # cable chain in a tray, lying on its side, from the carriage to the arm
    for k, zc in enumerate((61.55, 61.95)):
        e = armp((15.9, 5.72, zc)); a = V(18.75, 3.3+.35*k, zc); c1, c2 = a+V(-2.6-.3*k, -.4, 0), e+V(-1.7, -1.7, 0); t = np.linspace(0, 1, 60)[:, None]; pts = (1-t)**3*a+3*t*(1-t)**2*c1+3*t*t*(1-t)*c2+t**3*e; M = march(pts, .11, 0, (0, 0, 1)); b.put("link", [np.c_[M_[:, 2], np.cross(M_[:3, 0], M_[:3, 2]).tolist()+[0], M_[:, 0], M_[:, 3]] for M_ in M])
        b.one("cable chain end bracket", join(box(.12, .18, .34, tuple(a+V(.05, 0, 0)), .01), box(.25, .30, .02, tuple(a+V(.12, 0, -.17)), .003)), "galv"); b.one("cable chain end bracket", join(box(.16, .16, .34, tuple(e), .01), box(.04, .04, 63.2-zc, tuple(e+V(0, 0, (63.2-zc)/2)), .005)), "galv")
    # hose loops with end fittings from a bulkhead on the carriage to one on the arm
    b.one("hose bulkhead", box(.03, 1.5, .34, (18.80, 3.55, 63.0), .005), "galv"); b.one("hose bulkhead", move(box(.9, .03, .34, (16.4, 5.72, 63.05), .005), np.linalg.inv(LIFT)@SWING), "galv")
    for i in range(9): s = V(18.78, 2.95+.15*i, 63.02+.05*(i % 2)); e = armp((16.05+.09*i, 5.70, 63.0+.05*(i % 2))); hose(b, "drooping hose", droop(s, e, .55+.10*(i % 4), 18), (.028, .036, .022)[i % 3], ("rubber", "rubber", "braid")[i % 3])
    # power packs, manifolds, boxes
    b.lib("tank", "oil tank with cooler", join(box(.70, 1.2, .75, (0, 0, .52), .03), box(.74, 1.24, .05, (0, 0, .92), .008), *[box(.60, .02, .55, (0, .64+.035*i, .5), .003) for i in range(6)], box(.60, .30, .04, (0, .72, .20), .005), cyl(.07, .14, 16, .94), *[box(.10, .10, .16, (sx*.28, sy*.5, .08), .01) for sx in (-1, 1) for sy in (-1, 1)]), "paint_grey"); b.lib("pump", "pump and motor", join(move(cyl(.17, .55, 24, 0, .02), Rot("x", 90)), move(cyl(.11, .30, 20, .55, .02), Rot("x", 90)), *[move(tube(.168, .19, .012, 24, .06+.05*i), Rot("x", 90)) for i in range(9)], box(.40, .7, .05, (0, -.35, -.20), .008), box(.14, .18, .12, (0, -.25, .22), .015)), "paint_grey")
    for z in (lv[2], lv[3]): b.put("tank", T(xm+.05, 3.3, z)); b.put("pump", [T(xm+.05, y, z+.24) for y in (2.4, 1.2)]); b.one("oil pipe on the deck", join(pipe([(xm, 2.6, z+.5), (xm-.2, 2.2, z+.6), (xm-.2, 1.0, z+.6), (xm-.2, .8, z+.02)], .025, .1, 8), pipe([(xm+.1, 2.6, z+.7), (xm+.1, 2.0, z+.75), (xm+.1, 1.0, z+.75), (xm+.1, .8, z+.02)], .025, .1, 8)), "steel")
    W = lambda y, z: fr((X0-.215, y, z), (0, 0, 1), (-1, 0, 0)); b.put("jbox", [W(YP_, z) for YP_, z in ((4.45, 49.2), (4.45, 53.6), (4.45, 58.9), (4.45, 60.3), (4.45, 64.6))]); b.put("label", [W(4.45, z)@T(.134, -.05, 0) for z in (49.2, 53.6, 58.9)]); b.put("valve", [W(4.45, z) for z in (54.9, 59.6, 62.3)]+[W(1.5, z)@T(-.09, 0, 0) for z in (55.2, 60.2, 64.2)]); b.put("sign", [W(4.45, z) for z in (50.3, 63.2)])
    for i in range(5): run(b, "pipe up the carriage post", [(X0-.26, 4.31+.065*i, C0+1.5+.1*i), (X0-.26, 4.31+.065*i, 53.1)], .018, "steel", 1.35, up=(-1, 0, 0), n=8); run(b, "pipe up the carriage post", [(X0-.26, 4.31+.065*i, 55.4), (X0-.26, 4.31+.065*i, 58.4)], .018, "steel", 1.35, up=(-1, 0, 0), n=8)
    for i in range(6): r_ = .02+.004*(i % 3); b.one("cable down the carriage", sweep(circle(r_, 7), smooth([(X1-.26, 3.85-.055*i, C1-.2), (X1-.26, 3.85-.055*i, 58.0), (X1-.22, 3.6-.06*i, 57.5), (X1-.26, 3.85-.055*i, 56.6), (X1-.26, 3.85-.055*i, C0+1.4)], .4)), ("cable", "cable", "rubber", "red", "cable", "plastic")[i])
    b.lib("ladc", "cable cleat", box(.11, .46, .03, (.03, 0, 0), .004), "galv"); b.put("ladc", [T(X1-.225, 3.71, z) for z in np.arange(C0+1.7, C1-.3, .9)])
    # caged gangways round the tower's corner, two levels
    for z in (52.0, 62.6):
        b.one("gangway bracket beam", join(box(.16, 3.6, .22, (19.62, 6.25, z-.20), .015), box(.12, 3.3, .16, (18.98, 6.3, z-.17), .012) if z > 90 else box(.12, .9, .16, (18.98, 7.45, z-.17), .012), box(1.75, .10, .16, (19.8, 7.05, z-.16), .01), box(1.75, .10, .16, (19.8, 7.85, z-.16), .01), bar((19.62, 4.7, z-1.6), (19.62, 6.6, z-.30), .10, .12)), "paint_tower", "C")
        b.put("grate", [T(19.38+i*.86, 7.45, z)@np.diag([.86, 1, 1, 1]) for i in range(2)]); b.put("railing", [T(19.75, 7.86, z)@np.diag([1.16, 1, 1, 1]), T(18.95, 7.45, z)@Rot("z", 90)@np.diag([.54, 1, 1, 1])])
        b.lib("cage", "gangway cage frame", join(*[box(.05, .05, 2.2, (0, s*.44, 1.1), .005) for s in (-1, 1)], box(.05, .93, .05, (0, 0, 2.2), .005), box(.04, .9, .04, (0, 0, 1.55), .004)), "paint_tower", "B"); b.put("cage", [T(x, 7.45, z) for x in (18.95, 19.5, 20.05, 20.6)]); b.one("gangway cage bracing", join(*[bar((x, 7.45+s*.44, z+(.2 if i % 2 else 2.15)), (x+.55, 7.45+s*.44, z+(2.15 if i % 2 else .2)), .035, .035) for i, x in enumerate((18.95, 19.5, 20.05)) for s in (-1, 1)], *[box(1.7, .04, .04, (19.78, 7.45+s*.44, z+2.2), .004) for s in (-1, 1)]), "paint_tower", "B"); lampset(b, T(19.7, 7.45, z-.42)@Rot("y", 80))
    # head frame over the rope sheaves, lower catwalk under the foot
    b.put("railing", [T(xm+dx, y, C1)@Rot("z", 90) for dx in (-.80,) for y in (-3.0, 3.0)], False); b.put("grate", [T(xm, y, C1+.03)@Rot("z", 90)@np.diag([1, 1.5, 1, 1]) for y in (-3.9, -2.9, 2.9, 3.9)], False); lampset(b, [T(18.82, y, C1-.1)@Rot("z", 180) for y in (.4, 3.4)]); camset(b, [T(18.70, 2.6, C1+.10)@Rot("z", 170)]); b.one("foot stop beam", join(box(1.5, .35, .30, (19.75, 5.55, C0+.12), .02), bar((19.4, YPOST, C0+.12), (19.4, 6.4, C0+.12), .25, .28)), "paint_tower", "C")
    # inner lattice: across the carriage at the posts and in the middle, bay by bay
    bays = ((48.3, 51.6), (52.5, 56.5), (57.5, 61.1), (62.1, 65.2))
    for za, zc in bays:
        h = (zc-za)/2
        for y in (4.45, 1.5):
            for k in (0, 1): b.one("carriage side lattice", join(bar((X0+.2, y-.05, za+h*k), (X1-.2, y-.05, za+h*(k+1)), .09, .07, (0, 1, 0)), bar((X1-.2, y+.05, za+h*k), (X0+.2, y+.05, za+h*(k+1)), .09, .07, (0, 1, 0))), "paint_tower", "C")
            b.one("carriage side strut", bar((X0+.2, y, za+h), (X1-.2, y, za+h), .12, .12), "paint_tower", "C"); b.put("gus", [fr((X0+.30, y+s*.09, za+h), (0, s, 0))@S(.6) for s in (-1, 1)]); b.put("b0.016", [fr((X0+.30+dx, y+.105, za+h+dz), (0, 1, 0)) for dx in (-.09, 0, .09) for dz in (-.08, .08)])
        b.one("plan bracing", join(bar((X0, 1.6, zc+.05), (X1, 4.3, zc+.05), .08, .08), bar((X1, 1.6, zc+.14), (X0, 4.3, zc+.14), .08, .08), bar((X0, -1.4, zc+.05), (X1, 1.4, zc+.05), .08, .08)), "paint_tower", "D")
    # racks of oil bottles
    b.lib("bottle", "oil pressure bottle", join(rev([(0, 0), (.07, 0), (.13, .05), (.14, .12), (.14, 1.30), (.12, 1.40), (.06, 1.46), (.045, 1.56), (0, 1.56)], 24), cyl(.06, .06, 12, 1.55), *[tube(.139, .155, .05, 24, z) for z in (.35, 1.05)]), "paint_grey", "D"); b.lib("bfr", "bottle rack", join(*[box(.05, 1.75, .06, (.19, 0, z), .006) for z in (.38, 1.08)], *[box(.06, .06, 1.35, (.21, sy*.84, .67), .006) for sy in (-1, 1)], box(.36, 1.8, .03, (0, 0, .015), .004)), "paint_tower")
    for z in (lv[0], lv[1], lv[2]): b.put("bottle", [T(X0+.42, 2.15+.31*i, z+.03) for i in range(6)]); b.put("bfr", T(X0+.42, 2.92, z)); b.one("bottle manifold pipe", join(pipe([(X0+.42, 2.10, z+1.68), (X0+.42, 3.78, z+1.68), (X0+.42, 3.78, z+2.3)], .022, .08, 8), *[rod((X0+.42, 2.15+.31*i, z+1.60), (X0+.42, 2.15+.31*i, z+1.69), .015, 8, 0) for i in range(6)]), "steel")
    # upright cable ladders on the front and the back, with tied cables
    b.lib("trr", "cable ladder rung", box(.025, .60, .03, (0, 0, 0), .003), "galv"); g = np.random.default_rng(5)
    for x, y, s in ((X0-.21, 2.35, -1), (X1+.12, .95, 1)):
        zs_ = np.arange(C0+1.3, C1-1.2, .36); b.put("trr", [T(x, y, z) for z in zs_]); b.one("cable ladder side", join(*[box(.07, .012, C1-C0-2.3, (x, y+sy*.30, (C0+C1)/2), .002) for sy in (-1, 1)]), "galv")
        for i in range(8): b.one("cable on the carriage ladder", sweep(circle((.024, .017, .020, .013)[i % 4], 7), [(x+s*(.036+.004*g.random()), y-.245+.07*i+.007*g.normal(), z) for z in np.linspace(C0+1.2, C1-1.1, 34)]), ("cable", "cable", "rubber", "cable", "red", "cable", "plastic", "paint_grey")[i])
    # festoons: cables hanging in long loops from the top girder, one bunch to each arm
    for i in range(7): b.one("cable festoon", sweep(circle((.022, .030, .018)[i % 3], 8), droop((X0-.20-.02*(i % 3), .25+.05*i, 65.62-.02*i), (X0-.20-.02*(i % 3), 2.4+.08*i, 65.62-.02*i), 1.3+.22*i, 22)), ("cable", "rubber", "cable", "braid", "cable", "rubber", "cable")[i], "C")
    b.lib("saddle2", "festoon saddle", join(move(cyl(.06, .5, 16, -.25), Rot("x", 90)), box(.12, .5, .02, (.06, 0, .06), .003), box(.02, .5, .20, (.12, 0, 0), .003)), "galv"); b.put("saddle2", [T(X0-.215, .42, 65.50), T(X0-.215, 2.66, 65.50)])
    # hose loops hanging inside the lowest bay
    for i in range(5): z = C0+3.1-.05*i; b.one("hanging supply hose", sweep(circle((.05, .035)[i % 2], 10), droop((X0-.24, .35+.13*i, z), (X0-.24, 2.0+.10*i, z), 1.1+.20*i, 18)), ("rubber", "braid")[i % 2], "D"); b.put("fit", [fr((X0-.24, .35+.13*i, z), (0, 0, -1), (1, 0, 0)), fr((X0-.24, 2.0+.10*i, z), (0, 0, -1), (1, 0, 0))])
    b.one("supply hose header", join(box(.16, 2.45, .14, (X0-.20, 1.30, C0+3.20), .02), *[box(.10, .10, .30, (X0-.16, y, C0+3.3), .01) for y in (.25, 1.5, 2.45)]), "galv", "D")
YPOST = 4.5

def ship_arm(b):
    N = False; n1, n2, d2 = V(0, 1), unit((-.634, .773)), unit((-.773, -.634)); zb, zt = 73.62, 76.0
    A1, K = V(19.0, 3.2), V(10.0, 3.2); R = [V(19.0, 4.25), V(9.62, 4.25), V(5.9, .95)]; Lf = [V(19.0, 2.15), V(10.38, 2.15), V(5.9, -.95)]; ZT = [76.0, 75.75, 75.45]; ZB = [73.62, 73.62, 73.55]; n = (6, 4)
    def nodes(Q, Z): out = [np.r_[Q[0], Z[0]]]; [out.append(np.r_[Q[s]+(Q[s+1]-Q[s])*k/n[s], Z[s]+(Z[s+1]-Z[s])*k/n[s]]) for s in (0, 1) for k in range(1, n[s]+1)]; return out
    J = {("R", 1): nodes(R, ZT), ("R", 0): nodes(R, ZB), ("L", 1): nodes(Lf, ZT), ("L", 0): nodes(Lf, ZB)}; nn = sum(n)
    for (s, t), P in J.items():
        for a, c in ((0, n[0]), (n[0], nn)): b.one("ship arm chord", bar(P[a], P[c], .26, .28), "paint_black", "B", N)
        for i in range(nn+1): d = P[min(i+1, nn)]-P[max(i-1, 0)]; o = unit(np.cross(d, (0, 0, 1)))*(1 if (np.cross(d, (0, 0, 1))[1] > 0) == (s == "R") else -1); M = fr(P[i]+o*.132, o)@T(-.10 if t else .10, 0, 0); b.put("gus", M@S(.9, .9, 1), N); b.put("b0.016", [M@T(x, y+e, .02) for x in (-.14, 0, .14) for y in (-.16, .16) for e in (-.035, .035)], N)
    for s in "RL":
        lo, up = J[(s, 0)], J[(s, 1)]
        for i in range(nn+1): b.one("ship arm upright", bar(lo[i], up[i], .16, .16, (1, 0, 0)), "paint_black", "B", N)
        for i in range(nn): a, c = (lo[i], up[i+1]) if i % 2 else (up[i], lo[i+1]); b.one("ship arm diagonal", bar(a, c, .13, .15), "paint_black", "B", N)
    for t in (0, 1):
        for i in range(nn+1): b.one("ship arm cross beam", bar(J[("R", t)][i], J[("L", t)][i], .14, .18), "paint_black", "B", N)
        for i in range(nn):
            b.one("light cross brace", join(bar(J[("R", t)][i]+V(0, 0, -.10), J[("L", t)][i+1]+V(0, 0, -.10), .07, .07), bar(J[("L", t)][i]+V(0, 0, -.18), J[("R", t)][i+1]+V(0, 0, -.18), .07, .07)), "galv", "B", N)
    # white walkway with 1.1 m rails, stepping down toward the ship
    c0, c1, c2 = V(19.2, 3.2, 76.24), V(10.0, 3.2, 76.0), V(6.1, .12, 75.72); b.lib("railing_t", "white handrail with kick plate", move(b.lib_["railing_w"][1], np.diag([1, 1, 1.1/1.05, 1])), "paint_white", "B")
    deck(b, c0, c1+V(.3, 0, 0), "railing_t", both=N, rows=2); u = unit(c2-c1); deck(b, c1+u*.35, c2, "railing_t", both=N, rows=2); b.put("grate", [T(10.02, 3.0, 75.985)@Rot("z", 20)@np.diag([.9, 2.0, 1, 1])], N)
    b.lib("sleeper", "walkway bearer", box(.06, 1.9, .10, (0, 0, -.09), .006), "paint_white"); b.put("sleeper", [M@Rot("y", 90) for M in march([c0, c1], .75, .2)]+[M@Rot("y", 90) for M in march([c1, c2], .75, .3)], N)
    # pipes inside, with saddles, flanges and red bands
    mid = lambda e, z: [V(18.6, 3.2+e, z), V(10.0-.36*e, 3.2+e, z), V(7.0-.6*e, .74+e*.8, z)]
    for e, z, r, mat in ((-.55, 74.10, .17, "paint_white"), (.50, 74.10, .17, "paint_white"), (0, 74.92, .11, "steel"), (-.62, 74.85, .07, "steel"), (.62, 74.85, .07, "paint_grey"), (.30, 75.25, .035, "steel"), (.42, 75.25, .035, "steel"), (.54, 75.25, .035, "brass"), (-.35, 75.25, .028, "steel"), (-.45, 75.25, .028, "steel")):
        P = mid(e, z); P[2] = V(6.62, .10 if e < 0 else .90, z) if r > .15 else P[2]; run(b, "service pipe" if r < .1 else "lagged service pipe", P, r, mat, 1.5, N, start=.75, bend=max(.5, 3*r), n=24 if r > .1 else 10)
        if r > .05:
            key = f"fl{r}"; f, s_ = flange_pair(r, .05, 10, .022); b.lib(key, "pipe flange pair", f, "steel"); b.lib(key+"b", "flange bolts", s_, "galv"); M = [fr(P[0]+(P[1]-P[0])*t, P[1]-P[0]) for t in (.12, .52)]+[fr(P[1]+(P[2]-P[1])*.55, P[2]-P[1])]; b.put(key, M, N); b.put(key+"b", M, N)
        if r > .15: b.lib("band", "red pipe band", tube(.165, .178, .10, 28, -.05), "red", "C"); b.put("band", [fr(P[0]+(P[1]-P[0])*t, P[1]-P[0]) for t in (.2, .44, .7)], N)
    b.lib("shelf", "pipe shelf across the arm", join(box(.08, 1.95, .10, (0, 0, 0), .008), *[box(.06, .06, 2.0, (0, s*.90, 1.0), .006) for s in (-1, 1)], box(.07, 1.95, .07, (0, 0, .72), .006), box(.07, 1.95, .07, (0, 0, 1.10), .006)), "paint_white", "C"); b.put("shelf", [T(18.0-1.5*i, 3.2, 73.83) for i in range(6)]+[T(*(V(10, 3.2, 73.83)+np.r_[d2, 0]*s))@Rot("z", 39.4) for s in (1.0, 2.5)], N)
    # white frames with valves in the sides
    fm = join(*[box(.05, .05, 1.35, (sx*.52, 0, 0), .005) for sx in (-1, 1)], *[box(1.09, .05, .05, (0, 0, z), .005) for z in (-.65, -.1, .65)], ); vp = join(*[move(join(cyl(.016, 1.24, 8, -.62), prism(circle(.035, 6), .07, z), move(cyl(.05, .05, 14), T(0, .03, z+.035)@Rot("x", -90)), move(cyl(.012, .10, 8), T(0, .06, z+.035)@Rot("x", -90))), T(x, 0, 0)) for x, z in ((-.36, .1), (-.2, .3), (-.04, .05), (.12, .25), (.28, .1), (.42, .38))]); gg = join(*[move(cyl(.055, .035, 18), T(x, .03, -.32)@Rot("x", -90)) for x in (-.35, -.18, 0, .18, .35)], box(.95, .02, .20, (0, .015, -.32), .003))
    b.lib("vf", "white valve frame", fm, "paint_white", "B", False); b.lib("vp", "small pipes and valves", vp, "steel", "C", False); b.lib("vg", "gauge board", gg, "machined", "D", False); FS = []
    for s in "RL":
        lo = J[(s, 0)]
        for i in range(nn): p = (lo[i]+lo[i+1])/2; d = lo[i+1]-lo[i]; o = V(d[1], -d[0], 0) if s == "L" else V(-d[1], d[0], 0); o = unit(o); o = o if (o[1] > 0) == (s == "R") else -o; X = np.cross(o, (0, 0, 1)); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = X, o, (0, 0, 1), p-o*.16+V(0, 0, 1.12); FS.append(M)
    b.put("vf", FS, N); b.put("vp", FS, N); b.put("vg", FS[::2], N); b.put("jbox", [M@T(0, -.03, .25)@Rot("z", 90)@S(.8) for M in FS[1::2]], N)
    # cable tray with cables under the walkway
    P = [V(18.9, 3.2, 75.50), V(10.0, 3.2, 75.45), V(6.4, .35, 75.25)]; b.one("cable tray", join(sweep([(-.22, -.006), (.22, -.006), (.22, .006), (-.22, .006)], smooth(P, .5))), "galv", "C", N); g = np.random.default_rng(8)
    for i in range(9): e = -.19+.045*i; b.one("cable in the tray", sweep(circle((.018, .022, .014)[i % 3], 7), [p+V(.3*e, e, .025+.008*g.random()) for p in smooth([P[0]+(P[1]-P[0])*t for t in np.linspace(0, 1, 9)]+[P[1]+(P[2]-P[1])*t for t in (.3, .7, 1.)], .5, 3)]), ("cable", "rubber", "cable", "red", "cable", "plastic", "cable", "paint_grey", "cable")[i], "D", N)
    b.lib("hook", "hose hook", join(box(.34, .05, .03, (.17, 0, -.10), .004), box(.03, .05, .16, (.34, 0, -.03), .004), box(.02, .16, .30, (.01, 0, -.02), .003), bar((.02, 0, -.16), (.30, 0, -.11), .03, .03)), "galv", "C")
    for s, zs_ in (("L", (74.95, 74.45)), ("R", (74.95,))):
        lo = J[(s, 0)]; hk = []
        for i in range(nn+1): d = lo[min(i+1, nn)]-lo[max(i-1, 0)]; o = unit(np.cross(d, (0, 0, 1))); o = o if (o[1] > 0) == (s == "R") else -o; hk.append((lo[i], o))
        for z in zs_:
            for i, (q, o) in enumerate(hk[:-1]): M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 3] = o, np.cross((0, 0, 1), o), V(q[0], q[1], z)+o*.08; b.put("hook", M, N)
            for j, (e, r_) in enumerate(((.15, .06), (.29, .042))):
                W = sum([droop(V(hk[i][0][0], hk[i][0][1], z-.08+r_)+hk[i][1]*(.08+e), V(hk[i+1][0][0], hk[i+1][0][1], z-.08+r_)+hk[i+1][1]*(.08+e), .13+.05*((i+j) % 3), 7)[:-1] for i in range(nn-1)], []); hose(b, "braided hose along the ship arm", W, r_, ("braid", "rubber")[j], N, 14); b.put("tie", [M_@S(r_/.055) for M_ in march(W, .5, .3)], N)
    # head: portal frame, plates against the ship, latches, hoses
    for y in (-.95, .95): b.one("head post", box(.30, .28, 2.35, (5.9, y, 74.50), .02), "paint_black", "C", N)
    for z in (73.42, 74.15, 75.05, 75.6): b.one("head beam", box(.24, 1.9, .20, (5.86, 0, z), .015), "paint_black", "C", N)
    b.one("head side shroud", join(*[move(prism([(5.0, 73.45), (6.05, 73.30), (6.05, 75.70), (5.40, 75.70), (5.0, 75.2)], .03), T(0, y, 0)@Rot("x", 90)) for y in (-1.10, 1.13)]), "paint_black", "C", N); b.put("b0.016", [fr((x, s*1.13, z), (0, s, 0)) for s in (-1, 1) for x in (5.78, 6.0) for z in np.arange(73.5, 75.7, .27)], N); b.one("head roof plate", join(box(.75, 2.2, .03, (5.75, 0, 75.72), .004), box(.55, 2.2, .03, (5.60, 0, 75.76), .004)), "rust", "C", N)
    pl = join(prism([(-.55, -.33), (-.42, -.45), (.42, -.45), (.55, -.33), (.55, .33), (.42, .45), (-.42, .45), (-.55, .33)], .05), prism([(-.48, -.28), (-.36, -.38), (.36, -.38), (.48, -.28), (.48, .28), (.36, .38), (-.36, .38), (-.48, .28)], .03, .05), *[box(.03, .80, .07, (x, 0, .085), .004) for x in (-.40, 0, .40)])
    b.lib("qplate", "quick-disconnect plate", pl, "cast", "C"); b.lib("qseal", "plate edge seal", prism([(-.57, -.35), (-.43, -.47), (.43, -.47), (.57, -.35), (.57, .35), (.43, .47), (-.43, .47), (-.57, .35)], .03, -.025, [[(-.50, -.30), (-.38, -.40), (.38, -.40), (.50, -.30), (.50, .30), (.38, .40), (-.38, .40), (-.50, .30)]]), "rubber", "D"); b.lib("coup", "coupling body", join(cyl(.17, .05, 28, .08), cyl(.13, .22, 28, .10, .01), cyl(.155, .06, 28, .18, .01), cyl(.145, .03, 28, .30), *[move(bolt(.016), polar(36*k, .150, .13)) for k in range(10)]), "steel", "C"); b.lib("coups", "small coupling", join(cyl(.06, .12, 18, .08), prism(circle(.072, 6), .05, .13), cyl(.045, .10, 16, .17)), "brass", "C"); b.lib("latch", "plate latch", join(box(.16, .10, .20, (0, 0, .15), .012), move(cyl(.03, .16, 14, -.08), T(0, 0, .22)@Rot("x", 90)), box(.07, .05, .26, (.05, 0, .10), .008)), "machined"); b.lib("guide", "guide pin housing", join(cyl(.06, .20, 18, .05, .01), cyl(.085, .03, 18, .08), cyl(.03, .10, 14, -.09, .012)), "machined")
    b.lib("hring", "hose guard ring", torus(.078, .010, 20, 6), "steel"); b.one("service header", join(move(cyl(.17, 1.72, 32, 0, .03), fr((6.45, -.42, 74.10), (0, 1, 0))), *[move(join(cyl(.10, .22, 20), cyl(.15, .04, 20, .18)), fr((6.45, y, 74.10), (-1, 0, 0))) for y in (.56, .81, 1.06, .30, .05, -.20)], *[box(.30, .05, .40, (6.45, y, 73.90), .008) for y in (-.32, 1.18)]), "steel", "C", N)
    b.one("small hose header", join(box(.14, 1.35, .12, (6.88, .50, 74.68), .015), *[box(.06, .06, .80, (6.90, y, 75.10), .006) for y in (-.05, 1.05)]), "galv", "D", N)
    for sg, ang in ((1, 9), (-1, 351)):
        Q = fr(polar(ang, 4.625, 74.4)[:3, 3], polar(ang, 1)[:3, 0]); b.put("qplate", Q, N); b.put("qseal", Q, N); big = [Q@T(x, y, 0) for x, y in ((.22, -.19), (.22, .19), (-.20, 0))]; sm = [Q@T(-.20, y, 0) for y in (-.27, .27)]+[Q@T(-.42, y, 0) for y in (-.16, 0, .16)]; b.put("coup", big, N); b.put("coups", sm, N); b.put("latch", [Q@T(sx*.47, sy*.30, 0) for sx in (-1, 1) for sy in (-1, 1)], N); b.put("guide", [Q@T(0, sy*.40, 0) for sy in (-1, 1)]+[Q@T(.42, 0, 0)], N); b.put("b0.016", [Q@T(x, sy*.425, .05) for x in np.linspace(-.38, .38, 7) for sy in (-1, 1)]+[Q@T(sx*.53, y, .05) for y in np.linspace(-.28, .28, 5) for sx in (-1, 1)], N)
        for k, M in enumerate(big):                   # three braided hoses from each plate to the header inside the head
            p = (M@np.r_[0, 0, .33, 1])[:3]; o = Q[:3, 2]; y = .43+sg*(.13+.25*k); W = smooth([p, p+o*.32, V(5.50, (p[1]+y)/2, 73.80-.03*k), V(5.95, y, 73.76), V(6.00, y, 74.10), V(6.26, y, 74.10)], .22, 7); hose(b, "braided service hose", W, .075, "braid", N, 18); b.put("hring", march(W, .10, .30)[:-3], N)
        for k, M in enumerate(sm): p = (M@np.r_[0, 0, .27, 1])[:3]; o = Q[:3, 2]; y = .50+sg*(.10+.11*k); hose(b, "small service hose", smooth([p, p+o*.25, p+o*.5+V(0, .03*k, -.35-.05*k), V(6.05, y, 73.72), V(6.88, y, 73.9), V(6.88, y, 74.60)], .2, 5), .024, ("rubber", "braid", "rubber", "cable", "braid")[k], N)
        for sz in (-.36, .36): p = (Q@np.r_[sz, sg*.10, .05, 1])[:3]; q = V(5.76, p[1]+.05*sg, p[2]); b.one("plate push rod", join(rod(p, p+(q-p)*.55, .035, 16), rod(p+(q-p)*.45, q, .065, 20), rod(p, p+(q-p)*.08, .07, 16)), "machined", "D", N)
    lampset(b, [T(5.55, y, 75.95)@Rot("z", 180)@Rot("y", 25) for y in (-.8, .8)]+[T(x, 3.2, 73.42)@Rot("y", 85) for x in (17, 14, 11)], N); camset(b, [T(5.50, 0, 75.95)@Rot("z", 180), T(5.6, -1.25, 74.9)@Rot("z", 150)], N); b.put("sign", [fr((x, 4.40, 74.1), (0, 0, 1), (0, 1, 0)) for x in (17.6, 12.9)]+[fr((5.6, s*1.133, 74.4), (0, 0, 1), (0, s, 0)) for s in (-1, 1)], N)
    # swing hinge, its bracket on the tower's +y column, swing cylinder, ladder
    X, Y = 19.5, 3.2; b.one("ship arm hinge post", move(join(cyl(.22, 4.2, 32, 73.1, .02), cyl(.34, .06, 32, 73.06), cyl(.34, .06, 32, 77.26)), T(X, Y, 0)), "machined", "C", N); b.put("b0.024", [T(X, Y, 77.32)@polar(45*k, .28) for k in range(8)]+[T(X, Y, 73.06)@Rot("x", 180)@polar(45*k, .28) for k in range(8)], N)
    for z in (73.62, 76.0): b.one("ship arm hinge collar", move(tube(.225, .36, .44, 36, z-.22), T(X, Y, 0)), "cast", "C", N); b.one("ship arm root plate", join(*[prism([(18.85, 2.0), (18.85, 4.4), (X-.12, Y+.33), (X-.12, Y-.33)][::-1], .04, z+s*.19-.02) for s in (-1, 1)], bar((18.95, 2.15, z), (X-.25, Y-.2, z), .06, .34), bar((18.95, 4.25, z), (X-.25, Y+.2, z), .06, .34)), "paint_black", "C", N); b.put("b0.024", [T(18.95, y, z+.21) for y in np.arange(2.2, 4.3, .22)]+[T(19.12, y, z+.21) for y in np.arange(2.4, 4.1, .22)], N)
    for z in (74.35, 76.75):
        b.one("ship arm post bearing", move(tube(.225, .38, .34, 36, z-.17), T(X, Y, 0)), "cast", "D", N); b.one("ship arm tower bracket", join(prism([(X+.1, Y-.36), (20.50, Y-.36), (20.50, 7.05), (20.25, 7.05), (X+.1, Y+.55)], .05, z-.17), prism([(X+.1, Y-.36), (20.50, Y-.36), (20.50, 7.05), (20.25, 7.05), (X+.1, Y+.55)], .05, z+.12), box(.04, 4.1, .26, (20.46, 4.95, z), .004), bar((X+.2, Y+.45, z), (20.30, 6.9, z), .04, .25)), "paint_black", "C", N)
        for y in (5.52, 6.50): b.one("bracket foot on the column", join(box(.28, .30, .62, (COLF-.15, y, z), .012), box(.03, .44, .80, (COLF-.015, y, z), .004)), "paint_black", "D", N); b.put("b0.024", [T(COLF-.03, y+sy*.18, z+dz)@Rot("y", -90) for sy in (-1, 1) for dz in (-.35, -.2, .2, .35)], N)
        b.one("side bracket round the tower's corner", join(box(.7, .06, .34, (20.62, 7.05, z), .006), box(.7, .26, .05, (20.62, 6.92, z-.17), .006), box(.7, .26, .05, (20.62, 6.92, z+.17), .006)), "paint_black", "B", N)
    b.one("bracket knee brace", join(bar((20.40, 3.3, 74.5), (20.40, 6.4, 76.65), .16, .08), bar((20.30, 6.4, 74.5), (20.30, 3.3, 76.65), .16, .08)), "paint_black", "C", N); cylinder(b, "ship arm swing cylinder", V(19.95, 5.9, 75.4), V(16.6, 4.50, 75.2), .11, N); b.one("cylinder lug", join(box(.4, .20, .4, (16.6, 4.32, 75.2), .02), box(.55, .5, .36, (20.32, 5.85, 75.4), .02)), "cast", "D", N); ladder(b, 18.45, 1.86, 73.5, 77.2, (0, 1, 0), N)
    for i in range(8): hose(b, "hose loop at the hinge", droop((19.75, 2.5-.10*i, 75.2-.12*(i % 3)), (18.45, 2.45+.12*i, 75.0-.1*(i % 2)), .5+.09*(i % 4), 16), (.045, .03, .036)[i % 3], ("rubber", "braid", "rubber")[i % 3], N)
    b.one("hose bulkhead at the hinge", join(box(.03, 1.1, .5, (19.78, 2.15, 75.1), .005), bar((19.78, 2.6, 75.3), (19.70, 3.2, 74.45), .06, .06), box(.03, 1.1, .5, (18.42, 2.9, 74.98), .005)), "galv", "D", N)

def build(m):
    b = Bag(m); library(b); b.F = SWING; arm(b); arm_dress(b); b.F = LIFT; carriage(b); carriage_dress(b); b.F = np.eye(4); ship_arm(b); b.flush()
