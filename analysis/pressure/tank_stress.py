"""Ring hoop stress, dome stress and the ring-dome joint at tank pressure. Hand, CalculiX, FEniCSx. Reads cad/params.json."""
import sys, os, json; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../lib"))
import numpy as np, ccxaxi, axigeo, fenrun; from common import *; from edge import Piece, solve
SC = "analysis/pressure/tank_stress.py"; pr = params(); R = pr["dia"]/2; t = pr["skin_t"]; E, nu = 200e9, .3
A = dict(p_flight_bar=(6.0, "assumed", "figure quoted for older vehicles in the press; no V3 tank pressure is public"),
  dome_t_mm=(t*1e3, "assumed", "same sheet as the rings"), dome_depth_m=(pr["dome_h"], "measured", "cad/params.json dome_h, one photo, +-0.25 m; ellipsoid shape assumed"),
  lap_mm=(12, "assumed", "dome rim fused to the inside of the ring over 3 wall thicknesses"), E_GPa=(200, "assumed", "handbook, austenitic stainless; cold-rolled 301 runs a little lower"), nu=(.3, "assumed", "handbook"))
td, lap = t, .012; am = R-t/2-td/2; dep = pr["dome_h"]/am; p = A["p_flight_bar"][0]*1e5; L, S = 1.2, 1.2
def hand(p, linear=False, ratio=dep):
    """ring under pressure below the joint, dry ring above, dome lapped inside. Each a beam on elastic foundation with its own axial tension."""
    e = (t+td)/2; N = p*am/2; Nd = p*am*(1-1/2/ratio**2)
    ps = [Piece(E, nu, R, t, p*R/2, (p*R-nu*p*R/2)*R/(E*t), p*R, 0., -1, linear), Piece(E, nu, R, t, 0., 0., 0., 0., 1, linear), Piece(E, nu, am, td, N, (Nd-nu*N)*am/(E*td), Nd, -e, 1, linear)]
    solve(ps); x = np.linspace(0, .6, 1201); o = {}
    for nm, q in zip(("ring", "ring_above", "dome"), ps):
        s = q.stress(x); o[nm] = {"vm_"+f: float(np.sqrt(s["mer_"+f]**2-s["mer_"+f]*s["hoop_"+f]+s["hoop_"+f]**2).max())/1e6 for f in ("in", "out")}
        o[nm]["hoop_min"] = float(min(s["hoop_in"].min(), s["hoop_out"].min()))/1e6
    return o
def faces_ccx(m, p, nl):
    X, BD, U, SS, n = ccxaxi.run(axigeo.dome, (m, R, t, td, dep*am, lap, L, S), E, nu, p, nlgeom=nl, axis="axis"); o = {}
    for k in ("hull_out", "pin_dome"):
        i = np.unique(BD[k]); o[k] = np.c_[X[i], SS[i], U[i, :2]]
    return o, n
def digest(f):
    """peaks on the two smooth faces: ring outside and dome inside above the joint. The lap's own notches are left out: a sharp notch has no converged elastic stress."""
    q = {}
    for k, nm, sel in (("hull_out", "ring_outside", lambda a: abs(a[:, 1]) < .6), ("pin_dome", "dome_inside", lambda a: (a[:, 1] > 1e-6) & (a[:, 1] < .6)), ("pin_dome", "dome_crown", lambda a: (a[:, 0] > .02*R) & (a[:, 0] < .08*R)), ("hull_out", "ring_far", lambda a: a[:, 1] < -1.0)):
        a = np.array(f[k]); a = a[a[:, 0] > 1e-6]; a = a[sel(a)]; rr, zz, hh, rz = a[:, 2:6].T
        vm = np.sqrt(.5*((rr-zz)**2+(zz-hh)**2+(hh-rr)**2)+3*rz**2)/1e6; q[nm] = dict(vm=float(vm.max()), hoop_max=float(hh.max()/1e6), hoop_min=float(hh.min()/1e6), hoop_mean=float(hh.mean()/1e6), at_z_mm=float(a[np.argmax(vm), 1]*1e3))
    return q
