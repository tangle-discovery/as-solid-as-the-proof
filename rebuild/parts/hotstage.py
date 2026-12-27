"""The open truss ring between booster and ship, and the booster's forward dome under it.
Seen in public photographs of Booster 19: 40 round struts with long lower and short upper cones, black slotted two-pronged feet on the hull,
a plain turned top band with rivet triangles, grey boxes between some prongs, bent tubes over the band, a pale dome with zigzag seams and a scalloped steel layer.
Everything inside the bays (pipes, trays, connectors, latches, cameras) is our guess, grade D."""
from rebuild.kit import *
Z0, Z1, N, RN = L.T_BOT, L.T_TOP, L.T_NODES, 4.42                # hull edge, ship's seat, bays, node radius
DR, DH, DZ = 4.30, 2.36, L.B_FWD_DOME                             # dome foot radius (the bottom ring fills 4.30 to 4.49), height, joint plane
STEP = 360/N; NODES = [STEP*k for k in range(N)]; TOPS = [STEP*(k+.5) for k in range(N)]
TOW = np.array([[0, 0, 1., 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]])                               # polygon xy becomes y and z, thickness along x

def dome(az, r, off=0.):                                          # point and outward normal on the dome at radius r, lifted by off
    s = min(r/DR, 1); c = math.sqrt(1-s*s); n = np.array([s/DR, 0, c/DH]); n /= np.linalg.norm(n); a = rad(az); w = lambda q: np.array([q[0]*math.cos(a), q[0]*math.sin(a), q[2]]); return w(np.array([DR*s, 0, DZ+DH*c])+n*off), w(n)
def on_dome(az, r, off=0., spin=0):                               # frame standing on the dome: z outward, x down the slope, y round
    p, n = dome(az, r, off); a = rad(az); y = np.array([-math.sin(a), math.cos(a), 0]); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.cross(y, n), y, n, p; return M @ Rot("z", spin)
def dz(r): return DZ+DH*math.sqrt(max(0, 1-(r/DR)**2))
def dr(z): return DR*math.sqrt(max(0, 1-((z-DZ)/DH)**2))
def cylp(az, r, z): return np.array([r*math.cos(rad(az)), r*math.sin(rad(az)), z])
def nodep(az, y, z, r=RN): return (polar(az, r, z) @ np.array([0, y, 0, 1]))[:3]
def slab(poly, t, b=.004):                                        # convex plate with all edges broken, polygon in xy, centred on z = 0
    p = np.asarray(poly, float); c = p.mean(0); d = p-c; q = c+d*(1-b/np.maximum(np.linalg.norm(d, axis=1), 1e-6))[:, None]; return hull(np.vstack([np.c_[p, np.full(len(p), z)] for z in (-t/2+b, t/2-b)]+[np.c_[q, np.full(len(q), z)] for z in (-t/2, t/2)]))
def upright(m): return move(m, np.array([[1., 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]]))     # polygon xy becomes x and height
def slot(w, h, t, x, y, z): q = [(y+w/2*math.cos(a), z+(h/2-w/2)*(1 if a <= math.pi else -1)+w/2*math.sin(a)) for a in np.r_[np.linspace(0, math.pi, 9), np.linspace(math.pi+.001, 2*math.pi, 9)]]; return move(prism(q, t, 0, (), True), T(x) @ TOW)   # round-ended hole cutter through x
def strut_frame(p, q):                                            # z along the strut, x away from the rocket's axis
    z = (q-p)/np.linalg.norm(q-p); m = (p+q)/2; o = np.array([m[0], m[1], 0]); o /= np.linalg.norm(o); x = o-z*(o@z); x /= np.linalg.norm(x); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(z, x), z, p; return M
def rivet(d=.02, h=.006): return rev([(0, -.002), (d/2, -.002), (d/2, h*.35), (d*.33, h*.85), (0, h)], 10)
def mark(l=.03, w=.012, h=.003): return hull([(x*l/2*s, y*w/2*s, z) for x in (-1, 1) for y in (-1, 1) for z, s in ((-.002, 1), (h, .72))])
def nut(d=.016): return join(prism(circle(d*.95, 6), .7*d), cyl(d*1.25, .12*d, 12, 0, 0), cyl(.5*d, 1.05*d, 8, 0, 0))
def zigbead(fn, n, r=.006): return sweep([(1.6*r, -r*.6), (1.1*r, r*.7), (0, r), (-1.1*r, r*.7), (-1.6*r, -r*.6)], [fn(i/n, 1 if i % 2 else -1) for i in range(n+1)])
def bar(p, q, w, t): return between(p, q, lambda l: box(t, w, l, (0, 0, l/2), min(w, t)*.2))
def at_x(r0, r1, h, x, y, z): return move(tube(r0, r1, h, 20), T(x, y, z))

def build(m):
    truss(m); feet(m); top_ring(m); bottom_ring(m); dome_parts(m); services(m)

# ---------------------------------------------------------------- struts
def struts():
    out = []
    for a in NODES:
        for s in (1, -1): p, q = nodep(a, s*.068, Z0+.075), nodep(a+s*STEP/2, -s*.10, Z1-.34); out.append((a, s, strut_frame(p, q), float(np.linalg.norm(q-p))))
    return out
