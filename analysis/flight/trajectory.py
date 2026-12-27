"""Liftoff to splashdown, planar point mass about a round, turning Earth. ILLUSTRATION fitted to public times.
State: r, theta (inertial), vr, vt (inertial), m. The air turns with the Earth at omega*cos(inclination) in the plane.
Speeds written out are relative to the ground, which is what the webcast overlay is taken to show."""
import json, math, os, sys
import numpy as np
from scipy.optimize import least_squares, brentq
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "thermal")]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from common import *
from vehicle import P, V, set_mass
import telemetry; from telemetry import PAD_KM
HERE = os.path.dirname(os.path.abspath(__file__)); FIT12 = os.path.join(HERE, "fit12.json")
W = OMEGA*math.cos(math.radians(P["inclination_deg"]))
MD_SL = P["thrust_raptor_sl_tf"]*1e3/P["isp_sl_sea_s"]       # kg/s one engine
MD_VAC = P["thrust_rvac_tf"]*1e3/P["isp_rvac_s"]
F_SL_VAC = MD_SL*P["isp_sl_vac_s"]*G0
AE = (F_SL_VAC-P["thrust_raptor_sl_tf"]*TF)/101325.0         # effective exit area giving the two published impulses
SCALE33 = P["thrust_booster_sl_tf"]/(33*P["thrust_raptor_sl_tf"])

def cd_mach(M):
    return 1.0+1.0*math.exp(-((M-1.15)/0.35)**2)+(0.25 if M > 1.15 else 0.25*max(0, (M-.7)/.45))

def rel(s):
    r, th, vr, vt, m = s
    u = vt-W*r
    return math.hypot(vr, u), math.atan2(vr, u)

def deriv(s, thrust_fn, md, dirn, cda, lift_ratio, t):
    r, th, vr, vt, m = s
    z = r-RE
    rho, p, T, a = atmosphere(z)
    u = vt-W*r; v = math.hypot(vr, u)
    q = .5*rho*v*v
    D = q*cda*(cd_mach(v/a) if cda < 40 else 1.0)
    F = thrust_fn(p)
    ex, ey = (u/v, vr/v) if v > 1 else (0., 1.)
    if dirn is None: px, py = ex, ey
    elif isinstance(dirn, tuple): c, n = math.cos(dirn[0]), math.sin(dirn[0]); px, py = ex*c+ey*n, ey*c-ex*n     # leaning this far below the path
    else: px, py = math.cos(dirn), math.sin(dirn)
    L = D*lift_ratio
    ax = (F*px-D*ex-L*ey)/m; ay = (F*py-D*ey+L*ex)/m
    return (vr, vt/r, ay-MU/r**2+vt*vt/r, ax-vr*vt/r, -md), q, math.hypot(ax, ay)/G0

def step(s, dt, *a):
    k1, q, g = deriv(s, *a); f = lambda k, h: tuple(x+h*y for x, y in zip(s, k))
    k2 = deriv(f(k1, dt/2), *a)[0]; k3 = deriv(f(k2, dt/2), *a)[0]; k4 = deriv(f(k3, dt), *a)[0]
    return tuple(x+dt/6*(b+2*c+2*d+e) for x, b, c, d, e in zip(s, k1, k2, k3, k4)), q, g

def masses():
    global M0, MSHIP
    M0 = 1e3*(P["dry_booster_t"]+P["prop_booster_t"]+P["dry_ship_t"]+P["prop_ship_t"]+P["payload_t"])
    MSHIP = 1e3*(P["dry_ship_t"]+P["prop_ship_t"]+P["payload_t"])
masses()

def booster_throttle(t, thr):
    """steady level thr with a dip through max-Q (shape assumed)."""
    return thr-P['bucket_depth']*.5*(math.tanh((t-P['bucket_on'])/2.5)-math.tanh((t-P['bucket_off'])/2.5))

def ascent1(kick, thr, dt=.25, log=None, t0=0., stop=None):
    """t0: when the stack starts to move. The clock reads zero about three seconds earlier."""
    s = (RE, W*t0, 0., W*RE, M0); t = t0; end = stop or P["t_hotstage"]      # held on the pad it turns with the ground
    if log is not None: log.append((0., (RE, 0., 0., W*RE, M0), 0., 1., 33, 0))
    while t < end-1e-9:
        h = min([dt, end-t]+[e-t for e in (P["t_booster_engine_out"], P["t_meco"], P["t_ship_ignite"], t0+8, t0+28) if e > t+1e-9]); n = 33 if t < P["t_booster_engine_out"] else 32
        if t >= P["t_meco"]: n = 3
        th = booster_throttle(t, thr) if n > 3 else .6
        v, gam = rel(s)
        d = None if t > t0+28 else math.pi/2 if t < t0+8 else (kick*math.sin(math.pi*(t+h/2-t0-8)/20)**2,)      # lean over early, then let gravity turn it
        ns = 6 if t >= P["t_ship_ignite"] else 0
        cap = P["g_cap"]*G0*s[4]/(n*SCALE33*F_SL_VAC); th = min(th, cap)
        fn = lambda p: n*th*SCALE33*(F_SL_VAC-AE*p)+(3*(F_SL_VAC-AE*p)+3*P["thrust_rvac_tf"]*TF if ns else 0)
        md = n*th*MD_SL*SCALE33+(3*(MD_SL+MD_VAC) if ns else 0)
        s2, q, g = step(s, h, fn, md, d, P["cda_ascent_m2"], 0., t)
        if log is not None: log.append((t, s, q, g, n, ns))
        s = s2; t += h
    if log is not None: log.append((end, s, q, g, n, ns))
    return s

