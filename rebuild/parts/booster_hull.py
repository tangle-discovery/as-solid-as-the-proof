"""The booster's welded steel shell: 35 rings, their welds, stiffeners, doublers, skirt, doors and small hardware.
Seen in public photographs: ring welds, columns of spot welds about 14 cm apart (so about 100 hat stringers round), zigzag closing strips, stitched octagonal ports, diamond lugs, outside ribs at the common dome. Hidden sizes are guesses.
Sheets, beads and frames are split at 86.4 and 212.4 degrees, midway between two stringers, so a slice can leave out that window."""
from rebuild.kit import *
import bisect
R, H, Z0, N = L.R, L.RING, L.B_BOT, 35
P = 3.6                                          # degrees between stringers: 100 round
CUTS = (86.4, 212.4); ARCS = [CUTS, (CUTS[1], CUTS[0]+360)]; MIRROR = CUTS[0]+CUTS[1]
SK = .008; HAT = .046                            # drawn wall, stringer depth
HATS = [1.8+P*k for k in range(100)]             # stringer centres; spot welds stand .68 degrees either side
near = lambda a, b, w: abs((a-b+180) % 360-180) < w
wz = lambda i: Z0+i*H                            # height of weld i
rng = np.random.default_rng(19)
# ---- the wavy surface
class Wave:
    def __init__(s, seed, amp=1.):
        g = np.random.default_rng(100+seed); s.amp = amp; s.pil = -np.abs(g.normal(.0013, .0007, 200)); s.pil[1::2] *= .6; s.ph = g.uniform(0, 6.28, 200); s.zz = g.uniform(1.2, 3.5, 200)
        n = 46; s.g = [(g.uniform(0, 360), g.uniform(-.7, .7), g.normal(0, .0021), g.uniform(1.6, 8), g.uniform(.22, .8), g.uniform(-6, 6)) for _ in range(n)]
        s.h = [(k, g.normal(0, .0016/k**.5), g.uniform(0, 6.28), g.uniform(-1.2, 1.2)) for k in range(3, 14)]; s.p = [(k, g.uniform(0, 6.28)) for k in (7, 11, 17, 29)]
    def __call__(s, a, z):                       # a in degrees, z from -H/2 to H/2: how far the sheet stands off a true circle
        a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float)); d = H/2-np.abs(z); t = np.clip(d/.17, 0, 1); t = t*t*(3-2*t); o = np.zeros(a.shape)
        j = np.round(a/1.8).astype(int); q = np.cos(np.pi/2*np.clip((a-1.8*j)/.9, -1, 1))**2; j %= 200; o += s.pil[j]*q*(1+.55*np.sin(s.zz[j]*z+s.ph[j]))
        for c, z1, h, wa, w, sl in s.g: da = (a-c-sl*z+180) % 360-180; o += h*np.exp(-(da/wa)**2-((z-z1)/w)**2)
        for k, h, f, sl in s.h: o += h*np.cos(np.radians(k*a)+f+sl*z)
        r = 1+.45*sum(np.sin(np.radians(k*a)+f) for k, f in s.p)/2
        return s.amp*(o*t+.0011*r*np.exp(-((d-.105)/.042)**2))-.0016*np.exp(-(d/.045)**2)
