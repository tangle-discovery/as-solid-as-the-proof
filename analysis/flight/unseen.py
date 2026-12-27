"""How well does the fixed flight path meet readings it never saw? python3 analysis/flight/unseen.py [--write]"""
import json, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; T = json.load(open(H/"trajectory.json")); U = json.load(open(H/"unseen.json"))["points"]; LAG = 2.64  # s, height figure behind speed figure (results.json)
def at(k, x):
    t = T["t_s"]; i = next(i for i in range(1, len(t)) if t[i] >= x); u = (x-t[i-1])/(t[i]-t[i-1]); return T[k][i-1]+u*(T[k][i]-T[k][i-1])
rows = []
for p in U:
    c = p["clock_s"]; v = [at("speed_mps", c+e)*3.6 for e in (0, .5, 1)]; h = [at("alt_km", c+e-LAG) for e in (0, .5, 1)]
    rows.append(dict(clock_s=c, legible=p["legible"], broadcast_kmh=p["speed_kmh"], ours_kmh=round(v[1]), ours_within_the_second_kmh=[round(v[0]), round(v[2])], inside_the_second=round(v[0]) <= p["speed_kmh"] <= round(v[2]), broadcast_km=p["altitude_km"], ours_km=round(h[1], 2)))
climb = [r for r in rows if r["clock_s"] < 100]
o = dict(what="our fixed path against broadcast readings it never saw", label="computed against measured", script="analysis/flight/unseen.py", rows=rows, climb_worst_speed_miss_kmh=max(abs(r["ours_kmh"]-r["broadcast_kmh"]) for r in climb), climb_worst_height_miss_km=round(max(abs(r["ours_km"]-r["broadcast_km"]) for r in climb), 2), climb_inside_the_second=f"{sum(r['inside_the_second'] for r in climb)} of {len(climb)}",
  note="The clock shows whole seconds, so a reading may be up to a second older than it looks. The late reading at T+9:46 is after the engines stopped, two seconds before one the path did use, so it proves little.")
print(json.dumps(o, indent=1))
if "--write" in sys.argv: json.dump(o, open(H/"unseen_results.json", "w"), indent=1)