def truss(m):
    S_ = struts(); F = [f for _, _, f, _ in S_]; Ls = S_[0][3]; lo, up = .60, .34; rb = .110; up0 = Ls-up
    m.add("strut barrel, round tube", rev([(rb-.012, lo), (rb, lo), (rb, up0), (rb-.012, up0)], 28), "steel", F, "B")
    m.add("strut lower cone, drawn long", rev([(0, 0), (.044, 0), (.045, .10), (.050, .18), (.064, .32), (.086, .48), (.106, .597), (0, .597)], 28), "steel", F, "B")
    m.add("strut upper cone", rev([(0, up0+.003), (.106, up0+.003), (.088, up0+.11), (.055, up0+.28), (.047, Ls), (0, Ls)], 28), "steel", F, "B")
    m.add("strut weld ring", bead(rb-.001, .016, .005, 40, 1), "weld", [f @ T(0, 0, z) for f in F for z in (lo, up0)], "B")
    hz = lambda z, h, r0, r1: rev([(r0-.004, z), (r0+.0012, z), (r1+.0012, z+h), (r1-.004, z+h)], 28)
    m.add("heat-stained band beside a strut weld", hz(lo+.012, .045, rb, rb), "bell", F, "B"); m.add("heat-stained band beside a strut weld", hz(up0-.050, .038, rb, rb), "bell", F, "B")
    m.add("heat-stained band at the strut tip", hz(.060, .040, .0446, .0450), "bell_hot", F, "B"); m.add("heat-stained band at the strut tip", hz(Ls-.115, .05, .0600, .052), "bell_hot", F, "B")
    m.add("strut lengthwise seam", sweep([(.004, -.001), (.002, .0022), (-.002, .0022), (-.004, -.001)], [(rb*math.cos(rad(152)), rb*math.sin(rad(152)), z) for z in np.linspace(lo+.01, up0-.01, 14)]), "weld", F, "C")
    m.add("strut drain plug", rivet(.022, .008), "forged", [f @ polar(a, rb, z) @ Rot("y", 90) for f in F for a, z in ((20, up0-.09), (-34, up0-.13), (15, lo+.07))], "B")
    m.add("strut socket, lower", rev([(.040, -.012), (.060, -.012), (.060, .010), (.056, .034), (.051, .040), (.040, .040)], 24), "machined", [f @ T(0, 0, .002) for f in F], "C")
    m.add("weld bead at the strut foot", bead(.051, .014, .006, 28, 3), "weld", [f @ T(0, 0, .046) for f in F], "B")
    m.add("strut socket, upper", rev([(.042, -.05), (.056, -.05), (.070, -.040), (.082, -.008), (.082, .012), (.042, .012)], 24), "machined", [f @ T(0, 0, Ls) for f in F], "C")
    m.add("weld bead at the strut head", bead(.055, .013, .006, 28, 4), "weld", [f @ T(0, 0, Ls-.054) for f in F], "B")
    m.add("strut serial plate", join(box(.003, .055, .035, (0, 0, 0), .001), *[box(.0045, .040, .003, (0, 0, z), 0) for z in (-.009, 0, .009)]), "plate", [f @ T(rb+.001, 0, lo+.16) for f in F[::2]], "D")
    m.add("scrap of red tape", rev([(rb-.001, 0), (rb+.0015, 0), (rb+.0015, .035), (rb-.001, .035)], 40, -20, 45), "red", [F[i] @ T(0, 0, z) for i, z in ((5, 1.45), (22, 1.2), (31, 1.62))], "B")
# ---------------------------------------------------------------- black slotted feet on the hull. frame: x outward from the node radius, y round, z up from the hull edge; hull face at x = .08
def feet(m):
    F = [f for _, _, f, _ in struts()]; A = [polar(a, RN, Z0) for a in NODES]; hx = L.R-RN
    prong = union(upright(slab([(hx+.006, -.93), (hx+.028, -.93), (hx+.050, -.80), (hx+.006, -.80)], .030, .003)), upright(slab([(hx+.006, -.82), (hx+.046, -.82), (hx+.120, -.68), (hx+.150, -.28), (hx+.150, -.02), (hx+.100, .055), (hx+.006, .055)], .058, .007)), upright(slab([(-.060, .004), (hx+.02, .004), (hx+.09, .05), (hx+.03, .110), (-.030, .120), (-.060, .09)], .040, .006)))
    prong = cut(prong, *[upright(slab([(hx+.040, a), (hx+.105-c, a), (hx+.115, b), (hx+.040, b)], .2, .001)) for a, b, c in ((-.24, -.06, 0), (-.46, -.30, 0), (-.64, -.52, .012))])        # three lightening windows through each prong
    m.add("foot prong on the hull, slotted black casting", prong, "paint_black", [a @ T(0, y, 0) for a in A for y in (-.152, .152)], "B")
    head = cut(union(box(.215, .268, .062, (.045, 0, .036), .008), box(.05, .268, .13, (hx+.115, 0, -.02), .008)), *[slot(.070, .11, .2, hx+.115, y, -.02) for y in (-.066, .066)], *[box(.07, .075, .2, (hx+.055, y, .03), .008) for y in (-.066, .066)])
    m.add("foot head, pocketed casting", head, "paint_black", A, "B")
    m.add("foot cross bar", union(box(.075, .272, .034, (hx+.088, 0, -.292), .006), box(.012, .262, .06, (hx+.055, 0, -.27), .003)), "paint_black", A, "B")
    m.add("foot back web, slotted", cut(box(.012, .240, .27, (hx+.012, 0, -.145), .002), *[slot(.052, .20, .1, hx+.012, y, -.150) for y in (-.066, .066)]), "paint_black", A, "C")
    m.add("foot middle rib", upright(slab([(hx+.006, -.285), (hx+.080, -.285), (hx+.130, -.10), (hx+.110, .010), (hx+.006, .010)], .018, .003)), "paint_black", A, "C")
    # fork lugs either side of each strut tip, cross pin and nut
    lug = cut(move(slab([(-.036, -.030), (.036, -.030), (.036, .030), (.020, .066), (-.020, .066), (-.036, .030)], .016, .003), TOW), move(cyl(.0135, .1, 14, -.05, 0), T(0, 0, .036) @ Rot("y", 90)))
    m.add("fork lug at the strut tip", lug, "forged", [f @ T(s*.068, 0, .004) for f in F for s in (-1, 1)], "C"); m.add("fork pin", move(rev([(0, -.095), (.013, -.095), (.013, .076), (.022, .077), (.022, .086), (.018, .090), (0, .090)], 16), Rot("y", 90)), "machined", [f @ T(0, 0, .040) for f in F], "C"); m.add("fork pin nut", nut(.020), "machined", [f @ T(-.076, 0, .040) @ Rot("y", -90) for f in F], "C")
    m.add("lifting lug on the foot head", cut(upright(slab([(-.030, 0), (.030, 0), (.022, .055), (-.022, .055)], .016, .003)), move(cyl(.012, .1, 14, -.05, 0), T(0, 0, .034) @ Rot("x", 90))), "forged", [a @ T(hx+.115, s*.118, .040) for a in A for s in (-1, 1)], "C")
    m.add("foot bolt", bolt(.022), "forged", [a @ T(x, y, z) for a in A for x, y, z in ((.120+.012, 0, .067), (-.036, -.012+.012, .067))]+[a @ T(hx+.140, y, z) @ Rot("y", 90) for a in A for y in (-.115, 0, .115) for z in (.020, -.060)], "C")
    m.add("prong bolt", bolt(.016), "forged", [a @ T(hx+.128, s*.181, z) @ Rot("x", -90*s) for a in A for s in (-1, 1) for z in (-.05, -.15, -.25)]+[a @ T(hx+.022, s*.181, z) @ Rot("x", -90*s) for a in A for s in (-1, 1) for z in (-.05, -.15, -.27, -.39, -.49, -.61, -.72)], "C")
    m.add("cross bar bolt", bolt(.014), "forged", [a @ T(hx+.1255, y, -.292) @ Rot("y", 90) for a in A for y in (-.085, 0, .085)], "C")
    m.add("prong root doubler, stitched to the hull", union(*[box(.006, .115, .90, (hx+.003, y, -.46), .002) for y in (-.152, .152)]), "steel", A, "C")
    m.add("doubler weld stitch", mark(.032, .010, .003), "rust", [a @ T(hx+.006, sy*.152+d, -.06-.075*i) @ Rot("y", 90) for a in A for sy in (-1, 1) for d in (-.049, .049) for i in range(11)], "B")
    # grey boxes between the prongs of some feet
    B_ = [a @ T(hx, 0, 0) for k, a in enumerate(A) if k % 5 in (1, 4)]
    m.add("grey box between prongs", cut(box(.150, .222, .50, (0, 0, 0), .008), box(.134, .206, .5, (0, 0, -.02), 0)), "galv", [a @ T(.105, 0, -.61) for a in B_], "B")
    m.add("grey box hull bracket", box(.026, .10, .30, (.020, 0, -.60), .004), "galv", B_, "C")
    m.add("grey box corner strip", box(.030, .010, .50, (0, 0, 0), .002), "galv", [a @ T(.165, s*.112, -.61) for a in B_ for s in (-1, 1)], "B")
    m.add("grey box screw", rivet(.014, .006), "machined", [a @ T(.180, s*.095, -.84+.051*i) @ Rot("y", 90) for a in B_ for s in (-1, 1) for i in range(10)], "B")
    m.add("tan block in the grey box", box(.128, .200, .17, (0, 0, 0), .014), "insul", [a @ T(.105, 0, -.835) for a in B_], "B")
    m.add("grey box label", box(.0025, .035, .09, (0, 0, 0), .0005), "paint_white", [a @ T(.181, -.01, -.56) for a in B_], "B")

