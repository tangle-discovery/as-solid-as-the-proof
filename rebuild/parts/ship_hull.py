"""The ship's welded steel shell and nose, z 72 to 124: ring sheets, gores, welds, stringers, frames, raceways, plates and fittings.
Local frame for everything placed on the hull: +x points out of the steel, +y runs round the hull, +z up the hull."""
from rebuild.kit import *
from rebuild.kit import _m, _o
R, RING, ZB, ZT = L.R, L.RING, L.S_BOT, L.S_RINGS_TOP
WALL = .008
PITCH = 1.8                                  # degrees between dot columns; they come in pairs, one pair to each rib behind the steel
STEEL = 75                                   # bare steel shows from -75 to 75 degrees; tiles hide the rest
DOOR_Z, DOOR_H = L.S_DOOR["z"], L.S_DOOR["h"]
DOOR_HALF = math.degrees(L.S_DOOR["w"]/2/R)  # half angle of the door opening, width taken along the hull
rz = np.vectorize(L.nose_r)
COLS = [c for c in ((k+(.38 if k % 2 else .62))*1.8-180 for k in range(200)) if abs(c) < STEEL]      # the dot columns on bare steel
RIBS = [1.8+3.6*j for j in range(100)]       # the ribs inside, between the columns of each pair
SEG = 18                                     # degrees in one length of ring sheet

# ---------------------------------------------------------------- helpers
def slope(z): e = .004; return (L.nose_r(z+e)-L.nose_r(z-e))/(2*e) if ZT < z < 123.9 else 0.
def on(az, z, lift=0.):                       # frame on the hull surface: x out, y round, z up the slope
    if lift >= 0: lift += float(dev(az, z))
    c, s, d = math.cos(rad(az)), math.sin(rad(az)), slope(z); k = 1/math.hypot(1, d); n = np.array([c*k, s*k, -d*k]); y = np.array([-s, c, 0]); u = np.cross(n, y); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = n, y, u; r = L.nose_r(z); M[:3, 3] = np.array([r*c, r*s, z])+n*lift; return M
def plate(poly, t, x0=0., holes=()): V, F = prism(poly, t, x0, holes); return V[:, [2, 0, 1]], F      # polygon in (y, z), thickness along x
def fine(m, l): return _m(_o(m).refine_to_length(l))
def wrap(m, az=0., z=0., r0=None):            # bend a flat-built part (x out, y round, z up) onto the hull
    V = m[0]; r0 = r0 or L.nose_r(z); k = 1/math.hypot(1, slope(z)); zz = z+V[:, 2]*k; r = rz(zz); a = rad(az)+V[:, 1]/r0
    d = np.array([slope(q) for q in zz]) if z+V[:, 2].max() > ZT else np.zeros(len(zz)); q = 1/np.hypot(1, d); rr = r+V[:, 0]*q
    return np.stack([rr*np.cos(a), rr*np.sin(a), zz-V[:, 0]*d*q], 1), m[1]
def rrect(w, h, r, n=5):                      # rounded rectangle, centre at 0
    P = []
    for cx, cy, a in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)): P += [(cx+r*math.cos(rad(a+90*k/n)), cy+r*math.sin(rad(a+90*k/n))) for k in range(n+1)]
    return P
def octo(r): return circle(r, 8, a0=22.5)
def xcyl(r, h, x0=0., n=16, y=0., z=0., bevel=None): V, F = cyl(r, h, n, x0, bevel); return V[:, [2, 0, 1]]+[0, y, z], F
def xrev(p, n=32, y=0., z=0.): V, F = rev(p, n); return V[:, [2, 0, 1]]+[0, y, z], F                 # profile (radius, x)
def screw(d=.012, y=0., z=0., x=0.):          # light bolt: washer and hexagon head, 36 triangles
    V, F = join(cyl(1.15*d, .2*d, 8, -.1*d, 0), prism([(d*.9*math.cos(math.pi/3*k), d*.9*math.sin(math.pi/3*k)) for k in range(6)], .75*d)); return V[:, [2, 0, 1]]+[x, y, z], F
def dot(r=.010, h=.0016, y=0., z=0., n=5):    # one weld dot, 10 triangles
    V = [(h, y, z), (-.0022, y, z)]+[(-.0004, y+r*math.cos(2*math.pi*k/n+.3), z+r*math.sin(2*math.pi*k/n+.3)) for k in range(n)]; F = []
    for k in range(n): a, b = 2+k, 2+(k+1) % n; F += [(0, a, b), (1, b, a)]
    m = (np.array(V), np.array(F)); return m if volume(m) > 0 else (m[0], m[1][:, ::-1])
def dash(y, z, a=0., l=.045, w=.011, h=.0022): return move(_dash(l, w, h), T(0, y, z) @ Rot("x", a))
def _dash(l, w, h):                           # one short stitch bead, long along y
    V = [(-.006, -l/2, -w/2), (-.006, l/2, -w/2), (-.006, l/2, w/2), (-.006, -l/2, w/2), (h, -l*.36, 0), (h, l*.36, 0)]; F = [(0, 2, 1), (0, 3, 2), (0, 1, 5), (0, 5, 4), (1, 2, 5), (2, 3, 4), (2, 4, 5), (3, 0, 4)]; m = (np.array(V), np.array(F)); return m if volume(m) > 0 else (m[0], m[1][:, ::-1])
def stitches(r, n, a=90., l=.05, z=0., x=.004, y=0.):   # ring of dashes round a doubler; a = 90 lies along the edge
    return join(*[move(_dash(l, .012, .0025), T(x, y+r*math.cos(2*math.pi*k/n), z+r*math.sin(2*math.pi*k/n)) @ Rot("x", 360*k/n+a)) for k in range(n)])
def beadline(P, N, w, h, seed=0, rough=.2, sink=.004, sec=None):   # weld bead along a path P with outward normals N; closed ends
    g = np.random.default_rng(seed); P, N = np.asarray(P, float), np.asarray(N, float); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; s = np.cross(t, N); sec = sec or [(None, -.5), (.62, -.36), (1., -.03), (.7, .3), (None, .5)]; k, n = len(sec), len(P); V = []
    for i in range(n):
        e, q, o = 1+rough*g.normal(), 1+.5*rough*g.normal(), .12*rough*w*g.normal(); V += [P[i]+N[i]*(-sink if u is None else u*h*e)+s[i]*(v*w*q+o) for u, v in sec]
    F = []
    for i in range(n-1):
        for j in range(k): a, b = i*k+j, i*k+(j+1) % k; F += [(a, a+k, b+k), (a, b+k, b)]
    F += [(0, j, j+1) for j in range(1, k-1)]+[((n-1)*k, (n-1)*k+j+1, (n-1)*k+j) for j in range(1, k-1)]; m = (np.array(V), np.array(F)); return m if volume(m) > 0 else (m[0], m[1][:, ::-1])
def arc(r, a0, a1, n, z=0.): a = np.radians(np.linspace(a0, a1, n)); N = np.stack([np.cos(a), np.sin(a), 0*a], 1); return N*r+[0, 0, z], N
def meridian(az, z0, z1, n, off=0.):
    M = [on(az, z, off) for z in np.linspace(z0, z1, n)]; return np.array([m[:3, 3] for m in M]), np.array([m[:3, 0] for m in M])
def panel(Po, uo, vo, Pi, ui, vi):            # closed sheet with a fine outside face and a coarse inside face
    a, b, c, d = len(uo), len(vo), len(ui), len(vi); V = np.vstack([Po.reshape(-1, 3), Pi.reshape(-1, 3)]); o = a*b; F = []
    for nu, nv, k, fl in ((a, b, 0, 0), (c, d, o, 1)):
        i, j = np.meshgrid(np.arange(nu-1), np.arange(nv-1), indexing="ij"); p = (i*nv+j).ravel()+k; q, r_, s = p+nv, p+nv+1, p+1; t = np.vstack([np.stack([p, q, r_], 1), np.stack([p, r_, s], 1)]); F.append(t[:, ::-1] if fl else t)
    def loop(u, v, k): n, m = len(u), len(v); I = lambda i, j: k+i*m+j; q = [(u[i], I(i, 0)) for i in range(n)]+[(1+v[j], I(n-1, j)) for j in range(1, m)]+[(3-u[i], I(i, m-1)) for i in range(n-2, -1, -1)]+[(4-v[j], I(0, j)) for j in range(m-2, 0, -1)]; return q+[(4, q[0][1])]
    A, B = loop(uo, vo, 0), loop(ui, vi, o); i = j = 0; W = []
    while i < len(A)-1 or j < len(B)-1:
        if j == len(B)-1 or (i < len(A)-1 and A[i+1][0] <= B[j+1][0]): W.append((A[i+1][1], A[i][1], B[j][1])); i += 1
        else: W.append((B[j][1], B[j+1][1], A[i][1])); j += 1
    return V, np.vstack(F+[np.array(W)])

