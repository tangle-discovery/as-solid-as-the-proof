"""Weighs the ship from its own broadcast: force over acceleration, less the propellant on the ring. The plan and the errors were fixed in prediction.md (commit 527deb1).
That plan allows climb angles only from flights that also meet the reading at 158 s, or else 0 to 8 degrees. The nine smooth flights in family.json miss it by 21 to 34 km/h, so angles="rule" uses 0 to 8. A second reader caught it; angles="nine" is our first, wrong, try.
python weigh.py          Monte Carlo from family.json;   python weigh.py family   recomputes the family of flights (a few minutes)"""
import json, math, os, sys, numpy as np; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f"{H}/../../../analysis/flight"); from trajectory import *; import trajectory as Tj
LIMIT, N = 163., 200000; six, five = 3*(MD_SL+MD_VAC)/1e3, (3*MD_SL+2*MD_VAC)/1e3; F6_, F5_ = 3*F_SL_VAC+3*P["thrust_rvac_tf"]*TF, 3*F_SL_VAC+2*P["thrust_rvac_tf"]*TF; OUT_ = P["t_ship_engine_out"]
def family():
    """Flights that all meet the readings at 370 (or 390) and 588 s but start differently. In each: climb angle and thrust angle where we weigh, and the ship's mass at ignition if the engines ran at exactly the published figure."""
    set_mass("published"); masses(); f = json.load(open(FIT12))["published"]; s = stage1(np.array(list(f["stage1"].values()))); o = []; v = math.hypot(s[2], s[3]-W*s[0]); g0 = math.degrees(rel(s)[1])
    for dg, dh, ap, pin in ((0, 0, 190, 370.5), (0, 0, 190, 390.5), (5, 0, 190, 370.5), (-3, 0, 190, 370.5), (9, 0, 190, 370.5), (0, 4, 190, 370.5), (0, -4, 190, 370.5), (0, 0, 165, 370.5), (0, 0, 230, 370.5)):
        a = math.radians(g0+dg); st = (s[0]+dh*1e3, s[1], v*math.sin(a), v*math.cos(a)+W*(s[0]+dh*1e3), s[4]); P["apogee_km"] = ap; y, c = fit_stage2(st, pin); L = []; ascent2(st, y[0], y[1], y[2]*100, True, 1., log=L, thr=y[3]); r = dict(climb_angle_at_parting=g0+dg, height_shift_km=dh, peak_km=ap, pinned_at_s=pin, misfit=float(c), cutoff_s=float(y[2]*100), mass_at_ignition_full_thrust_t=float(MSHIP/1e3/y[3]))
        for q in (163.5, 380.5): i = interp1(L, q); r[f"climb_deg_{q:.0f}"] = float(i[3]); r[f"thrust_off_path_deg_{q:.0f}"] = float(math.degrees(math.atan(y[0]-y[1]*(q-P["t_hotstage"])/347.))-i[3]); r[f"height_km_{q:.0f}"] = float(i[1])
        if c < 1: o.append(r)
        print(r, flush=True)
    json.dump(o, open(f"{H}/family.json", "w"), indent=1)
