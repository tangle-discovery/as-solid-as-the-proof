"""Two stacks that decide whether it works, in millimetres. Every tolerance is ASSUMED (no SpaceX tolerance is public) and labelled. Worst case and 200,000-draw statistics."""
import sys, os, json; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../analysis/lib"))
import numpy as np; from common import *
SC = "tolerances/stack.py"; p = params(); N = 200000; rng = np.random.default_rng(12); D, rh, R = p["dia"]*1e3, p["ring_h"]*1e3, p["dia"]*500
A = {"ring height": (1.0, "mm +-", "laser-trimmed coil edge, large sheet work"), "girth weld gap and shrinkage": (0.7, "mm +-, each joint", "butt weld in 4 mm sheet"), "ring edges out of parallel": (0.5, "mm +- across 9 m", "trim and fit-up"), "fit-up step at a joint": (1.0, "mm +- sideways", "a quarter of the wall"),
     "hull radius": (6.0, "mm +-", "9 m thin ring, held round by its neighbours and stringers"), "tile size": (0.5, "mm +-", "pressed and machined ceramic"), "pin position": (1.0, "mm +-", "robot-welded studs"), "nominal gap": (3.0, "mm", "our guess; no gap is public. The Shuttle's belly had 1.14 mm +-0.41, Lockheed, printed 1983"), "hull temperature change": (-200., "K", "room temperature to liquid-oxygen-cold skin"), "steel expansion": (13.6e-6, "1/K", "mean 90-290 K, austenitic stainless, handbook")}
a = {k: v[0] for k, v in A.items()}; r = {}; inp = "; ".join(f"{k} {v[0]} {v[1]} (assumed: {v[2]})" for k, v in A.items()); add = lambda k, v, u="mm": r.__setitem__(k, (float(v), u, "computed", inp))
U = lambda w, *s: rng.normal(0, w/3, s)      # +- limits taken as 3 sigma
for nm, sec in (("booster", p["booster_sections"]), ("ship", p["ship_sections"])):
    n = sum(x[1] for x in sec); z = np.arange(n)*rh; top = n*rh; L = (U(a["ring height"], N, n)+U(a["girth weld gap and shrinkage"], N, n)).sum(1)
    lean = 0.
    for ax in range(2):
        th = U(a["ring edges out of parallel"], N, n)/D; st = U(a["fit-up step at a joint"], N, n); lean = lean+((th*(top-z)).sum(1)+st.sum(1))**2/1.
    lean = np.sqrt(lean); add(f"{nm}_rings", n, "rings"); add(f"{nm}_length_worst", n*(a["ring height"]+a["girth weld gap and shrinkage"])); add(f"{nm}_length_3sigma", 3*L.std()); add(f"{nm}_lean_worst", ((a["ring edges out of parallel"]/D)*(top-z)).sum()+n*a["fit-up step at a joint"]); add(f"{nm}_lean_99.7pct", np.percentile(lean, 99.7)); add(f"{nm}_lean_median", np.median(lean))
s = p["tile_af"]*1e3; cold = a["steel expansion"]*a["hull temperature change"]*s; g0 = a["nominal gap"]
wor = s*a["hull radius"]/R+a["tile size"]+2*a["pin position"]; g = g0+cold+s*U(a["hull radius"], N)/R+U(a["tile size"], N)+U(a["pin position"], N)-U(a["pin position"], N)
add("tile_pitch", s); add("tile_gap_change_from_cold_hull", cold); add("tile_gap_change_from_hull_radius", s*a["hull radius"]/R); add("tile_gap_worst_min_cold", g0+cold-wor); add("tile_gap_worst_max_warm", g0+wor); add("tile_gap_0.15pct_cold", np.percentile(g, .15)); add("tile_gap_99.85pct_cold", np.percentile(g, 99.85)); add("tiles_touching_when_cold_per_10000", (g < 0).mean()*1e4, "tiles"); add("tiles_touching_when_cold_per_10000_at_shuttle_gap_1.14mm", (g-g0+1.14 < 0).mean()*1e4, "tiles")
fl = s**2/8/R; add("flat_tile_edge_lift_on_curved_hull", fl); add("hull_shrinks_in_diameter_when_cold", a["steel expansion"]*a["hull temperature change"]*D); add("hull_shrinks_in_length_ship_barrel_when_cold", a["steel expansion"]*a["hull temperature change"]*21*rh)
save(os.path.join(H, "results.json"), r, SC)
