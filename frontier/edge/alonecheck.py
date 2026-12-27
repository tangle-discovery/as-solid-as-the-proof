"""Is "one dent alone" really alone? Same dent, longer cell, and neighbours in step or in opposition. If alone, none of it matters."""
import json, os; from shell import *; import run; H = os.path.dirname(os.path.abspath(__file__)); o = []
for d, n in ((1., 19.), (2., 12.2)):
    for cell in (100., 150.):
        for ph in (0., math.pi):
            s, mu, _ = Shell(d, cell, 0., kmax=2.5).strength(phis=(ph,), mus=n/(run.q*4.5)*np.geomspace(.8, 1.25, 5)); o.append(dict(depth=d, bar=0, seam_far_away_m=round(cell/run.q, 1), phase=round(ph/math.pi), strength=round(float(s), 4), waves_round=round(float(mu*run.q*4.5), 1))); print(o[-1], flush=True)
json.dump(o, open(f"{H}/alonecheck.json", "w"), indent=1)