# ---------------------------------------------------------------- the skin
FS = []                                      # the four ring variants
def lay(k): return (3*k+1) % 4, SEG*((7*k) % 20), k % 3 == 1        # which variant ring k uses, how far it is turned, whether it stands on its head
def dev(az, z):                               # how far the steel of the placed rings stands from a true cylinder at this spot
    az, z = np.broadcast_arrays(np.asarray(az, float), np.asarray(z, float)); k = np.floor((z-ZB)/RING+1e-9).astype(int); o = np.zeros(az.shape)
    for q in np.unique(k):
        if 0 <= q <= 20: v, turn, flip = lay(int(q)); s = k == q; h = z[s]-ZB-q*RING; o[s] = FS[v]((turn-az[s]) if flip else (az[s]-turn), RING-h if flip else h)
    return o
def follow(m): V = m[0].copy(); r = np.hypot(V[:, 0], V[:, 1]); f = 1+dev(np.degrees(np.arctan2(V[:, 1], V[:, 0])), np.clip(V[:, 2], ZB+.001, ZT-.001))/r; V[:, :2] *= f[:, None]; return V, m[1]      # lay a finished part on the waves of the steel
def field(v, pillow=.0005):                   # how far the outside face of ring variant v stands from a true cylinder (degrees, height 0..RING)
    g = np.random.default_rng(100+v); low = [(n, .0032/n**.5*g.normal(), g.uniform(0, 6.28), g.normal()*.5) for n in range(3, 10)]; dents = [(g.uniform(0, 360), g.uniform(.25, RING-.25), g.uniform(3, 9), g.uniform(.15, .42), g.uniform(-.0040, -.0012)) for _ in range(26)]
    amp = [g.uniform(.4, 1.5) for _ in range(200)]
    def w(a, z):
        a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float)); q = np.radians(a); e = np.minimum(z, RING-z); s = np.clip(e/.16, 0, 1); s = s*s*(3-2*s); o = -.0026*np.exp(-(e/.035)**2)+.0011*np.exp(-((e-.10)/.05)**2)*(1+.6*np.sin(23*q+v)+.5*np.sin(41*q))
        sl = np.clip(e/.50, 0, 1); sl = sl*sl*(3-2*sl)      # the welds hold every ring round; between them it bends its own way
        for n, k, p, tw in low: o = o+sl*k*np.sin(n*q+p+tw*(z/RING-.5))
        for d, h, wa, wz, dep in dents: o = o+s*dep*np.exp(-(((a-d+180) % 360-180)/wa)**2-((z-h)/wz)**2)
        k = (np.floor(a/PITCH).astype(int)) % 200; return o+s*pillow*np.asarray(amp)[k]*(1-np.cos(2*math.pi*a/PITCH))
    return w
VS = np.array([0, .014, .035, .065, .105, .16, .26, .40, .58, .76, .92])/1.834; VS = np.r_[VS, 1-VS[::-1][1:]] if abs(VS[-1]-.5) < .01 else np.r_[VS, 1-VS[::-1]]
def ring_segment(w, a0, a1, z0=-RING/2):      # one 30 degree length of a ring; a hair-thin first and last column keeps the shine unbroken across the joint
    us = np.unique(np.r_[0, .004, np.arange(1, 40)/40, .996, 1]); ui = np.linspace(0, 1, 7); vi = np.array([0, .03, .3, .7, .97, 1]); a = a0+(a1-a0)*us; A, Z = np.meshgrid(a, VS*RING, indexing="ij"); r = R+w(A, Z); Po = np.stack([r*np.cos(np.radians(A)), r*np.sin(np.radians(A)), Z+z0], -1)
    A, Z = np.meshgrid(a0+(a1-a0)*ui, vi*RING, indexing="ij"); r = R-WALL+0*A; Pi = np.stack([r*np.cos(np.radians(A)), r*np.sin(np.radians(A)), Z+z0], -1); return panel(Po, us, VS, Pi, ui, vi)
def slot(half_deg, h, grow=0., n=8):          # outline of the long door with round ends, in (arc, z)
    w = rad(half_deg)*R*2+2*grow; H = h+2*grow; r = H/2; return [(w/2-r+r*math.cos(t), r*math.sin(t)) for t in np.linspace(-math.pi/2, math.pi/2, n)]+[(-(w/2-r)+r*math.cos(t), r*math.sin(t)) for t in np.linspace(math.pi/2, 1.5*math.pi, n)]
def skin(m):
    seg = {(v, s): ring_segment(FS[v], SEG*s, SEG*s+SEG) for v in range(4) for s in range(20)}; at = {k: [] for k in seg}; cutter = wrap(fine(plate(slot(DOOR_HALF, DOOR_H), .4, -.2), .25), 0, DOOR_Z)
    for k in range(21):
        v, turn, flip = lay(k); z = ZB+(k+.5)*RING; M = T(0, 0, z) @ Rot("z", turn) @ (Rot("x", 180) if flip else np.eye(4)); door = z-RING/2 < DOOR_Z+DOOR_H/2 and z+RING/2 > DOOR_Z-DOOR_H/2
        for s in range(20):
            mid = (turn+(-1 if flip else 1)*(SEG*s+SEG/2)+180) % 360-180
            if door and abs(mid)-SEG/2 < DOOR_HALF: m.add(f"ring sheet at the payload door", cut(move(seg[v, s], M), cutter), "skin", grade="B")
            else: at[v, s].append(M)
    for (v, s), q in at.items():
        if q: m.add("ring sheet, dented skin", seg[v, s], "skin", q, "A")

TIERS = [(110.514, 112.95, 24, 100), (112.95, 115.35, 24, 100), (115.35, 117.65, 24, 100), (117.65, 119.85, 24, 50), (119.85, 121.75, 12, 50), (121.75, 123.15, 12, 25), (123.15, 123.93, 12, 0)]   # nose: from, to, gores, inside stringers
def nose_skin(m):
    for t, (z0, z1, n, _) in enumerate(TIERS):
        da = 360/n
        for v in range(3):
            g = np.random.default_rng(700+10*t+v); D = [(g.uniform(.2, .8), g.uniform(.2, .8), g.uniform(.10, .25), g.uniform(-.004, .0015)) for _ in range(4)]; us = np.unique(np.r_[0, .008, np.linspace(0, 1, 19), .992, 1]); vs = np.unique(np.r_[0, .012, .03, np.linspace(0, 1, 13), .97, .988, 1]); ui, vi = np.linspace(0, 1, 7), np.linspace(0, 1, 7)
            def pt(U, V, inn):
                A, Z = np.radians(da*U), z0+(z1-z0)*V; r = rz(Z); d = np.vectorize(slope)(Z); q = 1/np.hypot(1, d); L_ = z1-z0; ev, eu = np.minimum(V, 1-V)*L_, np.minimum(U, 1-U)*np.radians(da)*r; x = -WALL if inn else 0*r
                if not inn:
                    b = np.clip(np.minimum(ev, eu)/.15, 0, 1); x = x-.0024*np.exp(-(ev/.035)**2)-.0016*np.exp(-(eu/.03)**2)
                    for a, h, s, dep in D: x = x+b*dep*np.exp(-((U-a)/s)**2-((V-h)/s)**2)
                rr = np.maximum(r+x*q, .002); return np.stack([rr*np.cos(A), rr*np.sin(A), Z-x*d*q], -1)
            Uo, Vo = np.meshgrid(us, vs, indexing="ij"); Ui, Vi = np.meshgrid(ui, vi, indexing="ij"); m.add(f"nose gore panel, tier {t+1}", panel(pt(Uo, Vo, 0), us, vs, pt(Ui, Vi, 1), ui, vi), "skin", [Rot("z", da*k) for k in range(n) if k % 3 == v], "B")
        # weld between gores, and the weld round the top of the tier
        P, N = meridian(0, z0+.02, z1-.01, 26); m.add("gore weld bead", beadline(P, N, .009, .0025, 40+t), "weld", [Rot("z", da*k) for k in range(n)], "B")
        r = L.nose_r(z1); d = slope(z1); q = 1/math.hypot(1, d); P, N = arc(r, 0, 30, 36, z1); N = N*q+[0, 0, -d*q]
        for v in range(2): m.add("nose ring weld bead", beadline(P, N, .020, .005, 80+2*t+v), "weld", [Rot("z", 30*k) for k in range(12) if k % 2 == v], "B")
        if t < 6: m.add("nose ring weld heat tint", beadline(P-N*.0005, N, .036, .0012, 90+t, .3), "weld", [Rot("z", 30*k) for k in range(12) if abs((30*k+15+180) % 360-180) < 100], "C")
    m.add("nose tip cap", rev([(0, 123.90), (.20, 123.88), (.235, 123.90), (.23, 123.945), (.14, 123.985), (0, 124.0)], 32), "machined", grade="C")

