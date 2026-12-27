"""The ship's payload bay: floor over the forward dome, dispenser, 22 flat simulators, slot door, and the services round the wall.
Dispenser, flat simulators and slot are shown in public broadcasts; sizes are assumed unless the layout says otherwise. Local rule: x points out of the slot."""
from rebuild.kit import *
WP = [66, 78, 90, 102, 114, 126, 138, 150, 162, 168.5, 186, 198, 210, 222, 234, 246, 258, 270, 282, 294]; EP = [-60, -44, -30, -15, 0, 15, 30, 44, 60]      # wall posts, clear of the header lines at 174 and 180
ZF = 106.49                                      # top of the grating (the dome's crown is at 106.26)
ZB = 106.34                                      # underside of the floor beams
DX0, DXM, DX1, DY, ZT = -1.14, .60, 2.34, 3.02, 111.25     # dispenser posts, side-frame plane, top beam axis
LEV = [106.55, 107.70, 108.90, 110.10, ZT]
Z0, PITCH, NS = 106.95, .19, 22                  # simulators
SW, SL = 2.9, 5.5
DOOR_DZ, DOOR_R = 1.0, 4.27                      # the door stands open: pulled in and lifted by this much
pt = lambda a, r, z: np.array([r*math.cos(rad(a)), r*math.sin(rad(a)), z])
def polyline_ties(P, step):                      # placements along a path, local z along it
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; out = []
    for s in np.arange(step/2, d[-1], step):
        i = min(np.searchsorted(d, s, "right")-1, len(P)-2); p = P[i]+(P[i+1]-P[i])*(s-d[i])/(d[i+1]-d[i]); out.append(aim(p, p+P[i+1]-P[i]))
    return out
def loom(path, n=6, rc=.011, seed=0, k=6):       # bundle of cables that wander a little round one another
    g = np.random.default_rng(seed); P = np.asarray(path, float); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; up = np.where(np.abs(t[:, 2:]) < .9, [[0, 0, 1.]], [[1., 0, 0]]); u = np.cross(up, t); u /= np.linalg.norm(u, axis=1)[:, None]; w = np.cross(t, u); s = np.linspace(0, 1, len(P)); out = []
    for i in range(n):
        q = 0 if i == 0 else rc*2.05; a = 2*math.pi*i/max(n-1, 1)+.5*np.sin(s*g.uniform(10, 25)+g.uniform(0, 6)); out.append(sweep(circle(rc*g.uniform(.75, 1.05), k), P+q*(np.cos(a)[:, None]*u+np.sin(a)[:, None]*w)))
    return join(*out)
def outline(half_s, half_h, r, n=10, step=.12):  # rounded slot in (arc length, z), anticlockwise, with outward normals
    P, N = [], []
    for cx, cz, a0 in ((half_s-r, half_h-r, 0), (-half_s+r, half_h-r, 90), (-half_s+r, -half_h+r, 180), (half_s-r, -half_h+r, 270)):
        for a in np.linspace(a0, a0+90, n): P.append((cx+r*math.cos(rad(a)), cz+r*math.sin(rad(a)))); N.append((math.cos(rad(a)), math.sin(rad(a))))
    Q, M = [], []
    for i in range(len(P)):
        p, q = np.array(P[i]), np.array(P[(i+1) % len(P)]); l = np.linalg.norm(q-p); k = max(1, int(l/step))
        if l < 1e-6: continue
        for j in range(k): Q.append(p+(q-p)*j/k); M.append(np.array(N[i])*(1-j/k)+np.array(N[(i+1) % len(P)])*j/k)
    return np.array(Q), np.array(M)
def wrap(s, z, r, zc): return np.stack([r*np.cos(s/L.R), r*np.sin(s/L.R), z+zc], -1)
def band(sec, half_s, half_h, r, zc, dr=0):      # section [(offset outward from the slot's edge, radius)] carried round the slot
    Q, N = outline(half_s, half_h, r); k = len(sec); n = len(Q); V = np.vstack([wrap(Q[:, 0]+o*N[:, 0], Q[:, 1]+o*N[:, 1], rr+dr, zc)[None] for o, rr in sec]).transpose(1, 0, 2).reshape(-1, 3); F = []
    for i in range(n):
        for j in range(k): a, b, c, d = i*k+j, i*k+(j+1) % k, ((i+1) % n)*k+(j+1) % k, ((i+1) % n)*k+j; F += [(a, b, c), (a, c, d)]
    m = (V, np.array(F)); return m if volume(m) > 0 else (V, m[1][:, ::-1])
def curved(half_s, half_h, r, r0, t, zc, n=60):  # curved plate with round ends: columns of the slot's outline
    s = np.concatenate([-half_s+r-r*np.cos(np.linspace(0.02, math.pi/2, 9)), np.linspace(-half_s+r, half_s-r, n)[1:-1], half_s-r+r*np.cos(np.linspace(math.pi/2, .02, 9))]); ex = np.maximum(np.abs(s)-(half_s-r), 0); h = half_h-r+np.sqrt(np.maximum(r*r-ex*ex, 1e-6))
    def fn(u, v): i = int(round(u*(len(s)-1))); z = (2*v-1)*h[i]; a = s[i]/L.R; return (r0*math.cos(a), r0*math.sin(a), zc+z), (math.cos(a), math.sin(a), 0)
    return sheet(fn, len(s), 3, t)
# ---------------------------------------------------------------- hardware
def rod(l, r, neck=.6, n=12): return rev([(0, 0), (r*neck, 0), (r*neck, .05), (r, .10), (r, l-.10), (r*neck, l-.05), (r*neck, l), (0, l)], n)
def clevis(w=.10, r=.025):                       # foot on z = 0, pin at z = .06, ears either side of y = 0
    e = lambda y: move(prism([(-w*.38, 0), (w*.38, 0), (w*.22, .075), (0, .09), (-w*.22, .075)], .010), T(0, y+.005, 0.008) @ Rot("x", 90)); return join(box(w, w, .012, (0, 0, .006)), e(.024), e(-.024), move(cyl(.011, .078, 10, -.039), T(0, 0, .062) @ Rot("x", 90)), move(cyl(.018, .010, 6), T(0, -.029, .062) @ Rot("x", 90)))
def link(p=.08):                                 # one chain link: two side plates, two rollers, pin
    q = [(math.cos(rad(a))*.018, math.sin(rad(a))*.018-p/2) for a in range(180, 361, 45)]+[(math.cos(rad(a))*.018, math.sin(rad(a))*.018+p/2) for a in range(0, 181, 45)]; s = prism(q, .005); return join(move(s, T(0, .018, 0) @ Rot("x", 90) @ T(0, 0, 0)), move(s, T(0, -.013, 0) @ Rot("x", 90)), move(cyl(.013, .026, 8, -.013, 0), T(0, 0, p/2) @ Rot("x", 90)), move(cyl(.007, .050, 6, -.025, 0), T(0, 0, p/2) @ Rot("x", 90)))
def sprocket(r=.08, n=10):
    p = []
    for i in range(n): p += [((r+o)*math.cos(2*math.pi*(i+f)/n), (r+o)*math.sin(2*math.pi*(i+f)/n)) for f, o in ((-.32, -.012), (-.14, .012), (.14, .012), (.32, -.012))]
    return move(join(prism(p, .016, centre=True, holes=[circle(.012, 8, (.045*math.cos(rad(a)), .045*math.sin(rad(a)))) for a in range(0, 360, 60)]), tube(.022, .036, .06, 16, -.03)), Rot("x", 90))
def pillow(r=.03):                               # bearing block, shaft along y, foot on z = 0, shaft axis at z = .07
    b = prism([(-.09, 0), (.09, 0), (.09, .018), (.052, .03), (.046, .085), (.028, .112), (-.028, .112), (-.046, .085), (-.052, .03), (-.09, .018)], .05, centre=True, holes=[circle(r, 16, (0, .07))]); return join(move(b, Rot("x", 90)), move(tube(r, r+.012, .062, 16, -.031), T(0, 0, .07) @ Rot("x", 90)), move(bolt(.014), T(.072, 0, .018)), move(bolt(.014), T(-.072, 0, .018)), move(cyl(.006, .02, 8), T(0, 0, .11)))
