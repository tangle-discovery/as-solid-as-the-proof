"""Quick versions of the slow parts, one case saved at a time: python sweep.py alone | spacing | shapes | pressure. Fewer wave numbers tried, shorter series; checked against run.py where both exist.
The search once started at 7 waves round the hull and missed the weakest shape, 6 waves, for two walls at 3 bar. It now starts at 2; all 90 cases were rerun and two moved."""
import json, os, sys; import run; from shell import *; q, BAR, H = run.q, run.BAR, run.H; o = []; f = f"{H}/parts/{sys.argv[1]}.json"
def case(d, p, L, cell=None, mus=None, kmax=3., sh=None):
    c = cell or q*L; s, m, ph = Shell(d, c, BAR(p), kmax=kmax, **({"shape": run.SH[sh]} if sh else {})).strength(phis=(0.,) if cell else (0., math.pi), mus=np.geomspace(.033, .42, 13) if mus is None else mus)
    o.append(dict(depth=d, bar=p, spacing_m=L, strength=round(float(s), 5), waves_round=round(float(m*q*4.5), 1), phase=round(ph/math.pi, 2), **({"shape": sh} if sh else {}))); json.dump(dict(rows=o, solves=COUNT[0]), open(f, "w"), indent=0); print(o[-1], flush=True)
if sys.argv[1] == "alone":
    for d in (.5, .25):
        for p in (0, 6, 1, 2, 4): case(d, p, None, cell=130., kmax=2.5, mus=np.geomspace(.033, .40, 12))
if sys.argv[1] == "spacing":
    for d, p in ((1., 0), (2., 0), (.25, 0), (1., 1)):
        for L in (1.834, .4, .55, .7, .85, 1., 1.2, 1.5, 2.2, 2.7, 3.3, 4., 5., 6., 8.): case(d, p, L)
if sys.argv[1] == "shapes":
    for n in run.SH:
        for p in (0, 6): case(1., p, None, cell=130., kmax=2.5, mus=np.geomspace(.033, .40, 12), sh=n)
if sys.argv[1] == "pressure":                    # how fast pressure ends the talk between seams; 1.834 m against alone
    for p in (.05, .2, .5, 1.5, 3.):
        for d in (1., 2.): case(d, p, 1.834); case(d, p, None, cell=110., kmax=2.5, mus=np.geomspace(.033, .40, 12))