KD = 19                                      # the ring weld that runs into the payload doorway
def welds(m):
    door = wrap(fine(plate(slot(DOOR_HALF, DOOR_H, .06), .4, -.2), .25), 0, DOOR_Z)
    P, N = arc(R, 0, 30, 46)
    for v in range(4): m.add("ring weld bead", beadline(P, N, .018, .0055, v, .22), "weld", [T(0, 0, ZB+RING*k) @ Rot("z", 30*s) for k in range(1, 22) for s in range(12) if (k*5+s*3) % 4 == v and not (k == KD and (s < 2 or s > 9))], "A")
    P, N = arc(R-WALL, 0, 30, 31)
    m.add("ring weld bead, inside face", beadline(P, -N, .016, .004, 9), "weld", [T(0, 0, ZB+RING*k) @ Rot("z", 30*s) for k in (1, 2, 3, 18, 19, 20, 21) for s in range(12) if not (k == KD and (s < 2 or s > 9))], "C")
    e = DOOR_HALF+.4
    for a0, a1 in ((e, 60), (-60, -e)): P, N = arc(R, a0, a1, 12, ZB+RING*KD); m.add("ring weld bead, up to the door frame", beadline(P, N, .018, .0055, 77, .22), "weld", grade="B")
    P, N = arc(R-.0012, 0, 30, 31)
    for v in range(3): m.add("ring weld heat tint", beadline(P-N*.0006, N, .023, .0014, 20+v, .3), "weld", [T(0, 0, ZB+RING*k+dz) @ Rot("z", 30*s) for k in range(1, 22) for s in range(-3, 3) if not (k == KD and -2 <= s < 2) for dz in (-.0195, .0195) if (k*5+s*3+(dz > 0)) % 3 == v], "B")
    # closing weld of each ring's sheet
    z = np.linspace(-RING/2+.012, RING/2-.012, 40); ax = lambda y: (np.stack([0*z+R, 0*z+y, z], 1), np.tile([1., 0, 0], (len(z), 1))); close = [(-39.14 if k % 2 == 0 else 35.52) for k in range(21)]
    m.add("closing weld of a ring sheet", beadline(*ax(0), .014, .004, 31), "weld", [T(0, 0, ZB+(k+.5)*RING) @ Rot("z", a) for k, a in enumerate(close)], "B")
    n = 46; zz = (np.arange(n+1)+1)/48*RING-RING/2
    def zig(y0, sg): y = np.array([y0+sg*(-.025 if i % 2 == 0 else .025) for i in range(n+1)]); return beadline(np.stack([np.sqrt(R*R-y*y)+.0005, y, zz], 1), np.stack([0*y+1, y/R, 0*y], 1), .010, .003, 5, .15)
    strip = fine(plate(rrect(.20, RING-.036, .012, 2), .0065, -.005), .16)
    for k, a in enumerate(close):                 # a dark strip one ring tall over the closing weld, stitched down both sides, laid on that ring's own waves
        M = T(0, 0, ZB+(k+.5)*RING) @ Rot("z", a); q = follow(move(join(zig(-.110, -1), zig(.110, 1)), M)); w = follow(wrap(strip, a, ZB+(k+.5)*RING, R))
        if k in (18, 19): q, w = cut(q, door), cut(w, door)
        m.add("zigzag weld stitches", q, "weld", grade="A"); m.add("seam strip, one ring tall", w, "cast", grade="B")
    m.add("seam strip, one ring tall, under the tiles", wrap(strip, 0, 0, R), "cast", [T(0, 0, ZB+(k+.5)*RING) @ Rot("z", 140.9 if k % 2 == 0 else 215.5) for k in range(21)], "C")
    # dot columns
    g = np.random.default_rng(3)
    for v in range(4):
        d = [dot(.0095*g.uniform(.8, 1.2), .0016, g.normal()*.0015, -RING/2+(i+.5)*.0917+g.normal()*.001) for i in range(1, 19) if g.random() > .02]; m.add("weld dot column, one ring tall", join(*d), "weld", [T(0, 0, ZB+(k+.5)*RING) @ polar(a, R+float(np.percentile(dev(a, ZB+(k+np.linspace(.08, .92, 14))*RING), 65))) for k in range(21) for i, a in enumerate(COLS) if clear(a, -.5) and (i*3+k) % 4 == v and not (k in (18, 19) and abs(a) < DOOR_HALF+2)], "A")
    for t, (z0, z1, _, ns) in enumerate(TIERS[:5]):
        zz = [z for z in ZB+(np.arange(560)+.5)*.0917 if z0+.05 < z < z1-.05]; q = []
        for z in zz:
            M = on(0, z); q.append(move(dot(.009), M))
        m.add(f"nose weld dot column, tier {t+1}", join(*q), "weld", [Rot("z", a) for i, a in enumerate(COLS) if t < 3 or i % 4 in (1, 2)], "B")

# ---------------------------------------------------------------- stringers and frames
def hat(h, w, a, l, t=.003, tip=.05, x0=0.):  # hat section rib along z from 0 to l, foot on x = x0, crown at x = h, tips cut to a point
    b = (w/2+a)/2; p = [(0, -w/2), (t, -w/2), (t, -b), (h, -a), (h, a), (t, b), (t, w/2), (0, w/2), (0, b-t), (h-t, a-t), (h-t, -a+t), (0, -b+t)]; q = prism(p, l)
    if tip:
        k = prism([(-w, 0), (0, -tip*.0), (w, 0), (w, l), (-w, l)], 1); s = hull([(x, y, z) for y in (-w/2-.001, w/2+.001) for x, z in ((-.001, tip*.35), (-.001, l-tip*.35), (h+.001, tip), (h+.001, l-tip))]+[(x, y, z) for y in (-a*.3, a*.3) for x, z in ((-.001, 0), (-.001, l), (h+.001, tip*.7), (h+.001, l-tip*.7))]); q = _m(_o(q) ^ _o(s))
    return q[0]+[x0, 0, 0], q[1]
def loft(sec, z0, z1, n, az=0., off=0.):      # carry a section (x out of the hull, y round) up the curved nose
    V = []; k = len(sec); F = []; s = np.asarray(sec, float); a = np.sum(s[:, 0]*np.roll(s[:, 1], -1)-np.roll(s[:, 0], -1)*s[:, 1]); s = s if a > 0 else s[::-1]
    for z in np.linspace(z0, z1, n): M = on(az, z, off); V.append(s[:, :1]*M[:3, 0]+s[:, 1:]*M[:3, 1]+M[:3, 3])
    for i in range(n-1):
        for j in range(k): p, q = i*k+j, i*k+(j+1) % k; F += [(p, q, q+k), (p, q+k, p+k)]
    c = m3.triangulate([s]); F += [tuple(int(x) for x in t[::-1]) for t in c]+[tuple(int(x)+(n-1)*k for x in t) for t in c]; m = (np.vstack(V), np.array(F)); return m if volume(m) > 0 else (m[0], m[1][:, ::-1])
