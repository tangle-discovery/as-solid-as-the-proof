"""Scores prediction.md. Written and committed before any Flight 13 figure was read. python3 frontier/edge/maxq13/run.py readings.json [--write]"""
import json, math, pathlib, random, sys
import numpy as np
H = pathlib.Path(__file__).resolve().parent; LAG = 2.6; T0, T1 = 25, 95
def rho(h):                                       # textbook air (ISA), h in km
    T = 288.15-6.5*min(h, 11.); p = 101325*(T/288.15)**5.2559*(math.exp(-(h-11)/(29.27e-3*T)) if h > 11 else 1); return p/287.05/T
def peak(t, v, h, lag):
    """Cubic in time through speed, and through height; the height on screen is the true one LAG seconds earlier."""
    if len(set(t)) < 4: return None
    m = np.mean(t); cv = np.polyfit(np.array(t)-m, v, 3); ch = np.polyfit(np.array(t)-m-lag, h, 3); x = np.arange(max(min(t), T0), min(max(t), T1)+.1, .25)
    q = [.5*rho(float(np.polyval(ch, a-m)))*(float(np.polyval(cv, a-m))/3.6)**2/1e3 for a in x]; i = int(np.argmax(q)); return float(x[i]), q[i], 0 < i < len(x)-1
def score(P, n=4000):
    P = [p for p in P if p.get("speed_kmh") is not None and p.get("altitude_km") is not None and T0 <= p["clock_s"] <= T1]
    before = [p for p in P if 36 <= p["clock_s"] <= 52]; after = [p for p in P if 64 <= p["clock_s"] <= 85]
    out = dict(readings_used=len(P), between_036_and_052=len(before), between_104_and_125=len(after))
    if len({p["clock_s"] for p in before}) < 2 or len({p["clock_s"] for p in after}) < 2: return dict(out, verdict="not enough to say")
    t, v, h = ([p[k] for p in P] for k in ("clock_s", "speed_kmh", "altitude_km")); random.seed(1); R = []; inside = 0
    base = peak(t, v, h, LAG)
    for _ in range(n):                            # each reading up to 1 s late, speed good to 1 km/h, height to 0.05 km, lag 2 to 3.3 s
        r = peak([a+random.random() for a in t], [a+random.uniform(-1, 1) for a in v], [a+random.uniform(-.05, .05) for a in h], random.uniform(2., 3.3))
        if r: R.append(r[0]-.5); inside += r[2]
    R.sort(); lo, mid, hi = (round(R[int(len(R)*x)], 1) for x in (.025, .5, .975)); turned = inside/len(R) > .9
    return dict(out, peak_push_at_s=mid, range_95=[lo, hi], push_kPa=round(base[1], 1), rise_and_fall_seen=turned, verdict="won" if 52 <= mid <= 64 and turned else "lost")
if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x[0] != "-"]; J = json.load(open(a[0] if a else H/"readings.json")); r = score(J["points"] if isinstance(J, dict) else J); print(json.dumps(r, indent=1))
    if "--write" in sys.argv: json.dump(r, open(H/"results.json", "w"), indent=1)