def motor(r=.075, l=.24):                        # along z, face on z = 0: flange, finned body, end bell, connector box with gland
    f = [(0, 0), (r*1.25, 0), (r*1.25, .014), (r*.92, .014)]
    for i in range(9): z = .03+i*(l-.08)/9; f += [(r*.92, z), (r, z), (r, z+.006), (r*.92, z+.006)]
    f += [(r*.92, l-.03), (r*.98, l-.03), (r*.98, l-.008), (r*.8, l), (0, l)]; return join(rev(f, 28), box(.07, .05, .09, (r+.015, 0, l*.55)), move(cyl(.014, .05, 10), T(r+.02, 0, l*.55+.045)), *[move(bolt(.010), T(r*1.1*math.cos(rad(a)), r*1.1*math.sin(rad(a)), .014)) for a in (45, 135, 225, 315)])
def gearbox(sx=.24, sy=.18, sz=.22):             # split casting with ribs, flange line, cover and plug; centred
    b = [box(sx, sy, sz, bevel=.022), box(sx+.036, sy+.036, .022, bevel=.004)]; b += [box(.010, sy+.022, sz*.8, (x, 0, 0), .002) for x in np.linspace(-sx*.36, sx*.36, 4)]; b += [move(bolt(.012), T(x, y, .011)) for x in (-sx*.4, 0, sx*.4) for y in (-sy/2-.010, sy/2+.010)]; b += [move(cyl(.06, .02, 20), T(0, 0, sz/2-.002)), move(bolt(.016), T(.0, 0, sz/2+.018))]; return join(*b)
def boxlid(sx, sy, sz, glands=3):                # junction box, back on x = 0, lid toward +x, glands underneath
    b = [box(sx, sy, sz, (sx/2, 0, 0), .006), box(.010, sy*1.05, sz*1.05, (sx+.004, 0, 0), .003)]; b += [move(bolt(.008), T(sx+.009, y*sy*.45, z*sz*.45) @ Rot("y", 90)) for y in (-1, 1) for z in (-1, 0, 1)]; b += [box(.012, .03, sz*1.25, (.006, y*sy*.3, 0), .002) for y in (-1, 1)]
    b += [move(join(cyl(.016, .018, 6), cyl(.011, .034, 10)), T(sx*.5, y, -sz/2) @ Rot("x", 180)) for y in np.linspace(-sy*.32, sy*.32, glands)]; return join(*b)
def camera_body():                               # looks along +x, foot at z = 0
    return join(box(.17, .085, .08, (0, 0, .105), .008), box(.20, .10, .008, (.01, 0, .150), .002), move(tube(.026, .036, .045, 20), T(.084, 0, .105) @ Rot("y", 90)), box(.03, .012, .07, (-.02, .040, .035), .002), box(.03, .012, .07, (-.02, -.040, .035), .002), box(.10, .11, .008, (-.02, 0, .004), .002), move(cyl(.013, .04, 10), T(-.085, 0, .10) @ Rot("y", -90)), *[move(bolt(.008), T(x, y, .008)) for x in (-.055, .015) for y in (-.045, .045) if x < 0 or 1])
def lamp_body():                                 # looks along +x: finned back, bezel, cage bars, yoke; foot at z = 0
    b = [rev([(0, -.05), (.05, -.05), (.05, -.04), (.075, -.02), (.085, .02), (.095, .02), (.095, .035), (.078, .035), (.074, .018), (0, .018)], 24)]; m = move(join(*b), T(0, 0, .14) @ Rot("y", 90)); return join(m, *[box(.05, .006, .10, (-.065, y, .14), .001) for y in np.linspace(-.036, .036, 5)], *[move(cyl(.0035, .19, 6, -.095, 0), T(.044, y, .14)) for y in (-.045, 0, .045)], move(cyl(.0035, .19, 6, -.095, 0), T(.044, 0, .14) @ Rot("x", 90)), box(.035, .006, .14, (0, .098, .075), .001), box(.035, .006, .14, (0, -.098, .075), .001), box(.05, .205, .008, (0, 0, .004), .002))
def turnbuckle(): return join(*[box(.012, .012, .16, (x, 0, 0), .003) for x in (-.02, .02)], cyl(.026, .03, 6, .075, .003), cyl(.026, .03, 6, -.105, .003))
def bellows(r, l, n=10, seg=28):
    p = [(r*.94, 0)]; q = l/n
    for i in range(n): p += [(r, i*q+.15*q), (r*1.13, i*q+.4*q), (r*1.13, i*q+.6*q), (r, i*q+.85*q)]
    p += [(r*.94, l)]; return rev(p+[(a-.006, z) for a, z in reversed(p[1:-1])]+[], seg) if False else rev(p+[(r*.88, l), (r*.88, 0)], seg)
def flexlink(): return join(box(.07, .010, .055, (0, .045, 0), .003), box(.07, .010, .055, (0, -.045, 0), .003), box(.012, .09, .006, (0, 0, .024), .001), box(.012, .09, .006, (0, 0, -.024), .001), move(cyl(.011, .105, 8, -.0525, 0), T(-.028, 0, 0) @ Rot("x", 90)))
# ================================================================ the bay
def floor(m):
    I = beam_i(.12, .075, .008, .010, 1.); xs = np.arange(-5, 6)*.75; RI = 4.06
    m.add("floor beam, I section", I, "galv", [T(x, -math.sqrt(RI**2-x*x), ZB+.06) @ Rot("x", -90) @ S(1, 1, 2*math.sqrt(RI**2-x*x)) for x in xs], "D")
    C = channel(.09, .045, .006, .74); at = [T(x+.005, y, ZB+.065) @ Rot("y", 90) @ Rot("z", 90) for x in xs[:-1] for y in np.arange(-3.5, 3.6, 1.) if max(math.hypot(x, abs(y)), math.hypot(x+.75, abs(y))) < 4.02]
    m.add("floor cross member, channel", C, "galv", at, "D"); c = join(box(.05, .006, .07, bevel=.001), box(.006, .05, .07, (.025, .022, 0), .001), move(bolt(.012), T(.005, .003, .018) @ Rot("x", -90)), move(bolt(.012), T(.005, .003, -.018) @ Rot("x", -90))); m.add("beam end cleat with bolts", c, "steel", [a @ T(0, 0, z) @ Rot("y", 90) for a in at for z in (.03, .71)], "D")
    m.add("floor edge ring, channel", rev([(4.06, ZB), (4.17, ZB), (4.17, ZB+.012), (4.075, ZB+.012), (4.075, ZB+.128), (4.17, ZB+.128), (4.17, ZF+.05), (4.158, ZF+.05), (4.158, ZB+.14), (4.06, ZB+.14)], 144, 184.5, 530.), "steel", grade="D"); m.add("floor edge link round the header lines", join(rev([(3.90, ZB), (3.965, ZB), (3.965, ZB+.012), (3.912, ZB+.012), (3.912, ZF), (3.90, ZF)], 144, 168, 186.5), *[move(join(box(.30, .012, .13, (.02, 0, 0), .002), *[move(bolt(.012), T(x, .006, z) @ Rot("x", -90)) for x in (-.09, .13) for z in (-.035, .035)]), polar(a, 4.03, ZB+.075)) for a in (169.6, 184.9)]), "steel", grade="D")
    R1 = rev([(4.27, 105.02), (4.436, 105.02), (4.436, 105.20), (4.424, 105.20), (4.424, 105.032), (4.27, 105.032)], 144); m.add("floor foot ring, angle", R1, "steel", grade="D"); b = bolt(.018); m.add("foot ring bolt", b, "steel", [polar(a, 4.424, 105.12) @ Rot("y", -90) for a in np.arange(1, 360, 5)], "D")
    A = [15*k+7.5 for k in range(24)]; p, q = pt(0, 4.30, 105.095), pt(0, 4.13, ZB-.06); s = between(p, q, lambda l: rod(l, .028)); m.add("floor strut, upright", s, "steel", [Rot("z", a) for a in A if a != 172.5], "D"); q2 = pt(12.5, 4.12, ZB-.06); s2 = between(pt(2.2, 4.30, 105.10), q2, lambda l: rod(l, .020)); m.add("floor strut, sloping", s2, "steel", [Rot("z", a) for a in A if a != 172.5]+[Rot("z", a) @ S(1, -1, 1) for a in A if a != 187.5], "D")
    cl = clevis(); m.add("strut clevis with pin", cl, "machined", [polar(a, 4.30, 105.032) for a in A if a != 172.5]+[polar(a, 4.13, ZB) @ Rot("x", 180) for a in A if a != 172.5], "D")
    # grating
    bw, rr = .75, 4.05; full = None; same = []; n = 0; clips = []
    for x in xs[:-1]:
        for y in np.arange(-4., 4., 1.):
            bars = []; whole = max(math.hypot(a, c) for a in (x, x+bw) for c in (y, y+1)) < rr; hatch = (abs(x+3.) < .01 and y in (-1., 0.))
            if hatch: continue
            for yy in np.arange(y+.025, y+1, .042):
                h = (3.89 if x < -3 and -.3 < yy < .75 else rr)**2-yy*yy
                if h <= 0: continue
                a, c = max(x+.006, -math.sqrt(h)), min(x+bw-.006, math.sqrt(h))
                if c-a > .04: bars.append(box(c-a, .005, .028, ((a+c)/2, yy, ZF-.014), 0))
            for xx in np.arange(x+.075, x+bw, .15):
                h = (3.89 if xx < -3.88 else rr)**2-xx*xx
                if h <= 0: continue
                a, c = max(y+.01, -math.sqrt(h)), min(y+.995, math.sqrt(h))
                if c-a > .04: bars.append(box(.007, c-a, .007, (xx, (a+c)/2, ZF-.0035), 0))
            if len(bars) < 6: continue
            clips += [T(xx, yy, ZF) for xx in (x+.035, x+bw-.035) for yy in (y+.15, y+.85) if math.hypot(xx, yy) < 3.98]
            if whole:
                if full is None: full = (x, y, join(*bars))
                same.append(T(x-full[0], y-full[1]))
            else: m.add("floor grating panel, cut to the round", join(*bars), "galv", grade="D")
    m.add("floor grating panel", full[2], "galv", same, "D"); m.add("grating clip with bolt", join(box(.05, .062, .004, (0, 0, .002), 0), box(.012, .010, .03, (.018, .026, -.012), 0), box(.012, .010, .03, (.018, -.026, -.012), 0), move(bolt(.010), T(0, 0, .004))), "machined", clips, "D")
    h = join(box(.70, 1.96, .012, bevel=.003), box(.60, .03, .03, (0, .5, -.02)), box(.60, .03, .03, (0, -.5, -.02)), *[move(pipe([(-.07, 0, 0), (-.07, 0, .06), (.07, 0, .06), (.07, 0, 0)], .008, .02, 8, 4), T(.2*i, y, .005)) for i in (-1, 1) for y in (-.7, .7)], *[move(bolt(.014), T(x, y, .006)) for x in (-.32, .32) for y in np.linspace(-.92, .92, 9)]); m.add("floor access cover with handles", h, "plate", T(-2.625, 0, ZF-.006), "D")
