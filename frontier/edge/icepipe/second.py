"""Second, separate sum: does methane freeze on a bare steel pipe standing in chilled oxygen? Written from prediction.md alone. Physics of freezing only.
python second.py [N]
Method: heat flow through oxygen layer + wall + ice + methane layer, followed second by second. The methane in the pipe cools as one well stirred body (reason: see turnover below); a second run keeps it at its first temperature."""
import json, os, sys, time, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); N = int(sys.argv[1]) if len(sys.argv) > 1 else 6000; G = 9.81
T = {k: np.loadtxt(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"nist-{f}-3bar.tsv"), skiprows=1) for k, f in (("ch4", "methane"), ("o2", "oxygen"))}
LF = 939.2/16.0425e-3                           # J/kg. NIST WebBook, methane, crystal I to liquid at 90.67 K: 0.9392 kJ/mol (Vogt and Pitzer 1976)
TF0, PT = 90.67, .1169                          # K, bar: triple point, NIST WebBook
RS, CS = 490., 2.8e3                            # solid methane near melting: kg/m3, J/kgK. From memory, assumed; the page gives neither
L_, D_ = 39., 2.95; AW = np.pi*D_*L_; VOL = np.pi/4*D_**2*L_; MO = 2.76e6     # m, m2, m3; oxygen in the tank, kg (our drawing's figure)
CLAP = LF/(TF0*(1/451.7-1/RS))/1e5              # bar per K: slope of the melting line from the volume change (Clapeyron)
def prop(f, t): d = T[f]; r, c, m, k = (np.interp(t, d[:, 0], d[:, j]) for j in (1, 2, 3, 4)); b = -(np.interp(t+1, d[:, 0], d[:, 1])-np.interp(t-1, d[:, 0], d[:, 1]))/2/r; return r, c*1e3, m, k, b
def coef(f, tfilm):                             # q = coef * dT^(4/3): turbulent limit of Churchill and Chu, free of height
    r, c, m, k, b = prop(f, tfilm); pr = m*c/k; return .387**2*(1+(.492/pr)**(9/16))**(-16/27)*k*(G*b*r*r*c/(m*k))**(1/3)
def through(ao, R, dT, q, am=None):             # flux q with (q/ao)^.75 + q R + (q/am)^.75 = dT
    c = ao**-.75+(0 if am is None else am**-.75)
    for _ in range(4): f = c*q**.75+q*R-dT; q = np.maximum(q-f/(.75*c*q**-.25+R), 1.)
    return q
def draw(n, seed=7):
    g = np.random.default_rng(seed); U = lambda a, b: g.uniform(a, b, n); F = lambda: 2**g.uniform(-1, 1, n)
    return dict(To=U(66, 80), Tm=U(95, 111), wall=U(3e-3, 10e-3), kw=U(7, 9), fo=F(), fm=F(), ki=U(.2, .5), t_end=U(900, 2100))
def run(p, cools=True, impurity=0., bar=3., tmax=2100., dt=1., keep=()):
    n = len(p["To"]); Tf = TF0+(bar-PT)/CLAP-8.314*TF0**2/939.2*impurity; To, Tm = p["To"].copy(), p["Tm"].copy(); Rw = p["wall"]/p["kw"]; s = np.zeros(n); first = np.full(n, np.nan); qo = np.full(n, 5e3); q0 = qo.copy()
    end, Te, S = np.full(n, np.nan), np.full(n, np.nan), {}; Tn = p["Tm"].copy(); prop_every = 10
    for i in range(int(tmax/dt)):
        if i % prop_every == 0:                 # properties at the mean temperature of each liquid layer
            two = To+(qo/(ao if i else 400.))**.75; ao = p["fo"]*coef("o2", (To+two)/2); am = p["fm"]*coef("ch4", np.maximum((Tm+Tf)/2, 91.)); r, c, *_ = prop("ch4", np.maximum(Tm, 91.)); cap = r*VOL*c
        qin = am*np.maximum(Tm-Tf, 0)**(4/3); qo = through(ao, Rw+s/p["ki"], Tf-To, qo); q0 = through(ao, Rw, Tm-To, q0, am); ice = (s > 0) | (qo > qin)
        L = LF+CS*(qo*s/p["ki"])/2; s = np.where(ice, np.maximum(s+dt*(qo-qin)/(RS*L), 0), 0); first = np.where((s > 1e-5) & np.isnan(first), (i+1)*dt, first)      # counted once a hundredth of a millimetre stands
        qm = np.where(ice, qin, q0)
        if cools: Tm = Tm-dt*qm*AW/cap
        To = To+dt*np.where(ice, qo, q0)*AW/(MO*1677)
        t = (i+1)*dt; d = (end != end) & (t >= p["t_end"]); end[d], Te[d] = s[d], Tm[d]
        if t in keep: S[t] = s.copy()
    return dict(s=end, Tm=Te, first=np.minimum(first, p["t_end"]), S=S, To=To, Tf=Tf)
