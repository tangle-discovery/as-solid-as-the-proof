import json, os, subprocess, tempfile
FEM = os.environ.get("FENICSX_PYTHON", "python"); HERE = os.path.dirname(os.path.abspath(__file__))
def call(script, spec):
    d = tempfile.mkdtemp(prefix="fen"); json.dump(spec, open(f"{d}/s.json", "w")); env = {k: v for k, v in os.environ.items() if k not in ("LD_LIBRARY_PATH", "PYTHONPATH")}; env["OMP_NUM_THREADS"] = os.environ.get("OMP_NUM_THREADS", "2")
    env["PATH"] = os.path.dirname(FEM)+":"+env["PATH"]
    r = subprocess.run([FEM, f"{HERE}/{script}", f"{d}/s.json", f"{d}/o.json"], env=env, capture_output=True, text=True)
    if r.returncode: raise RuntimeError(r.stderr[-2500:])
    o = json.load(open(f"{d}/o.json")); subprocess.run(["rm", "-rf", d]); return o
