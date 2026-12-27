"""Reruns the headline numbers, at most three jobs at once, and fails if any drifts from expected.json. python analysis/check.py [--write]"""
import json, os, subprocess, sys, tempfile, time; from concurrent.futures import ThreadPoolExecutor
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); EX = f"{R}/expected.json"; os.chdir(R)
JOBS = {"flight": ("analysis/flight/trajectory.py --quick", "analysis/flight/quick.json"), "pressure": ("analysis/pressure/tank_stress.py --quick", "analysis/pressure/quick.json"), "buckling": ("analysis/buckling/buckling.py --quick", "analysis/buckling/quick.json"),
        "thermal": ("analysis/thermal/tile_heat.py --quick", "analysis/thermal/quick.json"), "propellant": ("analysis/propellant/tanks.py", "analysis/propellant/results.json"), "tolerances": ("tolerances/stack.py", "tolerances/results.json"),
        "test_weld_mismatch": ("validation/validate_mismatch.py", "validation/mismatch.json"), "test_buckling": ("validation/validate_buckling.py", "validation/buckling.json"), "test_tile": ("validation/validate_tile.py", "validation/tile.json"), "fit": ("cad/check_fit.py", None),
        "edge": ("frontier/edge/run.py --quick", "frontier/edge/quick.json"), "late": ("analysis/flight/late.py --write", "analysis/flight/late.json"), "unseen": ("analysis/flight/unseen.py --write", "analysis/flight/unseen_results.json"),
        "icepipe": ("frontier/edge/icepipe/run.py --write", "frontier/edge/icepipe/results.json")}
FLOOR = (("difference_pct", .1), ("difference", 3.), ("extra_tank_height", .02), ("dome_shift", .02), ("max_change", .001), ("max_gap", .001))   # small leftovers of big numbers get an absolute allowance
def flat(d, p=""):
    if isinstance(d, dict):
        if set(d) >= {"value", "label", "script"}: d = d["value"]; return {p: d} if isinstance(d, (int, float)) and not isinstance(d, bool) else {}
        o = {}; [o.update(flat(v, f"{p}.{k}" if p else k)) for k, v in d.items()]; return o
    return {p: d} if isinstance(d, (int, float)) and not isinstance(d, bool) else {}
def run(n):
    t = time.time(); c, f = JOBS[n]; q = subprocess.run([sys.executable, *c.split()], capture_output=True, text=True); s = time.time()-t
    if q.returncode: return n, s, None, (q.stdout+q.stderr)[-900:]
    v = flat(json.load(open(f))) if f else {}
    if f and f.endswith("quick.json"): os.remove(f)
    return n, s, v, ""
if {"-h", "--help"} & set(sys.argv): sys.exit(print(__doc__))
if "FENICSX_PYTHON" not in os.environ: print("FENICSX_PYTHON is not set: pressure, buckling and thermal need a python that has FEniCSx, and will fail without it.")
t0 = time.time(); got = {}; bad = []
with ThreadPoolExecutor(3) as ex:
    for n, s, v, err in ex.map(run, JOBS):
        print(f"{n:20s} {s:5.0f} s  {'ran' if v is not None else 'FAILED'}", flush=True)
        if v is None: bad.append(f"{n} did not run: {err}")
        else: got[n] = v
if "--write" in sys.argv:
    if bad: sys.exit("\n".join(bad))
    E = {n: {k: dict(value=v, tol=max(abs(v)*(.03 if n in ("tolerances", "test_weld_mismatch", "test_buckling", "test_tile") else .01), 1e-6, next((f for w, f in FLOOR if w in k), 0))) for k, v in d.items()} for n, d in got.items() if d}
    json.dump(E, open(EX, "w"), indent=1); print("wrote expected.json"); sys.exit()
E = json.load(open(EX)); n_ok = 0
for n, d in E.items():
    for k, e in d.items():
        v = got.get(n, {}).get(k)
        if v is None: bad.append(f"{n}: {k} is missing") if n in got else None
        elif not abs(v-e["value"]) <= e["tol"]: bad.append(f"{n}: {k} is {v:.6g}, expected {e['value']:.6g} +- {e['tol']:.2g}")
        else: n_ok += 1
with tempfile.TemporaryDirectory() as d:          # the page's table must be the one these results give
    q = subprocess.run([sys.executable, "analysis/make_gaps.py", d], capture_output=True, text=True)
    if q.returncode: bad.append("make_gaps.py: "+q.stderr[-500:])
    elif open(f"{d}/headline.json").read() != open("analysis/headline.json").read(): bad.append("analysis/headline.json is stale: run python analysis/make_gaps.py")
print(f"{n_ok} numbers hold, {len(bad)} problems, {time.time()-t0:.0f} s"); [print("  BAD", b) for b in bad]; sys.exit(bool(bad))