# ---------------------------------------------------------------- the band the ship sits on, z 71.70 to 72.0
def top_ring(m):
    zb, zt = Z1-.30, Z1-.022; seg = 10; at = [Rot("z", 360/seg*k) for k in range(seg)]; sp = 360/seg-.05
    n = 9; g = [(4.488, zb)]
    for i in range(n): z = zb+(zt-zb)*(i+.5)/n; g += [(4.488, z-.004), (4.4855, z-.0015), (4.4855, z+.0015), (4.488, z+.004)]
    g += [(4.488, zt), (4.474, zt), (4.474, zb)]
    m.add("top band, turned outer face", rev(g, 240, 0, sp), "steel", at, "B")
    m.add("top band bottom lip", rev([(4.325, zb-.014), (4.488, zb-.014), (4.488, zb), (4.325, zb)], 240, 0, sp), "machined", at, "B")
    m.add("top band seat flange", rev([(4.300, zt), (4.488, zt), (4.488, zt+.014), (4.300, zt+.014)], 240, 0, sp), "machined", at, "C")
    m.add("top band inner angle", rev([(4.325, zb), (4.333, zb), (4.333, zb+.045), (4.325, zb+.045)], 240, 0, sp), "steel", at, "C"); m.add("top band inner angle", rev([(4.300, zt-.045), (4.308, zt-.045), (4.308, zt), (4.300, zt)], 240, 0, sp), "steel", at, "C")
    m.add("top band butt weld", union(box(.004, .012, zt-zb, (4.489, 0, (zt+zb)/2), .0015), box(.16, .012, .004, (4.405, 0, zb-.0155), .001)), "weld", [a @ Rot("z", -.025) for a in at], "C")
    rib = cut(upright(prism([(4.332, zb), (4.474, zb), (4.474, zt), (4.306, zt)], .008, 0, (), True)), move(cyl(.042, .1, 20, -.05, 0), T(4.400, 0, zb+.085) @ Rot("x", 90)), move(cyl(.036, .1, 20, -.05, 0), T(4.395, 0, zb+.195) @ Rot("x", 90)))
    k = 120; m.add("top band ladder rib", rib, "steel", [Rot("z", 360/k*i+1.5) for i in range(k)], "B")
    half = 4.318*math.sin(rad(180/k)); zz = lambda s: bar((4.327, -s*half*.86, zb+.02), (4.305, s*half*.86, zt-.02), .034, .006); m.add("top band zigzag web", zz(1), "steel", [Rot("z", 360/k*i) for i in range(0, k, 2)], "B"); m.add("top band zigzag web", zz(-1), "steel", [Rot("z", 360/k*i) for i in range(1, k, 2)], "B")
    m.add("zigzag web rivet", rivet(.014, .006), "forged", [Rot("z", 360/k*i+s) @ T(4.300, 0, zt-.022) @ Rot("y", -90) for i in range(k) for s in (-1.0, 1.0)], "D")
    # rivet triangles and lip bolts
    rows = [(0, 2), (1, 3), (2, 2), (3, 3), (4, 4), (5, 4)]; tri = [((j-(c-1)/2)*.032, zt-.060-.027*i) for i, c in rows for j in range(c)]
    m.add("rivet of the triangle patch", rivet(.021, .007), "forged", [polar(a, 4.488, z) @ T(0, y) @ Rot("y", 90) for a in NODES for y, z in tri], "B")
    m.add("triangle patch backing plate", box(.010, .19, .21, (0, 0, 0), .002), "machined", [polar(a, 4.470, (zb+zt)/2) for a in NODES], "D")
    flip = Rot("x", 180); under = [polar(a+math.degrees(y/RN), r, zb-.022) @ flip for a in NODES for y in np.linspace(-.40, .40, 12) for r in (4.455, 4.375)]
    m.add("splice strip under the lip", rev([(4.345, zb-.022), (4.482, zb-.022), (4.482, zb-.014), (4.345, zb-.014)], 240, -5.7, 5.7), "steel", [Rot("z", a) for a in NODES], "B"); m.add("lip bolt", bolt(.018), "forged", under, "B")
    # node blocks
    T_ = [polar(a, RN, zb-.014) for a in TOPS]; blk = union(box(.150, .42, .022, (-.015, 0, -.011), .004), box(.105, .30, .022, (0, 0, -.030), .006)); m.add("upper node block", blk, "machined", T_, "C")
    m.add("node block bolt", bolt(.020), "forged", [t @ T(x, y, -.022) @ flip for t in T_ for x in (-.066, .036) for y in (-.185, .185)]+[t @ T(-.072, y, -.022) @ flip for t in T_ for y in (-.13, 0, .13)], "B")
    gus = cut(upright(slab([(-.085, .012), (.040, .012), (.040, .20), (-.010, .20), (-.095, .06)], .010, .002)), move(cyl(.022, .1, 16, -.05, 0), T(-.02, 0, .085) @ Rot("x", 90))); m.add("node gusset plate inside the band", gus, "steel", [t @ T(.012, y, 0) for t in T_ for y in (-.10, .10)], "D")
    m.add("node tie plate, inner", cut(box(.010, .34, .16, (0, 0, 0), .002), *[move(cyl(.028, .1, 16, -.05, 0), T(0, y, 0) @ Rot("y", 90)) for y in (-.09, 0, .09)]), "steel", [t @ T(-.100, 0, .080) for t in T_], "D"); m.add("node tie plate bolt", bolt(.014), "forged", [t @ T(-.105, y, z) @ Rot("y", -90) for t in T_ for y in (-.15, -.045, .045, .15) for z in (.025, .135)], "D")
    # seat pads, guides, latches, push-off housings
    m.add("ship seat pad", box(.115, .20, .010, (0, 0, .003), .002), "brass", [polar(a+o, 4.405, zt+.014) for a in TOPS for o in (-4.5, 4.5)], "D"); m.add("seat pad screw", rivet(.012, .0015), "machined", [polar(a+o, 4.405+x, zt+.0205) @ T(0, y) for a in TOPS for o in (-4.5, 4.5) for x in (-.04, .04) for y in (-.08, .08)], "D")
    C_ = [polar(a, 4.300, Z1) for a in (0, 54, 90, 144, 180, 234, 270, 324)]
    m.add("guide cone", rev([(0, -.20), (.045, -.20), (.050, -.19), (.050, -.05), (.012, .075), (0, .080)], 24), "machined", [c @ T(-.075) for c in C_], "D"); m.add("guide cone bracket", union(box(.11, .15, .016, (-.055, 0, -.205), .003), upright(slab([(-.004, -.30), (-.004, -.21), (-.11, -.21)], .012, .002)), box(.012, .15, .19, (-.006, 0, -.23), .003)), "steel", C_, "D"); m.add("guide cone bolt", bolt(.012), "forged", [c @ T(-.012, y, z) @ Rot("y", -90) for c in C_ for y in (-.055, .055) for z in (-.17, -.24, -.29)], "D")
    P_ = [polar(a, 4.300, Z1) for a in (31, 76, 130, 162, 211, 256, 301, 346)]
    m.add("latch housing", cut(union(box(.17, .26, .24, (-.085, 0, -.17), .014), box(.10, .15, .07, (-.09, 0, -.045), .010)), box(.07, .06, .12, (-.10, 0, -.03), .004)), "paint_grey", P_, "D"); m.add("latch hook", union(upright(slab([(-.125, -.12), (-.075, -.12), (-.070, -.03), (-.085, -.008), (-.130, -.012)], .045, .005)), move(cyl(.018, .19, 16, -.095), T(-.10, 0, -.08) @ Rot("x", 90))), "forged", P_, "D")
    m.add("latch cover plate", box(.006, .20, .16, (-.173, 0, -.18), .002), "galv", P_, "D"); m.add("latch cover screw", rivet(.012, .006), "machined", [p @ T(-.176, y, -.18+z) @ Rot("y", -90) for p in P_ for y in (-.085, 0, .085) for z in (-.065, .065)], "D")
    m.add("latch lead", pipe([(-.09, 0, -.285), (-.09, 0, -.37), (.0, .10, -.40), (.045, .22, -.312)], .009, .05, 8, 4), "cable", P_, "D")
    U_ = [polar(a, 4.300, Z1) for a in (18, 108, 198, 288)]
    m.add("push-off housing", rev([(0, -.52), (.055, -.52), (.062, -.51), (.062, -.47), (.054, -.465), (.054, -.16), (.066, -.155), (.066, -.115), (.040, -.105), (.040, -.10), (0, -.10)], 28), "paint_white", [u @ T(-.10) for u in U_], "D"); m.add("push-off rod and foot", rev([(0, -.11), (.020, -.11), (.020, -.03), (.045, -.022), (.048, -.004), (.042, 0), (0, 0)], 24), "machined", [u @ T(-.10) for u in U_], "D")
    m.add("push-off strap", union(tube(.053, .062, .035, 28, 0), box(.05, .12, .035, (.080, 0, .0175), .003)), "steel", [u @ T(-.10, 0, z) for u in U_ for z in (-.24, -.42)], "D"); m.add("push-off strap bolt", bolt(.012), "forged", [u @ T(-.045, y, z+.0175) @ Rot("y", -90) for u in U_ for y in (-.047, .047) for z in (-.24, -.42)], "D")
    m.add("push-off carrier plate", box(.012, .15, .42, (.002, 0, -.31), .003), "steel", U_, "D")
    # bent tubes that hook over the band, and the flat latch plate outside
    H_ = [Rot("z", a) for a in (9.6, 81.6, 153.6, 261.6)]; m.add("bent tube outside the band", pipe([(4.56, 0, zb-.24), (4.545, .0, zb-.02), (4.545, 0, zb+.17), (4.545, .12, zb+.175)], .018, .07, 12, 6), "steel", H_, "B"); m.add("bent tube end cap", between((4.545, .10, zb+.1735), (4.545, .16, zb+.176), lambda l: cyl(.027, l, 16)), "machined", H_, "B"); m.add("bent tube saddle", union(box(.045, .06, .025, (4.510, 0, zb+.05), .003), at_x(.017, .026, .025, 4.545, 0, zb+.0375)), "machined", H_, "C"); m.add("bent tube foot on the strut cone", box(.075, .035, .03, (4.525, 0, zb-.235), .004), "machined", H_, "C")
    X_ = [polar(a, 4.488, zb+.045) for a in (333, 100.5, 213)]; m.add("flat latch plate on the band", cut(union(box(.022, .62, .055, (.009, 0, 0), .005), box(.034, .16, .085, (.015, .20, 0), .006)), move(cyl(.013, .2, 14, -.1, 0), T(0, .20, 0) @ Rot("y", 90))), "steel", X_, "B"); m.add("latch plate bolt", bolt(.014), "forged", [x @ T(.020, y, 0) @ Rot("y", 90) for x in X_ for y in (-.27, -.18, -.09, 0, .08)]+[x @ T(.032, y, z) @ Rot("y", 90) for x in X_ for y in (.14, .26) for z in (-.026, .026)], "B")