def main():
    quick = "--quick" in sys.argv; hn, hl = hand(p), hand(p, True); C = [faces_ccx(m, p, True) for m in ((2,) if quick else (2, 4, 6))]; dc = [digest(c[0]) for c in C]
    FE = fenrun.call("fenaxi.py", [dict(geo="dome", args=[m, R, t, td, dep*am, lap, L, S], E=E, nu=nu, p=p, nlgeom=True) for m in ((2,) if quick else (2, 3))]); df = [digest(q["faces"]) for q in FE]; c, f = dc[-1], df[-1]
    inp = "cad/params.json; "+"; ".join(f"{k}={v[0]:.4g} ({v[1]})" for k, v in A.items()); r = {}
    def add(k, v, u="MPa", i=inp, l="computed"): r[k] = (v, u, l, i)
    hoop = p*R/t/1e6
    add("ring_hoop_hand", hoop); add("ring_hoop_calculix", c["ring_far"]["hoop_mean"]); add("ring_hoop_fenicsx", f["ring_far"]["hoop_mean"])
    add("dome_crown_hand", p*am/dep/2/td/1e6); add("dome_crown_calculix", c["dome_crown"]["hoop_mean"]); add("dome_crown_fenicsx", f["dome_crown"]["hoop_mean"])
    add("dome_rim_membrane_hoop_hand", p*am*(1-1/2/dep**2)/td/1e6); add("dome_rim_hoop_min_hand", hn["dome"]["hoop_min"]); add("dome_rim_hoop_min_calculix", c["dome_inside"]["hoop_min"]); add("dome_rim_hoop_min_fenicsx", f["dome_inside"]["hoop_min"])
    add("joint_ring_outside_mises_hand", max(hn["ring"]["vm_out"], hn["ring_above"]["vm_out"])); add("joint_ring_outside_mises_calculix", c["ring_outside"]["vm"]); add("joint_ring_outside_mises_fenicsx", f["ring_outside"]["vm"])
    add("joint_dome_inside_mises_hand", hn["dome"]["vm_in"]); add("joint_dome_inside_mises_calculix", c["dome_inside"]["vm"]); add("joint_dome_inside_mises_fenicsx", f["dome_inside"]["vm"])
    r["mesh_convergence"] = (dict(calculix_elements=[x[1] for x in C], calculix_ring_mises=[d["ring_outside"]["vm"] for d in dc], calculix_dome_mises=[d["dome_inside"]["vm"] for d in dc], calculix_hoop=[d["ring_far"]["hoop_mean"] for d in dc], fenicsx_cells=[q["cells"] for q in FE], fenicsx_ring_mises=[d["ring_outside"]["vm"] for d in df], fenicsx_dome_mises=[d["dome_inside"]["vm"] for d in df]), "MPa", "computed", inp)
    if quick: save(os.path.join(H, "quick.json"), r, SC); return
    cl = digest(faces_ccx(4, p, False)[0]); add("joint_ring_outside_mises_small_displacement_calculix", cl["ring_outside"]["vm"]); add("joint_ring_outside_mises_small_displacement_hand", max(hl["ring"]["vm_out"], hl["ring_above"]["vm_out"]))
    ps = [1, 2, 3, 4, 5, 6, 7, 8, 8.5, 9]; ts = [3.0, 3.6, 3.97, 4.5]
    r["curve_hoop_vs_pressure"] = (dict(p_bar=ps, t_mm=ts, hoop_MPa=[[round(q*1e5*R/(x/1e3)/1e6, 1) for q in ps] for x in ts]), "MPa", "computed", "p R/t")
    r["curve_joint_vs_pressure_hand"] = (dict(p_bar=ps, ring_mises=[round(max(hand(q*1e5)[k]["vm_out"] for k in ("ring", "ring_above")), 1) for q in ps], dome_mises=[round(hand(q*1e5)["dome"]["vm_in"], 1) for q in ps]), "MPa", "computed", inp)
    rat = [.4, .45, .5, .5245, .6, .7071, .8, 1.0]; r["curve_dome_depth"] = (dict(depth_over_radius=rat, crown_MPa=[round(p*am/(2*q)/td/1e6, 1) for q in rat], rim_membrane_hoop_MPa=[round(p*am*(1-1/2/q**2)/td/1e6, 1) for q in rat]), "MPa", "computed", "ellipsoid membrane theory at the assumed flight pressure")
    T = json.load(open(f"{ROOT}/analysis/flight/trajectory.json")); hs = json.load(open(f"{ROOT}/analysis/propellant/results.json"))["fill_heights_m"]["value"]
    g = np.array(T["accel_g"]); tt = np.array(T["t_s"]); b_ = np.array([x or 0 for x in T["prop_booster_t"]]); out = {}
    for nm, rho in (("booster_lox", 1237.5), ("booster_ch4", 439.2), ("ship_lox", 1237.5), ("ship_ch4", 439.2)):
        lvl = hs[nm]*(b_/3650 if nm[0] == "b" else np.array(T["prop_ship_t"])/1600); h = rho*g*G0*lvl/1e5; i = int(np.argmax(h))
        out[nm] = dict(static_bar=round(float(rho*G0*hs[nm]/1e5), 2), peak_bar=round(float(h[i]), 2), at_s=float(tt[i]), at_g=round(float(g[i]), 2), hoop_added_MPa=round(float(h[i]*1e5*R/t/1e6), 1))
    r["hydrostatic_head"] = (out, "bar", "computed", "level falls in step with propellant mass (assumed); acceleration from flight/trajectory.json"); add("ring_hoop_bottom_of_booster_oxygen", hoop+out["booster_lox"]["hoop_added_MPa"]); add("wall_for_same_hoop_at_bottom_mm", t*1e3*(1+out["booster_lox"]["peak_bar"]*1e5/p), "mm")
    add("burst_implied_hoop_TT2", 8.5e5*R/.004/1e6, "MPa", "8.5 bar published burst (Wikipedia, List of Starship vehicles, TT2, 29 Jan 2020); 4 mm wall assumed"); save(os.path.join(H, "results.json"), r, SC)
main()