Q = lambda x, k=1.: [round(float(v)*k, 2) for v in np.percentile(x, (2.5, 50, 97.5))] if len(x) else None
def tell(p, o):
    s = o["s"]; w = s > 1e-5; a, b = o["S"].get(900.), o["S"].get(1800.); m = (a > 1e-5) if a is not None else None; m2 = (b > 1e-5) if b is not None else None; d = dict(chance_of_ice=round(float(w.mean()), 3), thickness_mm_all_tries=Q(s, 1e3), thickness_mm_if_any=Q(s[w], 1e3), ice_kg_all_tries=Q(s*AW*RS), ice_kg_if_any=Q(s[w]*AW*RS), first_seen_min_if_any=Q(o["first"][w], 1/60), share_of_iced_tries_with_ice_in_the_first_minute=round(float((o["first"][w] <= 60).mean()), 3), chance_1_to_5_mm=round(float(((s > 1e-3) & (s < 5e-3)).mean()), 3), methane_cools_K=Q(p["Tm"]-o["Tm"]), oxygen_warms_K_at_35_min=Q(o["To"]-p["To"]))
    if a is not None: d.update(share_with_ice_at_15_min=round(float(m.mean()), 3), share_with_ice_at_30_min=round(float(m2.mean()), 3), growth_15_to_30_min_where_ice_at_15=Q((b/np.where(m, a, 1))[m]), share_of_those_growing_more_than_twofold=round(float((b[m] > 2*a[m]).mean()), 3), share_where_ice_appears_only_after_15_min=round(float((m2 & ~m).mean()), 3), share_where_ice_melts_back=round(float((b[m] < a[m]).mean()), 3))
    return d
if __name__ == "__main__":
    t0 = time.time(); p = draw(N); K = (900., 1800.); base = run(p, keep=K); fed = run(p, cools=False, keep=K); R = dict(what="second, separate sum of methane freezing on a bare pipe in chilled oxygen", label="computed", tries=N, heat_of_fusion_J_per_kg=round(LF), heat_of_fusion_source="NIST Chemistry WebBook, methane, 0.9392 kJ/mol at 90.67 K, crystal I to liquid, Vogt and Pitzer 1976", from_memory=dict(solid_density=RS, solid_heat_capacity=CS, steel_W_per_mK=[7, 9]), pipe_contents_cool=tell(p, base), pipe_contents_kept_fresh=tell(p, fed))
    mid = {k: np.array([v]) for k, v in dict(To=73., Tm=103., wall=6.5e-3, kw=8., fo=1., fm=1., ki=.35, t_end=1500.).items()}; a, b = run(mid), run(mid, cools=False); ao, am = coef("o2", 78.), coef("ch4", 97.)
    R["middle_values"] = dict(cooling=dict(mm=round(float(a["s"][0])*1e3, 2), first_min=round(float(a["first"][0])/60, 1), methane_ends_K=round(float(a["Tm"][0]), 1)), fresh=dict(mm=round(float(b["s"][0])*1e3, 2)), h_methane_W_m2K=round(float(am*12.3**(1/3))), h_oxygen_W_m2K=round(float(ao*10**(1/3))))
    rk = lambda x: np.argsort(np.argsort(x)); R["rank_correlation_with_thickness"] = {k: round(float(np.corrcoef(rk(v), rk(base["s"]))[0, 1]), 2) for k, v in p.items()}
    pin = {}                                    # hold one input at each end of its range, leave the rest free: chance of ice, middle thickness
    for k, lo, hi in (("To", 66, 80), ("Tm", 95, 111), ("fo", .5, 2.), ("fm", .5, 2.), ("wall", 3e-3, 10e-3), ("ki", .2, .5), ("t_end", 900, 2100)):
        o = []
        for v in (lo, hi): q = {a: b[:1500].copy() for a, b in p.items()}; q[k][:] = v; r = run(q, dt=2.); o.append(dict(at=v, chance=round(float((r["s"] > 1e-5).mean()), 2), middle_mm=round(float(np.median(r["s"]))*1e3, 2)))
        pin[k] = o
    R["one_input_held_at_each_end"] = pin; q = {a: b[:1500] for a, b in p.items()}; R["impurity_mole_fraction"] = {str(x): dict(freezing_point_K=round(float(r["Tf"]), 2), chance=round(float((r["s"] > 1e-5).mean()), 3), middle_mm=round(float(np.median(r["s"]))*1e3, 2)) for x in (0., .01, .03, .05) for r in [run(q, impurity=x, dt=2.)]}
    R["pressure"] = dict(melting_line_bar_per_K=round(CLAP, 1), shift_K_3_bar=round((3-PT)/CLAP, 3), shift_K_5_bar=round((5-PT)/CLAP, 3)); r, c, m, k, b_ = prop("ch4", 97.); gr = G*b_*12.3*L_**3*(r/m)**2; pr = m*c/k; z = 1+.494*pr**(2/3); u = 1.185*m/r/L_*gr**.5*z**-.5; de = L_*.565*gr**-.1*pr**(-8/15)*z**.1; fl = .1463*u*de*np.pi*D_
    R["stirring_in_the_pipe"] = dict(wall_layer_flow_m3_s=round(float(fl), 2), pipe_turned_over_every_s=round(float(VOL/fl)), top_to_bottom_K=round(float(am*12.3**(4/3)*AW/(r*c*fl)), 1), note="Eckert and Jackson's turbulent layer; far beyond the sizes it was measured at", methane_gets_denser_pct_per_K=round(float(b_)*100, 2))
    R["steps_check"] = dict(chance_dt_2s=round(float((run(q, dt=2.)["s"] > 1e-5).mean()), 3), chance_dt_1s=round(float((base["s"][:1500] > 1e-5).mean()), 3), middle_mm=[round(float(np.median(run(q, dt=2.)["s"]))*1e3, 3), round(float(np.median(base["s"][:1500]))*1e3, 3)]); R["seconds"] = round(time.time()-t0)
    json.dump(R, open(f"{H}/second.json", "w"), indent=1); print(json.dumps(R, indent=1))