RACE = [(342.4, .75, .36), (17.6, .50, .26)]  # large and small raceway: angle, width, how proud
def clear(a, extra=1.0): return all(abs((a-q+180) % 360-180) > math.degrees(w/2/R)+extra for q, w, _ in RACE)
BAY = [(104.20, 106.33), (106.47, 107.98), (108.12, 109.28), (109.42, 110.44)]; BAY_F = [106.40, 108.05, 109.35]
BAFFLES = (80.3, 82.1, 84.0, 85.8, 87.6, 89.5, 91.3, 96.8, 98.6, 100.4, 102.2)     # levels of the tanks' baffles; ribs stop short of them, of the ring welds and of what is bolted to the wall
SKIP = {2, 5, 6, 10, 11, 16, 22, 33, 44, 49, 50, 55, 66, 67, 77, 80, 83, 88, 89, 93, 94, 95, 96, 97}; SKIP_B = SKIP | {8, 12, 14, 17, 19, 23, 25, 28, 30, 34, 36, 45, 47, 56, 58, 62, 63, 64, 69, 73, 75, 78, 84, 86}
def tank_spans():
    b = sorted([(ZB+RING*k, .05, .05, 0) for k in range(4, 18)]+[(z, .04, .07, 1) for z in BAFFLES]); o = [(p+u, min(q-d, 93.26 if q < 94.1 else 999), f) for (p, _, u, _), (q, d, _, f) in zip(b, b[1:])]; return [(a, c, f) for a, c, f in o if c-a > .25 and (a < 94 or a > 95.8)]
TANK = tank_spans()
def dots2(l, y, step=.09): return [dot(.007, .0014, s*y, z) for s in (-1, 1) for z in np.arange(.06, l-.05, step)]
def stringers(m):
    for nm, z0, z1 in (("aft", 77.8, 78.9), ("common", 94.3, 94.9), ("forward", 103.5, 104.3)):
        l = z1-z0; h = hat(.045, .100, .017, l, .003, .11); m.add(f"outside stringer, {nm} dome band", join(h, *[(V+[.003, 0, 0], F) for V, F in dots2(l, .040, .07)]), "steel", [polar(a, R-.001, z0) for a in np.arange(-STEEL+1, STEEL, 2.) if clear(a)], "A")
    for i, (z0, z1) in enumerate(BAY): m.add("payload bay stringer, hat section", hat(.055, .135, .026, z1-z0, .003, .03), "steel", [polar(a, R-WALL+.0005, z0) @ Rot("z", 180) for a in RIBS if not (i == 1 and abs((a+180) % 360-180) < DOOR_HALF+3)], "D")
    z = [(-.040, .0), (-.040, .003), (.0, .003), (0, .030), (.045, .030), (.045, .027), (.003, .027), (.003, 0)]
    # the engine bay's frames stand at r = 4.449: these ribs and the shoe carry them
    for z0, z1 in ((72.26, 73.80), (73.87, 75.63), (75.71, 77.15)): m.add("skirt rib, shallow hat section", hat(.0432, .135, .030, z1-z0, .003, .03), "steel", [polar(a, R-WALL+.0004, z0) @ Rot("z", 180) for a in RIBS], "D")
    m.add("skirt end ring, inside shoe", rev([(4.4492, 72.0), (4.4916, 72.0), (4.4916, 72.25), (4.456, 72.25), (4.4492, 72.243)], 180, .02, 29.98), "machined", [Rot("z", 30*k) for k in range(12)], "D")
    for t, (z0, z1, _, n) in enumerate(TIERS):
        if n: k = 1-.06*t; m.add(f"nose stringer, tier {t+1}", loft([(-x*k, y*k) for x, y in ((0, -.045), (.003, -.045), (.003, -.028), (.050, -.018), (.050, .018), (.003, .028), (.003, .045), (0, .045), (0, .025), (.047, .015), (.047, -.015), (0, -.025))], z0+.05, z1-.05, 9, 0, -WALL+.0005), "steel", [Rot("z", 1.8+360/n*i) for i in range(n)], "D")
    for lo, hi, below in TANK:
        m.add("tank wall rib, hat section", hat(.050, .135, .026, hi-lo, .003, .04), "steel", [polar(a, R-WALL+.0005, lo) @ Rot("z", 180) for j, a in enumerate(RIBS) if j not in (SKIP_B if below else SKIP)], "C")
    # frames: channel rings in 15 degree lengths, lightening holes, splice plates, clips
    def frame(r1, d, fl=.045, t=.004, a=15., holes=3, tilt=0.):
        p = [(r1, -fl/2), (r1, fl/2), (r1-t, fl/2), (r1-t, -fl/2+t), (r1-d+t, -fl/2+t), (r1-d+t, fl/2), (r1-d, fl/2), (r1-d, -fl/2)]; f = rev(p, int(360/a*6), .05, a-.05); return cut(f, *[move(cyl(d*.27, .1, 12, -.05, 0), polar(a*(k+.5)/holes, r1-d/2)) for k in range(holes)])
    def splice(d): return join(box(d*.8, .11, .005, (0, 0, 0), 0), *[move(screw(.010), T(x, y, .002) @ Rot("y", -90)) for x in (-d*.27, 0, d*.27) for y in (-.036, .036)])
    ri = R-WALL; bay = cut(rev([(ri+.0005, -.03), (ri+.0005, .03), (ri-.004, .03), (ri-.004, -.026), (ri-.050, -.026), (ri-.050, .012), (ri-.054, .012), (ri-.054, -.03)], 120, .1, 17.9), *[move(cyl(.013, .1, 10, -.08, 0), polar(3.6*k+1.8, ri-.027)) for k in range(5)])
    m.add("payload bay hoop between the ribs", bay, "steel", [T(0, 0, z) @ Rot("z", 18*k) for z in BAY_F for k in range(20)], "D")
    for t, (z0, z1, _, n) in enumerate(TIERS[:6]):
        for z in (z0, (z0+z1)/2) if t < 3 else (z0,):
            if z < 110.6: z = 110.514
            r1 = L.nose_r(z)-WALL-.002; mid = z != z0; d = .13-.012*t; m.add(f"nose ring frame, tier {t+1}", frame(r1-(.052 if mid else 0)-.02*(z > 118), d, .045, .004, 15., 2 if t > 3 else 3), "steel", [T(0, 0, z) @ Rot("z", 15*k) for k in range(24)], "D")
            m.add("nose frame splice plate with bolts", splice(d), "machined", [T(0, 0, z-.0165) @ polar(30*k, r1-(.052 if mid else 0)-.02*(z > 118)-d/2) for k in range(12)], "D")

# ---------------------------------------------------------------- raceways
def shellsec(w, h, t, fl, n=9):               # open half-round cover with side flanges: closed thin section in (x out, y round)
    q = [math.pi*(k/(n-1)) for k in range(n)]; f = lambda a, W, H: (H*abs(math.sin(a))**.7*1., -W/2*np.sign(math.cos(a))*abs(math.cos(a))**.62); o = [f(a, w, h) for a in q]; i = [f(a, w-2*t, h-t) for a in q]
    return [(0, -w/2-fl), (t, -w/2-fl), (t, -w/2)]+o[1:-1]+[(t, w/2), (t, w/2+fl), (0, w/2+fl), (0, w/2-t)]+i[::-1][1:-1]+[(0, -w/2+t)]