# ---------------------------------------------------------------- the ledge between hull and dome, z 68.86 to 68.96
def bottom_ring(m):
    a, b = DZ+.002, Z0; seg = 10; at = [Rot("z", 360/seg*k+STEP/2) for k in range(seg)]; sp = 360/seg-.05
    m.add("bottom ring, open box section", rev([(4.302, a), (4.489, a), (4.489, b), (4.479, b), (4.479, a+.010), (4.312, a+.010), (4.312, b), (4.302, b)], 240, 0, sp), "steel", at, "D")
    m.add("bottom ring stiffener", cut(box(.169, .008, .084, (4.3955, 0, a+.050), .0015), move(cyl(.024, .1, 14, -.05, 0), T(4.395, 0, a+.052) @ Rot("x", 90))), "steel", ring(160, 0, 0, 1.125), "D")
    m.add("bottom ring lid", rev([(4.311, b-.006), (4.480, b-.006), (4.480, b), (4.311, b)], 240, 3.2, STEP-3.2), "galv", [Rot("z", q) for q in NODES], "D"); m.add("ring lid screw", rivet(.014, .006), "machined", [polar(q+3.7+(STEP-7.4)*i/9, r, b) for q in NODES for i in range(10) for r in (4.335, 4.458)], "D")
    m.add("hull edge weld", bead(4.489, .012, .004, 220, 5), "weld", [T(0, 0, b-.004)], "B")
    m.add("dome foot gusset", upright(slab([(4.290, .000), (4.352, .000), (4.352, .018), (4.300, .120), (4.280, .120)], .008, .0015)), "steel", [polar(q, 0, b) for q in np.arange(1.5, 360, 3.) if min(q % STEP, STEP-q % STEP) > 2.4], "D")