SHIP_PRE = lambda: 3*(MD_SL+MD_VAC)*(P["t_separate"]-P["t_ship_ignite"])   # ship propellant burnt before separation

def ascent2(s1, a, b, tseco, eng_out, dt=.5, log=None, thr=1.0):
    """linear-tangent steering tan(pitch)=a-b*tau, held in the local horizon frame."""
    s = s1[:4]+(MSHIP-SHIP_PRE(),); t = P["t_separate"]; te = P["t_ship_engine_out"]
    n1 = int(math.ceil((te-t)/dt)); n2 = int(math.ceil((tseco-te)/dt))
    for i in range(n1+n2):
        nv = 2 if (eng_out and i >= n1) else 3
        dt = (te-P["t_separate"])/n1 if i < n1 else (tseco-te)/n2
        F0_ = 3*F_SL_VAC+nv*P["thrust_rvac_tf"]*TF; th = min(thr, P["g_cap_ship"]*G0*s[4]/F0_)
        fn = lambda p: th*(3*(F_SL_VAC-AE*p)+nv*P["thrust_rvac_tf"]*TF)
        md = th*(3*MD_SL+nv*MD_VAC)
        d = math.atan(a-b*(t-P["t_hotstage"])/347.)
        s2, q, g = step(s, dt, fn, md, d, P["cda_ascent_m2"], 0., t)
        if log is not None: log.append((t, s, q, g, 0, 3+nv))
        s = s2; t += dt
    return s

def orbit(s):
    r, th, vr, vt, m = s
    e = .5*(vr*vr+vt*vt)-MU/r; h = r*vt; a = -MU/2/e
    ec = math.sqrt(max(0, 1-h*h/MU/a)); return a, ec, a*(1+ec)-RE, a*(1-ec)-RE

def time_to_alt(s, z):
    """seconds from state to descending through altitude z (Kepler)."""
    a, e, ap, pe = orbit(s); n = math.sqrt(MU/a**3)
    E = lambda r: math.acos(max(-1, min(1, (1-r/a)/e)))
    E1 = E(s[0]); E1 = E1 if s[2] >= 0 else 2*math.pi-E1
    E2 = 2*math.pi-E(RE+z)
    return ((E2-e*math.sin(E2))-(E1-e*math.sin(E1)))/n

def interp1(L, q, end=None):
    """speed m/s, height km, mass t, climb angle deg at time q from a flight log"""
    t = [l[0] for l in L]; i = max(0, min(len(t)-2, int(np.searchsorted(t, q))-1)); f = (q-t[i])/(t[i+1]-t[i]) if t[i+1] > t[i] else 0.; g = lambda l: (rel(l[1])[0], (l[1][0]-RE)/1e3, l[1][4]/1e3, math.degrees(rel(l[1])[1])); return [x+(y-x)*f for x, y in zip(g(L[i]), g(L[i+1]))]
RING_TOP = 1.0175                              # where the booster ring's straight fall, 18 to 43 s, points back to at lift-off
N1 = ("moves_at_s", "throttle", "dip", "lean_rad", "g_cap", "height_lag_s", "height_offset_km", "booster_cda_m2")
def use1(x): P["bucket_depth"], P["g_cap"] = x[2], x[4]
def stage1(x, dt=.5, log=None):
    use1(x); s = ascent1(x[3], x[1], dt=dt, log=log, t0=x[0]); P["booster_reserve_t"] = (s[4]-MSHIP+SHIP_PRE())/1e3-P["dry_booster_t"]; return s
def fit_stage1(max_nfev=30):
    """to the clear readings of the climb. The gap 43 to 158 s holds none, so four partly hidden ones pin what nothing else can: speed at 63 s (depth of the throttle dip),
    speed at 153 s (how hard it pushed late), and the booster's height and speed at 370 s (climb angle, drag of the fall). The booster ring at 153 s is left as a check."""
    F = [r for r in telemetry.rows() if r[0] < 150 and r[4] == "fit"]; pick = lambda t, v: next(r for r in telemetry.rows() if r[0] == t and r[1] == v and r[2] and r[4] == "check"); a, c, bo = pick(63.5, "booster"), pick(153.5, "ship"), pick(370.5, "booster")
    def f(z):
        x = z*XS; L = []; s = stage1(x, log=L); o = []
        for t, v, sp, h, u in F: o += [(interp1(L, t)[0]-sp)/1.8]+([(interp1(L, t-x[5])[1]+x[6]-h)/.07] if h is not None else [])
        i = interp1(L, 153.5); e = booster_after(s, x[7], stop=370.5)[2]
        return o+[(interp1(L, 63.5)[0]-a[2])/3, (i[0]-c[2])/3, ((e[0]-RE)/1e3-bo[3]-.05)/.2, (rel(e)[0]-bo[2])/5]
    XS = np.array([1, .05, .1, .02, .3, .5, .05, 30.]); r = least_squares(f, np.array([3, .96, .22, .029, 2.1, 2.5, 0., 160])/XS, bounds=(np.array([0, .5, 0, 0, 1.5, -1, -.1, 30])/XS, np.array([6, 1.1, .6, .2, 4, 5, .1, 400])/XS), max_nfev=max_nfev, diff_step=1e-3); fit_stage1.res = r
    C = np.linalg.pinv(r.jac.T@r.jac); return r.x*XS, np.sqrt(np.diag(C))*XS, 2*r.cost

