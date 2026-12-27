"""Heating of a tile on the windward centreline over the whole flight, two codes. LI-900 properties stand in for the real tile, which is not public."""
import sys, os, json; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "../lib"), H]
import numpy as np, tile1d, fenrun; from common import *
SC = "analysis/thermal/tile_heat.py"; quick = "--quick" in sys.argv; T = json.load(open(f"{ROOT}/analysis/flight/trajectory.json")); a = lambda k: np.array(T[k], float); t, q, z, v = a("t_s"), a("heatflux_kWm2")*1e3, a("alt_km")*1e3, a("speed_mps"); w = t >= 2200; t, q, z, v = t[w], q[w], z[w], v[w]; st = params()["skin_t"]; pa, Tr = tile1d.starship_inputs(t, z, v); r = {}
inp = "flight/trajectory.json from T+2200 s; LI-900 (NASA RP-1289, published); emissivity 0.85; tile 50 mm (assumed); steel skin from cad/params.json, insulated behind"; add = lambda k, x, u="K", l="computed", i=inp: r.__setitem__(k, (x, u, l, i))
run = lambda h=.05, n=40, dt=1.: tile1d.march(t, q, pa, [("LI900", h)], tile1d.STEEL_RC*st, 290., Trec=Tr, dt=dt, n=n)
pr = {"LI900": {k: x.tolist() if hasattr(x, "tolist") else x for k, x in tile1d.mat("LI900").items() if k not in ("k", "cp")}}
spec = lambda n, dt: dict(props=pr, layers=[("LI900", .05)], n=n, dt=dt, t=t.tolist(), tend=float(t[-1]), q=q.tolist(), patm=pa.tolist(), Trec=Tr.tolist(), skin=tile1d.STEEL_RC*st, T0=290., eps=.85)
V = [run(n=n) for n in ((40,) if quick else (20, 40, 80))]; F = [np.array(x) for x in fenrun.call("fentile.py", [spec(20, 2.)] if quick else [spec(12, 2.), spec(24, 2.)])]; i = int(np.argmax(q))
Te = 1000.
for _ in range(60): Te = (q[i]*(1-Te/Tr[i])/(.85*5.670374e-8))**.25*.5+Te*.5
add("surface_peak_hand", Te, i=inp+"; radiation balance, no conduction"); add("surface_peak_finite_volume", V[-1][:, 1].max()); add("surface_peak_fenicsx", F[-1][:, 1].max())
k_ = 0.0416*tile1d.KU; tau = 900.; dT = k_*(Te*.55-290*.55)/.05*tau/(tile1d.STEEL_RC*st); add("skin_rise_hand", dT, i="steady conduction at mean k 0.072 W/mK for 900 s, tile heat capacity ignored: upper-side estimate"); add("skin_peak_finite_volume", V[-1][:, 2].max()); add("skin_peak_fenicsx", F[-1][:, 2].max())
r["mesh_convergence"] = (dict(fv_cells=[40] if quick else [20, 40, 80], fv_surface=[x[:, 1].max() for x in V], fv_skin=[x[:, 2].max() for x in V], fe_surface=[x[:, 1].max() for x in F], fe_skin=[x[:, 2].max() for x in F]), "K", "computed", inp)
if not quick:
    add("skin_at_splash_no_tile", float("nan")); r.pop("skin_at_splash_no_tile"); hs = [20, 30, 40, 50, 60, 80]; r["curve_skin_vs_tile_mm"] = (dict(tile_mm=hs, skin_peak_K=[round(float(run(h/1e3)[:, 2].max()), 1) for h in hs]), "K", "computed", inp)
    add("peak_heat_flux", float(q.max()/1e3), "kW/m2", i="Sutton-Graves constant 1.7415e-4 (textbook), 4.5 m radius, 1/sqrt2 for a cylinder"); add("heat_load", float(np.sum((q[1:]+q[:-1])/2*np.diff(t))/1e6), "MJ/m2")
save(os.path.join(H, "quick.json" if quick else "results.json"), r, SC)