def shell_run(w, h, l, t=.004, fl=.035): return prism(shellsec(w, h, t, fl), l)
def raceway(m):
    z0, z1 = L.S_RACEWAY["z"]; n = 16; l = (z1-z0-.35)/n
    for (az, w, h), nm in zip(RACE, ("large", "small")):
        cov = shell_run(w-.07, h, l-.012); zs = [z0+l*k for k in range(n)]; big = lambda z: any(a-.1 < z+l/2 < b+.1 for a, b in ((75.9, 77.9), (93.2, 95.6), (102.4, 105.8)))
        m.add(f"{nm} raceway cover segment", cov, "skin", [polar(az, R+.004, z+.006) for z in zs], "B")
        slv = join(shell_run(w-.01, h+.03, 1.0, .005, .045), *[move(shell_run(w-.0, h+.036, .05, .008, .046), T(0, 0, q)) for q in (0, .475, .95)]); m.add(f"{nm} raceway thick sleeve", slv, "steel", [polar(az, R+.004, z) for z in (z0+.02, 78.2, 93.5, 94.6, 102.6, 103.7, 104.6)], "B")
        strap = shell_run(w-.055, h+.008, .085, .006, .05); m.add(f"{nm} raceway joint strap", join(strap, *[screw(.011, s*(w/2+q), z, .007) for s in (-1, 1) for q in (-.004,) for z in (.022, .062)]), "steel", [polar(az, R+.004, z-.0425) for z in zs[1:]], "B")
        rows = join(*[screw(.009, s*(w/2-.0175), z, .005) for s in (-1, 1) for z in np.arange(.10, l-.06, .15)]); m.add(f"{nm} raceway flange screws, one segment", rows, "machined", [polar(az, R+.003, z) for z in zs], "B")
        # feet and saddles under the cover, and the lines it carries
        base = join(box(.004, w+.02, .06, (.002, 0, 0), 0), box(.05, .008, .06, (.028, -w*.30, 0), 0), box(.05, .008, .06, (.028, w*.30, 0), 0), box(.006, w*.62, .06, (.053, 0, 0), 0)); m.add(f"{nm} raceway bracket", base, "galv", [polar(az, R, z+l*f) for z in zs for f in (.25, .75)], "D")
        for j, (y, r, mat) in enumerate([(-.17, .045, "steel"), (-.05, .035, "braid"), (.05, .040, "cable"), (.16, .028, "cable"), (.0, .02, "cable")][:5 if w > .6 else 3]):
            y = y*(w/.75); m.add(f"line inside the {nm} raceway", move(join(cyl(r, l-.01, 10, .005, 0), *[tube(r, r+.007, .03, 10, l*q) for q in (.25, .75)]), T(.056+r+.004, y, 0)), mat, [polar(az, R, z) for z in zs], "D")
        # blunt or pointed top, and the foot that turns into the hull
        ztop = z0+l*n; H = [(0, 1, 1), (.10, 1, 1), (.24, .80, .72), (.33, .55, .40), (.36, .45, .30)] if w > .6 else [(0, 1, 1), (.12, .93, .95), (.32, .55, .6), (.46, .16, .2), (.48, .10, .12)]; P = [(x*b, y*a, q) for q, a, b in H for x, y in shellsec(w-.05, h+.01, .004, 0)[2:12]]
        m.add(f"{nm} raceway top cap", hull(P+[(0, y, z) for _, y, z in P]), "steel", polar(az, R+.002, ztop-.02), "B"); P = [(x*b, y*a, -q) for q, a, b in ((0, 1, 1), (.10, 1.06, 1.05), (.22, 1.12, .75), (.34, 1.0, .20)) for x, y in shellsec(w-.03, h+.01, .004, 0)[2:12]]; m.add(f"{nm} raceway foot shoe", hull(P+[(0, y, z) for _, y, z in P]), "steel", polar(az, R+.002, z0+.02), "B")
        m.add("raceway end doubler plate", join(wrap(fine(plate(rrect(w+.5, .62, .12), .006, -.001), .12)), wrap(join(*[dash(s*(w/2+.20), z, 0) for s in (-1, 1) for z in np.arange(-.25, .26, .07)]+[dash(y, s*.27, 90) for s in (-1, 1) for y in np.arange(-w/2-.12, w/2+.13, .08)]))), "steel", [T(0, 0, z) @ Rot("z", az) for z in (z0-.12, ztop+.10)], "C")
        m.add("grounding strap, braided", join(sweep([(-.003, -.014), (.003, -.014), (.003, .014), (-.003, .014)], smooth([(.01, 0, 0), (.055, .05, .01), (.05, .13, .03), (.01, .19, .04)], .05, 4)), xcyl(.017, .012, 0, 10), xcyl(.017, .012, 0, 10, .19, .04), screw(.010, 0, 0, .012), screw(.010, .19, .04, .012)), "copper", [polar(az+s*math.degrees((w/2+.03)/R), R, z) @ (np.eye(4) if s > 0 else Rot("x", 180)) for z in np.arange(80.2, 103, 3.668) for s in (-1, 1)], "D")
    # thin drain line under the large raceway, and a pair of small tubes beside the small one
    m.add("drain line below the raceway", pipe([(0, 0, 0), (.05, 0, 0), (.05, 0, -2.1), (0, 0, -2.16)], .022, .05, 10), "steel", polar(340.0, R, 75.75), "B"); m.add("line clamp", clamp(.022, .03, .024), "steel", [polar(340.0, R+.0505, z) for z in (75.3, 74.7, 74.1, 73.75)], "C")
    for j, (da, r) in enumerate(((.0, .016), (.55, .012))): m.add("small tube run beside the raceway", cyl(r, RING-.01, 10, 0, 0), "steel", [polar(22.6+da, R+.032, ZB+RING*k+.005) for k in range(4, 17)], "C"); m.add("small tube coupling", join(cyl(r*1.7, .05, 6, 0), cyl(r*1.4, .09, 10, -.02)), "machined", [polar(22.6+da, R+.032, ZB+RING*k-.02) for k in range(4, 18)], "C")
    m.add("double tube clamp", join(box(.012, .13, .03, (.006, .02, 0)), box(.05, .10, .022, (.032, .022, 0)), screw(.008, -.030, 0, .012), screw(.008, .075, 0, .012)), "steel", [polar(22.6, R, ZB+RING*(k+f)) for k in range(4, 17) for f in (.3, .7)], "C")

