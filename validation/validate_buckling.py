"""Cylinder buckling: classical theory in two codes, then the NASA SP-8007 design rule against NACA tests, with and without internal pressure."""
import sys, os, csv, json; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../analysis/lib"))
import numpy as np, shellbuck as sb, fenrun
E, nu = 10.5e6*6894.757, .33; IN = .0254; R_, t_ = 15.01245*IN, .0249*IN; rows = lambda f: [r for r in csv.reader(l for l in open(f"{H}/data/{f}") if l[0] != "#")][1:]
if __name__ == "__main__":
    cl = sb.classical(E, nu, R_, t_); C = [sb.ccx(E, nu, R_, t_, n) for n in (4, 6, 8)]; F = fenrun.call("fenbuck.py", sb.fen_specs(E, nu, R_, t_)); n = E*t_/R_; out = dict(perfect=dict(hand=cl/n, calculix=[c[0]/n for c in C], calculix_elements=[c[1] for c in C], fenicsx=[f/n for f in F], unit="stress x R/(E t)"))
    print(out["perfect"]); T = []
    for p, s in rows("lo_crate_schwartz_1951_table1.csv"):
        p, s = float(p), float(s); rt = R_/t_; d = .6*sb.knock(rt)*(.605/.6)+sb.dgamma(p*E/rt**2, E, rt); T.append([p, s, round(d, 3), round(d/s, 2), round(s/(cl/n), 2)])
    out["pressurised_tests"] = dict(columns=["pbar", "test", "SP-8007 rule", "rule/test", "test/perfect"], rows=T); [print(x) for x in T]
    L = []
    for rt, se in rows("lundquist_1933_fig9.csv"): rt, se = float(rt), float(se); d = .605*sb.knock(rt); L.append([rt, round(se*rt, 3), round(d, 3), round(d/(se*rt), 2)])
    q = np.array(L); out["unpressurised_tests"] = dict(columns=["r/t", "test", "SP-8007 rule", "rule/test"], rows=L, rule_over_test_mean=float(q[:, 3].mean()), max=float(q[:, 3].max()), min=float(q[:, 3].min()), unsafe_count=int((q[:, 3] > 1).sum()), n=len(L), test_over_perfect_min=float((q[:, 1]/.605).min()), test_over_perfect_max=float((q[:, 1]/.605).max()))
    print({k: v for k, v in out["unpressurised_tests"].items() if k != "rows"}); json.dump(out, open(f"{H}/buckling.json", "w"), indent=1)