def burn(a, b): return six*max(0, min(b, OUT_)-a)+five*max(0, b-max(a, OUT_))      # tonnes at the published rate
def run(fix=(), v370=11073., engines=5, seed=1, thrust_from_ring=False, angles="rule"):
    R_ = np.random.default_rng(seed); U = lambda a, b, k: np.full(N, (a+b)/2) if k in fix else R_.uniform(a, b, N); G = lambda k: np.zeros(N) if k in fix else R_.normal(0, .01, N); D = json.load(open(f"{H}/family.json")); j = np.zeros(N, int) if "angles" in fix else R_.integers(0, len(D), N); A = lambda k: np.array([d[k] for d in D])[j]
    top = U(.96, 1.04, "ring scale")*1600; r1, r370, r390 = .96+G("ring"), .46+G("ring"), .42+G("ring"); thr = U(.92, 1.02, "thrust")
    if thrust_from_ring: thr = top*(r1-r390)/burn(158.5, 390.5)
    def mass(F, a, g, r, v, c, rate):              # push along the path and across it; the thrust angle follows from the climb angle and how fast that changes, as the plan says
        up = MU/r**2-(v+W*r)**2/r; return thr*F/np.hypot(a+g*np.sin(c), up*np.cos(c)+v*np.radians(rate))/1e3
    def ang(lo, hi, rlo): return np.radians(U(lo, hi, "angles")), U(rlo, 0, "angles")
    o = {}; a = (12044-v370)/3.6/(20+U(0, 1, "clock")-U(0, 1, "clock")); r = RE+A("height_km_380")*1e3; g = MU/r**2-W*W*r; c, k = np.radians(A("climb_deg_380")), np.radians(A("thrust_off_path_deg_380"))
    F = F5_ if engines == 5 else F6_; m = thr*F*np.cos(k)/(a+g*np.sin(c))/1e3
    if angles == "rule": m = mass(F, a, g, r, 11558/3.6, *ang(0, 8, -.12))       # degrees; degrees a second, 0 to the fastest in steer.json
    o["pair 370 to 390 s"] = (m, top*(r370+r390)/2)
    tv = np.array([(158, 5909), (160, 5949), (165, 6043), (170, 6140)], float); t = np.array([x+U(0, 1, "clock") for x in tv[:, 0]]); tm = t.mean(0); a = ((t-tm)*(tv[:, 1:2]-tv[:, 1].mean())).sum(0)/((t-tm)**2).sum(0)/3.6
    r = RE+A("height_km_164")*1e3; g = MU/r**2-W*W*r; c, k = np.radians(A("climb_deg_164")), np.radians(A("thrust_off_path_deg_164")); m = thr*F6_*np.cos(k)/(a+g*np.sin(c))/1e3
    if angles == "rule": m = mass(F6_, a, g, r, 6010/3.6, *ang(15, 30, -.25))
    o["four readings 158 to 170 s"] = (m, top*(.96+.96+.945+.935)/4+top*G("ring")/2)
    M = A("mass_at_ignition_full_thrust_t")*thr; o["whole burn, 154 to 588 s, if the nose comes down smoothly"] = (M, top*r1+thr*burn(P["t_ship_ignite"], 158.5)); return o, thr
def show(o): return {k: dict(ship_total_t=round(float(np.median(m)), 0), propellant_t=round(float(np.median(p)), 0), ship_and_cargo_t=round(float(np.median(m-p)), 0), spread_t=round(float(np.std(m-p)), 0), from_t=round(float(np.percentile(m-p, 2.5)), 0), to_t=round(float(np.percentile(m-p, 97.5)), 0), chance_over_163=round(float(np.mean(m-p > LIMIT)), 2)) for k, (m, p) in o.items()}
if __name__ == "__main__":
    if sys.argv[1:] == ["family"]: family()
    base, _ = run(); R = dict(by_the_rule=show(base)); x, thr = run(thrust_from_ring=True); R["thrust_from_the_ring"] = show(x); R["thrust_level_from_the_ring"] = [round(float(np.mean(thr)), 3), round(float(np.std(thr)), 3)]
    R["first_try_angles_from_nine_smooth_flights"] = show(run(angles="nine")[0]); R["if six engines were lit"] = show(run(engines=6)[0])["pair 370 to 390 s"]; R["if 11,073 were 11,173"] = show(run(v370=11173.)[0])["pair 370 to 390 s"]
    key = "pair 370 to 390 s"; full = np.std(np.subtract(*base[key])); R["error_budget_pair_t"] = {k: round(float(math.sqrt(max(0, full**2-np.std(np.subtract(*run(fix=(k,))[0][key]))**2))), 0) for k in ("clock", "thrust", "angles", "ring", "ring scale")}
    f12 = json.load(open(FIT12)); b = f12["published"]; set_mass("published"); M0_, b0 = 5533., 3650-b["booster_left_t"]; R["booster"] = dict(ring_burnt=round((1.0175-.13)/1.0175, 3), ours_burnt_published=round(b0/3650, 3), ours_burnt_own_masses=round((3650-f12["own"]["booster_left_t"])/3650, 3), empty_stages_and_cargo_t=round(M0_*((1.0175-.13)/1.0175*3650)/b0-5250))
    json.dump(R, open(f"{H}/results.json", "w"), indent=1); print(json.dumps(R, indent=1))