def simulators(m):
    lev = [(1.5 if i == 0 else DXM, 0, Z0+i*PITCH) for i in range(NS)]; at = [T(*p) for p in lev]; put = lambda loc: [a @ b for a in at for b in loc]; hx, hy = SW/2, SL/2
    f = [box(SW-.02, SL-.02, .010, (0, 0, .057), .003)]+[box(.66, 1.28, .004, (x, y, .0635), .0015) for x in (-1.05, -.35, .35, 1.05) for y in (-2.0, -.67, .67, 2.0)]; m.add("simulator face plate with raised panels", join(*f), "satellite", at, "C")
    e = []
    for z, w, h in ((.040, .030, .024), (-.053, .040, .024)): e += [box(SW, w, h, (0, y, z), .003) for y in (-hy+w/2, hy-w/2)]+[box(w, SL-2*w, h, (x, 0, z), .003) for x in (-hx+w/2, hx-w/2)]
    for y in np.arange(-hy+.25, hy, .25): e += [box(.012, .010, .075, (x, y, -.006), 0) for x in (-hx+.012, hx-.012)]
    for x in np.arange(-hx+.20, hx, .25): e += [box(.010, .012, .075, (x, y, -.006), 0) for y in (-hy+.012, hy-.012)]
    m.add("simulator edge rail, upper and lower with uprights", join(*e), "steel", at, "C")
    def rib(l, h=.092, n=9): c = l/n; return move(prism([(-l/2, -h/2), (l/2, -h/2), (l/2, h/2), (-l/2, h/2)], .006, centre=True, holes=[circle(.030, 10, (-l/2+c*(i+.5), 0)) for i in range(n)]), Rot("x", 90))
    m.add("simulator long rib with lightening holes", rib(SL-.09, n=18), "steel", put([T(x, 0, .004) @ Rot("z", 90) for x in (-.72, 0, .72)]), "D"); m.add("simulator cross rib", rib(SW-.09, n=10), "steel", put([T(0, y, .002) for y in (-2.0, -1.2, -.4, .4, 1.2, 2.0)]), "D")
    m.add("simulator ballast block with bolts", join(box(.34, .46, .055, bevel=.006), *[move(bolt(.016), T(x, y, -.0275) @ Rot("x", 180)) for x in (-.13, .13) for y in (-.19, .19)]), "cast", put([T(x, y, .022) for x in (-1.06, 1.06) for y in (-1.6, 0, 1.6)]), "D")
    k = join(prism([(-.13, .02), (-.13, -.02), (.0, -.02), (.02, 0), (.02, .13), (-.02, .13), (-.02, .035), (-.04, .02)], .112, centre=True), move(cyl(.02, .125, 14, -.0625), T(-.005, .004, 0))); m.add("simulator corner casting", k, "machined", put([T(sx*(hx-.012), sy*(hy-.012), -.003) @ S(sx, -sy, 1) for sx in (-1, 1) for sy in (-1, 1)]), "D")
    y = join(box(.07, .05, .010, (0, 0, .005), .002), move(rev([(.014, -.006), (.026, -.006), (.026, .006), (.014, .006)], 14), T(0, 0, .030) @ Rot("x", 90)), move(bolt(.007), T(.026, 0, .010)), move(bolt(.007), T(-.026, 0, .010))); m.add("simulator lifting eye", y, "forged", put([T(x, sy*(hy-.035), .062) @ S(.95) for x in (-.95, .95) for sy in (-1, 1)]), "D")
    p = rev([(0, -.002), (.028, -.002), (.028, .012), (.018, .018), (.018, .046), (.012, .060), (0, .060)], 14); m.add("simulator tie-down pin and cup", p, "machined", [a @ T(x, sy*(hy-.09), .064) for a in at[1:-1] for x in (-1.25, -.35, .35, 1.25) for sy in (-1, 1)], "D")
    d = join(box(.12, .003, .045, bevel=.0008), box(.10, .0014, .010, (0, -.002, .010), 0), box(.07, .0014, .006, (-.012, -.002, -.004), 0), box(.085, .0014, .006, (-.005, -.002, -.013), 0)); m.add("simulator data plate", d, "plate", put([T(hx, -.62, -.004) @ Rot("z", 90), T(-hx, .62, -.004) @ Rot("z", -90), T(-.60, -hy, -.004), T(.60, hy, -.004) @ Rot("z", 180)]), "D")
    m.add("simulator guide shoe", join(box(.10, .05, .05, (0, .020, 0), .004), box(.03, .035, .05, (-.032, .055, 0), .003), box(.03, .035, .05, (.032, .055, 0), .003)), "plastic", [a @ T(x-DXM, sy*(hy-.0), -.004) @ S(1, sy, 1) for a in at[1:] for x in (-.45, 1.65) for sy in (-1, 1)], "D")
    b = bolt(.012); m.add("simulator rail bolt", b, "steel", put([T(sx*hx, yy, z) @ Rot("y", 90*sx) for sx in (-1, 1) for yy in np.linspace(-2.45, 2.45, 8) for z in (.040,)]+[T(xx, sy*hy, -.053) @ Rot("x", -90*sy) for sy in (-1, 1) for xx in (-1.2, -.4, .4, 1.2)]), "D")
    h = loom([(-hx+.055, yy, -.02+.008*math.sin(9*yy)) for yy in np.linspace(-2.3, 2.3, 40)], 3, .007, 3, 5); m.add("simulator harness", h, "cable", at, "D")
