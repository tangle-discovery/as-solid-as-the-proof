import sys, os, csv; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../analysis/lib"))
import numpy as np; from edge import *
E, nu, t = 10.6e6, 1/3, .08; Rm = 6.0; p = 100.; e = .048
def run(linear=False):
    S = p*Rm/t; ps = []
    for R, side, ecc in ((Rm+e/2, -1, e/2), (Rm-e/2, 1, -e/2)):
        N = p*R/2; ps.append(Piece(E, nu, R, t, N, p*R*R/(E*t)*(1-nu/2), p*R, ecc, side, linear))
    solve(ps); return ps, S
if __name__ == "__main__":
    ps, S = run(); d = [r for r in csv.reader(l for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data/bizon_morgan_1966_fig9a.csv")) if l[0] != "#")][1:]
    for f, c, x, y in d:
        x = float(x); q = ps[0] if x < 0 else ps[1]
        k = ("mer_" if c[0] == "m" else "hoop_")+("in" if f == "inner" else "out")
        print(f, c, x, y, round(q.stress(np.array([abs(x)]))[k][0]/S, 3))
