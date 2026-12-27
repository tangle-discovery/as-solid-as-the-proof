"""Checks made before any case that bears on the answer. Pass marks are in result.md and were written first."""
import csv, json, math, os, numpy as np; from shell import *; H = os.path.dirname(os.path.abspath(__file__))
def main(quick=False):
    o = {}; v = [Shell(0., 40., P).strength(phis=(0.,))[0] for P in (0, 1, 2, 4, 6.4)]; o["perfect"] = dict(strength=v, passed=all(abs(x-1) < .002 for x in v)); T = []
    for xi in (.05, .16, .45):
        for P in ((0, 6) if quick else (0, 1, 2, 4, 6)):
            h = hutch29(xi, P); S = Shell(0, 2*math.pi, P, nu=1/3, wave=xi, kmax=5); G = np.geomspace(.1, 2, 24); one = S.strength(phis=(math.pi,), modes=(-1, 0), mus=G)[0]; full = S.strength(phis=(0., math.pi/2, math.pi), mus=G)[0]; T.append([xi, P, h, one, full])
    o["hutchinson"] = dict(columns=["wave height, walls", "pressure number", "his equation 29", "ours, his one wave", "ours, all waves"], rows=T, passed_same=all(abs(r[3]/r[2]-1) < .01 for r in T), passed_limit=all(r[4] <= r[2]*1.01 for r in T))
    R = [(float(a), float(b)) for a, b in list(csv.reader(l for l in open(f"{H}/../../validation/data/lo_crate_schwartz_1951_table1.csv") if l[0] != "#"))[1:]]; nu = .33; c = math.sqrt(3*(1-nu*nu)); f = lambda d, P: Shell(d, 40., P, nu=nu, shape=lambda k: dentA(k, nu=nu), kmax=4).strength(phis=(0.,))[0]; lo, hi = .3, 1.5   # strength falls with depth only up to about 1.5 walls; take the shallowest dent that fits
    for _ in range(10): m = (lo+hi)/2; lo, hi = (m, hi) if f(m, 0) > R[0][1]*c else (lo, m)
    d = (lo+hi)/2; N = [[p, b*c, f(d, p*c)] for p, b in R]; o["naca1027"] = dict(columns=["pressure (p/E)(R/t)^2", "test / perfect", "ours"], rows=N, fitted_depth_walls=d, worst=max(abs(r[2]/r[1]-1) for r in N[1:]), passed=all(abs(r[2]/r[1]-1) < .2 for r in N[1:]))
    # extra, added after the NACA check failed, no pass mark: D.V.L. aluminium cylinders, read by eye from Hutchinson figure 7 (scan 27)
    V = [(0, .20), (0, .37), (.21, .49), (.45, .57), (.71, .62), (.81, .63), (1.27, .70), (1.5, .79), (1.68, .69), (2., .685), (2.45, .73)]; m0 = (V[0][1]+V[1][1])/2; g = lambda d, P: Shell(d, 40., P, kmax=4).strength(phis=(0.,))[0]; lo, hi = .3, 1.5
    if not quick:
        for _ in range(9): m = (lo+hi)/2; lo, hi = (m, hi) if g(m, 0) > m0 else (lo, m)
        o["dvl_extra"] = dict(columns=["pressure number", "test / perfect", "ours"], rows=[[a, b, round(g(lo, a), 3)] for a, b in V], fitted_depth_walls=lo)
    return o
if __name__ == "__main__":
    o = main(); o["solves"] = COUNT[0]; json.dump(o, open(f"{H}/validation.json", "w"), indent=1)
    print(o["perfect"]); [print([round(x, 4) for x in r]) for r in o["hutchinson"]["rows"]]; print(o["hutchinson"]["passed_same"], o["hutchinson"]["passed_limit"]); [print([round(x, 3) for x in r]) for r in o["naca1027"]["rows"]]; print({k: o["naca1027"][k] for k in ("fitted_depth_walls", "worst", "passed")}, COUNT); print(o.get("dvl_extra"))
