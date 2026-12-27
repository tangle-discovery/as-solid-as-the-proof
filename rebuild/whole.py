"""Put the whole machine together and look for trouble. From the top folder: python -m rebuild.whole [--build]
Counts every placed piece. Finds pieces that touch nothing (floating) by their boxes, and places where two modules stand in the same 6 cm of space."""
import json, pathlib, subprocess, sys, collections, numpy as np
from .kit import OUT, closed
W = OUT/"mod"; HERE = pathlib.Path(__file__).resolve().parent
def main():
    names = sorted(p.stem for p in (HERE/"parts").glob("*.py") if p.stem != "__init__")
    if "--build" in sys.argv:
        for n in names:
            r = subprocess.run([sys.executable, "-m", "rebuild.run", n], cwd=HERE.parent, capture_output=True, text=True); print(r.stdout.strip() or (n+" FAILED: "+r.stderr.strip()[-300:]))
    lo, hi, tag, tot, tri, kinds, grades, occ = [], [], [], {}, 0, set(), collections.Counter(), {}
    for n in names:
        if not (W/f"{n}.npz").exists(): print(f"{n:16s} not built"); continue
        Z = np.load(W/f"{n}.npz"); J = json.loads((W/f"{n}.json").read_text()); tot[n] = sum(j["n"] for j in J); cells = {}
        for i, j in enumerate(J):
            v, at = Z[f"{i}v"], Z[f"{i}a"]
            if not len(v) or not len(at): print("EMPTY PART:", n, j["name"]); continue
            tri += j["tri"]*j["n"]; kinds.add((n, j["name"])); grades[j["grade"]] += j["n"]; c = np.array([v.min(0), v.max(0)]); q = np.array([(c[a, 0], c[b, 1], c[d, 2], 1) for a in (0, 1) for b in (0, 1) for d in (0, 1)]); w = np.einsum("nij,kj->nki", at, q)[..., :3]; lo.append(w.min(1)); hi.append(w.max(1)); tag += [(n, j["name"])]*len(at)
            s = v[:: max(1, len(v)//14)]; p = np.einsum("nij,kj->nki", at, np.c_[s, np.ones(len(s))])[..., :3].reshape(-1, 3); p = p[(np.hypot(p[:, 0], p[:, 1]) < 40)]; k = np.unique(np.floor(p/.06).astype(np.int64)@np.array([1, 100003, 10000600009]))
            for x in k.tolist(): cells.setdefault(x, j["name"])
        occ[n] = cells
    lo, hi = np.vstack(lo)-.004, np.vstack(hi)+.004; print("\n".join(f"{n:16s}{c:8,}" for n, c in tot.items())); print(f"{'all':16s}{len(tag):8,} pieces, {len(kinds)} kinds, {tri:,} triangles; grades {dict(grades)}")
    big = (hi-lo).max(1) > 60; order = np.argsort(lo[:, 2]); zlo = lo[order, 2]; float_ = collections.Counter()
    for i in np.random.default_rng(1).permutation(len(tag))[:4000]:                       # a sample is enough to find a kind that floats
        a = np.searchsorted(zlo, hi[i, 2], "right"); c = order[:a]; c = c[(hi[c, 2] >= lo[i, 2])]; t = ((lo[c, :2] <= hi[i, :2]) & (hi[c, :2] >= lo[i, :2])).all(1); t = c[t]; t = t[(t != i) & ~big[t]]
        if not len(t): float_[tag[i]] += 1
    print("FLOATING (sampled):", float_.most_common(15) or "none"); P = collections.Counter(); N = list(occ)
    for a in range(len(N)):
        for b in range(a+1, len(N)):
            for x in occ[N[a]].keys() & occ[N[b]].keys(): P[(N[a], occ[N[a]][x], N[b], occ[N[b]][x])] += 1
    print("SHARED SPACE (6 cm cells; contact is fine, hundreds are not):"); [print("  ", c, *k) for k, c in P.most_common(25)]
main()