def dispenser(m):
    sq = .11; PX = (DX0, DXM, DX1)
    def tubebar(p, q, a=sq, t=.006): return between(p, q, lambda l: tube_sq(a, t, l))
    parts = [tubebar((x, 0, LEV[0]-.055), (x, 0, ZT+.055)) for x in PX]
    for z in LEV:
        for a, b in zip(PX, PX[1:]): parts.append(tubebar((a+sq/2, 0, z), (b-sq/2, 0, z), .09))
    for i, (z0, z1) in enumerate(zip(LEV, LEV[1:])):
        for j, (a, b) in enumerate(zip(PX, PX[1:])): u, w = ((a, z0), (b, z1)) if (i+j) % 2 else ((b, z0), (a, z1)); u, w = np.array(u), np.array(w); d = (w-u)/np.linalg.norm(w-u); u, w = u+d*.10, w-d*.10; parts.append(tubebar((u[0], 0, u[1]), (w[0], 0, w[1]), .06, .005))
    m.add("dispenser side frame, welded", join(*parts), "paint_white", [T(0, DY, 0), T(0, -DY, 0)], "C")
    g = join(prism([(-.17, -.10), (-.10, -.17), (.10, -.17), (.17, -.10), (.17, .10), (.10, .17), (-.10, .17), (-.17, .10)], .010)); gat = [T(x, s*(DY+sq/2), z) @ Rot("x", -90*s) for x in PX for z in LEV[1:-1] for s in (-1, 1)]+[T(x, s*(DY+sq/2), z) @ Rot("x", -90*s) for x in PX for z in (LEV[0]+.06, ZT-.06) for s in (-1, 1)]; m.add("dispenser gusset plate", g, "paint_white", gat, "D")
    b = bolt(.018); m.add("dispenser gusset bolt", b, "steel", [a @ T(x, y, .010) for a in gat for x, y in ((-.12, .035), (-.12, -.035), (.12, .035), (.12, -.035), (0, .12), (0, -.12))], "D")
    # cross members between the side frames
    cb = lambda x, z, a=.10: between((x, -DY+sq/2, z), (x, DY-sq/2, z), lambda l: tube_sq(a, .006, l)); X = cb(0, 0); m.add("dispenser cross beam", X, "paint_white", [T(DX0, 0, z) for z in LEV]+[T(DX1, 0, z) for z in (LEV[0], 107.42, 108.9, 110.1, ZT)]+[T(DXM, 0, ZT)], "D")
    kb = join(prism([(0, 0), (.16, 0), (.16, .03), (.03, .16), (0, .16)], .010, centre=True)); cs = [(x, z) for x in (DX0, DX1) for z in (107.70 if x < 0 else 107.42, 108.9, 110.1, ZT)]; m.add("dispenser knee plate", kb, "paint_white", [T(x, s*(DY-sq/2), z-.05) @ Rot("z", 90 if s < 0 else -90) @ Rot("x", -90) @ T(0, 0, dz) for x, z in cs for s in (-1, 1) for dz in (-.03, .03)], "D")
    # rod cross braces, back and front
    rods, tb, fk = [], [], []
    for x, zs in ((DX0, [(106.6, 107.7), (107.7, 108.9), (108.9, 110.1), (110.1, ZT)]), (DX1, [(107.42, 108.9), (108.9, 110.1), (110.1, ZT)])):
        for z0, z1 in zs:
            for s in (-1, 1):
                for y0, y1 in ((-2.9, -.06), (2.9, .06)):
                    dx = .018*s; p, q = np.array([x+dx, y0, z0+.12 if s > 0 else z1-.12]), np.array([x+dx, y1, z1-.12 if s > 0 else z0+.12]); m.add("dispenser tie rod", between(p, q, lambda l: cyl(.011, l, 8, 0, 0)), "steel", grade="D"); tb.append(aim(p, q) @ T(0, 0, .42*np.linalg.norm(q-p))); fk += [aim(p, q), aim(q, p)]
    m.add("dispenser tie rod turnbuckle", turnbuckle(), "machined", tb, "D"); m.add("dispenser tie rod fork with pin", join(box(.012, .036, .10, (.014, 0, 0), .003), box(.012, .036, .10, (-.014, 0, 0), .003), box(.04, .036, .02, (0, 0, .05), .003), move(cyl(.009, .06, 8, -.03), T(0, 0, -.03) @ Rot("y", 90))), "machined", fk, "D")
    lug = join(box(.012, .14, .16, bevel=.003), box(.05, .10, .010, (0, 0, .085), .002)); m.add("dispenser tie rod lug plate", lug, "paint_white", [T(x, y, z) for x, zs in ((DX0, (107.7, 108.9, 110.1)), (DX1, (108.9, 110.1))) for z in zs for y in (-2.88, 0, 2.88)], "D")
    # guide rails
    GR = move(prism([(-.035, 0), (.035, 0), (.035, .010), (.008, .012), (.008, .058), (-.008, .058), (-.008, .012), (-.035, .010)], ZT-107.05, 107.0), T()); gx = [(x, s) for x in (-.45, 1.65) for s in (-1, 1)]; m.add("guide rail, T section", GR, "machined", [T(x, s*2.93, 0) @ S(1, -s, 1) for x, s in gx], "D")
    rb = join(box(.11, .012, .10, (0, .006, 0), .003), box(.05, .03, .06, (0, .022, 0), .004), *[move(bolt(.011), T(.043*i, .0, .034*j) @ Rot("x", 90)) for i in (-1, 1) for j in (-1, 1)]); m.add("guide rail bracket with bolts", rb, "steel", [T(x, s*2.93, z) @ S(1, s, 1) for x, s in gx for z in LEV[1:]], "D")
    # lift chains
    ZL, ZU, rs = 106.70, 111.12, .08; links = []; dogs = []
    for x in (.05, 1.15):
        for s in (-1, 1):
            H = ZU-ZL; per = 2*H+2*math.pi*rs; n = round(per/.08); 
            for i in range(n):
                q = i*per/n
                if q < H: p, a = (rs, ZL+q), 0
                elif q < H+math.pi*rs: t = (q-H)/rs; p, a = (rs*math.cos(t), ZU+rs*math.sin(t)), t
                elif q < 2*H+math.pi*rs: p, a = (-rs, ZU-(q-H-math.pi*rs)), math.pi
                else: t = math.pi+(q-2*H-math.pi*rs)/rs; p, a = (rs*math.cos(t), ZL+rs*math.sin(t)), t
                links.append(T(x+p[0], s*2.87, p[1]) @ Rot("y", -math.degrees(a)))
            dogs += [T(x+rs, s*2.87, Z0+i*PITCH-.075) @ S(1, -s, 1) for i in range(1, NS)]
    m.add("lift chain link", link(), "forged", links, "D"); m.add("chain carrier dog", join(box(.05, .04, .06, (0, .022, 0), .006), box(.06, .13, .016, (0, .095, 0), .004), move(cyl(.010, .07, 8, -.035), T(0, .03, 0) @ Rot("y", 90))), "machined", dogs, "D")
    m.add("chain sprocket", sprocket(), "machined", [T(x, s*2.87, z) for x in (.05, 1.15) for s in (-1, 1) for z in (ZL, ZU)], "D")
    sh = move(rev([(0, -2.98), (.026, -2.98), (.026, -2.80), (.030, -2.79), (.030, -.12), (.055, -.12), (.055, -.07), (.030, -.07), (.030, .07), (.055, .07), (.055, .12), (.030, .12), (.030, 2.79), (.026, 2.80), (.026, 2.98), (0, 2.98)], 20), Rot("x", 90)); m.add("chain cross shaft with couplings", sh, "machined", [T(x, 0, z) for x in (.05, 1.15) for z in (ZL, ZU)], "D")
    pl = pillow(); m.add("shaft pillow block", pl, "cast", [T(x, y, ZL-.07) for x in (.05, 1.15) for y in (-2.72, -1.45, 1.45, 2.72)]+[T(x, y, ZU+.07) @ Rot("x", 180) for x in (.05, 1.15) for y in (-2.72, -1.45, 1.45, 2.72)], "D"); m.add("pillow block pedestal", join(box(.20, .09, .012, (0, 0, .134), .002), box(.012, .08, .13, (.07, 0, .065), .002), box(.012, .08, .13, (-.07, 0, .065), .002), box(.13, .010, .12, (0, 0, .065), .002), box(.24, .10, .010, (0, 0, .005), .002)), "steel", [T(x, y, ZF) for x in (.05, 1.15) for y in (-2.72, -1.45, 1.45, 2.72)], "D")
    tl = between((DX0+.05, 0, 0), (DX1-.05, 0, 0), lambda l: channel(.10, .05, .007, l)); m.add("top shaft beam, channel", tl, "paint_white", [T(0, y, ZU+.12) for y in (-2.72, -1.45, 1.45, 2.72)], "D")
    # drives: gearbox and motor on the lower shafts and on the upper
    dr = [T(x, s*.45, ZL) for x in (.05, 1.15) for s in (-1, 1)]; gb = gearbox(.20, .22, .28); m.add("lift drive gearbox", gb, "cast", dr, "D"); m.add("lift drive motor", motor(), "paint_grey", [d @ T((-1 if d[0, 3] < .5 else 1)*.10, 0, .02) @ Rot("y", -90 if d[0, 3] < .5 else 90) for d in dr], "D"); m.add("lift drive base plate", join(box(.34, .30, .014, (0, 0, .007), .003), *[box(.012, .24, .06, (x, 0, .04), .002) for x in (-.10, .10)], *[move(bolt(.016), T(x, y, .014)) for x in (-.145, .145) for y in (-.12, .12)]), "steel", [T(d[0, 3], d[1, 3], ZF) for d in dr], "D")
    # hold latches at the posts
    la = join(box(.07, .05, .07, (0, .025, 0), .006), prism([(-.02, -.02), (.02, -.02), (.02, .02), (-.02, .02)], .001), box(.022, .10, .022, (0, -.03, .012), .004), move(cyl(.010, .09, 10, -.045), T(0, .015, .012) @ Rot("y", 90)), move(cyl(.013, .05, 10), T(0, .02, .03)), move(bolt(.010), T(0, .02, .08))); lat = [T(x, s*(DY-sq/2), Z0+i*PITCH-.035) @ S(1, s, 1) @ T(0, -.05, 0) for i in range(1, NS) for x, s in ((DXM, 1), (DXM, -1))]; m.add("hold latch, spring pawl", la, "machined", lat, "D")
    strip = box(.12, .012, 4.2, bevel=.002); m.add("latch mounting strip", strip, "steel", [T(DXM, s*(DY-sq/2-.0), 109.0) for s in (-1, 1)], "D")
    # exit rails and rollers
    ry = (-2.55, -.95, .95, 2.55); xr0, xr1 = -.9, 3.3; rl = between((xr0, 0, 0), (xr1, 0, 0), lambda l: channel(.09, .045, .006, l)); m.add("exit rail, channel", rl, "machined", [T(0, y, 106.82) for y in ry]+[T(0, y+.10, 106.82) @ S(1, -1, 1) for y in ry], "D")
    xs = np.arange(xr0+.10, xr1, .165); m.add("exit rail roller with bearings", join(move(rev([(0, -.032), (.012, -.032), (.012, -.028), (.033, -.028), (.035, -.024), (.035, .024), (.033, .028), (.012, .028), (.012, .032), (0, .032)], 18), Rot("x", 90))), "rubber", [T(x, y+.05, 106.848) for y in ry for x in xs], "D"); m.add("roller axle with nuts", join(move(cyl(.009, .125, 8, -.0625), Rot("x", 90)), move(cyl(.016, .010, 6, .052), Rot("x", 90)), move(cyl(.016, .010, 6, -.062), Rot("x", 90))), "steel", [T(x, y+.05, 106.848) for y in ry for x in xs], "D")
    leg = join(box(.09, .16, .010, (0, 0, .005), .002), box(.08, .010, .28, (0, .056, .14), .002), box(.08, .010, .28, (0, -.056, .14), .002), box(.010, .10, .16, (0, 0, .09), .002), *[move(bolt(.012), T(x, y, .010)) for x in (-.03, .03) for y in (-.070, .070)]); m.add("exit rail leg", leg, "steel", [T(x, y+.05, ZF) for y in ry for x in (-.8, -.25, .55, 1.6, 2.2, 2.75, 3.2)], "D")
    # pusher
    m.add("pusher bar with pads", join(box(.08, 4.7, .09, bevel=.006), *[box(.03, .16, .10, (.05, y, 0), .008) for y in (-2.1, -.7, .7, 2.1)], *[box(.10, .012, .05, (-.02, y, -.06), .002) for y in (-1.36, -1.24, 1.24, 1.36)]), "paint_white", T(-.02, 0, 106.95), "D")
    n = 60; scr = move(rev([(0, -2.55), (.012, -2.55)]+[(r_, -2.5+i*4.4/n+d) for i in range(n) for d, r_ in ((0, .015), (.02, .021), (.045, .021), (.06, .015))]+[(.012, 1.95), (0, 1.95)], 10), Rot("y", 90)); m.add("pusher screw", scr, "machined", [T(0, y, 106.80) for y in (-1.3, 1.3)], "D"); m.add("pusher nut block", join(box(.12, .11, .10, bevel=.008), move(tube(.024, .042, .05, 18), T(.05, 0, 0) @ Rot("y", 90)), *[move(bolt(.010), T(-.03+.06*i, -.03+.06*j, .05)) for i in (0, 1) for j in (0, 1)]), "brass", [T(-.05, y, 106.80) for y in (-1.3, 1.3)], "D")
    pb = move(pillow(.018), Rot("z", 90)); m.add("pusher screw bearing", pb, "cast", [T(x, y, 106.73) for x in (-2.15, 1.85) for y in (-1.3, 1.3)], "D"); m.add("pusher bearing pedestal", join(box(.09, .22, .010, (0, 0, .235), .002), box(.07, .16, .23, (0, 0, .115), .006), box(.12, .26, .010, (0, 0, .005), .002)), "steel", [T(x, y, ZF) for x in (-2.15, 1.85) for y in (-1.3, 1.3)], "D")
    m.add("pusher drive gearbox", gearbox(.22, .20, .26), "cast", [T(-2.52, y, 106.76) for y in (-1.3, 1.3)], "D"); m.add("pusher drive motor", motor(.07, .30), "paint_grey", [T(-2.52, y+(.11 if y < 0 else -.11), 106.80) @ Rot("x", -90 if y < 0 else 90) for y in (-1.3, 1.3)], "D"); m.add("pusher drive stand", box(.26, .24, .14, bevel=.01), "steel", [T(-2.52, y, ZF+.07) for y in (-1.3, 1.3)], "D")
    # cable chain to the pusher
    pth = [(-2.3+i*.056, .25, 106.53) for i in range(38)]; c = .11; pth += [(-.17+c*math.sin(t), .25, 106.64-c*math.cos(t)) for t in np.linspace(.5, math.pi, 6)]; pth += [(-.17-i*.056, .25, 106.75) for i in range(1, 16)]; m.add("cable chain link", flexlink(), "plastic", [T(*p) @ Rot("y", -math.degrees(math.atan2(q[2]-p[2], q[0]-p[0]))) for p, q in zip(pth, pth[1:]+[(pth[-1][0]-.05, .25, pth[-1][2])])], "D")
