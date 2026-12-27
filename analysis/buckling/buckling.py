"""Would the bare 4 mm skin carry the stack? Axial load at each station against the NASA SP-8007 allowable, with and without tank pressure. Perfect-shell stress in two codes."""
import sys, os, json; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "../lib"), os.path.join(H, "../flight")]
import numpy as np, shellbuck as sb, fenrun; from common import *; from vehicle import P
SC = "analysis/buckling/buckling.py"; pr = params(); R, t, E, nu = pr["dia"]/2, pr["skin_t"], 200e9, .3; T = json.load(open(f"{ROOT}/analysis/flight/trajectory.json")); quick = "--quick" in sys.argv
tt = np.array(T["t_s"]); g = np.array(T["accel_g"]); q = np.array(T["dyn_pressure_kPa"])*1e3; at = lambda x: int(np.argmin(abs(tt-x)))
iq = at(T["events"]["maxq_ours"]); ib = int(np.argmax(np.where(tt < T["events"]["meco"], g, 0))); isec = int(np.argmax(np.where((tt > T["events"]["separation"]) & (tt < 700), g, 0))); ist = at(T["events"]["separation"]+1)
cl = sb.classical(E, nu, R, t); al = sb.allowable(E, nu, R, t); r = {}; inp = "cad/params.json dia, skin_t; E 200 GPa, nu 0.3 (assumed)"
def add(k, v, u="MPa", i=inp, l="computed"): r[k] = (v, u, l, i)
add("radius_over_wall", R/t, "-"); add("perfect_shell_stress_hand", cl/1e6)
C = [sb.ccx(E, nu, R, t, n) for n in ((4,) if quick else (4, 6, 8))]; F = fenrun.call("fenbuck.py", sb.fen_specs(E, nu, R, t, ns=((2, 40),) if quick else ((2, 40), (2, 80))))
add("perfect_shell_stress_calculix", C[-1][0]/1e6); add("perfect_shell_stress_fenicsx", F[-1]/1e6); r["mesh_convergence"] = (dict(calculix_elements=[c[1] for c in C], calculix=[c[0]/1e6 for c in C], fenicsx=[f/1e6 for f in F]), "MPa", "computed", inp)
add("knockdown_SP8007", sb.knock(R/t), "-", "NASA SP-8007 (1968) eq 5"); add("bare_allowable_stress", al/1e6); add("bare_allowable_load_tf", al*2*math.pi*R*t/TF, "tf")
if not quick:
    ship = P["dry_ship_t"]+P["payload_t"]; fwd = .35*P["dry_ship_t"]+P["payload_t"]; ch4 = 777.
    from trajectory import cd_mach
    def drag(i): return q[i]*P["cda_ascent_m2"]*cd_mach(T["speed_mps"][i]/atmosphere(T["alt_km"][i]*1e3)[3])   # all the drag is put above each station
    pb = lambda i: (T["prop_booster_t"][i] or 0)/3650
    ST = [("payload bay foot, above the ship's tanks (never pressurised)", lambda i: fwd, False), ("ship skirt, below the oxygen tank (never pressurised)", lambda i: ship+T["prop_ship_t"][i], False), ("booster methane tank, top", lambda i: ship+T["prop_ship_t"][i], True), ("booster oxygen tank, bottom", lambda i: ship+T["prop_ship_t"][i]+ch4*pb(i)+.5*P["dry_booster_t"], True)]
    rows = []
    for nm, m, pres in ST:
        for ev, i in (("lift-off", 1), ("max Q", iq), ("booster peak g", ib), ("ship peak g", isec)):
            if ev == "ship peak g" and pres: continue
            if ev == "ship peak g" and "skirt" in nm: pass
            F_ = m(i)*1e3*g[i]*G0+(drag(i) if i < 200 else 0); need = 0.
            f = lambda p: sb.allowable(E, nu, R, t, p)*2*math.pi*R*t+p*math.pi*R**2-F_
            if f(0) < 0:
                lo, hi = 0., 2e6
                for _ in range(60): mid = (lo+hi)/2; lo, hi = (mid, hi) if f(mid) < 0 else (lo, mid)
                need = hi
            rows.append([nm, ev, round(float(g[i]), 2), round(F_/TF), round(F_/(al*2*math.pi*R*t), 2), round(need/1e5, 2), "tank" if pres else "no pressure here"])
    r["stations"] = (dict(columns=["where", "when", "felt g", "axial load, tf", "load / bare-shell allowable", "pressure needed, bar", "pressurised?"], rows=rows), "-", "computed", "masses: published total split by our build-up (assumed); no bending from wind or steering, which would add load; the booster's peak g is worked back from broadcast speeds, the ship's 3.5 g limit is assumed; ring weld and cut-outs ignored")
    add("worst_ratio_unpressurised", max(x[4] for x in rows if x[6] != "tank"), "-"); add("worst_ratio_tank", max(x[4] for x in rows if x[6] == "tank"), "-"); add("max_pressure_needed_in_tanks_bar", max(x[5] for x in rows if x[6] == "tank"), "bar")
    w = max(x[3] for x in rows if "skirt" in x[0])*TF; f = lambda tt_: sb.allowable(E, nu, R, tt_)*2*math.pi*R*tt_-w; lo, hi = .002, .1
    for _ in range(60): mid = (lo+hi)/2; lo, hi = (mid, hi) if f(mid) < 0 else (lo, mid)
    add("plain_wall_needed_at_ship_skirt_mm", hi*1e3, "mm"); r["curve_allowable_vs_pressure"] = (dict(p_bar=list(range(0, 9)), load_tf=[round((sb.allowable(E, nu, R, t, p*1e5)*2*math.pi*R*t+p*1e5*math.pi*R**2)/TF) for p in range(9)]), "tf", "computed", "SP-8007 eq 34 form, figure 6")
save(os.path.join(H, "quick.json" if quick else "results.json"), r, SC)