def ship_at_588(se, ts):
    t = ts
    while t < 588.5-1e-9: h = min(2., 588.5-t); se = step(se, h, lambda p: 0., 0., None, P["cda_ascent_m2"], 0., t)[0]; t += h
    return se
def fit_stage2(s1, pin=370.5, free="throttle"):
    """steering (two numbers), cutoff time, and how hard the engines ran, from the speed at 370 s, the speed and height at 588 s, and Flight 6's peak height.
    All three Flight 12 readings are partly hidden: there is no clear one between 158 s and the landing. Those at 167 and 390 s are left as checks."""
    w = [r for r in telemetry.rows() if r[1] == "ship" and r[4] == "check" and r[2]]; v1 = next(r for r in w if r[0] == pin)[2]; c = next(r for r in w if r[0] == 588.5)
    def f(y):
        L = []; ts = y[2]*100; se = ascent2(s1, y[0], y[1], ts, True, 1., log=L, thr=y[3]); L.append((ts, se)); q = ship_at_588(se, ts); return [(interp1(L, pin)[0]-v1)/5, (rel(q)[0]-c[2])/5, (q[0]-RE)/1e3-c[3]-PAD_KM, (math.copysign((orbit(q)[2]-q[0]+RE)/1e3, q[2])-(P["apogee_km"]-c[3]-PAD_KM))/5]      # still climbing at 588 s, towards the peak
    best = None
    for a0, b0 in ((1.0, 1.1), (.8, .9), (1.2, 1.4), (.6, .6)):
        r = least_squares(f, [a0, b0, 5.6, .95], x_scale=[.1, .1, .05, .05], bounds=([-1, -1, 4.6, .6], [4, 4, 5.88, 1.2]), max_nfev=30)
        if best is None or r.cost < best.cost: best = r
        if best.cost < 1e-3: break
    return best.x, best.cost
def solve2(s1, eng_out, tseco, v):
    """the plan: six engines, cutoff at the planned time; same height and peak height"""
    def f(x): s = ascent2(s1, x[0], x[1], tseco, eng_out, 1.0, thr=x[2]); return [((s[0]-RE)/1e3-150)/10, (orbit(s)[2]/1e3-P["apogee_km"])/5, (rel(s)[0]-v)/20]
    return least_squares(f, [.8, .9, .97], x_scale=[.1, .1, .05], max_nfev=40)

VK = [0, 1000, 2500, 4000, 5500, 6500, 7000, 7500]     # knots for the fitted vertical lift-to-drag schedule

def coast_entry(s, t, ld, cda, cda_sub, log=None, tstop=1e9, zstop=0., dt0=.5):
    """coast, then entry with vertical lift-to-drag as a function of speed (attitude and bank lumped together)."""
    ev = {}
    while t < tstop-1e-9 and s[0]-RE > zstop and t < 6000:
        z = s[0]-RE; dt = 2. if z > 130e3 else dt0
        dt = min(dt, tstop-t)
        v, g = rel(s); M = v/atmosphere(z)[3]
        if z < 90e3:
            if M < 1 and "transonic" not in ev: ev["transonic"] = t
            if M < .8 and "subsonic" not in ev: ev["subsonic"] = t
        w = min(1, max(0, (M-.8)/1.2)); c = max(41., cda_sub+(cda-cda_sub)*w)
        s2, q, gg = step(s, dt, lambda p: 0., 0., None, c, float(np.interp(v, VK, ld))*w, t)
        if log is not None: log.append((t, s, q, gg, 0, 0))
        s = s2; t += dt
    return s, t, ev

def flight6():
    f = os.path.join(ROOT, "validation/data/flight6_telemetry_5s.csv")
    return np.array([[float(y) if y else np.nan for y in l.strip().split(",")] for l in open(f) if l[0].isdigit()])

def fit_entry6():
    """fit L/D schedule and drag areas to Flight 6 altitude and speed, T+2560 to T+3860 s."""
    D = flight6(); m = (D[:, 0] >= 2560) & (D[:, 0] <= 3860); tt, zz, vv = D[m, 0], D[m, 3], D[m, 4]/3.6
    ms = P["entry_fit_mass_t"]*1e3
    def sim(x):
        r = RE+x[10]*1e3
        s0 = (r, 0., -x[11], math.sqrt(vv[0]**2-x[11]**2)+W*r, ms); L = []
        coast_entry(s0, 2560., x[:8], x[8]*100, x[9]*100, log=L, tstop=3862, dt0=1.)
        return np.array([(l[0], (l[1][0]-RE)/1e3, rel(l[1])[0], l[2], l[3]) for l in L])
    def res(x):
        A = sim(x)
        return np.r_[(np.interp(tt, A[:, 0], A[:, 1])-zz)/1.5, (np.interp(tt, A[:, 0], A[:, 2])-vv)/60, .3*np.diff(x[:8]), (x[8]-6)/2]
    x0 = [.1, .2, .3, .3, .3, .3, .3, .3, 6, 3.5, 107.5, 100]
    r = least_squares(res, x0, bounds=([0]*8+[3, 2, 106, 60], [1.]*8+[10, 8, 109, 140]), x_scale=[.1]*8+[1, 1, 1, 20], max_nfev=40)
    A = sim(r.x)
    rms = lambda i, y: float(np.sqrt(np.mean((np.interp(tt, A[:, 0], A[:, i])-y)**2)))
    return r.x, A, rms(1, zz), rms(2, vv)