# ---------------------------------------------------------------- doubled openings and fittings
def doubler(r, t=.006, hole=0., n=None): n = n or max(16, int(r*70)); return join(wrap(fine(plate(octo(r), t, -.002, [circle(hole, 24)] if hole else ()), max(.10, r/3)), 0, 90, R), move(wrap(join(stitches(r-.035, n, 90, .042, 0, t-.002), *( [stitches(hole+.05, int(hole*60)+10, 90, .04, 0, t-.002)] if hole else [])), 0, 90, R), T()))
def local(m_): return (m_[0]-[R, 0, 90], m_[1])   # wrapped at az 0, z 90 -> back to the local frame
def fittings(m):
    # bolted hatches into the tanks
    H = [(-52, 80.6), (50, 80.6), (-52, 98.2), (52, 98.2), (0, 91.4), (0, 100.7)]; at = [on(a, z) for a, z in H]; d = local(doubler(.52, .008, .30)); m.add("tank hatch doubler, octagonal, stitched", d, "steel", at, "C")
    m.add("tank hatch cover", join(xrev([(0, .004), (.34, .004), (.34, .030), (.325, .036), (.27, .036), (.255, .030), (.235, .030), (.20, .048), (0, .052)], 40), move(torus(.045, .007, 16, 6), T(.075, 0, 0) @ Rot("y", 90) @ Rot("z", 0)), box(.03, .02, .03, (.06, 0, .045))), "machined", at, "C")
    m.add("tank hatch bolt", bolt(.020), "machined", [M @ T(.036, .298*math.cos(rad(15*k)), .298*math.sin(rad(15*k))) @ Rot("y", 90) for M in at for k in range(24)], "C")
    # pressure and camera ports
    P = [(-20, 77.35), (-62, 76.0), (28, 77.2), (-9, 97.0), (9, 97.0), (-45, 92.4), (36, 92.4), (60, 90.0), (-48, 102.9), (-33, 102.9), (30, 104.75), (46, 104.75), (-10, 108.9), (24, 109.3), (-60, 108.8), (55, 84.0), (-60, 83.2), (0, 82.0)]; at = [on(a, z) for a, z in P]
    m.add("port doubler, octagonal, stitched", local(doubler(.24, .006, .085, 18)), "steel", at, "B"); m.add("port flange", xrev([(.055, 0), (.105, 0), (.105, .016), (.10, .020), (.07, .020), (.055, .012)], 24), "machined", at, "B"); m.add("port screen, dark", join(xcyl(.058, .006, .002, 20), *[box(.004, .10, .004, (.010, 0, q), 0) for q in (-.03, -.01, .01, .03)]), "paint_black", at, "C"); m.add("port flange bolts, ring of eight", join(*[screw(.009, .088*math.cos(rad(45*k)), .088*math.sin(rad(45*k)), .019) for k in range(8)]), "machined", at, "C")
    small = [(a, z) for z in (73.0, 80.0, 88.9, 96.2, 101.0, 105.4, 110.0) for a in (-66, -38, -4, 12, 44, 67)]; m.add("pressure tap, screwed", join(xcyl(.040, .008, 0, 16), xcyl(.022, .022, .004, 6), xcyl(.010, .034, .004, 10)), "machined", [on(a, z) for a, z in small], "D")
    # horn vents
    path = smooth([(-.02, -.34, -.10), (.16, -.20, -.05), (.40, .20, .06), (.52, .50, .13)], .4, 7); inner = [np.array(path[0])*2-path[1]]+path[1:-1]+[np.array(path[-1])*2-path[-2]]; o, i_ = sweep(circle(.28, 28), path), sweep(circle(.268, 28), inner); cutb = box(1.2, 1.2, 2, (-.605, 0, 0), 0); horn = cut(o, i_, cutb); at = [on(-42, 105.75), on(61, 104.95), on(-44, 76.75)]
    m.add("horn vent, slant-cut stub", horn, "steel", at, "B"); e = np.array(path[-1])-path[-2]; M = aim(path[-1], np.array(path[-1])+e); m.add("horn vent rolled lip", move(torus(.276, .011, 32, 8), M), "steel", at, "B"); m.add("horn vent inside, dark", _m(_o(sweep(circle(.262, 24), path[:-5])) - _o(cutb)), "paint_black", at, "C")
    m.add("horn vent doubler, stitched", local(doubler(.50, .007)), "steel", [M @ T(0, -.16, -.05) for M in at], "B"); m.add("horn vent gusset", plate([(0, 0), (.26, 0), (.0, .20)], .008), "steel", [M @ T(.0, -.02, s*.24) @ Rot("x", 90 if s > 0 else -90) @ Rot("z", 0) for M in at for s in (-1, 1)], "D")
    # open round vent beside the raceway
    M = on(10.6, 106.0); m.add("flush round vent", join(local(doubler(.34, .006, .22)), xrev([(.205, -.01), (.245, -.01), (.245, .02), (.235, .026), (.205, .026)], 40), *[box(.006, .42, .022, (.002, 0, q), 0) for q in (-.12, -.06, 0, .06, .12)]), "steel", M, "B"); m.add("flush round vent, dark back", xcyl(.215, .008, -.004, 32), "paint_black", M, "C")
    # nose window plate, cameras, antennas
    M = on(-32, 113.0); m.add("square dark window plate", join(plate(rrect(.60, .60, .05), .02), ), "paint_black", M, "B"); m.add("window plate frame with screws", join(plate(rrect(.70, .70, .06), .012, -.002, [rrect(.58, .58, .04)]), *[screw(.010, .32*x, .32*y, .010) for x in (-1, -.5, 0, .5, 1) for y in (-1, 1)], *[screw(.010, .32*x, .32*y, .010) for y in (-.5, 0, .5) for x in (-1, 1)]), "steel", M, "B")
    cams = [on(-55, 104.9), on(34, 108.6), on(-70, 109.6), on(68, 91.0), on(-68, 81.5), on(-24, 118.4), on(30, 118.0), on(0, 74.9)]
    m.add("camera housing", join(hull([(x, y, z) for x, y, z in [(0, -.09, -.16), (0, .09, -.16), (0, -.09, .12), (0, .09, .12), (.09, -.06, -.10), (.09, .06, -.10), (.10, -.06, .02), (.10, .06, .02), (.03, -.07, .11), (.03, .07, .11)]]), box(.006, .26, .36, (.002, 0, -.02)), *[screw(.009, s*.11, q, .005) for s in (-1, 1) for q in (-.17, -.02, .13)]), "paint_white", cams, "C"); m.add("camera lens and hood", join(move(tube(.030, .040, .035, 20), T(.052, 0, -.10) @ Rot("y", 140) @ T(0, 0, .0)), move(cyl(.030, .02, 20), T(.052, 0, -.10) @ Rot("y", 140))), "glass", cams, "C")
    ant = [(12, 111.7), (30, 111.7), (-58, 112.1), (6, 116.6)]
    m.add("antenna panel", local(wrap(fine(plate(rrect(.42, .62, .04), .018), .12), 0, 90, R)), "paint_grey", [on(a, z) for a, z in ant], "D"); m.add("antenna panel frame with screws", join(local(wrap(fine(plate(rrect(.50, .70, .06), .010, -.004, [rrect(.415, .615, .03)]), .12), 0, 90, R)), *[screw(.008, s*.23, q, .004) for s in (-1, 1) for q in np.linspace(-.30, .30, 6)], *[screw(.008, q, s*.33, .006) for s in (-1, 1) for q in (-.12, 0, .12)]), "steel", [on(a, z) for a, z in ant], "D")
    # plates with numbers on them
    m.add("serial plate with four screws", join(box(.004, .22, .12, (.002, 0, 0), 0), *[screw(.006, s*.098, q*.048, .004) for s in (-1, 1) for q in (-1, 1)], *[box(.0014, .15-.03*(k % 2), .008, (.0046, -.01*(k % 2), .032-.021*k), 0) for k in range(4)]), "plate", [on(a, z) for a, z in ((-24, 73.2), (24, 73.2), (-46, 84.0), (40, 96.6), (-6, 105.7), (26, 105.9), (-40, 109.2), (6, 112.0), (0, 79.6), (-60, 95.8), (30, 90.6), (-22, 100.2))], "D")
    # lifting points
    at = [on(a, z) for a in L.S_LIFT for z in L.S_LIFT_Z]; m.add("lift point backing plate, stitched", local(doubler(.42, .012, .10)), "steel", at, "B"); m.add("lift point socket", xrev([(.055, -.01), (.16, -.01), (.16, .018), (.125, .026), (.105, .060), (.095, .066), (.055, .066), (.050, .058), (.050, .0)], 32), "cast", at, "C"); m.add("lift point blanking plug", join(xcyl(.052, .05, 0, 20), box(.012, .07, .014, (.055, 0, 0))), "machined", at, "D"); m.add("lift point bolts, ring of ten", join(*[screw(.014, .142*math.cos(rad(36*k)), .142*math.sin(rad(36*k)), .022) for k in range(10)]), "machined", at, "D"); m.add("lift point stiffener", plate([(.0, 0), (.20, 0), (.0, .045)], .01, -.005), "steel", [M @ Rot("x", 45+90*k) @ T(0, .15, 0) @ Rot("y", 0) @ np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]) @ np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0], [0, 0, 0, 1.]]) for M in at for k in range(4)], "D")

def catch(m):
    z = sum(L.S_CATCH["z"])/2; at = [on(a, z) for a in L.S_CATCH["at"]]
    m.add("catch point backing plate", local(wrap(fine(plate(rrect(1.15, 1.5, .18), .016, -.003), .15), 0, 90, R)), "steel", at, "C"); m.add("catch point stitch weld", local(wrap(join(*[dash(s*.53, q, 0, .06, .016, .004) for s in (-1, 1) for q in np.arange(-.62, .63, .09)], *[dash(q, s*.71, 90, .06, .016, .004) for s in (-1, 1) for q in np.arange(-.42, .43, .09)]), 0, 90, R)), "weld", [M @ T(.013) for M in at], "D")
    m.add("catch point pin", xrev([(0, .0), (.19, .0), (.19, .05), (.145, .09), (.13, .14), (.13, .40), (.175, .42), (.18, .44), (.18, .47), (.165, .485), (0, .485)], 40), "cast", at, "B"); m.add("catch point end cap bolts", join(*[screw(.016, .10*math.cos(rad(60*k)), .10*math.sin(rad(60*k)), .485) for k in range(6)]), "machined", at, "D")
    g = cut(plate([(.10, .0), (.52, .0), (.52, .03), (.18, .30), (.10, .30)], .022, -.011), move(cyl(.045, .1, 16, -.05, 0), T(0, .24, .10) @ Rot("y", 90))); g = (g[0][:, [2, 0, 1]], g[1])
    G = plate([(.0, .13), (.0, .56), (.03, .56), (.30, .16), (.30, .13)], .022, -.011); G = (np.stack([G[0][:, 1], G[0][:, 2], G[0][:, 0]], 1), G[1]); m.add("catch point gusset", G, "steel", [M @ Rot("x", 45*k) for M in at for k in range(8)], "C")
    m.add("catch point shear block", box(.10, .5, .12, (.05, 0, 0)), "forged", [M @ T(0, 0, s*.62) for M in at for s in (-1, 1)], "D")
