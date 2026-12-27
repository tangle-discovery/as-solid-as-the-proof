"""Build one module and check it. From the top folder: python -m rebuild.run <module>. Each rebuild/parts/<module>.py has def build(m): ... m.add(...)"""
import importlib, sys, time, numpy as np
from . import kit as K
def main(n):
    t = time.time(); m = K.Module(n); importlib.import_module(f"rebuild.parts.{n}").build(m); J = m.save(); lo, hi = np.full(3, 1e9), np.full(3, -1e9); bad = []
    for p in m.parts:
        c = np.array([p["v"].min(0), p["v"].max(0)]); q = np.array([(c[i, 0], c[j, 1], c[k, 2], 1) for i in (0, 1) for j in (0, 1) for k in (0, 1)]); w = np.einsum("nij,kj->nki", p["at"], q)[..., :3].reshape(-1, 3); lo, hi = np.minimum(lo, w.min(0)), np.maximum(hi, w.max(0))
        if not K.closed(p["f"]): bad.append(p["name"]+" NOT CLOSED")
        if K.volume((p["v"].astype(float), p["f"])) <= 0: bad.append(p["name"]+" inside out")
    tri = sum(j["tri"]*j["n"] for j in J); print(f"{n}: {sum(j['n'] for j in J):,} pieces, {len({j['name'] for j in J})} kinds, {sum(j['tri'] for j in J):,} stored triangles, {tri:,} placed; box {lo.round(2).tolist()} to {hi.round(2).tolist()}; {time.time()-t:.0f} s"); print("PROBLEMS:", bad[:20] if bad else "none")
if __name__ == "__main__": [main(a) for a in sys.argv[1:]]