def booster_after(s1, cda, dt=.5, stop=900.):
    """Partial boostback then ballistic fall. Engine count and burn length are assumed; the drag area is fitted to the speed read at 370 s. Returns log-ready end state."""
    s = s1[:4]+((P["dry_booster_t"]+P["booster_reserve_t"])*1e3,); t = P["t_hotstage"]; L = []
    while (s[0] > RE or stop < 800) and t < stop-1e-9:            # while fitting it may pass below the sea, so the miss still has a slope
        h = min([dt, stop-t]+[e-t for e in (P["t_bb_on"], P["t_bb_on"]+P["bb_burn_s"]) if e > t+1e-9]); n = P["bb_engines"] if P["t_bb_on"] <= t < P["t_bb_on"]+P["bb_burn_s"]-1e-9 else 0
        if n == 0 and t > 250 and s[0]-RE < P["land_alt_m"] and stop > 800: n = 1
        v, g = rel(s); d = None if n == 0 else math.pi if t < 250 else math.atan2(-s[2], -(s[3]-W*s[0])); fn = lambda p: n*(F_SL_VAC-AE*p)
        s2, q, gg = step(s, h, fn, n*MD_SL, d, cda, 0., t); L.append((t, s, q, gg, n, 0)); s = s2; t += h
    return cda, L, s, t

def dr(s, t): return R0*(s[1]-W*t)
R0 = RE
K_SG = 1.7415e-4            # Sutton-Graves constant for air, SI (NASA TR R-376)
R_BODY = 4.5

def heat(z, v):
    """Convective flux on the windward centreline: sphere of 4.5 m radius, times 1/sqrt(2) for a cylinder in crossflow."""
    return K_SG*math.sqrt(max(atmosphere(z)[0], 0)/R_BODY)*v**3/math.sqrt(2)

LAND = ((0., 98.6), (4., 98.6), (11.5, 18.5), (17., 4.7))   # seconds after the engines relight, m/s: straight lines through the clear readings
def ship_flight(s1, y, x6, fall=None):
    ts = y[2]*100; L = []; s2 = ascent2(s1, y[0], y[1], ts, True, 1.0, log=L, thr=y[3]); used = (MSHIP-SHIP_PRE()-s2[4])/1e3; m_e = (P["dry_ship_t"]+P["ship_entry_prop_t"])*1e3
    s2c = s2[:4]+(m_e,); tb = P["t_flip"]        # leftover propellant beyond the landing reserve is taken as vented in coast (assumed), payload as deployed
    T = np.arange(0, 17.01, 1.); vl = np.interp(T, *zip(*LAND)); drop = np.r_[0, np.cumsum((vl[1:]+vl[:-1])/2)]; zl = drop[-1]-drop
    def land(scale, k, log=None): s, t, ev = coast_entry(s2c[:4]+(m_e*k,), ts, x6[:8]*scale, x6[8]*100, x6[9]*100, log=log, tstop=tb); return s, ev
    def at(k):                                  # lift scaled so that the ship is at relight height at the relight time
        g = lambda sc: land(sc, k)[0][0]-RE-zl[0]; xs = np.linspace(.6, 2.4, 13); y0 = g(xs[0])
        for a, b in zip(xs, xs[1:]):
            y1 = g(b)
            if y0*y1 < 0: return brentq(g, a, b, xtol=1e-4)
            y0 = y1
    if fall: sc, k = fall; L2 = []; s3, ev = land(sc, k, L2)
    k, f0, k0, f1 = k if fall else 1.5, None, None, None      # weight over drag area against Flight 6, so that the fall is as fast as read
    for _ in range(0 if fall else 6):
        sc = at(k); L2 = []; s3, ev = land(sc, k, L2); f1 = rel(s3)[0]/LAND[0][1]-1
        if abs(f1) < .002: break
        k, k0, f0 = (k/(1+f1)**2 if k0 is None else k-f1*(k-k0)/(f1-f0)), k, f1
    v3, g3 = rel(s3); x3 = dr(s3, tb); m = m_e; L3 = []
    for i, w in enumerate(T):                   # the landing as read, not a guidance claim
        a = (vl[i]-vl[min(i+1, len(T)-1)]); L3.append((tb+w, zl[i], vl[i], x3+v3*math.cos(g3)*(w-w*w/34), a/G0+1, m)); m -= m*(a+G0)/(P["isp_sl_sea_s"]*G0)
    return dict(L=L, L2=L2, L3=L3, tseco=ts, s2=s2, used=used, scale=sc, ev=ev, k_fall=float(k), thr=float(y[3]), m_e=m_e, v_flip=v3)