def door(m):
    hs, hh, r = 4.2, .45, .44; ZD = L.S_DOOR["z"]; Q, N = outline(hs, hh, r)
    m.add("door frame, flanged ring", band([(.001, 4.371), (.001, 4.335), (.010, 4.335), (.010, 4.360), (.085, 4.360), (.085, 4.371)], hs, hh, r, ZD), "machined", grade="D")
    m.add("door seal, rubber bulb", band([(.006+.012*math.cos(rad(a)), 4.326+.012*math.sin(rad(a))) for a in range(0, 360, 45)], hs, hh, r, ZD), "rubber", grade="D")
    O, NN = outline(hs+.052, hh+.052, r+.052, 14, .13); O = O[np.r_[True, np.linalg.norm(np.diff(O, axis=0), axis=1) > .05]]; fb = []
    for s, z in O: a = math.degrees(s/L.R); fb.append(polar(a, 4.360, ZD+z) @ Rot("y", -90))
    m.add("door frame bolt", bolt(.014), "steel", fb, "D")
    zc = ZD+DOOR_DZ; m.add("slot door panel, curved", curved(hs-.02, hh-.02, r-.02, DOOR_R, .010, zc), "steel", grade="C"); m.add("slot door rim", band([(-.05, DOOR_R-.009), (-.02, DOOR_R-.009), (-.02, DOOR_R-.05), (-.05, DOOR_R-.05)], hs, hh, r, zc), "machined", grade="D")
    A = np.degrees(np.arange(-3.6, 3.61, .3)/L.R); rib = join(box(.050, .006, .80, (-.034, 0, 0), .001), box(.006, .040, .80, (-.058, 0, 0), .001)); m.add("slot door stiffener, tee", rib, "steel", [polar(a, DOOR_R, zc) for a in A], "D"); hoop = [rev([(DOOR_R-.075, z-.02), (DOOR_R-.061, z-.02), (DOOR_R-.061, z+.02), (DOOR_R-.075, z+.02)], 180, -48, 48) for z in (-.24, .24)]; m.add("slot door hoop bar", join(*hoop), "steel", T(0, 0, zc), "D"); m.add("slot door rivet", bolt(.009), "steel", [polar(a, DOOR_R-.075, zc+z) @ Rot("y", -90) for a in A for z in (-.24, .24)], "D")
    # end tracks, rollers, screws
    tr = move(join(channel(.10, .05, .008, 3.0), *[box(.012, .15, .06, (-.004, 0, z), .002) for z in np.linspace(.03, 2.96, 9)], *[move(bolt(.012), T(.002, y, z) @ Rot("y", 90)) for z in np.linspace(.03, 2.96, 9) for y in (-.063, .063)]), Rot("z", 180)); TA = (-57.5, 57.5); m.add("door track, channel", tr, "machined", [polar(a, 4.276, 106.40) for a in TA], "D")
    m.add("door track roller", join(move(cyl(.038, .035, 18, -.0175), Rot("y", 90)), move(cyl(.012, .11, 10, -.08), Rot("y", 90)), move(bolt(.014), T(-.08, 0, 0) @ Rot("y", -90))), "machined", [polar(a, 4.247, zc+z) for a in TA for z in (-.30, -.22, .22, .30)], "D")
    ar = join(*[box(.016, .52, .07, (0, -.22, z), .003) for z in (-.26, .26)], box(.014, .10, .64, (0, .0, 0), .003), box(.012, .05, .60, (0, -.44, 0), .003)); m.add("door end arm", ar, "machined", [polar(a, 4.205, zc) @ S(1, 1 if a > 0 else -1, 1) for a in TA], "D")
    SA = (-44, -15, 15, 44); n = 34; sc = rev([(0, 0)]+[(q, .02+i*.05+d) for i in range(n) for d, q in ((0, .012), (.015, .018), (.032, .018), (.047, .012))]+[(0, .02+n*.05)], 10); m.add("door lift screw", sc, "machined", [polar(a, 4.13, 107.75) for a in SA], "D"); m.add("door lift nut and bracket", join(box(.09, .11, .09, bevel=.008), box(.10, .03, .05, (.05, 0, 0), .004), tube(.02, .038, .13, 16, -.065), *[move(bolt(.010), T(.0, y, .045)) for y in (-.04, .04)]), "brass", [polar(a, 4.13, zc+z) for a in SA for z in (-.24, .24)], "D")
    m.add("door lift gearbox", gearbox(.16, .20, .16), "cast", [polar(a, 4.12, 109.52) for a in SA], "D"); m.add("door lift motor", motor(.055, .22), "paint_grey", [polar(a, 4.12, 109.52) @ T(0, 0, .10) for a in SA], "D"); m.add("door drive bracket", join(box(.012, .30, .30, (.074, 0, 0), .003), box(.12, .012, .16, (.01, -.108, -.02), .003), box(.12, .012, .16, (.01, .108, -.02), .003), *[move(bolt(.014), T(.068, y, z) @ Rot("y", -90)) for y in (-.125, .125) for z in (-.11, .11)]), "steel", [polar(a, 4.122, 109.52) for a in SA], "D")
    sp = cyl(.012, 1, 10, 0, 0); m.add("door drive line shaft", sp, "machined", [aim(pt(a, 4.12, 109.52)+np.array([0, 0, 0]), pt(b, 4.12, 109.52)) @ T(0, 0, .10) @ S(1, 1, np.linalg.norm(pt(a, 4.12, 0)-pt(b, 4.12, 0))-.20) for a, b in zip(SA, SA[1:])], "D")
    dg = join(box(.05, .09, .05, (-.03, 0, 0), .005), box(.03, .03, .12, (-.05, 0, .06), .006), move(cyl(.012, .11, 10, -.055), T(-.045, 0, 0) @ Rot("x", 90)), move(cyl(.018, .09, 12), T(-.035, 0, -.10))); m.add("door dog latch", dg, "machined", [polar(a, 4.360, 107.475) @ S(.62) @ Rot("x", 180) for a in np.linspace(-46, 46, 11)]+[polar(a, 4.360, 106.525) @ S(.62) for a in np.linspace(-46, 46, 11)], "D")