WAVES = [Wave(k) for k in range(6)]+[Wave(6, .4), Wave(7, .8)]
def kind(i): return (6, False) if i == 0 else (7, False) if i == N-1 else ((i*5+i//6) % 6, (i//6+i) % 2 == 1)
DS = np.array([0, .036, .07, .115, .17, .42, H/2]); ZS = np.r_[DS-H/2, H/2-DS[-2::-1]]
GA = np.arange(0, 360, .9); GRID = [w(GA[:, None], ZS[None, :]) for w in WAVES]; ZL = ZS.tolist()
def surf(a, z):                                  # outside radius of the shell at angle a, height z, read off the drawn sheet itself
    i = int(min(max((z-Z0)//H, 0), N-1)); k, fl = kind(i); q = z-wz(i)-H/2; a, q = (MIRROR-a, -q) if fl else (a, q); u = (a % 360)/.9; m = int(u); u -= m; q = min(max(q, ZL[0]), ZL[-1]); n = min(max(bisect.bisect_right(ZL, q)-1, 0), len(ZL)-2); v = (q-ZL[n])/(ZL[n+1]-ZL[n]); G = GRID[k]; m %= 400; o = (m+1) % 400
    return R+float((G[m, n]*(1-v)+G[m, n+1]*v)*(1-u)+(G[o, n]*(1-v)+G[o, n+1]*v)*u)
def cols(a0, a1): e = np.array([0, .08, .28, .9]); return np.r_[a0+e, np.arange(a0+1.8, a1-1.7, .9), a1-e[::-1]]
def closed_sheet(A, Z, rad_, t):                 # A angles, Z heights, rad_ = outside radius array (na, nz), t thickness inward
    na, nz = rad_.shape; ca, sa = np.cos(np.radians(A))[:, None], np.sin(np.radians(A))[:, None]; Z = np.broadcast_to(Z, rad_.shape); g = lambda r: np.stack([r*ca, r*sa, Z], -1).reshape(-1, 3); V = np.vstack([g(rad_), g(rad_-t)]); k = na*nz
    I = np.arange(k).reshape(na, nz); a, b, c, d = I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel(); F = [np.c_[a, b, c], np.c_[a, c, d], np.c_[a, c, b]+k, np.c_[a, d, c]+k]
    E = np.r_[I[:, 0], I[-1, 1:], I[-2::-1, -1], I[0, -2:0:-1]]; e, f = E, np.roll(E, -1); F += [np.c_[f, e, e+k], np.c_[f, e+k, f+k]]; m = (V, np.vstack(F)); return m if volume(m) > 0 else (V, m[1][:, ::-1])
def skin(k, arc, t=SK): A = cols(*arc); return closed_sheet(A, ZS[None, :], R+WAVES[k](A[:, None], ZS[None, :]), t)
FLIP = Rot("z", MIRROR/2) @ Rot("x", 180) @ Rot("z", -MIRROR/2)
def bead_arc(arc, r, h, w, seed, step=.9, sign=1):   # uneven weld bead along part of a ring, on the outside or (sign -1) the inside
    g = np.random.default_rng(seed); A = np.linspace(*arc, int(round((arc[1]-arc[0])/step))+1); n = len(A); e = h*(1+.22*g.normal(size=n)); q = w*(1+.12*g.normal(size=n)); y = np.cumsum(g.normal(0, .0006, n)); y -= np.linspace(y[0], y[-1], n)
    sec = [(-.8, -.5), (.7, -.3), (1, .08), (.55, .36), (-.8, .5)]; V = np.array([[((r+sign*u*e[i])*math.cos(rad(a)), (r+sign*u*e[i])*math.sin(rad(a)), v*q[i]+y[i]) for u, v in sec] for i, a in enumerate(A)]).reshape(-1, 3); k = len(sec); F = []
    for i in range(n-1):
        for j in range(k): p, s = i*k+j, i*k+(j+1) % k; F += [(p, p+k, s+k), (p, s+k, s)]
    for j in range(1, k-1): F += [(0, j, j+1), ((n-1)*k, (n-1)*k+j+1, (n-1)*k+j)]
    m = (V, np.array(F)); return m if volume(m) > 0 else (V, m[1][:, ::-1])
def tint(arc, seed):                             # heat-coloured halo, about 6 cm wide over all, ragged edge
    g = np.random.default_rng(seed); A = np.linspace(*arc, int(round((arc[1]-arc[0])/.9))+1); n = len(A); w = lambda: np.clip(.027+.006*np.convolve(g.normal(size=n+4), np.ones(5)/2.2, "valid"), .014, .0355); lo, up = w(), w(); edge = lambda q: -.0016+(-.0016*math.exp(-(.036/.045)**2)+.0003+.0016)*q/.036
    return closed_sheet(A, np.stack([-lo, 0*lo, up], 1), R+.0004+np.stack([edge(lo), edge(0*lo), edge(up)], 1), .002)
# ---- small shapes. Plates are drawn flat (u along the hull, v up) and bent to the hull's curve
def bend(m): V = m[0]; r, a = R+V[:, 0], V[:, 1]/R; return (np.c_[r*np.cos(a)-R, r*np.sin(a), V[:, 2]], m[1])
def fine(m, l): return _m_(m3.Manifold(m3.Mesh(np.asarray(m[0], np.float32), np.asarray(m[1], np.uint32))).refine_to_length(l))
def _m_(o): q = o.to_mesh(); return np.asarray(q.vert_properties[:, :3], float), np.asarray(q.tri_verts, int)
def plate(poly, t, holes=(), x=0, l=.14): m = prism(poly, t, x, holes); m = (m[0][:, [2, 0, 1]], m[1]); return bend(fine(m, l) if l else m)
def rrect(w, h, r, n=4): return [(sx*(w/2-r)+r*math.cos(rad(a0+90*k/n)), sy*(h/2-r)+r*math.sin(rad(a0+90*k/n))) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for k in range(n+1)]
def octa(w, c=.29): a = w/2; b = a-w*c; return [(a, -b), (a, b), (b, a), (-b, a), (-a, b), (-a, -b), (-b, -a), (b, -a)]
def dash(l, w, h=.0025, c=(0, 0), a=0, x=0): m = move(box(l, w, h+.004, (0, 0, h/2-.002), 0), T(c[0], c[1], 0) @ Rot("z", a)); return bend((m[0][:, [2, 0, 1]]+[x, 0, 0], m[1]))
def screw(d, h=None, n=8): h = h or .5*d; return rev([(0, -.002), (d, -.002), (d, .4*h), (.72*d, h), (0, h)], n)
def on(a, z, u=0, v=0, lift=0): return polar(a+math.degrees(u/R), surf(a, z)+lift, z+v)
def face(a, z, u=0, v=0, lift=0): return on(a, z, u, v, lift) @ Rot("y", 90)            # local z points out of the hull
def hat(l, h, crown, foot, t, slant=0):          # hat section, feet on x = 0, crown toward -x, along z and centred
    s = crown/2; b = s+h*.28; p = [(0, -b-foot), (0, -b+t*.6), (-h+t, -s+t*.6), (-h+t, s-t*.6), (0, b-t*.6), (0, b+foot), (-t, b+foot), (-t, b+t*.4), (-h, s+t*.2), (-h, -s-t*.2), (-t, -b-t*.4), (-t, -b-foot)]
    V, F = prism(p, l, -l/2); V = V.copy(); V[:, 2] -= np.sign(V[:, 2])*slant*np.abs(V[:, 0]); return V, F
def ell(a, b, w, t): m = prism([(0, 0), (a, 0), (a, t), (t, t), (t, b), (0, b)], w, 0, centre=True); return m
def fits(a, z, w=0):                             # is this spot on the outside free of what others build there?
    for c in L.B_CHINE_LONG["at"]:
        if z < 36.9 and near(a, c, 9+w): return False
    for c in L.B_CHINE_SHORT["at"]:
        if z < 28.6 and near(a, c, 9+w): return False
    if z > 27 and near(a, 4, 6+w) or 36 < z < 63.5 and near(a, 350, 5+w): return False
    if any(near(a, f, 11+w) for f in L.B_FINS) and 63.2 < z < 67: return False
    if z > 47 and near(a, 334, 1.5+w): return False
    if z < 7 and any(near(a, q, 7+w) for q in (20, 340)): return False
    return True
# ---- where the special things sit
PORTS = [(45, 68.05, 1.4), (135, 68.05, 1.4), (225, 68.05, 1.4), (279, 68.05, 1.4), (25, 67.53, .7), (153, 67.53, .7), (243, 67.53, .7), (299, 67.53, .7)]   # angle, height, width of the stitched plate
PA = {.7: (2.6, 4.7), 1.4: (5.3, 9.1)}           # half angles kept free of stringers and of spot welds
DOORS = [73, 100, 141, 169, 200, 222, 263, 317]
MAN = [(50, 5.83), (290, 5.83)]                  # round openings in the skirt, where the aft dome's two manways come close to the wall
VENTS = [61, 86, 154, 184, 211, 252, 277, 304, 356]                                     # skirt cut-outs
JACKS = [37.8, 66.6, 109.8, 135, 163.8, 192.6, 226.8, 257.4, 299.5, 322.2]
HATCH = [(216, 9.45), (147.6, 43.9), (302.4, 49.7), (68.4, 53.2), (223.2, 58.7)]
SEAM = [108.86 if i % 2 == 0 else 240.07 for i in range(N)]     # closing seams stand in two columns, every second ring; same angles as the stitches drawn in the skin's own material
def stringer_span(i):                            # height range of the inside stringers in ring i; the domes hug the wall just under their joints
    lo, hi = wz(i)+.055, wz(i+1)-.055
    if i == 0: lo, hi = 4.88, 5.64
    if i == 22: hi = 46.10
    if i == 34: hi = 68.80
    return lo, hi
FR = (.93, 1.74)                                 # the two frames of the top ring, above its lower weld
def blocked(a, i): return any(near(a, p, PA[w][0]) for p, _, w in PORTS) and i == 34 or i == 0 and any(near(a, p, 2.7) for p in VENTS) or i == 0 and any(near(a, p, 8) for p, _ in MAN)
def build(m):
    sheets(m); welds(m); inside(m); outside(m); skirt(m)
def sheets(m):
    at = {}
    for i in [i for i in range(1, N-1) if i not in (32, 33)]: k, fl = kind(i); at.setdefault(k, []).append(T(0, 0, wz(i)+H/2) @ (FLIP if fl else np.eye(4)))
    for k, A in at.items():
        for arc in ARCS: m.add("hull ring sheet", skin(k, arc), "skin", A, "A")
    shaft = [move(cyl(.398, .5, 48, -.25, 0), polar(a, R, L.B_FIN_Z) @ Rot("y", 90)) for a in L.B_FINS]
    for i in (32, 33):
        for arc in ARCS: m.add("hull ring sheet with fin shaft hole", cut(move(skin(kind(i)[0], arc), T(0, 0, wz(i)+H/2) @ (FLIP if kind(i)[1] else np.eye(4))), *shaft), "skin", None, "B")
    port = lambda w: move(cyl(.235*w, .5, 36, -.25, 0), Rot("y", 90)); top = [move(port(w), polar(a, R, z-wz(34)-H/2)) for a, z, w in PORTS]
    vent = move(prism(rrect(.34, .22, .07), .5, -.25), Rot("y", 90) @ Rot("z", 90)); low = [move(vent, polar(a, R, 5.62-wz(0)-H/2)) for a in VENTS]+[move(cyl(.43, .5, 40, -.25, 0), polar(a, R, z-wz(0)-H/2) @ Rot("y", 90)) for a, z in MAN]
    for arc in ARCS:
        m.add("top ring sheet with ports", cut(skin(7, arc), *top), "skin", [T(0, 0, wz(34)+H/2)], "B"); m.add("aft skirt ring, thick, with cut-outs", cut(skin(6, arc, .016), *low), "steel", [T(0, 0, wz(0)+H/2)], "C")
        A = cols(*arc); Z = np.r_[ZS[1:]+wz(0)+H/2, wz(1)+np.array([.036, .07, .115, .196])]; r = np.array([[surf(a, z-1e-7) for z in Z] for a in A])+.0007
        m.add("black painted band", cut(closed_sheet(A, Z[None, :], r, .002), *[move(q, T(0, 0, wz(0)+H/2)) for q in low]), "paint_black", None, "B")
def welds(m):
    for s in range(3):
        rows = [T(0, 0, wz(i)) for i in range(1, N) if i % 3 == s]
        for j, arc in enumerate(ARCS):
            m.add("ring weld bead", bead_arc(arc, R-.0016, .0038, .017, 10*s+j), "weld", rows, "B"); m.add("ring weld back, inside", bead_arc(arc, R-SK-.0016, .003, .013, 50+10*s+j, 1.8, -1), "weld", rows, "D"); m.add("heat tint beside ring weld", tint(arc, 70+10*s+j), "weld", rows, "B")
    # one upright seam per ring, under a stitched doubler; a few are bare
    l = H-.06; g = np.random.default_rng(4); n = 60; zz = np.linspace(-l/2, l/2, n)
    def upright(w, h, seed): g = np.random.default_rng(seed); A = np.linspace(-1, 1, 3); e = h*(1+.2*g.normal(size=n)); q = w/2*(1+.12*g.normal(size=n)); V = np.vstack([np.c_[-.002+0*e, -q, zz], np.c_[e, 0*q, zz], np.c_[-.002+0*e, q, zz]]); F = []; [F.extend([(a*n+i, b*n+i, b*n+i+1), (a*n+i, b*n+i+1, a*n+i+1)]) for a, b in ((0, 1), (1, 2), (2, 0)) for i in range(n-1)]; F += [(0, 2*n, n), (n-1, 2*n-1, 3*n-1)]; k = (V, np.array(F)); return k if volume(k) > 0 else (V, k[1][:, ::-1])
    odd, even = [i for i in range(1, N) if i % 4 == 1 and i > 1], [i for i in range(1, N) if not (i % 4 == 1 and i > 1)]; zc = lambda i: wz(i)+H/2
    m.add("upright weld bead", upright(.017, .0035, 1), "weld", [on(SEAM[i], zc(i)) for i in odd], "B"); m.add("heat tint beside upright weld", upright(.062, .0011, 2), "weld", [on(SEAM[i], zc(i)) for i in odd], "B")
    m.add("upright weld back, inside", upright(.012, .003, 3), "weld", [on(SEAM[i], zc(i), 0, 0, -SK) @ Rot("z", 180) for i in range(1, N)], "D")
    m.add("seam doubler plate", plate(rrect(.305, l, .02), .0022), "skin", [on(SEAM[i], zc(i)) for i in even], "B")
    k = 24; q = [((.085 if j % 2 == 0 else .135)-.110, -H/2+H*j/(2*k)) for j in range(2, 2*k-1)]; zig = plate([(u, v-.0125) for u, v in q]+[(u, v+.0125) for u, v in q[::-1]], .0022, l=0)
    m.add("zigzag closing weld", zig, "rust", [on(SEAM[i], zc(i), s*.110, 0, .0022) @ Rot("x", 90-90*s) for i in even for s in (-1, 1)], "B")
    m.add("inside seam strap", plate(rrect(.075, l-.05, .012), .003, l=.2), "steel", [on(SEAM[i], zc(i), 0, 0, -SK-.0045) for i in even], "D")
def inside(m):
    clips, short, over, fin, dots = [], [], [], [], [[], [], []]; tops = {}
    clip = ell(.052, .040, .05, .004)       # foot on the skin, tab up the stringer
    for i in range(N):
        lo, hi = stringer_span(i)
        for a in HATS:
            if i in (32, 33) and any(near(a, f, 21) for f in L.B_FINS):
                fin.append(polar(a, R-SK, (63.81 if i == 32 else 66.76))); continue
            if blocked(a, i):
                if i == 34 and any(w < 1 and near(a, p, PA[w][0]) for p, _, w in PORTS): short.append(polar(a, surf(a, 68.3)-SK+.0008, 68.36))
                continue
            zc = (lo+hi)/2; M = polar(a, surf(a, zc)-(SK if i else .016)+.0008, zc)
            tops.setdefault(round(hi-lo, 3), []).append(M)
            for z, s in ((lo, 1), (hi, -1)): clips.append(polar(a, surf(a, z+s*.03)-(SK if i else .016), z) @ (Rot("x", 180) if s < 0 else np.eye(4)))
        k, fl = kind(i); C = np.array([.9+1.8*j+(.216 if j % 2 == 0 else -.216) for j in range(200)]); zz = np.linspace(-.72, .72, 7); D = np.stack([WAVES[k](MIRROR-C if fl else C, -z if fl else z) for z in zz], 1); s1 = (D*zz).sum(1)/(zz**2).sum(); s0 = D.mean(1)
        for c, a, b in zip(C, s0, s1):
            if i in (32, 33) and any(near(c, f, 5.6) for f in L.B_FINS): continue
            if i == 34 and any(w < 1 and near(c, p, PA[w][1]) for p, _, w in PORTS): over.append(polar(c, R+a, wz(i)+H/2) @ Rot("y", math.degrees(math.atan(b))))
            if i == 34 and any(near(c, p, PA[w][1]) for p, _, w in PORTS) or not (i % 4 == 1 and i > 1) and near(c, SEAM[i], 2.0) or i == 0: continue
            dots[rng.integers(3)].append(polar(c, R+a, wz(i)+H/2) @ Rot("y", math.degrees(math.atan(b))))
    for l, A in tops.items(): m.add("stringer, hat section", hat(l, HAT, .062, .030, .003, .5), "steel", A, "B" if l > 1.6 else "C")
    m.add("stringer end clip", move(clip, Rot("z", 180)), "steel", clips, "D")
    m.add("cut-back stringer near a fin shaft", hat(.58, HAT, .062, .030, .003, .5), "steel", fin, "D"); m.add("short stringer over a port", hat(.86, HAT, .062, .030, .003, .5), "steel", short, "D")
    g = np.random.default_rng(8)
    for s in range(4):
        V, F = [], []
        for j in range(18 if s < 3 else 9):
            z = -.7794+.0917*(j+9*(s == 3))+g.normal(0, .001); y = g.normal(0, .0008); a = g.uniform(.5, 1.1); r = .0135*(1+.12*g.normal()); o = 5*j; V += [(-.0010, y+r*math.cos(a+1.5708*q), z+r*1.25*math.sin(a+1.5708*q)) for q in range(4)]+[(.0018, y, z)]; F += [(o+q, o+(q+1) % 4, o+4) for q in range(4)]+[(o, o+2, o+1), (o, o+3, o+2)]
        m.add("stringer spot weld row" if s < 3 else "short spot weld row over a port", (np.array(V), np.array(F)), "rust", dots[s] if s < 3 else over, "B")
    # frames: a Z-shaped hoop resting on the stringer caps, in six lengths joined by bolted splices
    r1 = R-SK-HAT-.0005; r0 = r1-.10; seg = [(CUTS[0], 63, 2), (CUTS[1], 58.5, 4)]; fz = [{32: 63.85, 33: 66.62}.get(i, wz(i)+H/2+.125) for i in range(1, N) if i not in (22, 34)]+[45.75]+[wz(34)+s for s in FR]
    for a0, sp, cnt in seg:
        A = np.radians(np.arange(0, sp+.01, sp/round(sp/1.8))); q = [(r1*math.cos(a), r1*math.sin(a)) for a in A]+[(r0*math.cos(a), r0*math.sin(a)) for a in A[::-1]]; ho = [circle(.028, 7, ((r0+r1)/2*math.cos(rad(a)), (r0+r1)/2*math.sin(rad(a)))) for a in np.arange(P, sp-1, 2*P)]; nn = round(360/sp*round(sp/1.8))
        fr = join(prism(q, .004, -.002, ho), rev([(r1-.004, -.002), (r1, -.002), (r1, .036), (r1-.004, .036)], nn, 0, sp), rev([(r0, .002), (r0+.004, .002), (r0+.004, -.030), (r0, -.030)], nn, 0, sp))
        m.add("ring frame, Z section", fr, "steel", [T(0, 0, z) @ Rot("z", a0+k*sp) for z in fz for k in range(cnt)], "D")
    ends = [CUTS[0]+63, CUTS[1], CUTS[1]+58.5, CUTS[1]+117, CUTS[1]+175.5, CUTS[0]]; sp = join(box(.07, .30, .005, (0, 0, 0)), *[move(screw(.010, n=6), T(x, y, .0025)) for x in (-.02, .02) for y in (-.11, -.045, .045, .11)])
    m.add("frame splice plate", sp, "machined", [polar(a+(.0 if a not in CUTS else -2.2 if a == CUTS[0] else 2.2), (r0+r1)/2, z+.0045) for z in fz for a in ends], "D")
    tie = ell(.045, .05, .036, .004); m.add("frame to stringer clip", move(tie, Rot("x", 90) @ Rot("y", 180)), "steel", [polar(a+.55, r1+.001, z-.002) for z in fz for a in HATS[::2] if not (z > wz(34) and blocked(a, 34))], "D")
    m.add("frame stitch weld through the skin", dash(.09, .016), "rust", [on(P*k, wz(i)+s) for i in (34,) for s in FR for k in range(100) if fits(P*k, wz(i)+s) and not (i == 34 and any(w > 1 and near(P*k, p, PA[w][1]+.4) for p, z, w in PORTS))], "B")
def outside(m):
    # stitched octagonal ports below the forward dome
    for w in (.7, 1.4):
        A = [on(a, z) for a, z, q in PORTS if q == w]; n = 24 if w < 1 else 40; dp = -.16 if w < 1 else -.045; o = .235*w; up = Rot("y", 90); arc = lambda *c: move(join(*c), up)
        m.add("port doubler plate, octagonal", plate(octa(w), .005, [circle(o+.012, 36)]), "steel", A, "B")
        m.add("port stitch welds", join(*[dash(.085, .013, c=(r*math.cos(rad(a)), r*math.sin(rad(a))), a=a+t, x=.005) for r, t, c in ((.435*w, 0, n), (o+.085, 90, n//2)) for a in [360*k/c+7.5 for k in range(c)]]), "rust", A, "B")
        m.add("port collar, bolted", bend(arc(rev([(o-.036, dp), (o-.001, dp), (o-.001, .020), (o+.036, .020), (o+.044, .026), (o+.044, .034), (o+.032, .040), (o-.020, .040), (o-.036, .026)], 48), *[move(screw(.011), polar(360*k/n, o+.016, .039)) for k in range(n)])), "machined", A, "B")
        q = o-.034; deep = (lambda k: (k[0]*[1. if w < 1 else .27, 1, 1], k[1])); m.add("port inner fitting", bend(deep(arc(rev([(0, -.17), (q, -.17), (q, -.13), (.8*q, -.125), (0, -.125)], 36), rev([(.36*q, -.13), (.69*q, -.13), (.63*q, -.05), (.54*q, -.045), (.36*q, -.09)], 28), rev([(.76*q, -.13), (.92*q, -.13), (.92*q, -.095), (.76*q, -.095)], 36), cyl(.26*q, .055, 16, -.13), *[move(screw(.009), polar(360*k/(n//2), .84*q, -.096)) for k in range(n//2)]))), "steel", A, "C")
    # tank hatches
    C = [on(a, z) for a, z in HATCH]; m.add("hatch doubler plate", plate(circle(.50, 40), .005, [circle(.30, 32)]), "steel", C, "D"); m.add("hatch stitch welds", join(*[dash(.06, .012, c=(.465*math.cos(rad(a)), .465*math.sin(rad(a))), a=a, x=.005) for a in range(0, 360, 10)]), "weld", C, "D")
    lid = move(join(rev([(.30, -.012), (.41, -.012), (.415, .022), (.41, .028), (.30, .028)], 48), rev([(0, .022), (.385, .022), (.392, .032), (.385, .044), (.30, .046), (.24, .060), (0, .066)], 48)), Rot("y", 90)); m.add("tank hatch cover", lid, "machined", C, "D")
    m.add("hatch cover bolt", bolt(.016), "steel", [c @ Rot("y", 90) @ polar(360*k/28, .350, .045) for c in C for k in range(28)], "D")
    han = move(pipe([(-.07, 0, .05), (-.07, 0, .11), (.07, 0, .11), (.07, 0, .05)], .008, .02, 8, 4), Rot("y", 90)); m.add("hatch lifting handle", han, "steel", [on(a, z, u, 0) for a, z in HATCH for u in (-.14, .14)], "D")
    # outside ribs at the common dome: hats with slanted open ends
    for q in (0, 1):
        A = [a for k, a in enumerate(np.arange(140)*360/140) if k % 2 == q and fits(a, 46.6, 1.2)]; lo, hi = (45.93, 47.33) if q == 0 else (46.0, 47.26)
        m.add("outside rib at the common dome", move(hat(hi-lo, .062, .062, .022, .004, .9), Rot("z", 180)), "steel", [polar(a, R-.0015, (lo+hi)/2) for a in A], "B")
        m.add("outside rib spot welds", join(*[dash(.012, .022, c=(s*.0595, -.5*(hi-lo)+.05+j*(hi-lo-.1)/11), x=.004) for s in (-1, 1) for j in range(12)]), "weld", [polar(a, R-.0015, (lo+hi)/2) for a in A], "B")
    # diamond lugs
    lug = hull([(0, 0, -.17), (0, 0, .17), (.010, .008, .165), (.010, -.008, .165), (.010, .008, -.165), (.010, -.008, -.165), (0, .04, 0), (0, -.04, 0), (.022, .032, .012), (.022, -.032, .012), (.022, .032, -.012), (.022, -.032, -.012), (.045, .012, .02), (.045, -.012, .02), (.045, .012, -.02), (.045, -.012, -.02)]); LUG = [(a, z) for z, o in ((61.9, 31), (54.6, 20), (47.95, 44), (38.7, 15), (29.6, 36), (20.4, 9), (11.3, 28)) for a in np.arange(o, 360, 51.4) if fits(a, z)]+[(a, 68.35) for a in (9, 63, 99, 171, 207, 261, 315)]
    m.add("diamond lifting lug", lug, "steel", [on(a, z) for a, z in LUG], "B"); m.add("lug weld halo", plate([(0, -.20), (.062, 0), (0, .20), (-.062, 0)], .0012), "weld", [on(a, z) for a, z in LUG], "C")
    # scatter of small things
    def spots(n, z0, z1, w=0, seed=0, clear=.12):
        g = np.random.default_rng(seed); out = []
        while len(out) < n:
            a, z = g.uniform(0, 360), g.uniform(z0, z1); i = int((z-Z0)//H); d = min(z-wz(i), wz(i+1)-z)
            if d > clear and fits(a, z, w) and not near(a, SEAM[i], 3+w) and not any(near(a, p, 9+w) and abs(z-q) < .8 for p, q in HATCH+[(p, q) for p, q, _ in PORTS]) and not 45.7 < z < 47.5: out.append((a, z))
        return out
    m.add("ground-off bracket scar", rev([(0, -.003), (.027, -.003), (.024, .0012), (0, .0016)], 12), "weld", [face(a, z) @ Rot("z", 40*k) @ S(1, .8+.1*(k % 5), 1) for k, (a, z) in enumerate(spots(420, 7.2, 68.6, 0, 1, .07))], "B")
    bos = spots(90, 7.2, 68.5, 1, 2); m.add("threaded boss with plug", join(rev([(0, -.003), (.030, -.003), (.030, .012), (.026, .016), (.015, .016), (.015, .010), (0, .010)], 16), prism(circle(.010, 6), .012, .009)), "machined", [face(a, z) for a, z in bos], "D")
    sen = spots(64, 8, 68.4, 1, 3); m.add("flush sensor port", join(rev([(.018, -.003), (.055, -.003), (.055, .002), (.052, .004), (.020, .004), (.018, .002)], 20), rev([(0, -.004), (.017, -.004), (.017, .001), (0, .0015)], 14), *[move(screw(.0045, .002, 6), polar(60*k, .038, .004)) for k in range(6)]), "machined", [face(a, z) for a, z in sen], "D")
    br = spots(110, 7.4, 68.3, 1.2, 5); u = join(plate(rrect(.12, .09, .012), .003, l=0), box(.045, .004, .06, (.024, -.03, 0)), box(.045, .004, .06, (.024, .03, 0)), move(cyl(.007, .078, 10, -.039), T(.032, 0, 0) @ Rot("x", 90)), *[move(screw(.006, None, 6), T(.003, y, z) @ Rot("y", 90)) for y in (-.05, .05) for z in (-.035, .035)]); m.add("small welded bracket, left from building", u, "steel", [on(a, z) @ Rot("x", 90*(k % 2)) for k, (a, z) in enumerate(br)], "C")
    pl = spots(34, 7.6, 66, 1.4, 6); m.add("serial plate", join(plate(rrect(.16, .10, .008), .0025, l=0), *[dash(.10-.025*(k % 2), .006, .0007, (-.008*(k % 2), .028-.018*k), 0, .0025) for k in range(4)]), "plate", [on(a, z) for a, z in pl], "D"); m.add("serial plate screw", screw(.005, None, 6), "machined", [face(a, z, x, y, .0025) for a, z in pl for x in (-.072, .072) for y in (-.042, .042)], "D")
    m.add("red tape flag", bend(box(.0016, .034, .17, (.0004, 0, 0), .0003)), "red", [on(a, z) @ Rot("x", q) for a, z, q in ((197, 63.9, 4), (283, 63.8, -5), (231, 48.4, 6), (316, 41.2, 3), (207, 7.9, -4))], "B")
    # strap pads: six black bars either side of a cleat, seen on an earlier booster
    PAD = [(219.6, 36.3), (43.2, 38.1), (133.2, 38.1), (309.6, 40.0)]; bars = [(-.36, .02), (-.245, .06), (-.13, 0), (.13, -.02), (.245, .05), (.36, .01)]
    m.add("lifting strap pad", join(*[bend(box(.014, .072, .92, (.008, x, v), .004)) for x, v in bars], *[box(.03, .16, .05, (.02, s*.245, 0)) for s in (-1, 1)], *[bend(box(.012, .012, .92, (.018, x, v), .003)) for x, v in bars]), "paint_black", [on(a, z) for a, z in PAD], "B")
    cleat = join(box(.02, .30, .13, (.012, 0, 0)), box(.09, .025, .11, (.06, -.065, 0)), box(.09, .025, .11, (.06, .065, 0)), move(cyl(.022, .19, 16, -.095), T(.075, 0, 0) @ Rot("x", 90)), *[move(bolt(.012), T(.022, y, z) @ Rot("y", 90)) for y in (-.12, .12) for z in (-.045, .045)]); m.add("lifting cleat and pin", cleat, "forged", [on(a, z) for a, z in PAD], "B")
    # horn-shaped vent stubs
    V = [(a, z) for z in (48.12, 66.75) for a in (52, 129, 206, 232, 283, 322) if fits(a, z, 1)]; pts = smooth([(-.012, 0, 0), (.17, 0, 0), (.30, 0, -.32)], .16, 7); k = len(pts); horn = sweep(circle(1, 20), pts); W = horn[0]; f = np.r_[np.repeat(np.linspace(.105, .17, k), 20), .105, .17]; c = np.vstack([np.repeat(np.array(pts), 20, 0), pts[0], pts[-1]]); body = (c+(W-c)*f[:, None], horn[1]); ax = np.array(pts[-1])-pts[-2]; ax /= np.linalg.norm(ax); lip = move(rev([(.150, -.012), (.184, -.012), (.187, 0), (.184, .012), (.150, .012), (.144, 0)], 28), aim(pts[-1], pts[-1]+ax)); hol = move(cyl(.146, .16, 24, -.10, 0), aim(pts[-1], pts[-1]+ax)); size = lambda z: S(.75 if z < 50 else .5)
    m.add("vent stub", cut(body, hol), "steel", [on(a, z) @ size(z) for a, z in V], "B"); m.add("vent stub lip", lip, "machined", [on(a, z) @ size(z) for a, z in V], "B"); m.add("vent stub base flange", join(move(rev([(.10, -.002), (.20, -.002), (.20, .010), (.19, .014), (.112, .014), (.10, .03)], 28), Rot("y", 90)), *[move(screw(.013), Rot("y", 90) @ polar(30*q, .165, .013)) for q in range(12)]), "machined", [on(a, z) @ size(z) for a, z in V], "C")
def skirt(m):
    zc = 5.62; W, HH = .42, .56
    fr = [on(a, zc, 0, 0, .0007) for a in DOORS]
    m.add("skirt door frame", plate(rrect(W+.14, HH+.14, .06), .006, [rrect(W+.012, HH+.012, .035)]), "paint_black", fr, "D"); m.add("skirt access door", plate(rrect(W, HH, .03), .009), "paint_black", fr, "D")
    pts = [(x*(W/2-.028), -HH/2+.028+(HH-.056)*k/6) for x in (-1, 1) for k in range(7)]+[(-W/2+.028+(W-.056)*k/5, y*(HH/2-.028)) for y in (-1, 1) for k in range(1, 5)]; m.add("skirt door screw", screw(.008), "machined", [face(a, zc, u, v, .0095) for a in DOORS for u, v in pts], "D")
    pf = [((W/2+.035)*x, -HH/2+HH*k/5) for x in (-1, 1) for k in range(6)]+[(-W/2+W*k/3, y*(HH/2+.035)) for y in (-1, 1) for k in range(4)]; m.add("door frame rivet", screw(.006, .003, 6), "paint_black", [face(a, zc, u, v, .0065) for a in DOORS for u, v in pf], "D")
    m.add("door quarter-turn latch", join(cyl(.022, .008, 14, 0), box(.032, .007, .010, (0, 0, .011))), "machined", [face(a, zc, u, v, .0095) @ Rot("z", 30) for a in DOORS for u, v in ((.10, 0), (-.10, 0))], "D")
    vf = [on(a, 5.62, 0, 0, .0007) for a in VENTS]; m.add("skirt cut-out doubler", plate(rrect(.50, .38, .10), .008, [rrect(.33, .21, .066)]), "steel", vf, "D"); m.add("cut-out doubler screw", screw(.009), "machined", [face(a, 5.62, u, v, .0085) for a in VENTS for u, v in [(x*.205, y*.07) for x in (-1, 1) for y in (-1, 0, 1)]+[(x*.055, y*.148) for y in (-1, 1) for x in (-2.5, -1, 1, 2.5)]], "D")
    slat = [move(box(.004, .345, .055, (0, 0, 0), .001), T(-.035, 0, -.09+.036*k) @ Rot("y", 40)) for k in range(6)]; m.add("louvre slats in skirt cut-out", join(*slat, box(.05, .012, .24, (-.04, -.172, 0)), box(.05, .012, .24, (-.04, .172, 0))), "steel", vf, "D")
    M = [on(a, z, 0, 0, .0007) for a, z in MAN]; m.add("skirt round opening doubler", plate(circle(.54, 48), .008, [circle(.435, 40)]), "steel", M, "D"); m.add("round opening rolled lip", bend(move(torus(.436, .010, 48, 8), Rot("y", 90))), "machined", M, "D"); m.add("round opening bolt", bolt(.012), "steel", [face(a, z, .492*math.cos(t), .492*math.sin(t), .0085) for a, z in MAN for t in np.linspace(0, 2*math.pi, 24, endpoint=False)], "D")
    # quick-disconnect surround: the plate itself belongs to someone else
    m.add("quick-disconnect surround plate", plate(rrect(1.12, 1.42, .10), .010, [rrect(.94, 1.24, .05)]), "steel", [on(a, L.B_QD["z"], 0, 0, .0007) for a in (20, 340)], "D"); m.add("surround plate bolt", bolt(.014), "steel", [face(a, L.B_QD["z"], u, v, .0107) for a, o in ((20, -1), (340, 1)) for u, v in [(x*.515, -.62+1.24*k/10) for x in (-1, 1) for k in range(11)]+[(-.40+.80*k/6, y*.665) for y in (-1, 1) for k in range(7)] if o*u > .2], "D")
    # outside ribs round the skirt, short, painted
    free = lambda a: fits(a, 5.6, 1) and not any(near(a, d, 4.7) for d in DOORS) and not any(near(a, d, 4.3) for d in VENTS) and not any(near(a, d, 3.2) for d in JACKS) and not any(near(a, d, 7.9) for d, _ in MAN); A, a = [], 0.
    while a < 358: ok = free(a); A += [a]*ok; a += 2.35 if ok else .25
    m.add("skirt outside rib", move(hat(1.36, .05, .07, .03, .004, .9), Rot("z", 180)), "paint_black", [polar(a, R-.001, 5.70) for a in A], "C")
    m.add("skirt rib rivet", screw(.0065, .003, 6), "paint_black", [polar(a+s*.875, R+.003, 5.12+.129*k) @ Rot("y", 90) for a in A for s in (-1, 1) for k in range(10)], "D")
    # foot of the skirt: thick hoop with bolts, jacking blocks
    for arc in ARCS: m.add("skirt foot hoop", rev([(4.470, .001), (4.508, .001), (4.528, .012), (4.528, .085), (4.516, .097), (4.498, .100), (4.470, .100)], 180, arc[0], arc[1]), "machined", [T(0, 0, Z0)], "D")
    m.add("foot hoop bolt", bolt(.014), "steel", [polar(3.6*k+.9, 4.528, Z0+.05) @ Rot("y", 90) for k in range(100)], "D")
    jack = union(box(.17, .20, .16, (.080, 0, 0), .014), hull([(0, -.085, .07), (0, .085, .07), (.15, -.085, .07), (.15, .085, .07), (0, -.05, .34), (0, .05, .34), (.02, -.05, .34), (.02, .05, .34)])); jack = cut(jack, move(cyl(.042, .14, 20, -.12, 0), T(.09, 0, 0)), move(cyl(.028, .5, 16, -.25, 0), T(.10, 0, .115) @ Rot("x", 90)))
    m.add("jacking block", jack, "cast", [polar(a, R, 4.99) for a in JACKS], "D"); m.add("jacking block foot plate", plate(rrect(.32, .50, .03), .010), "steel", [polar(a, R, 5.10) for a in JACKS], "D"); m.add("jacking plate bolt", bolt(.014), "steel", [polar(a+math.degrees(x*.135/R), R+.010, 5.10+v) @ Rot("y", 90) for a in JACKS for x in (-1, 1) for v in (-.20, -.07, .07, .20)], "D")
    # earthing straps across ring welds
    G = [(a, z) for z in (wz(1), wz(22), wz(24)) for a in (40, 62, 104.4, 148, 176, 205, 230.4, 270, 295, 312) if fits(a, z, .5)]; st = join(sweep([(-.012, -.0015), (.012, -.0015), (.012, .0015), (-.012, .0015)], smooth([(.006, 0, -.11), (.010, 0, -.08), (.035, .004, 0), (.010, 0, .08), (.006, 0, .11)], .05, 5)), *[box(.006, .032, .045, (.005, 0, s*.115), .002) for s in (-1, 1)])
    m.add("earthing strap, braided", st, "braid", [on(a, z) for a, z in G], "D"); m.add("earthing strap bolt", bolt(.009), "machined", [face(a, z, 0, s*.117, .008) for a, z in G for s in (-1, 1)], "D")