def fit12(case, spread=False, x=None, old=None):
    """the two fits, and how far the cutoff time moves when what we assumed is changed"""
    set_mass(case); masses(); x, sd, chi = fit_stage1() if x is None else (x, np.array(list(old["stage1_sd"].values())), old["chi2"]); s1 = stage1(x); y, c = fit_stage2(s1); o = dict(stage1=dict(zip(N1, map(float, x))), stage1_sd=dict(zip(N1, map(float, sd))), chi2=float(chi), stage2=[float(v) for v in y], stage2_cost=float(c), booster_left_t=P["booster_reserve_t"]); print(case, json.dumps(o))
    if spread:
        V_ = {"as fitted": float(y[2]*100)}; ap, gc = P["apogee_km"], P["g_cap_ship"]
        def var(n, st=s1, **k): z = fit_stage2(st, **k); V_.update({n: round(float(z[0][2]*100), 1)} if z[1] < 1 else {}); print(n, z[0].round(4), round(z[1], 3), flush=True)
        var("speed at 390 s used, not 370 s", pin=390.5)
        for q in (160, 220): P["apogee_km"] = q; var(f"peak height {q} km")
        P["apogee_km"] = ap
        for q in (2.5, 4.5): P["g_cap_ship"] = q; var(f"ship's acceleration held under {q} g")
        P["g_cap_ship"] = gc; teo = P["t_ship_engine_out"]; P["t_ship_engine_out"] = P["t_ship_engine_out_other"]; var("engine lost 36 s after lighting, as Wikipedia says"); P["t_ship_engine_out"] = teo; v = math.hypot(s1[2], s1[3]-W*s1[0]); an = math.radians(P["gamma_sep_deg"]); var("climb angle at parting 33 degrees, as Flight 6", st=(s1[0], s1[1], v*math.sin(an), v*math.cos(an)+W*s1[0], s1[4])); o["seco_if"] = V_
    return o

def fly(case, x6):
    set_mass(case); masses(); f = json.load(open(FIT12))[case]; x = np.array(list(f["stage1"].values())); L1 = []; s1 = stage1(x, log=L1); fl = ship_flight(s1, f["stage2"], x6, f.get("fall"))
    if "fall" not in f: a = json.load(open(FIT12)); a[case]["fall"] = [fl["scale"], fl["k_fall"]]; json.dump(a, open(FIT12, "w"), indent=1)      # kept, so a rerun need not search again
    return x, L1, s1, fl

def misses(Ls, own=None):
    """every reading beside ours: km/h and km"""
    o = []
    for t, v, sp, z, u in telemetry.rows():
        L = Ls["booster" if v == "booster" and t > 154.5 else "ship"]
        if t > P["t_flip"]+17 or not L: continue
        lag, off = (Ls["lag"], Ls["off"]) if t < 154.5 else (0., 0.); a = interp1(L, t); b = interp1(L, t-lag); o.append(dict(t_s=t, vehicle=v, use=u, speed_kmh=None if sp is None else round(sp*3.6), ours_kmh=round(a[0]*3.6), height_km=z, ours_km=round(b[1]+off, 2)))
    return o