def walls(m):
    HR = [(107.05, 60, 300), (108.88, 0, 360), (110.30, 0, 360), (111.62, 0, 360), (112.62, 0, 360)]; rr = lambda z: min(4.35, L.nose_r(z)-.14); b = bolt(.014)
    for z, a0, a1 in HR: R1 = rr(z); m.add("bay ring brace, zed section", rev([(R1, z-.05), (R1, z+.004), (R1-.074, z+.004), (R1-.074, z+.05), (R1-.080, z+.05), (R1-.080, z-.004), (R1-.006, z-.004), (R1-.006, z-.05)], 144, a0, a1), "steel", grade="D")
    cl = join(box(.092, .034, .06, (.046, 0, -.02), .002), box(.006, .06, .09, (-.003, 0, -.02), .001), box(.07, .006, .07, (-.04, .02, -.035), .001), *[move(b, T(-.006, y, -.045) @ Rot("y", -90) @ S(.7)) for y in (-.012,)]); m.add("ring brace clip", cl, "steel", [polar(a, rr(z)-.006, z) for z, a0, a1 in HR for a in np.arange(a0+4, a1-3, 8)], "D"); m.add("ring brace bolt", b, "steel", [polar(a, rr(z)-.006, z-.03) @ Rot("y", -90) for z, a0, a1 in HR for a in np.arange(a0+8, a1-3, 8)], "D")
    hat = lambda l: join(prism([(0, -.075), (0, -.035), (-.055, -.025), (-.055, .025), (0, .035), (0, .075), (-.005, .075), (-.005, .040), (-.060, .030), (-.060, -.030), (-.005, -.040), (-.005, -.075)][::-1], l)); W, E = WP, EP; m.add("bay wall post, hat section", hat(6.05), "steel", [polar(a, 4.262, 106.50) for a in W], "D"); m.add("bay wall post, short, over the door", hat(3.66), "steel", [polar(a, 4.262, 108.89) for a in E], "D"); m.add("wall post rivet", bolt(.010), "steel", [polar(a, 4.257, z) @ T(0, y, 0) @ Rot("y", -90) for a in W for z in np.arange(106.7, 112.5, .72) for y in (-.058, .058)], "D")
    m.add("ring brace splice plate with bolts", join(box(.008, .34, .042, (-.010, 0, -.026), .001), *[move(bolt(.011), T(-.014, y, -.026) @ Rot("y", -90)) for y in (-.14, -.09, -.04, .04, .09, .14)]), "machined", [polar(a, rr(z), z) for z, a0, a1 in HR for a in np.arange(a0+24, a1-10, 48)], "D")
    # braces from dispenser to the hull
    cv = clevis(.12); st = []
    for z in (108.9, 110.1, ZT):
        for x, y, a in ((DX0, 3.08, 102), (DX0, -3.08, 258), (DX1, 3.08, 66), (DX1, -3.08, 294), (DX0-.06, 1.2, 150), (DX0-.06, -1.2, 210)):
            p, q = np.array([x, y, z]), pt(a, 4.202, z+.25); d = (q-p)/np.linalg.norm(q-p); m.add("frame brace to hull", between(p+d*.06, q-d*.06, lambda l: rod(l, .030, .6, 14)), "steel", grade="D"); st += [aim(p, q), aim(q, p)]
    m.add("brace clevis with pin", cv, "machined", st, "D")