def hinge_pads(m):
    lo, hi = np.array(L.S_FWD_FLAP["root"][1]), np.array(L.S_FWD_FLAP["root"][0]); u = (hi-lo)/np.linalg.norm(hi-lo); fz = [lo[1]+u[1]*b for b in (.75, 2.85, 4.95)]; az = [72.15+b for b in (.95, 4.15, 7.45, 10.7)]
    for nm, at, w, h, at_, bz in (("aft", [(a, z) for a in L.S_AFT_FLAP["at"] for z in az], 1.44, 1.52, (), ()), ("forward", [(a, z) for a in L.S_FWD_FLAP["at"] for z in fz], 1.10, 1.24, (112, 248), (114.75, 117.07, 118.75))):
        M = [on(a, z) for a, z in at]; W = lambda q: local(wrap(q, 0, 90, R))
        m.add(f"{nm} flap hinge pad, thin doubler", W(fine(plate(rrect(w, h, .2), .012, -.006), .14)), "steel", M, "C")
        m.add(f"{nm} flap hinge pad, stitch weld", W(join(*[dash(s*(w/2-.05), q, 0, .06, .014, .003) for s in (-1, 1) for q in np.arange(-h/2+.2, h/2-.19, .085)], *[dash(q, s*(h/2-.05), 90, .06, .014, .003) for s in (-1, 1) for q in np.arange(-w/2+.2, w/2-.19, .085)])), "weld", [q @ T(.005) for q in M], "C")
        if at_: m.add(f"{nm} flap hinge pad, backing beam", join(move(beam_i(.12, .07, .006, .008, 1.0), Rot("z", 90)), *[box(.106, .032, .006, (0, s*.019, z), 0) for s in (-1, 1) for z in (.1, .3, .5, .7, .9)]), "steel", [on(a, z, -WALL-.116) @ T(0, y, -.5) for a in at_ for z in bz for y in (-.30, 0, .30)], "D")
# ---------------------------------------------------------------- skirt, quick-disconnect plates, door frame
def lugs(m):
    at = [T(0, 0, ZB+RING*(k+1)) @ Rot("z", -39.14 if k % 2 == 0 else 35.52) for k in range(3, 20) if k != KD-1]; m.add("seam doubler where two welds meet, stitched", join(wrap(fine(plate(octo(.17), .005, -.003), .1), 0, 0, R), wrap(stitches(.14, 14, 90, .04, 0, .002), 0, 0, R)), "steel", at, "C")
    d = [(0, .19), (-.042, .05), (-.042, -.05), (0, -.19), (.042, -.05), (.042, .05)]; lug = join(hull([(x, y*k, z*k) for x, k in ((-.004, 1), (.018, 1), (.030, .72)) for y, z in d]), xcyl(.016, .012, .028, 12)); m.add("diamond-shaped lug", lug, "steel", [on(a, z) for z in (76.35, 79.05, 95.35, 104.45) for a in (-70, -29, 3, 26, 56)], "C")
    m.add("round stud with washer", join(xcyl(.10, .010, -.003, 24), xcyl(.045, .035, .006, 16), xcyl(.020, .055, .01, 6)), "machined", [on(a, 101.35) for a in (-46.5, -31)], "B")
def skirt(m):
    p = [(4.4925, 72.0), (4.508, 72.0), (4.512, 72.004), (4.512, 72.235), (4.506, 72.243), (4.4925, 72.243)]; m.add("skirt end ring", rev(p, 180, 0, 30), "machined", [Rot("z", 30*k) for k in range(12)], "B"); m.add("skirt end ring bolt", bolt(.018), "machined", [polar(a, 4.512, z) @ Rot("y", 90) for a in np.arange(1.5, 360, 3.) for z in (72.06, 72.19)], "C")
    A = [a for a in np.arange(-72, 73, 4.) if clear(a, 2.2) and abs(a+44) > 8]
    fr = join(plate(rrect(.15, .27, .035), .008, -.002, [rrect(.085, .20, .03)]), *[screw(.007, s*.058, q, .005) for s in (-1, 1) for q in (-.10, 0, .10)]); lv = join(plate(rrect(.09, .205, .03), .004, -.003), *[hull([(x, y, q+z) for y in (-.042, .042) for x, z in ((-.001, .016), (-.001, .012), (.011, -.004), (.011, -.007))]) for q in np.linspace(-.075, .065, 5)])
    m.add("skirt vent frame with screws", fr, "steel", [on(a, 77.42) for a in A], "B"); m.add("skirt vent louvres, dark", lv, "paint_black", [on(a, 77.42) for a in A], "B")
    A2 = [a for a in np.arange(-74, 75, 4.) if clear(a, 1.4) and abs(a+44) > 8]; m.add("skirt slot vent, dark", join(plate(rrect(.05, .16, .02), .006, -.003)), "paint_black", [on(a, 77.0) for a in A2], "B"); m.add("skirt slot vent rim", plate(rrect(.078, .19, .034), .006, -.002, [rrect(.048, .158, .018)]), "steel", [on(a, 77.0) for a in A2], "B")
    D = [(-58, 74.2), (30, 74.0), (60, 74.6), (-25, 75.6), (48, 76.0)]; at = [on(a, z) for a, z in D]; W = lambda q: local(wrap(q, 0, 90, R))
    m.add("access door frame, stitched", join(W(fine(plate(rrect(.74, .94, .12), .007, -.002, [rrect(.60, .80, .08)]), .12)), W(join(*[dash(s*.35, q, 0, .05) for s in (-1, 1) for q in np.arange(-.32, .33, .08)], *[dash(q, s*.45, 90, .05) for s in (-1, 1) for q in np.arange(-.24, .25, .08)]))), "steel", at, "C"); m.add("access door", W(join(fine(plate(rrect(.59, .79, .075), .008, .000), .12), fine(plate(rrect(.40, .60, .05), .006, .007), .12))), "skin", at, "C")
    m.add("access door screws", W(join(*[screw(.008, s*.27, q, .008) for s in (-1, 1) for q in np.linspace(-.33, .33, 8)], *[screw(.008, q, s*.37, .008) for s in (-1, 1) for q in np.linspace(-.20, .20, 5)])), "machined", at, "C"); m.add("access door latch and grip", join(plate(rrect(.12, .05, .02), .010, .012), pipe([(.018, -.04, 0), (.045, -.04, 0), (.045, .04, 0), (.018, .04, 0)], .006, .012, 8, 4)), "machined", [M @ T(0, y, z) for M in at for y, z in ((.14, .0), (-.14, .0))], "D")
def qd(m):
    at = [on(a, L.S_QD["z"]) for a in L.S_QD["at"]]; m.add("quick-disconnect doubler, stitched", local(join(wrap(fine(plate(rrect(1.26, 1.56, .2), .008, -.003), .14), 0, 90, R), wrap(join(*[dash(s*.59, q, 0, .06) for s in (-1, 1) for q in np.arange(-.55, .56, .10)], *[dash(q, s*.74, 90, .06) for s in (-1, 1) for q in np.arange(-.40, .41, .10)]), 0, 90, R))), "steel", at, "C")
    m.add("quick-disconnect plate", cut(plate(rrect(.60, 1.16, .07), .055, -.01), *[xcyl(r, .2, -.1, 28, y, z, 0) for y, z, r in ((0, .28, .165), (0, -.12, .12), (-.17, -.38, .062), (.17, -.38, .062), (0, -.45, .045))]), "machined", at, "C"); m.add("quick-disconnect plate edge bolts", join(*[screw(.014, s*.265, q, .044) for s in (-1, 1) for q in np.linspace(-.5, .5, 9)], *[screw(.014, q, s*.545, .044) for s in (-1, 1) for q in (-.16, -.05, .05, .16)]), "machined", at, "D")
    cp = lambda r: xrev([(0, .012), (r*.52, .012), (r*.58, .03), (r*.74, .03), (r*.80, .075), (r*.90, .085), (r*.99, .078), (r*.99, .0), (0, .0)], 36); m.add("quick-disconnect coupling, large", cp(.165), "steel", [M @ T(0, 0, .28) for M in at], "C"); m.add("quick-disconnect coupling, middle", cp(.12), "steel", [M @ T(0, 0, -.12) for M in at], "C"); m.add("quick-disconnect coupling, small", cp(.062), "steel", [M @ T(0, y, -.38) for M in at for y in (-.17, .17)], "D"); m.add("quick-disconnect electrical socket", join(cp(.045), *[xcyl(.004, .03, .01, 6, .014*math.cos(k), .014*math.sin(k)) for k in range(6)]), "brass", [M @ T(0, 0, -.45) for M in at], "D")
    m.add("coupling cover flap", join(xrev([(0, .0), (.17, .0), (.175, .008), (.15, .016), (0, .024)], 32), box(.02, .05, .10, (.008, 0, .19))), "steel", [M @ T(.05, 0, .60) @ Rot("y", -62) for M in at], "D"); m.add("guide pin", xrev([(0, .0), (.032, .0), (.032, .03), (.022, .04), (.022, .12), (.008, .155), (0, .157)], 20), "machined", [M @ T(.045, s*.22, q) for M in at for s, q in ((-1, .50), (1, .50), (-1, -.52), (1, -.52))], "D")
    m.add("quick-disconnect rain hood", hull([(x, y, z) for y in (-.36, .36) for x, z in ((0, .0), (0, .08), (.17, .0), (.17, -.015))]), "steel", [M @ T(0, 0, .67) for M in at], "D")