# ---------------------------------------------------------------- the dome and the steel layer on it
R1, R2 = 3.42, 1.30                                               # radii of the two circular seams
def blend(ra, rb_, t): return DR*math.sin(math.asin(min(ra/DR, 1))*(1-t)+math.asin(rb_/DR)*t)
def dome_parts(m):
    fnl = lambda ra, rb_, w: (lambda u, v: dome((u-.5)*w, blend(ra, rb_, v)))
    n1, n2 = 20, 10; g1, g2 = sheet(fnl(DR, R1, 360/n1-.10), 7, 16, .010), sheet(fnl(R1-.004, R2, 360/n2-.12), 13, 20, .010)
    for i, mat in enumerate(("galv", "plate")): m.add("dome gore panel, lower", g1, mat, [Rot("z", 360/n1*(k+.5)) for k in range(i, n1, 2)], "B"); m.add("dome gore panel, upper", g2, mat, [Rot("z", 360/n2*(k+.5)) for k in range(i, n2, 2)], "C")
    m.add("dome crown plate", rev([(0, DZ+DH-.012)]+[(r, dz(r)-.012) for r in np.linspace(.2, R2-.004, 8)]+[(r, dz(r)) for r in np.linspace(R2-.004, .2, 8)]+[(0, DZ+DH)], 64), "plate", None, "C")
    zs = lambda ra, rb_, n, w: zigbead(lambda t, s: dome(math.degrees(s*w/max(.5, ra*(1-t)+rb_*t)), blend(ra, rb_, t), .001)[0], n, .0055)
    m.add("dome radial weld seam, zigzag", zs(4.29, R1+.01, 46, .022), "rust", ring(n1, 0), "B"); m.add("dome radial weld seam, upper", zs(R1-.02, R2+.02, 60, .022), "rust", ring(n2, 0), "B")
    for r in (R1, R2):
        m.add("dome circular weld seam", bead(r, .022, .006, 200, 6), "weld", [T(0, 0, dz(r)+.002)], "C")
        for o in (-.075, .075): m.add("dome seam stitch row", mark(.040, .011, .004), "rust", [on_dome(a, r+o, .0005, 90) for a in np.arange(0, 360, 360/round(2*math.pi*r/.095))], "B")
    m.add("dome stitch mark", mark(.030, .010, .004), "rust", [on_dome(360*(i+.5)/200, dr(z), .0005) for i in range(200) for z in (69.10, 69.19, 69.28)+((69.37, 69.46) if i % 2 else (69.40,))], "B")
    m.add("dome foot weld bead", bead(DR-.004, .020, .007, 200, 8), "weld", [T(0, 0, Z0+.004)], "B")
    # scalloped steel layer: petals that overlap like shingles
    def petal(rin, r0, amp, w, off):
        ro = lambda t: r0+amp*math.sqrt(max(0, 1-.96*t*t)); pos = lambda t, v: (t*w/2, blend(rin, ro(t), v), off+.006*(t+1)); f = lambda u, v: dome(*pos(2*u-1, v)); cs = lambda u: (1-math.cos(math.pi*u))/2
        edge = [f(cs(u), 1)[0]-f(cs(u), 1)[1]*.003 for u in np.linspace(0, 1, 25)]; return sheet(lambda u, v: f(cs(u), v), 19, 9, .006), sweep([(.011, 0), (.006, .008), (-.006, .008), (-.011, 0), (-.006, -.008), (.006, -.008)], edge), pos
    for tier, (cnt, rin, r0, amp, off, nm) in enumerate(((10, 1.55, 2.60, .52, .022, "outer"), (8, .52, 1.45, .42, .048, "inner"))):
        p, e, pos = petal(rin, r0, amp, 360/cnt+3.0, off); H = [Rot("z", 360/cnt*(k+.5)) for k in range(cnt)]
        for i, mat in enumerate(("plate", "steel")): m.add(f"protective steel petal, {nm}", p, mat, H[i::2], "C")
        m.add("heat-stained edge strip", e, "bell_hot" if tier else "bell", H, "C"); q = [(t, .955) for t in np.linspace(-.9, .9, 13)]+[(.93, v) for v in np.linspace(.12, .85, 7)]
        m.add("petal fastener", nut(.016), "machined", [h @ on_dome(*pos(t, v)) for h in H for t, v in q], "C"); m.add("petal stitch dash", mark(.045, .011, .004), "rust", [h @ on_dome(*pos(t, v)) for h in H for v in np.linspace(.25, .85, 6) for t in np.linspace(-.8, .8, 9)], "B")
        m.add("petal spacer block", box(.05, .05, off, (0, 0, off/2-.002), .003), "machined", [h @ on_dome(*pos(t, .93)[:2]) for h in H for t in (-.75, -.25, .25, .75)], "D")
    # crown cap with bolts and lifting eyes
    z = DZ+DH; m.add("dome cap plate", rev([(0, z-.012), (.50, z-.030), (.60, z-.024), (.60, z+.055), (.585, z+.068), (.40, z+.074), (.38, z+.090), (0, z+.094)], 64), "machined", None, "C"); m.add("dome cap bolt", bolt(.026), "forged", ring(28, .50, z+.071), "C"); m.add("dome cap inner bolt", bolt(.018), "forged", ring(12, .30, z+.0905), "D")
    m.add("dome cap lifting eye", union(cyl(.055, .02, 20, 0), move(torus(.045, .013, 24, 8), T(0, 0, .065) @ Rot("x", 90))), "forged", ring(3, .17, z+.091), "D")
    # access hatches
    K_ = [on_dome(az, 3.36) for az in (288, 108)]
    m.add("access hatch pad ring", rev([(.23, -.05), (.40, -.05), (.395, .012), (.33, .020), (.33, .055), (.23, .055)], 48), "steel", K_, "D"); m.add("access hatch cover", rev([(0, .052), (.325, .052), (.330, .057), (.330, .080), (.322, .086), (.22, .086), (.17, .112), (0, .125)], 48), "machined", K_, "D")
    m.add("access hatch bolt", bolt(.018), "forged", [K @ k for K in K_ for k in ring(24, .285, .086)], "D"); m.add("access hatch hinge", union(box(.11, .05, .02, (-.36, -.07, .09), .003), box(.11, .05, .02, (-.36, .07, .09), .003), move(cyl(.016, .24, 14, -.12), T(-.395, 0, .098) @ Rot("x", 90)), box(.05, .20, .12, (-.40, 0, .035), .004)), "steel", K_, "D")
    m.add("access hatch handle", pipe([(.12, -.08, .108), (.12, -.08, .165), (.12, .08, .165), (.12, .08, .108)], .009, .025, 10, 4), "steel", K_, "D"); m.add("hatch data plate", box(.09, .06, .004, (-.10, 0, .1205), .0008), "plate", K_, "D"); m.add("hatch weld bead", bead(.398, .02, .008, 60, 9), "weld", K_, "D")