def services(m):
    # ring looms, drops
    for i, (z, a0, a1, r) in enumerate(((109.45, 62, 298, 4.13), (110.95, -170, 187, 4.12), (107.65, 64, 296, 4.13))):
        P = [pt(a, r-.19*max(0, min(1, (9.5-abs(a % 360-177))/3)), z+.012*math.cos(rad(a*30))) for a in np.arange(a0, a1, 1.5 if i else 3.)]; m.add("cable loom round the wall", loom(P, 7, .012, i, 6), "cable", grade="D"); m.add("cable tie", tube(.034, .040, .010, 12, -.005), "plastic", polyline_ties(P, .26), "D"); m.add("loom bracket", join(box(.08, .03, .006, (.04, 0, -.045), .001), box(.006, .03, .09, (.0, 0, -.01), .001), box(.006, .05, .06, (.075, 0, -.02), .001)), "steel", [polar(a, r, z) for a in WP+(EP if i == 1 else [])], "D")
    n = 0
    for a in (66, 78, 102, 126, 150, 162, 198, 222, 246, 270, 291):
        P = [pt(a+2.2, 4.10, 109.40)]+[pt(a+2.2+.25*math.sin(4*q), 4.13, z) for q, z in zip(np.linspace(0, 3, 14), np.linspace(109.2, 107.75, 14))]; m.add("cable drop", loom(P, 4, .010, 20+n, 6), "cable", grade="D"); n += 1; m.add("cable tie, small", tube(.026, .031, .008, 10, -.004), "plastic", polyline_ties(P, .30), "D")
    jb = boxlid(.10, .24, .30, 4); m.add("junction box with lid and glands", jb, "paint_grey", [polar(a, 4.20, z) @ Rot("z", 180) for a, z in ((66, 108.3), (90, 109.9), (102, 108.3), (126, 109.9), (138, 108.6), (150, 109.9), (168.5, 108.3), (186, 109.9), (210, 108.3), (222, 109.9), (234, 108.3), (258, 109.9), (270, 108.7), (294, 108.3), (-15, 110.55), (15, 110.55), (-30, 110.2), (30, 110.2), (0, 110.2))]+[T(x, s*3.09, z) @ Rot("z", 90*s) for x in (-.3, 1.5) for s in (-1, 1) for z in (108.3, 109.5)], "D")
    # avionics racks
    R_ = [90, 135, 180, 225, 270]; W_, D_, H_ = 1.1, .42, 2.0; fr = [move(tube_sq(.04, .004, H_), T(x*(D_/2-.02), y*(W_/2-.02), 0)) for x in (-1, 1) for y in (-1, 1)]
    for z in (.02, .62, 1.22, 1.82, H_-.02): fr += [box(D_-.08, .03, .03, (0, y*(W_/2-.02), z), .002) for y in (-1, 1)]+[box(.03, W_-.08, .03, (x*(D_/2-.02), 0, z), .002) for x in (-1, 1)]+[box(D_-.03, W_-.05, .004, (0, 0, z+.017), .001)]
    fr += [between((D_/2, -W_/2+.04, z0), (D_/2, W_/2-.04, z0+.56), lambda l: box(.03, .004, l, (0, 0, l/2), 0)) for z0 in (.03, .63, 1.23)]; rk = [polar(a, 3.72, ZF) for a in R_]; m.add("avionics rack frame", join(*fr), "steel", rk, "D")
    bx = join(box(.30, .28, .20, (0, 0, .10), .010), *[box(.24, .004, .024, (0, y, .210), 0) for y in np.linspace(-.11, .11, 11)], box(.006, .30, .22, (-.150, 0, .10), .002), *[move(join(cyl(.020, .024, 14), cyl(.024, .008, 6, .004)), T(-.152, y, z) @ Rot("y", -90)) for y in (-.09, -.03, .03, .09) for z in (.06,)], box(.004, .10, .03, (-.154, .05, .15), 0), *[move(bolt(.007), T(-.153, y, z) @ Rot("y", -90)) for y in (-.138, .138) for z in (.02, .18)]); m.add("avionics box, finned", bx, "paint_grey", [r @ T(0, y, z+.02) for r in rk for z in (.02, .62, 1.22) for y in (-.33, 0, .33)], "D")
    wh = join(*[loom([(-.18, y+dy, z+.08), (-.24, y+dy, z+.07), (-.25, y+dy*1.5, z-.04), (-.23, y*.5, z-.08), (-.20, y*.2+.48*0, z-.06)], 2, .006, 3, 5) for z in (.62, 1.22) for y in (-.33, 0, .33) for dy in (-.09, .03)]); m.add("rack cable jumper set", wh, "cable", rk, "D")
    # vent ducts
    DA = (78, 114, 162, 198, 246, 282); rd, zz = .10, 111.95; ls = join(rev([(rd-.004, 0), (rd, 0), (rd, 1.5), (rd+.008, 1.5), (rd+.008, 1.52), (rd, 1.52), (rd, 2.9), (rd-.004, 2.9)], 24)); f, s = flange_pair(rd, .022, 12, .011); D = [polar(a, 3.93, 0) for a in DA]
    m.add("vent duct, upright", ls, "steel", [d @ T(0, 0, 108.7) for d in D], "D"); m.add("vent duct flexible sleeve", bellows(rd, .38, 9), "steel", [d @ T(0, 0, 111.6) for d in D]+[d @ T(0, 0, 108.32) for d in D], "D"); m.add("vent duct flange pair", f, "machined", [d @ T(0, 0, z) for d in D for z in (108.32, 108.7, 111.6)], "D"); m.add("vent duct flange bolts", s, "steel", [d @ T(0, 0, z) for d in D for z in (108.32, 108.7, 111.6)], "D")
    hn = cut(join(rev([(0, 0), (rd, 0), (rd, .55), (rd*1.6, .80), (0, .80)], 24)), move(box(.5, .5, .5, bevel=0), T(.22, 0, .78) @ Rot("y", 35)), rev([(0, .01), (rd-.006, .01), (rd-.006, .55), (rd*1.6-.006, .81), (0, .81)], 24)); m.add("vent duct horn, lower end", hn, "steel", [d @ T(0, 0, 108.32) @ Rot("x", 180) @ Rot("z", 180) for d in D], "D"); m.add("vent duct clamp", clamp(rd, .04, .16), "machined", [d @ T(0, 0, z) @ Rot("z", 180) for d in D for z in (109.1, 109.9, 110.7, 111.4)], "D")
    m.add("vent ring main", torus(3.93, .075, 180, 14, 189, 525), "steel", T(0, 0, 112.05), "D"); m.add("vent ring end cap with bolts", join(cyl(.105, .014, 24, bevel=.003), tube(.074, .086, .05, 24, -.045), *[move(bolt(.010), polar(b, .092, .014)) for b in range(0, 360, 45)]), "machined", [polar(189, 3.93, 112.05) @ Rot("x", 90), polar(165, 3.93, 112.05) @ Rot("x", -90)], "D"); m.add("vent ring outlet", join(tube(.022, .028, .13, 14, -.13), tube(.028, .040, .02, 14, -.15)), "machined", [polar(a, 3.90, 111.98) @ Rot("y", 25) for a in np.arange(5, 360, 15) if not 163 < a < 191], "D"); m.add("vent ring hanger", join(tube(.076, .084, .04, 24, -.02), box(.28, .03, .008, (.20, 0, 0), .001)), "steel", [polar(a, 3.93, 112.05) @ Rot("x", 90) for a in np.arange(12, 360, 24) if not 163 < a < 191], "D")
    # cameras and lamps
    cam = [polar(a, 4.02, z) @ Rot("z", 180) @ Rot("y", 18) for a, z in ((30, 109.10), (-30, 109.10), (66, 109.10), (294, 109.10), (102, 111.75), (258, 111.75), (186, 111.75))]+[T(2.34, s*2.4, 107.48) for s in (-1, 1)]; m.add("camera in housing", camera_body(), "paint_white", cam, "D"); m.add("camera lens", rev([(0, 0), (.025, 0), (.022, .010), (0, .016)], 16), "glass", [c @ T(.115, 0, .105) @ Rot("y", 90) for c in cam], "D"); m.add("camera shelf bracket", join(box(.30, .12, .008, (-.04, 0, -.004), .002), box(.12, .010, .10, (-.12, 0, -.055), .002)), "steel", cam[:7], "D")
    lam = [polar(a, 4.08, 111.70) @ Rot("z", 180) @ Rot("y", 30) for a in np.arange(12, 360, 36)]+[polar(a, 4.08, 108.96) @ Rot("z", 180) @ Rot("y", 15) for a in (-52, 52, 98, 262, 230)]+[T(DX0-.09, y, 107.76) @ Rot("z", 180) for y in (-1.6, 1.6)]; m.add("bay lamp housing", lamp_body(), "paint_black", lam, "D"); m.add("bay lamp glass", rev([(0, 0), (.072, 0), (.066, .010), (0, .014)], 20), "lamp", [q @ T(.020, 0, .14) @ Rot("y", 90) for q in lam], "D")
    m.add("lamp bracket arm", join(box(.26, .06, .008, (.09, 0, 0), .001), box(.20, .008, .05, (.10, 0, -.025), .001), move(bolt(.012), T(.0, 0, .004))), "steel", [polar(a, 4.08, z) for a, z in [(a, 111.684) for a in np.arange(12, 360, 36)]+[(a, 108.944) for a in (-52, 52, 98, 262, 230)]], "D")
    # ladders
    LA = (122, 238); H = 6.0; m.add("ladder stile", box(.05, .012, H, (0, 0, H/2), .003), "galv", [polar(a, 3.98, ZF) @ T(0, y, 0) for a in LA for y in (-.2, .2)], "D"); m.add("ladder rung", move(cyl(.013, .40, 10, -.20, 0), Rot("x", 90)), "galv", [polar(a, 3.98, ZF+.25+.28*i) for a in LA for i in range(20)], "D"); m.add("ladder stand-off", join(box(.29, .008, .05, (.145, 0, 0), .001), box(.008, .06, .07, (.284, 0, 0), .001), move(bolt(.010), T(.01, 0.004, 0) @ Rot("x", -90))), "galv", [polar(a, 3.98, z) @ T(0, y, 0) for a in LA for y in (-.215, .207) for z in (107.05, 108.88, 110.30, 111.62)], "D")
