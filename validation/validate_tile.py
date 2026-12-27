"""Shuttle flight STS-5: published heating on the lower wing in, tile surface and aluminium skin temperatures out, against flight thermocouples. Two codes."""
import sys, os, json, csv; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "../analysis/thermal"), os.path.join(H, "../analysis/lib")]
import numpy as np, tile1d, fenrun; from common import atmosphere
D = [r for r in csv.reader(l for l in open(f"{H}/data/sts5_ws240_bay3.csv") if l[0] != "#")][1:]; g = lambda k: np.array([(float(r[1]), float(r[2])) for r in D if r[0] == k]).T
tq, q = g("q_kWm2"); ta = np.array([0, 100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1821])   # altitude and speed read from figure 2, page 17
za = np.array([122, 105, 88, 76, 74, 72, 71, 69, 65, 60, 54, 50, 43, 36, 29, 22, 14, 6, 0])*1e3; va = np.array([7400, 7450, 7450, 7450, 7400, 7100, 6800, 6300, 5700, 4900, 4000, 3000, 2200, 1500, 1000, 700, 400, 200, 90.])
A = [atmosphere(z) for z in za]; pa = np.array([(a[1]+.83*.5*a[0]*v*v)/101325 for a, v in zip(A, va)])
tt = np.arange(0, 3000, 5.); Q = np.interp(tt, tq, q)*1e3; PA = np.interp(tt, ta, pa); LAY = [("LI900", .0450), ("NOMEX", .0041)]; SK = lambda mm: 2780*900*mm/1e3; T0 = 273.15-17; TS = 300.
def fv(mm=3., n=40, dt=1.): return tile1d.march(tt, Q, PA, LAY, SK(mm), T0, dt=dt, n=n, Tsky=TS)
def fe(n=24, dt=2., mm=3.):
    pr = {m: {k: (v.tolist() if hasattr(v, "tolist") else v) for k, v in tile1d.mat(m).items() if k not in ("k", "cp")} for m, _ in LAY}
    return dict(props=pr, layers=LAY, n=n, dt=dt, t=tt.tolist(), tend=2990., q=Q.tolist(), patm=PA.tolist(), skin=SK(mm), T0=T0, eps=.85, Tsky=TS)
if __name__ == "__main__":
    F = [fv(n=k) for k in (20, 40, 80)]; E = [np.array(x) for x in fenrun.call("fentile.py", [fe(12), fe(24)])]; ts, Ts = g("Tsurf_C"); tk, Tk = g("Tskin_C"); R = {}
    for nm, o in (("finite_volume", F[-1]), ("fenicsx", E[-1])):
        d = np.interp(ts, o[:, 0], o[:, 1])-273.15-Ts; w = tk <= 1821; e = np.interp(tk, o[:, 0], o[:, 2])-273.15-Tk
        R[nm] = dict(surface_rms_C=float(np.sqrt((d**2).mean())), surface_worst_C=float(d[np.argmax(abs(d))]), surface_peak_C=float(o[:, 1].max()-273.15), surface_peak_flight_C=float(Ts.max()), skin_rms_to_touchdown_C=float(np.sqrt((e[w]**2).mean())), skin_worst_to_touchdown_C=float(e[w][np.argmax(abs(e[w]))]), skin_peak_C=float(o[:, 2].max()-273.15), skin_peak_flight_C=float(Tk.max()), skin_error_at_2900s_C=float(e[-1]))
        print(nm, R[nm])
    R["table_surface"] = [[float(a), float(b), round(float(np.interp(a, F[-1][:, 0], F[-1][:, 1])-273.15), 1), round(float(np.interp(a, E[-1][:, 0], E[-1][:, 1])-273.15), 1)] for a, b in zip(ts, Ts)]
    R["table_skin"] = [[float(a), float(b), round(float(np.interp(a, F[-1][:, 0], F[-1][:, 2])-273.15), 1), round(float(np.interp(a, E[-1][:, 0], E[-1][:, 2])-273.15), 1)] for a, b in zip(tk, Tk)]
    R["mesh"] = dict(fv_cells=[20, 40, 80], fv_skin_peak_C=[float(f[:, 2].max()-273.15) for f in F], fv_surface_peak_C=[float(f[:, 1].max()-273.15) for f in F], fe_elements=[12, 24], fe_skin_peak_C=[float(f[:, 2].max()-273.15) for f in E], fe_surface_peak_C=[float(f[:, 1].max()-273.15) for f in E])
    R["skin_thickness_effect"] = {f"{m} mm": round(float(fv(m)[:, 2].max()-273.15), 1) for m in (2., 3., 4.5)}; R["assumed"] = "aluminium skin with stringers as 3.0 mm effective (not stated in the report); Nomex felt stands in for the strain pad"
    print(R["mesh"], R["skin_thickness_effect"]); json.dump(R, open(f"{H}/tile.json", "w"), indent=1)