def main():
    import tile1d
    c = os.path.join(HERE, "fit6.npz")
    if os.path.exists(c) and "--refit" not in sys.argv: Z = np.load(c); x6, A6, rz, rv = Z["x"], Z["A"], float(Z["rz"]), float(Z["rv"])
    else: x6, A6, rz, rv = fit_entry6(); np.savez(c, x=x6, A=A6, rz=rz, rv=rv)
    if "--refit2" in sys.argv:                   # the ship's part only, from the climb already fitted
        o = json.load(open(FIT12)); [o.__setitem__(k, fit12(k, k == "published", np.array(list(o[k]["stage1"].values())), o[k])) for k in o]; json.dump(o, open(FIT12, "w"), indent=1)
    if "--refit" in sys.argv or not os.path.exists(FIT12): json.dump({k: fit12(k, k == "published") for k in ("own", "published")}, open(FIT12, "w"), indent=1)
    FT = json.load(open(FIT12)); own = None
    if "--quick" not in sys.argv: own = fly("own", x6); own_m0 = M0/1e3; own_up = MSHIP/1e3
    x12, L1, s1, fl = fly("published", x6); F1 = FT["published"]; thr = x12[1]
    r = solve2(s1, False, P["t_seco_plan"], rel(fl["s2"])[0]); s_nom = ascent2(s1, r.x[0], r.x[1], P["t_seco_plan"], False, 1.0, thr=r.x[2])
    cda_b, LB, sb, tb = booster_after(s1, x12[7]); LB.append((tb, sb, LB[-1][2], LB[-1][3], LB[-1][4], 0))
    LL = L1+fl["L"]+fl["L2"]
    R = np.array([(l[0], (l[1][0]-RE)/1e3, rel(l[1])[0], dr(l[1], l[0])/1e3, l[3], l[2]/1e3, l[1][4]/1e3, l[4], l[5]) for l in LL], float)
    te = np.concatenate([np.arange(0, 601), np.arange(610, 2600, 10), np.arange(2600, P["t_flip"], 2)]).astype(float)
    I = lambda j: np.interp(te, R[:, 0], R[:, j]); near = lambda j: R[np.clip(np.searchsorted(R[:, 0], te+1e-6)-1, 0, None), j]
    L3 = np.array(fl["L3"]); t = np.r_[te, L3[:, 0]]; cat = lambda a, b: np.r_[a, b]
    alt = cat(I(1), L3[:, 1]/1e3); sp = cat(I(2), L3[:, 2]); do = cat(I(3), L3[:, 3]/1e3); g = cat(I(4), L3[:, 4])
    q = cat(I(5), [atmosphere(z)[0]*v*v/2e3 for z, v in L3[:, 1:3]]); m = near(6); sep = P["t_separate"]; ign = P["t_ship_ignite"]
    held = t <= x12[0]; assert np.abs(do[held]).max() < 1e-6 and sp[held].max() < 1e-6 and np.abs(alt[held]).max() < 1e-6, "it must not leave the pad before it moves"
    dryb = P["dry_booster_t"]; up = MSHIP/1e3; mdS = 3*(MD_SL+MD_VAC)/1e3; ds = P["dry_ship_t"]; ts = fl["tseco"]
    shipm = np.where(te < sep, up-mdS*np.clip(te-ign, 0, None), m); end = fl["s2"][4]/1e3-ds-P["payload_t"]; ent = P["ship_entry_prop_t"]
    pb = [max(0., a-b-dryb) if x < sep else None for x, a, b in zip(te, m, shipm)]+[None]*len(L3)
    ps = [a-ds-P["payload_t"] if x < ts else end-(end-ent)*min(1, (x-ts)/600) for x, a in zip(te, shipm)]+[float(a/1e3-ds) for a in L3[:, 5]]
    over370 = float(np.interp(370.5, t, ps))-.46*P["prop_ship_t"]; over390 = 12044-float(np.interp(390.5, t, sp))*3.6; early = [v-float(np.interp(x, t, sp))*3.6 for x, v in ((158.5, 5909), (170.5, 6140))]      # where the fitted flight and the broadcast part
    eb = cat(near(7), 0*L3[:, 0]); es = cat(near(8), 2+0*L3[:, 0]); es[-1] = 0
    hf = np.array([heat(z*1e3, v) if z > 20 and v > 600 else 0. for z, v in zip(alt, sp)])
    H = tile1d.starship(t, hf, alt*1e3, sp, P["tile_thickness_m"], params()["skin_t"])
    ts_, tb_ = np.interp(t, H[:, 0], H[:, 1]), np.interp(t, H[:, 0], H[:, 2])
    B = np.array([(l[0], (l[1][0]-RE)/1e3, rel(l[1])[0], dr(l[1], l[0])/1e3, l[3], l[2]/1e3, l[1][4]/1e3-dryb, l[4]) for l in LB])
    tb1 = np.arange(sep, math.floor(tb)+1.); bi = lambda j: [round(float(x), 3) for x in np.interp(tb1, B[:, 0], B[:, j])]
    bn = [int(x) for x in B[np.clip(np.searchsorted(B[:, 0], tb1+1e-6)-1, 0, None), 7]]
    rd = lambda a, n=3: [None if x is None else round(float(x), n) for x in a]
    iq = int(np.argmax(np.where(t < 135, q, 0))); v1, g1 = rel(s1); hot = int(np.argmax(hf))
    json.dump(dict(_note=f"ILLUSTRATION, not SpaceX data. A planar point-mass flight, fitted to figures read off the Flight 12 broadcast (telemetry_f12.json). INPUT: published thrust and masses. MEASURED: parting, engine relight, splashdown. FITTED (agreement proves nothing): speed and height to 43 s, speed at 63, 153, 370 and 588 s, booster height and speed at 370 s, landing time. FOLLOWS FROM THE FIT AND THE ASSUMPTIONS, not seen: height and climb angle at parting, ship cutoff, max-Q, entry, heating. ASSUMED: booster cutoff, a second before the ship lights; that the ship's nose comes down smoothly; peak height as Flight 6; throttle dip shape; how many booster engines lit after staging. FAILS: {early[0]:.0f} to {early[1]:.0f} km/h slow at T+2:38 to 2:50, {over390:.0f} km/h slow at T+6:30, and {over370:.0f} t more ship propellant than the ring shows at T+6:10. Not seen: 43 to 153 s except one picture, 171 to 369 s, 390 to 588 s, 588 s to the landing. Speeds are relative to the ground; accel_g is felt acceleration.",
      labels="see note; per-value labels in results.json", script="analysis/flight/trajectory.py", assumptions={k: dict(v=v[0], label=v[1], src=v[2]) for k, v in V.items()},
      events=dict(liftoff=0, moves_ours=round(x12[0], 1), maxq_ours=float(t[iq]), maxq_published=45, booster_engine_out=P["t_booster_engine_out"], meco=round(P["t_meco"], 1), meco_published=P["t_meco_plan"], ship_ignition=ign, hotstage=sep, separation=sep, hotstage_published=P["t_hotstage_pub"],
        ship_engine_out=P["t_ship_engine_out"], seco_planned=P["t_seco_plan"], seco_as_flown_ours=round(ts, 1), boostback_on=P["t_bb_on"], booster_splash_ours=round(tb, 1), entry_published=P["t_entry"],
        transonic_ours=round(fl["ev"]["transonic"], 1), transonic_published=P["t_transonic"], subsonic_ours=round(fl["ev"]["subsonic"], 1), subsonic_published=P["t_subsonic"], flip=P["t_flip"], flip_published=P["t_flip_plan"], splashdown=P["t_splash"], splashdown_published=P["t_splash_plan"], booster_height_zero_seen_by=390),
      t_s=rd(t, 1), alt_km=rd(alt), speed_mps=rd(sp, 1), downrange_km=rd(do, 2), accel_g=rd(g), dyn_pressure_kPa=rd(q), prop_booster_t=rd(pb, 1), prop_ship_t=rd(ps, 1),
      engines_booster=[int(x) for x in eb], engines_ship=[int(x) for x in es], heatflux_kWm2=rd(hf/1e3, 2), tile_surface_K=rd(ts_, 1), tile_back_K=rd(tb_, 1),
      booster=dict(t_s=rd(tb1, 1), alt_km=bi(1), speed_mps=bi(2), downrange_km=bi(3), accel_g=bi(4), dyn_pressure_kPa=bi(5), prop_booster_t=bi(6), engines_booster=bn)),
      open(os.devnull if "--quick" in sys.argv else os.path.join(HERE, "trajectory.json"), "w"), separators=(",", ":"))
    C, F_, IN = "computed", "fitted", "input"; F0 = P["thrust_booster_sl_tf"]; fship = 3*F_SL_VAC/TF+3*P["thrust_rvac_tf"]; inp = "flight/vehicle.py"
    d = {"liftoff_mass_published_t": (M0/1e3, "t", IN, "SpaceX EU prospectus"), "tw_liftoff": (F0/(M0/1e3), "-", C, "published thrust / published mass"),
      "dry_plus_payload_published_t": (P["mass_liftoff_t"]-5250, "t", C, "5,533 less 3,650 less 1,600; light for two stages and a payload"),
      "tw_ship_ignition": (fship/up, "-", C, "ship mass: published total split by our build-up"), "tw_ship_ignition_published_1614tf": (1614/up, "-", C, "thrust from the vehicle page"),
      "tw_ship_engine_out": ((fship-P["thrust_rvac_tf"])/(up-mdS*(P["t_ship_engine_out"]-ign)), "-", C, inp),
      "booster_throttle_level": (thr, "-", F_, "the clear readings, 1 to 43 s"), "booster_throttle_level_sd": (F1["stage1_sd"]["throttle"], "-", C, "spread from the readings alone"), "throttle_dip": (F1["stage1"]["dip"], "-", F_, "speed at 1:03; shape and times assumed"), "maxq_kPa": (float(q[iq]), "kPa", C, "from the fitted climb"), "maxq_time_s": (float(t[iq]), "s", C, "no reading between 43 and 63 s; planned 45 s"), "meco_s": (P["t_meco"], "s", "assumed", "a second before the ship lights, itself assumed; planned 142, seen between 63 and 153"), "booster_prop_left_t": (F1["booster_left_t"], "t", C, "what the fitted climb leaves, 15% of a full load; the ring reads 13%"),
      "height_lag_s": (F1["stage1"]["height_lag_s"], "s", F_, "the height on screen trails the speed on screen by this much"),
      "sep_speed_mps": (v1, "m/s", C, inp), "sep_alt_km": ((s1[0]-RE)/1e3, "km", C, inp), "sep_angle_deg": (math.degrees(g1), "deg", F_, "readings to 43 s and where the booster was at 370 s; Flight 6 had 33"), "sep_downrange_km": (dr(s1, sep)/1e3, "km", C, inp), "ascent_peak_g": (float(max(l[3] for l in L1)), "g", F_, "set by the speed at 2:33 and the assumed booster cutoff"),
      "nominal_ship_throttle_for_811": (float(r.x[2]), "-", F_, "six engines, cutoff fixed at the published 8:11"), "ship_throttle_level": (fl["thr"], "-", F_, "speeds at 370 and 588 s, published masses"), "nominal_ship_prop_left_t": (P["prop_ship_t"]-(MSHIP-s_nom[4])/1e3, "t", C, inp),
      "engine_out_seco_s": (ts, "s", F_, "speeds at 370 and 588 s; five engines from 40 s after parting"), "engine_out_seco_low_s": (540., "s", C, "if the nose did not come down smoothly: frontier/edge/weigh/steer.json and steer_check.json"), "engine_out_seco_high_s": (580., "s", C, "smooth steering, other choices changed: fit12.json, seco_if"), "ship_prop_over_ring_at_370_t": (over370, "t", C, "ours less 46% of 1,600 t; about 40 t of it is there from the start, as the full ring reads 0.96"), "miss_at_390_s_kmh": (over390, "km/h", C, "ours is slow; not used in the fit"), "engine_out_ship_prop_left_t": (end, "t", C, inp),
      "seco_speed_mps": (rel(fl["s2"])[0], "m/s", C, "from the reading at 588 s, 26,495 km/h at 149 km"), "seco_alt_km": ((fl["s2"][0]-RE)/1e3, "km", F_, "height at 588 s and Flight 6 peak height"),
      "alt_at_published_entry_km": (float(np.interp(P["t_entry"], t, alt)), "km", C, inp), "transonic_s": (fl["ev"]["transonic"], "s", C, "planned 3749; entry scaled to meet the landing; not seen"), "subsonic_s": (fl["ev"]["subsonic"], "s", C, "planned 3788; entry scaled to meet the landing; not seen"),
      "splash_s": (P["t_splash"], "s", "measured", "broadcast, 3 s either way; planned 3926"), "entry_ld_scale_vs_flight6": (fl["scale"], "-", F_, "lift scaled to be at landing height at the measured relight"), "entry_weight_over_drag_vs_flight6": (fl["k_fall"], "-", F_, "falling speed read at 3,968 to 3,971 s, 356 km/h"), "entry_fit6_rms_alt_km": (rz, "km", F_, "residual of the Flight 6 fit"), "entry_fit6_rms_speed_mps": (rv, "m/s", F_, "same"),
      "splash_downrange_km": (float(do[-1]), "km", C, inp), "peak_heatflux_kWm2": (float(hf[hot]/1e3), "kW/m2", C, "Sutton-Graves, 4.5 m cylinder"), "peak_heat_alt_km": (float(alt[hot]), "km", C, inp),
      "peak_tile_surface_K": (float(ts_.max()), "K", C, "LI-900 stand-in"), "peak_tile_back_K": (float(tb_.max()), "K", C, "LI-900 stand-in, 50 mm assumed"),
      "booster_apogee_km": (float(B[:, 1].max()), "km", C, "8 engines for 15 s assumed"), "booster_splash_s": (tb, "s", C, "same"), "booster_impact_speed_kmh": (rel(sb)[0]*3.6, "km/h", C, "Wikipedia gives 1,450; not used in the fit"), "speed_at_relight_kmh": (fl["v_flip"]*3.6, "km/h", F_, "367 read at 3966 s"),
      "booster_fall_cda_m2": (cda_b, "m2", F_, "drag area that gives the speed read at 370 s; a drag coefficient of %.1f on the 9 m circle is high" % (cda_b/63.6))}
    if own:
        o_thr, o_L1, o_s1, o_fl = own; d.update({"own_buildup_liftoff_mass_t": (own_m0, "t", "assumed", "270 t booster, 160 t ship, 40 t payload"), "own_buildup_tw_liftoff": (F0/own_m0, "-", C, "same"), "own_buildup_gap_t": (own_m0-P["mass_liftoff_t"], "t", C, "ours minus published"),
          "own_buildup_tw_ship_ignition": (fship/own_up, "-", C, "same"), "own_buildup_sep_speed_mps": (rel(o_s1)[0], "m/s", C, "same"), "own_buildup_seco_s": (o_fl["tseco"], "s", C, "same"), "own_buildup_booster_throttle": (o_thr[1], "-", F_, "same"), "own_buildup_ship_throttle": (o_fl["thr"], "-", F_, "same"), "own_buildup_ship_prop_left_t": (P["prop_ship_t"]-SHIP_PRE()/1e3-o_fl["used"]+0, "t", C, "same")})
    MS = misses({"ship": L1+fl["L"]+fl["L2"]+[(x[0], (RE+x[1], 0., 0., W*(RE+x[1])+x[2], 1.), 0, 0, 0, 0) for x in fl["L3"]], "booster": LB, "lag": x12[5], "off": x12[6]}); rm = lambda k, a, b, c: float(np.sqrt(np.mean([(m[a]-m[b])**2 for m in MS if m["use"] == k and m[a] is not None and c(m)])))
    for k, n_ in (("fit", "fitted"), ("held", "held_back")):
        for z_, w_ in (("climb_to_43_s", lambda m: m["t_s"] < 60), ("landing", lambda m: m["t_s"] > 3900)): d[f"miss_{n_}_{z_}_speed_kmh"] = (rm(k, "speed_kmh", "ours_kmh", w_), "km/h", C, "root mean square, telemetry_f12.json, clear readings"+("; each is within two seconds of one that was fitted, so this tests our reading more than the flight" if k == "held" else "")); d[f"miss_{n_}_{z_}_height_km"] = (rm(k, "height_km", "ours_km", w_), "km", C, "same")
    lt = lambda a, b, c: float(np.sqrt(np.mean([(m[a]-m[b])**2 for m in MS if m["use"] == "later" and m[a] is not None and c(m)])))
    d["miss_arrived_later_climb_speed_kmh"] = (lt("speed_kmh", "ours_kmh", lambda m: m["t_s"] < 60), "km/h", C, "%d readings that came in after the split; the fit does not use them" % sum(m["use"] == "later" and m["t_s"] < 60 and m["speed_kmh"] is not None for m in MS)); d["miss_arrived_later_climb_height_km"] = (lt("height_km", "ours_km", lambda m: m["t_s"] < 60), "km", C, "same")
    d["miss_arrived_later_ship_160_to_170_s_kmh"] = (lt("speed_kmh", "ours_kmh", lambda m: 160 < m["t_s"] < 171), "km/h", C, "readings that came in after the split; ours is slow every time"); d["miss_arrived_later_landing_speed_kmh"] = (lt("speed_kmh", "ours_kmh", lambda m: m["t_s"] > 3900), "km/h", C, "readings that came in after the split")
    rg = [x for x in telemetry.ring("booster") if 18 <= x[0] <= 44]; sl, sc_ = np.polyfit([x[0] for x in rg], [x[1] for x in rg], 1, w=[1/x[2] for x in rg]); flow = P["thrust_booster_sl_tf"]/P["isp_sl_sea_s"]
    d["ring_fall_per_s"] = (float(-sl), "1/s", "measured", "booster ring, 18 to 43 s, %d readings" % len(rg)); d["ring_implied_booster_load_t"] = (float(thr*flow/-sl), "t", C, "propellant flow at the fitted throttle over the ring's fall; good to about 3%, so it cannot tell 3,650 from 3,557")
    if own: d["ring_implied_booster_load_own_masses_t"] = (float(o_thr[1]*flow/-sl), "t", C, "same, on our heavier masses")
    if "--quick" not in sys.argv: json.dump(MS, open(os.path.join(HERE, "misses.json"), "w"), indent=0)
    save(os.path.join(HERE, "quick.json" if "--quick" in sys.argv else "results.json"), d, "analysis/flight/trajectory.py")
F6_SRC = V["v_seco_mps"][2]
if __name__ == "__main__": main()