def extras(m):
    # sill between the floor and the slot, with screws; side rollers at the exit
    A = np.linspace(-50, 50, 11); pl = [rev([(4.175, ZF+.030), (4.330, ZF+.030), (4.330, ZF+.038), (4.175, ZF+.038)], 144, a-4.9, a+4.9) for a in A]; m.add("exit sill plate", join(*[join(p, move(box(.13, .012, .05, bevel=.002), polar(a-4, 4.245, ZF+.008)), move(box(.13, .012, .05, bevel=.002), polar(a+4, 4.245, ZF+.008))) for p, a in zip(pl, A)]), "machined", grade="D"); m.add("sill screw", bolt(.009), "steel", [polar(a+d, q, ZF+.038) for a in A for d in (-4.2, -1.4, 1.4, 4.2) for q in (4.19, 4.315)], "D")
    sr = join(move(cyl(.032, .07, 16), T(0, 0, .03)), cyl(.010, .125, 8, .0), box(.07, .10, .008, (0, .02, .008), .001), box(.07, .10, .008, (0, .02, .122), .001), box(.07, .010, .13, (0, .066, .065), .001)); at = [T(x, s*2.80, 106.87) @ S(1, s, 1) for x in np.arange(2.46, 3.05, .13) for s in (-1, 1)]; m.add("exit side roller in fork", sr, "machined", at, "D"); m.add("exit side roller beam", join(box(.70, .06, .16, (2.72, 0, 106.93), .004), box(.05, .05, .38, (2.44, 0, ZF+.19), .004), box(.05, .05, .38, (2.98, 0, ZF+.19), .004), *[box(.12, .12, .010, (x, 0, ZF+.005), .002) for x in (2.44, 2.98)]), "paint_white", [T(0, s*2.905, 0) for s in (-1, 1)], "D")
    # level switches with leads and number plates on the middle posts
    sw = join(box(.05, .035, .07, bevel=.005), move(cyl(.004, .05, 6), T(-.012, 0, .035)), move(cyl(.010, .010, 10, -.005), T(-.012, -.0, .085) @ Rot("x", 90)), move(cyl(.007, .02, 8), T(0, 0, -.053))); m.add("level switch with roller lever", sw, "yellow", [T(x, s*2.94, Z0+i*PITCH) for i in range(1, NS) for x in (DX0+.02, DX1-.02) for s in (-1, 1)], "D")
    lead = loom([(0, 0, -.05), (0, .012, -.075), (.0, .03, -.09), (.055, .035, -.10), (.075, .10, -.11), (.075, .15, -.14)], 1, .004, 1, 5); m.add("level switch lead", lead, "cable", [T(DX0+.02, s*2.94, Z0+i*PITCH) @ S(1, s, 1) for i in range(1, NS) for s in (-1, 1)]+[T(DX1-.02, s*2.94, Z0+i*PITCH) @ S(-1, s, 1) for i in range(1, NS) for s in (-1, 1)], "D")
    for k, (x, s) in enumerate(((DX0+.095, 1), (DX0+.095, -1), (DX1-.095, 1), (DX1-.095, -1))):
        P = [(x+.004*math.sin(5*z), s*3.09, z) for z in np.linspace(106.7, 111.2, 40)]; m.add("post cable loom", loom(P, 6, .009, 40+k, 6), "cable", grade="D"); m.add("cable tie, small", tube(.024, .030, .008, 10, -.004), "plastic", polyline_ties(P, .19), "D"); m.add("post loom clip", join(box(.075, .004, .03, (0, .035, 0), .0008), box(.004, .06, .03, (.036, .004, 0), .0008), box(.004, .06, .03, (-.036, .004, 0), .0008)), "steel", [T(x, s*3.09, z) @ S(1, -s, 1) for z in np.arange(106.85, 111.2, .38)], "D")
    m.add("level number plate", join(box(.10, .002, .05, bevel=.0005), box(.014, .0016, .032, (-.018, .0014, 0), 0), box(.030, .0016, .008, (.016, .0014, .010), 0), box(.030, .0016, .008, (.016, .0014, -.010), 0)), "yellow", [T(DXM, s*3.076, Z0+i*PITCH) @ Rot("z", 0 if s > 0 else 180) for i in range(1, NS) for s in (-1, 1)], "D")
    # hold-down arms on top of the stack
    z1 = Z0+(NS-1)*PITCH+.066; hd = join(box(.09, .30, .05, (0, -.06, .08), .006), rev([(0, 0), (.045, 0), (.045, .02), (.02, .03), (.02, .08), (0, .08)], 16), move(cyl(.012, .16, 10), T(0, -.0, .08)), move(tube(.018, .030, .04, 16), T(0, 0, .105)), move(cyl(.02, .12, 12, -.06), T(0, -.19, .085) @ Rot("y", 90)), box(.12, .06, .10, (0, -.20, .13), .004)); m.add("stack hold-down arm with screw pad", hd, "red", [T(x, s*2.62, z1) @ S(1, -s, 1) for x in (-.55, .10, 1.10, 1.75) for s in (-1, 1)], "D")
    # quilted blankets between the posts
    def quilt(w, h):
        nu, nv = 17, 17; f = lambda u, v: ((.012+.028*abs(math.sin(3*math.pi*u)*math.sin(3*math.pi*v))**.5, (u-.5)*w, (v-.5)*h), (1, 0, 0)); return sheet(f, nu, nv, .010)
    B = [(a+6, z) for a in (66, 78, 90, 102, 114, 126, 138, 150, 186, 198, 210, 222, 234, 246, 258, 270, 282) for z, k in ((109.60, 0), (110.96, 1)) if (int(a/12)+k) % 2]; q = [polar(a, 4.243, z) @ Rot("z", 180) for a, z in B]; m.add("wall blanket, quilted", quilt(.70, 1.12), "insul", q, "D"); m.add("blanket button", join(cyl(.016, .004, 12), cyl(.006, .010, 8)), "steel", [b @ T(.014, (i/3-.5)*.70*.97, (j/3-.5)*1.12*.97) @ Rot("y", 90) for b in q for i in range(4) for j in range(4)], "D"); m.add("blanket edge strip", join(*[box(.010, .03, 1.14, (.008, y, 0), .002) for y in (-.35, .35)], *[box(.010, .73, .03, (.008, 0, z), .002) for z in (-.56, .56)]), "steel", q, "D")
    # rack stays, floor cable tray, weld beads
    st = between((4.196, 0, 109.0), (3.93, 0, 108.46), lambda l: rod(l, .012, .6, 8)); m.add("rack top stay", st, "steel", [Rot("z", a+d) for a in (90, 138, 222, 270) for d in (0,)]+[Rot("z", 186)], "D")
    tr = lambda l: join(box(.006, .05, l, (.08, .025, l/2), .001), box(.006, .05, l, (-.08, .025, l/2), .001), *[box(.16, .010, .02, (0, .005, z), .001) for z in np.arange(.08, l, .16)])
    for y in (-1.75, 1.75): P0 = np.array([-3.3, y, ZF+.02]); L_ = 2.0; m.add("floor cable tray, ladder type", move(tr(L_), T(*P0) @ Rot("y", 90) @ Rot("z", 90)), "galv", grade="D"); m.add("floor tray loom", join(*[loom([(x, y+dy+.01*math.sin(5*x+dy*40), ZF+.045) for x in np.linspace(-3.4, -1.25, 24)], 5, .009, int(90+40*dy), 5) for dy in (-.045, .0, .045)]), "cable", grade="D")
    wb = join(*[box(.115, .010, .010, (0, sy*.058, sz*.050), .004) for sy in (-1, 1) for sz in (-1, 1)]); m.add("dispenser frame weld bead", wb, "weld", [T(x, s*DY, z) for x in (DX0, DXM, DX1) for z in LEV[1:-1] for s in (-1, 1)], "D")
    eye = join(box(.14, .10, .014, (0, 0, .007), .003), move(rev([(.026, -.010), (.055, -.010), (.055, .010), (.026, .010)], 20), T(0, 0, .062) @ Rot("x", 90)), *[move(bolt(.014), T(x, y, .014)) for x in (-.052, .052) for y in (-.032, .032)]); m.add("dispenser lifting eye", eye, "yellow", [T(x, s*DY, ZT+.055) for x in (DX0, DXM, DX1) for s in (-1, 1)], "D")
def build(m): extras(m); floor(m); simulators(m); dispenser(m); door(m); walls(m); services(m)
