"""Can one ship meet every reading if it did not steer smoothly? Added after the prediction and after the result. python steer.py
For each weight of ship plus cargo: engines steady at 97% (what the ring gives), climb angle at parting free from 19 to 29 degrees, pitch free at seven moments. Then the published weight with the climb angle our booster fit gives (24). Finds the flight that misses the readings least."""
import json, math, os, sys, numpy as np; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f"{H}/../../../analysis/flight"); from trajectory import *
KN = [154.5, 185., 230., 290., 370., 470., 575.]; THR = .966
READ = [(158.5, 5909, 6), (160.5, 5949, 6), (165.5, 6043, 6), (170.5, 6140, 6), (370.5, 11073, 15), (390.5, 12044, 15)]      # km/h, and what half a second of clock is worth
def fly(X, y, load=1600., thr=THR, log=None):
    v = 5829/3.6; g0 = math.radians(y[0]); r = RE+60.6e3; s = (r, 0., v*math.sin(g0), v*math.cos(g0)+W*r, (X+load)*1e3-SHIP_PRE()); t = 154.5; te = P["t_ship_engine_out"]; tc = y[8]*100; out = {}; marks = [q[0] for q in READ]+[te, tc]
    while t < tc-1e-9:
        dt = min([2.]+[m-t for m in marks if m > t+1e-9]); nv = 3 if t < te-1e-9 else 2; F = 3*F_SL_VAC+nv*P["thrust_rvac_tf"]*TF; th = min(thr, P["g_cap_ship"]*G0*s[4]/F); d = math.radians(np.interp(t+dt/2, KN, y[1:8]))
        if log is not None: log.append((t, (s[0]-RE)/1e3, rel(s)[0]*3.6, math.degrees(rel(s)[1]), math.degrees(d), s[4]/1e3))
        s = step(s, dt, lambda p: th*(3*(F_SL_VAC-AE*p)+nv*P["thrust_rvac_tf"]*TF), th*(3*MD_SL+nv*MD_VAC), d, P["cda_ascent_m2"], 0., t)[0]; t += dt
        for q in marks[:6]:
            if abs(t-q) < 1e-6: out[q] = rel(s)[0]*3.6
    return s, out
def best(X, load=1600., thr=THR, climb=(19, 29), smooth=60., also=()):
    def f(y):
        s, o = fly(X, y, load, thr); q = ship_at_588(s, y[8]*100); ap = (orbit(q)[2])/1e3 if q[2] > 0 else 2*(q[0]-RE)/1e3-orbit(q)[2]/1e3
        return [(o[a]-b)/c for a, b, c in READ]+[(rel(q)[0]*3.6-26495)/10, ((q[0]-RE)/1e3-148.9)/1., max(0, ap-250)/20, max(0, 150-ap)/3, min(0, s[4]/1e3-X)/5]+list(np.diff(np.diff(y[1:8])/np.diff(KN))*60/smooth)      # last: a wish for smooth steering, weak when smooth is large
    r = None
    for g in ((sum(climb)/2, 40, 36, 30, 22, 12, 4, -4, 5.75), (sum(climb)/2, 25, 30, 35, 30, 15, 0, -8, 5.8), *also):
        z = least_squares(f, g, x_scale=[2, 5, 5, 5, 5, 5, 5, 5, .1], bounds=([climb[0]]+[-60]*7+[4.6], [climb[1]]+[80]*7+[5.88]), max_nfev=60); r = z if r is None or z.cost < r.cost else r
    L = []; s, o = fly(X, r.x, load, thr, L); q = f(r.x); L = np.array(L); return dict(ship_and_cargo_t=X, load_t=load, engines=thr, misfit_of_readings=round(float(sum(v*v for v in q[:8])), 2), worst_miss_in_errors=round(max(abs(v) for v in q[:8]), 2), off_kmh={str(a): round(o[a]-b) for a, b, c in READ}, climb_angle_at_parting=round(r.x[0], 1), pitch_deg=[round(v, 1) for v in r.x[1:8]], most_thrust_off_path_deg=round(float(np.abs(L[:, 4]-L[:, 3]).max()), 0), highest_km=round(float(L[:, 1].max()), 0), cutoff_s=round(r.x[8]*100, 1), propellant_left_t=round(s[4]/1e3-X, 0), propellant_at_370_t=round(float(np.interp(370.5, L[:, 0], L[:, 5])-X), 0), climb_and_thrust_angle_at_380_deg=[round(float(np.interp(380.5, L[:, 0], L[:, 3])), 1), round(float(np.interp(380.5, L[:, 0], L[:, 4]-L[:, 3])), 1)], climb_and_thrust_angle_at_164_deg=[round(float(np.interp(164.5, L[:, 0], L[:, 3])), 1), round(float(np.interp(164.5, L[:, 0], L[:, 4]-L[:, 3])), 1)])
def chain(w):                                     # each weight also starts from its neighbour's answer, so that a bad miss is not just a search that stopped early
    set_mass("published"); masses(); o = []; y = ()
    if w == "official": k = dict(climb=(23.95, 24.05)); a = best(P["dry_ship_t"]+P["payload_t"], **k); return [a, best(P["dry_ship_t"]+P["payload_t"], smooth=3., also=[start(a)], **k)]
    for X in w: o.append(best(X, also=y)); y = [start(o[-1])]; print(json.dumps(o[-1]), flush=True)
    return o
def start(d): return tuple([min(28.9, max(19.1, d["climb_angle_at_parting"]))]+d["pitch_deg"]+[min(5.87, d["cutoff_s"]/100)])
if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(3) as p: up, down, off = p.map(chain, [(163., 200., 240., 280.), (150., 130., 100., 80.), "official"], chunksize=1)
    json.dump(dict(what="flights with free steering that come nearest to the readings", label="computed", added="after the prediction and after the result", knots_s=KN, any_climb_angle_19_to_29=sorted(up+down, key=lambda d: d["ship_and_cargo_t"]), published_weight_and_our_climb_angle=off[0], same_but_smoother=off[1]), open(f"{H}/steer.json", "w"), indent=1); print(json.dumps(off))