def door_frame(m):
    n = 12; outer = wrap(fine(plate(slot(DOOR_HALF, DOOR_H, .11), .007, -.002, [slot(DOOR_HALF, DOOR_H, .001)]), .16), 0, DOOR_Z); m.add("payload door doubler, stitched edge", outer, "steel", grade="C")
    jamb = plate(slot(DOOR_HALF, DOOR_H, .008), .12, -.128, [slot(DOOR_HALF, DOOR_H, .0)]); m.add("payload door jamb", wrap(fine(jamb, .16), 0, DOOR_Z), "steel", grade="D"); m.add("payload door inside frame", wrap(fine(plate(slot(DOOR_HALF, DOOR_H, .09), .012, -.02, [slot(DOOR_HALF, DOOR_H, .006)]), .16), 0, DOOR_Z), "steel", grade="D")
    o = np.array(slot(DOOR_HALF, DOOR_H, .055, 14)); o = np.vstack([o, o[:1]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]; k = np.arange(0, s[-1], .10); y, z = np.interp(k, s, o[:, 0]), np.interp(k, s, o[:, 1]); m.add("payload door edge screw", screw(.010), "machined", [on(math.degrees(b/R), DOOR_Z+c, .004) for b, c in zip(y, z)], "D")
    lug = join(box(.05, .07, .05, (-.10, 0, 0)), screw(.012, 0, 0, -.074)); m.add("payload door jamb bracket", box(.10, .012, .12, (-.066, 0, 0)), "steel", [on(a, DOOR_Z+s*(DOOR_H/2+.068)) for a in np.arange(-DOOR_HALF+7, DOOR_HALF-6, 5.) for s in (-1, 1)], "D")
# ---------------------------------------------------------------- what is fixed to the inside of the steel in the bay, the nose and the skirt
def arc_line(r, z, a0, a1, rad_, sag, n=9, k=7, ph=0.):   # one length of cable between ties, hanging a little
    a = np.linspace(a0, a1, n); u = (a-a0)/(a1-a0); q = np.radians(a); return sweep(circle(rad_, k), np.stack([r*np.cos(q), r*np.sin(q), z-sag*np.sin(2*np.pi*u)**2+.004*np.sin(6.28*u+ph)*0], 1))
def inside(m):
    g = np.random.default_rng(12); ri = R-WALL
    rows = [(z, L.nose_r(z)-WALL-.002-(.13-.012*t), 1) for t, z in ((1, 112.95), (2, 115.35))]
    for i, (z, r, _) in enumerate(rows):          # harness on the inner flange of each frame
        m.add("cable harness along a ring frame", join(*[arc_line(r-.004-c*.6+dr, z+.046+dz, 0, 15, c, .010+.012*j, 9, 7) for j, (c, dr, dz) in enumerate(((.013, .030, .0), (.010, .056, .0), (.009, .012, .020), (.007, .040, .022)))]), "cable", [Rot("z", 15*k) for k in range(24)], "D")
        m.add("harness clip and tie", join(box(.075, .016, .004, (.034, 0, .0245), 0), box(.004, .016, .05, (-.004, 0, .048), 0), box(.075, .012, .004, (.034, 0, .075), 0), box(.004, .016, .052, (.072, 0, .05), 0), screw(.007, 0, .030, -.006)), "galv", [T(0, 0, z) @ polar(7.5*k, r) for k in range(48)], "D")
    # upright cable ladders, a length between each pair of frames
    lad = lambda l, w=.24: join(*[move(channel(.045, .018, .003, l), T(0, s_*w/2, 0) @ Rot("z", 90 if s_ > 0 else -90)) for s_ in (-1, 1)], *[box(.012, w, .022, (0, 0, z), 0) for z in np.arange(.10, l-.04, .20)]); run = lambda l: join(*[cyl(c, l, 8, 0, 0) if False else sweep(circle(c, 7), [(.012+c, y+.006*math.sin(3*z+y*40), z) for z in np.linspace(0, l, 7)]) for y, c in ((-.085, .016), (-.05, .013), (-.022, .010), (.01, .018), (.05, .013), (.085, .014))]); tie = join(*[box(.036, .004, .010, (.018, q, 0), 0) for q in (-.105, .105)], box(.004, .214, .010, (.038, 0, 0), 0))
    lads = [(z0+.05, z1-.05, None) for z0, z1, _, _ in TIERS[1:4]]; A = (60, 100, 140, 220, 260, 300)
    for z0, z1, r in lads:
        l = z1-z0; M = [polar(a, r, z0) @ Rot("z", 180) if r else (on(a, z0, -WALL-.17) @ Rot("z", 180)) for a in A]
        if r is None:
            M = []
            for a in A: p0, p1 = on(a, z0, -WALL-.19)[:3, 3], on(a, z1, -WALL-.17)[:3, 3]; u = (p1-p0)/np.linalg.norm(p1-p0); y = np.array([-math.sin(rad(a)), math.cos(rad(a)), 0]); x = np.cross(y, u); E = np.eye(4); E[:3, 0], E[:3, 1], E[:3, 2], E[:3, 3] = -x, -y, u, p0; M.append(E); l = float(np.linalg.norm(p1-p0))
        m.add("cable ladder", lad(l), "galv", M, "D"); m.add("cable bundle on the ladder", run(l), "cable", M, "D"); m.add("cable bundle tie", tie, "plastic", [q @ T(.0, 0, z) for q in M for z in np.arange(.2, l-.1, .4)], "D")
        m.add("cable ladder foot", box(.16, .05, .006, (-.085, 0, 0), 0), "galv", [q @ T(0, y, z) for q in M for y in (-.10, .10) for z in (.04, l-.04)], "D")
    # boxes, their plugs and leads
    bx = join(box(.13, .34, .24, (-.075, 0, 0), .012), box(.012, .36, .26, (-.143, 0, 0), .004), box(.01, .42, .05, (-.006, 0, .07)), box(.01, .42, .05, (-.006, 0, -.07)), *[box(.09, .004, .19, (-.07, s_*(.172+.0), 0), 0) for s_ in (-1, 1)]); sc = join(*[move(screw(.007, y, z, 0), T(-.149, 0, 0) @ Rot("z", 180)) for y in (-.16, -.055, .055, .16) for z in (-.115, .115)]); plug = join(cyl(.021, .035, 14), cyl(.025, .016, 10, .03), cyl(.015, .05, 12, .04)); at = [on(a, z, -WALL-.060) for z, b in ((114.05, 7), (117.18, 33)) for a in (b, b+40, b+80, b+120, b+200, b+240, b+280, b+320)]
    m.add("equipment box with cooling ribs", bx, "paint_grey", at, "D"); m.add("equipment box screws", sc, "machined", at, "D"); m.add("round plug on a box", plug, "brass", [M @ T(-.075, y, -.118) @ Rot("x", 180) for M in at for y in (-.11, -.04, .04, .11)], "D")
    m.add("lead from a plug", join(*[sweep(circle(.0085, 7), smooth([(-.075, y, -.19), (-.075, y, -.27), (-.03, y*.5+.02, -.36), (-.02, .02, -.50)], .08, 5)) for y in (-.11, -.04, .04, .11)]), "cable", at, "D"); m.add("box data plate", box(.002, .09, .045, (-.150, .08, .03), 0), "plate", at, "D")
    at = [polar(a, L.nose_r(112.95)-WALL-.075, 112.922) @ Rot("y", 180) for a in range(33, 360, 40)]; m.add("bay lamp body with fins", join(cyl(.055, .02, 20, .0), cyl(.07, .035, 20, .02), *[cyl(.076, .003, 20, .024+.009*k, 0) for k in range(4)]), "paint_black", at, "D"); m.add("bay lamp glass", cyl(.056, .008, 20, .054), "lamp", at, "D")
def build(m):
    FS[:] = [field(v) for v in range(4)]; inside(m); skin(m); nose_skin(m); welds(m); stringers(m); raceway(m); fittings(m); catch(m); hinge_pads(m); lugs(m); skirt(m); qd(m); door_frame(m)
