"""Pressurised cylinder with a radial mismatch at a girth joint: NASA strain gauges against hand theory, CalculiX and FEniCSx."""
import sys, os, csv, json; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "../analysis/lib"), H]
import numpy as np, ccxaxi, axigeo, fenrun; from hand_mismatch import run as hand
IN = .0254; PSI = 6894.757; R, t, e, p, E, nu = 6*IN, .08*IN, .048*IN, 100*PSI, 10.6e6*PSI, 1/3; S = p*R/t; L = 6*IN
D = [r for r in csv.reader(l for l in open(f"{H}/data/bizon_morgan_1966_fig9a.csv") if l[0] != "#")][1:]
rb = R-e/2; end = p*(rb-t/2)**2/((rb+t/2)**2-(rb-t/2)**2)
def pick(faces):
    out = []
    for f, c, x, y in D:
        x = float(x)*IN; k = "pin" if f == "inner" else ("outer_a" if x < 0 else "outer_b"); z, S4 = faces(k, x)
        o = np.argsort(z); z, S4 = z[o], S4[o]; i = 2 if c == "hoop" else 1; out.append(np.interp(x, z, S4[:, i])/S)
    return np.array(out)
def ccx(m):
    X, BD, U, SS, n = ccxaxi.run(axigeo.mismatch, (m, R, t, e, L), E, nu, p, end=("end", end))
    def f(k, x):
        ids = np.unique(BD[k]); ids = ids[(X[ids, 1] < -1e-9) if x < 0 else (X[ids, 1] > 1e-9)]; return X[ids, 1], SS[ids]
    return pick(f), n
def fen(ms):
    o = fenrun.call("fenaxi.py", [dict(geo="mismatch", args=[m, R, t, e, L], E=E, nu=nu, p=p, nlgeom=False, end=["end", end]) for m in ms]); r = []
    for q in o:
        def f(k, x):
            a = np.array(q["faces"][k]); a = a[(a[:, 1] < -1e-9) if x < 0 else (a[:, 1] > 1e-9)]; return a[:, 1], a[:, 2:6]
        r.append((pick(f), q["cells"]))
    return r
if __name__ == "__main__":
    y = np.array([float(d[3]) for d in D]); ps, _ = hand(True); h = []
    for f, c, x, _ in D:
        x = float(x); q = ps[0] if x < 0 else ps[1]; h.append(q.stress(np.array([abs(x)]))[("mer_" if c[0] == "m" else "hoop_")+("in" if f == "inner" else "out")][0]*1/(100*6/.08))
    C = [ccx(m) for m in (2, 4, 8)]; F = fen((2, 4)); M = {"hand": np.array(h), "calculix": C[-1][0], "fenicsx": F[-1][0]}; R_ = {}
    for k, v in M.items():
        d = v-y; w = int(np.argmax(abs(d))); R_[k] = dict(rms=float(np.sqrt(np.mean(d**2))), mean=float(d.mean()), worst=float(d[w]), worst_at=D[w][:3]); print(k, R_[k])
    ref = C[-1][0]; R_["calculix_mesh_max_change"] = [float(abs(c[0]-ref).max()) for c in C[:-1]]; R_["fenicsx_mesh_max_change"] = float(abs(F[0][0]-F[1][0]).max()); R_["codes_max_gap"] = float(abs(F[1][0]-ref).max()); R_["elements"] = dict(ccx=[c[1] for c in C], fenicsx=[f[1] for f in F])
    R_["unit"] = "stress / membrane hoop stress"; R_["points"] = len(D)
    R_["table"] = [[*d, *(round(float(M[k][i]), 3) for k in M)] for i, d in enumerate(D)]
    json.dump(R_, open(f"{H}/mismatch.json", "w"), indent=1); print({k: v for k, v in R_.items() if "mesh" in k or "gap" in k or k == "elements"})