# ---------------------------------------------------------------- pipes, trays, connectors, cameras inside the bays (all our guess)
def clampring(r, st): return union(move(tube(r-.001, r+.005, .022, 16, -.011), Rot("x", 90)), box(st+.004, .022, .012, (-r-.001-st/2, 0, 0), .001), box(.006, .05, .045, (-r-st+.003, 0, 0), .001))
def services(m):
    # two ring pipes close to the dome foot, on standing clamps
    for R_, z, r, mat, nm in ((4.262, 69.36, .032, "steel", "ring pipe at the dome foot"), (4.150, 69.62, .024, "galv", "small ring pipe")):
        m.add(nm, torus(R_, r, 160, 10), mat, [T(0, 0, z)], "D"); st = R_-r-dr(z)+.004; m.add("ring pipe clamp", clampring(r, st), "machined", [polar(9*(k+.5), R_, z) for k in range(40)], "D"); f, b = flange_pair(r, .014, 6, .010); at = [polar(a, R_, z) @ Rot("x", 90) for a in range(27, 360, 72)]; m.add("ring pipe flange pair", f, "machined", at, "D"); m.add("ring pipe flange bolts", b, "forged", at, "D")
    # cable tray round the dome with bundles and ties
    Rt, zt = 3.985, 69.92; seg = 20
    m.add("dome cable tray, ring", rev([(Rt-.09, zt), (Rt+.09, zt), (Rt+.09, zt+.055), (Rt+.086, zt+.055), (Rt+.086, zt+.004), (Rt-.086, zt+.004), (Rt-.086, zt+.055), (Rt-.09, zt+.055)], 240, 0, 360/seg-.1), "galv", ring(seg, 0), "D")
    m.add("tray bracket", union(box(.215, .035, .006, (Rt-.012, 0, zt-.003), .001), upright(slab([(dr(zt-.18)-.004, zt-.18), (dr(zt)-.03, zt-.004), (Rt+.085, zt-.004)], .006, .001))), "steel", ring(40, 0, 0, 4.5), "D")
    for i, (o, r, h, mat) in enumerate(((-.062, .014, .019, "cable"), (-.030, .016, .021, "cable"), (.004, .015, .020, "braid"), (.036, .017, .022, "cable"), (.066, .012, .017, "copper"), (-.045, .013, .047, "cable"), (-.012, .014, .049, "cable"), (.024, .013, .049, "braid"))): m.add("cable in the ring tray", sweep(circle(r, 7), [cylp(a, Rt+o+.004*math.sin(a*.31+i), zt+h+.002*math.sin(a*.7+2*i)) for a in np.linspace(0, 359.99, 121)]), mat, None, "D")
    m.add("cable tie", union(box(.170, .006, .003, (Rt+.004, 0, zt+.066), .0005), *[box(.003, .006, .032, (Rt+s*.088, 0, zt+.052), .0005) for s in (-1, 1)], box(.012, .010, .008, (Rt+.05, 0, zt+.069), .001)), "plastic", ring(120, 0, 0, 1.), "D")
    # trays that climb to the ship
    for k, a in enumerate((9, 63, 117, 171, 225, 279, 333)):
        p, q = np.array([4.335, 0, Z0+.01]), np.array([4.205, 0, Z1-.31]); H = Rot("z", a) @ strut_frame(p, q); l = float(np.linalg.norm(q-p)); w = .11
        m.add("climbing tray side rail", box(.045, .006, l, (0, 0, l/2), .001), "galv", [H @ T(0, -w), H @ T(0, w)], "D"); m.add("climbing tray rung", box(.012, 2*w, .022, (-.012, 0, 0), .002), "galv", [H @ T(0, 0, z) for z in np.arange(.08, l, .16)], "D")
        for j, y in enumerate((-.080, -.050, -.018, .016, .046, .078)): rr = (.013, .015, .017, .014, .016, .011)[j]; m.add("cable in the climbing tray", sweep(circle(rr, 8), [(rr-.004+.003*math.sin(z*5+j+k), y+.004*math.sin(z*3.1+2*j), z) for z in np.linspace(.0, l+.02, 24)]), ("cable", "braid", "cable", "cable", "braid", "copper")[(j+k) % 6], H, "D")
        m.add("climbing tray tie", union(box(.004, 2*w-.004, .008, (.031, 0, 0), .001), *[box(.045, .004, .008, (.010, s*(w-.004), 0), .001) for s in (-1, 1)]), "plastic", [H @ T(0, 0, z) for z in np.arange(.16, l, .16)], "D"); m.add("climbing tray foot bracket", union(box(.05, .28, .010, (0, 0, .005), .002), box(.010, .28, .07, (-.02, 0, .035), .002)), "steel", [H @ T(-.004), H @ T(-.004, 0, l-.03)], "D")
        Q = polar(a, 4.235, Z1-.30); m.add("stage connector panel", union(box(.012, .38, .20, (0, 0, .10), .003), box(.070, .38, .010, (.032, 0, .005), .002)), "machined", Q, "D"); m.add("stage connector shell", rev([(0, 0), (.030, 0), (.030, .012), (.022, .016), (.022, .050), (.026, .052), (.026, .066), (0, .066)], 18), "brass", [Q @ T(-.005, y, z) @ Rot("y", -90) for y in (-.14, -.07, 0, .07, .14) for z in (.065, .145)], "D")
        m.add("connector tail", pipe([(-.068, 0, 0), (-.115, 0, 0), (-.125, 0, -.10), (.0, 0, -.20)], .010, .05, 8, 4), "cable", [Q @ T(0, y, .065) for y in (-.14, -.07, 0, .07, .14)], "D"); m.add("connector panel screw", rivet(.012, .005), "forged", [Q @ T(-.006, y, z) @ Rot("y", -90) for y in (-.178, .178) for z in (.03, .10, .17)], "D")
    # vent pipes from the dome up to the band
    for a, r in ((36, .085), (90, .060), (144, .085), (216, .060), (252, .085), (324, .060)):
        H = Rot("z", a); p0, n0 = dome(0, 3.30); up = p0+n0*.16; path = [p0-n0*.01, up+n0*.12, np.array([3.98, 0, 70.88]), np.array([4.10, 0, 71.05]), np.array([4.10, 0, Z1-.40])]
        m.add("vent pipe", pipe(path, r, 1.6*r+.06, 18, 7), "steel", H, "D"); m.add("vent pipe pad on the dome", rev([(r-.004, -.012), (r*2.1, -.012), (r*2.05, .008), (r*1.35, .016), (r*1.1, .05), (r-.004, .05)], 28), "steel", H @ on_dome(0, 3.30), "D")
        f, b = flange_pair(r, .022, 10, .014); W = [H @ aim(p0+n0*.12, p0+n0), H @ T(4.10, 0, 71.24)]; m.add("vent pipe flange pair", f, "machined", W, "D"); m.add("vent pipe flange bolts", b, "forged", W, "D")
        m.add("vent pipe bellows", rev([(r-.003, 0), (r, 0)]+[(r*(1.22 if i % 2 else 1.04), .012*(i+.5)) for i in range(10)]+[(r, .12), (r-.003, .12)], 24), "braid", H @ T(4.10, 0, 71.36), "D"); m.add("vent pipe outlet cup", rev([(r-.004, 0), (r*1.12, 0), (r*1.12, .02), (r*1.45, .055), (r*1.45, .07), (r*1.30, .07), (r-.004, .03)], 28), "machined", H @ T(4.10, 0, Z1-.44), "D")
        m.add("vent pipe strap", union(tube(r-.001, r+.007, .035, 24, -.0175), box(.014, 2.7*r+.05, .035, (r+.011, 0, 0), .002)), "steel", [H @ T(4.10, 0, 71.14), H @ T(4.10, 0, 71.53)], "D"); h0 = 4.10+r+.017; m.add("vent pipe hanger", union(box(.010, .06, .62, (h0+.004, 0, 71.415), .002), box(4.335-h0, .06, .010, ((4.335+h0)/2, 0, Z1-.327), .002)), "steel", H, "D")
    # small lines that climb some struts, with band clamps; sensors; earthing straps
    S_ = struts(); Ls = S_[0][3]; rb = .110
    for i, (a, s, f, _) in enumerate(S_):
        if i % 5 in (0, 3): m.add("conduit along a strut", pipe([(-.110, 0, .10), (-.095, 0, .28), (-rb-.013, 0, .62), (-rb-.013, 0, Ls-.38), (-.085, 0, Ls-.12), (-.095, 0, Ls+.02)], .009, .10, 8, 5), ("cable", "braid", "copper")[i % 3], f, "D"); m.add("strut band clamp", union(tube(rb-.001, rb+.0025, .016, 28, -.008), box(.024, .022, .016, (-rb-.010, .017, 0), .002), box(.018, .014, .018, (rb+.008, 0, 0), .002)), "machined", [f @ T(0, 0, z) for z in np.linspace(.72, Ls-.46, 6)], "D")
        if i % 5 == 1: m.add("strut sensor", union(box(.022, .034, .05, (rb+.010, 0, 0), .003), move(cyl(.009, .035, 12), T(rb+.010, 0, .02))), "paint_white", f @ T(0, 0, 1.32), "D"); m.add("strut sensor band", tube(rb-.001, rb+.002, .012, 28, -.006), "machined", [f @ T(0, 0, 1.32+z) for z in (-.032, .032)], "D"); m.add("strut sensor lead", pipe([(rb+.010, 0, .05), (rb+.012, .0, .10), (.082, .082, .20), (-.02, rb+.004, .32), (-.02, rb+.004, .80)], .004, .04, 6, 4), "cable", f @ T(0, 0, 1.32), "D")
    A = [polar(a, RN, Z0) for a in NODES]; m.add("earthing strap", sweep([(.014, -.0025), (.014, .0025), (-.014, .0025), (-.014, -.0025)], smooth([(-.045, .085, .072), (-.075, .085, .085), (-.085, .05, .045), (-.09, .0, .003)], .02, 5)), "braid", A, "D"); m.add("earthing strap lug", join(cyl(.016, .004, 14, 0), cyl(.007, .010, 10, .003)), "copper", [a @ T(*c) for a in A for c in ((-.045, .085, .067), (-.09, 0, 0))], "D")
    # cameras looking across the bays
    Az = (22.5, 97, 153, 204, 265, 354); cam = join(box(.13, .085, .085, (0, 0, 0), .008), move(rev([(0, .062), (.036, .062), (.040, .066), (.040, .105), (.034, .105), (.034, .082), (0, .082)], 24), Rot("y", 90)))
    Q = [polar(a, 4.27, Z1-.375) @ Rot("z", 180) @ Rot("y", 28) for a in Az]; m.add("camera housing", cam, "paint_white", Q, "D"); m.add("camera window", move(cyl(.0335, .004, 20, .081), Rot("y", 90)), "glass", Q, "D"); m.add("camera sun hood", box(.19, .105, .004, (.02, 0, .044), .001), "machined", Q, "D"); m.add("camera screw", rivet(.010, .004), "forged", [q @ T(x, s*.0425, z) @ Rot("x", -90*s) for q in Q for x in (-.05, .05) for z in (-.03, .03) for s in (-1, 1)], "D"); m.add("camera bracket", union(box(.09, .06, .008, (.055, 0, .080), .001), box(.008, .06, .10, (.014, 0, .034), .001)), "steel", [polar(a, 4.28, Z1-.398) for a in Az], "D")
    # small sensors on the dome with leads to the ring tray
    m.add("dome sensor", union(box(.05, .035, .010, (0, 0, .005), .002), move(cyl(.007, .03, 10), T(0, 0, .008))), "machined", [on_dome(a, 3.60, -.001) for a in range(14, 360, 24)], "D"); m.add("dome sensor lead", pipe([on_dome(0, 3.60)[:3, 3]+[0, 0, .03]]+[dome(q, r, .008)[0] for q, r in ((.6, 3.64), (1.0, 3.70), (1.1, 3.80))]+[cylp(1.1, Rt-.055, zt+.03)], .005, .02, 6, 3), "cable", ring(15, 0, 0, 14), "D")
    # the row under the truss: square cover plates (the hull's wide ports keep their room)
    V_ = [polar(a+o, L.R, 68.60) for a in NODES for o in (5.0, 9.0, 13.0) if all(abs(a+o-q) > 9.5 for q in (45, 135, 225, 279))]; m.add("small square cover plate", union(box(.006, .150, .150, (.003, 0, 0), .002), box(.010, .095, .095, (.005, 0, 0), .003)), "steel", V_, "C"); m.add("cover plate screw", rivet(.012, .005), "forged", [v @ T(.006, y, z) @ Rot("y", 90) for v in V_ for y in (-.061, 0, .061) for z in (-.061, 0, .061) if y or z], "C")
