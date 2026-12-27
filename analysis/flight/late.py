"""Was the flight on its published plan? Uses only figures read off the broadcast and a standard atmosphere, not our fitted flight. python3 analysis/flight/late.py [--write]"""
import json, math, pathlib, random, sys
H = pathlib.Path(__file__).resolve().parent; P = json.load(open(H/"telemetry_f12.json")); Q = P["points"]+[p for p in json.load(open(H/"unseen.json"))["points"] if p["legible"] == "clear"]; LAG = 2.64   # s: the height on screen trails the speed on screen (results.json, height_lag_s)
def rho(h, dT=0.):                                # ISA, km; dT = warmer day, same pressure at the ground
    T0 = 288.15+dT; T = T0-6.5*min(h, 11.); p = 101325*(1-6.5*min(h, 11.)/T0)**5.2559*(math.exp(-(h-11)/(29.27e-3*T)) if h > 11 else 1); return p/287.05/T
B = [q for q in Q if q["vehicle"] == "booster" and q["clock_s"] < 100 and q.get("speed_kmh") is not None and q.get("altitude_km") is not None]
def q_at(p, clock, height_shift=0., dT=0., lag=LAG):            # kPa. Climb rate comes from the readings next to it; the true height is the one shown LAG seconds later
    near = sorted((x for x in B if x["altitude_km"] > .5), key=lambda x: abs(x["clock_s"]-p["clock_s"]))[:6]; a = min(near, key=lambda x: x["clock_s"]); b = max(near, key=lambda x: x["clock_s"])
    climb = (b["altitude_km"]-a["altitude_km"])/(b["clock_s"]-a["clock_s"]); return .5*rho(p["altitude_km"]+height_shift+climb*lag, dT)*(p["speed_kmh"]/3.6)**2/1e3
a = next(p for p in B if p["clock_s"] == 43); b = next(p for p in B if p["clock_s"] == 63); c = next(p for p in B if p["clock_s"] == 38); d = next(p for p in B if p["clock_s"] == 48)
acc = (a["speed_kmh"]-c["speed_kmh"])/(a["clock_s"]-c["clock_s"])/3.6; random.seed(1); N = 20000; more = 0; R = []; more48 = 0; R48 = []
for _ in range(N):                                # every reading 0 to 1 s late, height good to 0.05 km, lag 2 to 3.3 s, day 0 to 20 K warmer than standard; from 43 s on, full thrust until 45 s, the most it could be
    u, v = random.random(), random.random(); lag = random.uniform(2., 3.3); dT = random.uniform(0, 20); qa = q_at(a, 0, random.uniform(-.05, .05), dT, lag); t45 = 45-43-u
    v45 = a["speed_kmh"]/3.6+acc*1.1*max(0, t45); h45 = a["altitude_km"]+.21*(lag+max(0, t45)); q45 = .5*rho(h45, dT)*v45**2/1e3; q63 = q_at(b, 0, random.uniform(-.05, .05), dT, lag); more += q63 > q45; R.append(q63/q45); q48 = q_at(d, 0, random.uniform(-.05, .05), dT, lag); more48 += q48 > q45; R48.append(q48/q45)
R.sort(); R48.sort(); ev = P["events"]
out = dict(what="broadcast readings against SpaceX's published timeline", label="computed", script="analysis/flight/late.py",
  speeding_up_at_43_s_m_per_s2=round(acc, 1), pressure_of_air_at_43_s_kPa=round(q_at(a, 0), 1), pressure_of_air_at_63_s_kPa=round(q_at(b, 0), 1), times_the_most_it_could_be_at_45_s=[round(R[int(N*x)], 2) for x in (.025, .5, .975)], chance_63_s_beats_45_s=round(more/N, 3), pressure_of_air_at_48_s_kPa=round(q_at(d, 0), 1), at_48_s_times_the_most_it_could_be_at_45_s=[round(R48[int(N*x)], 2) for x in (.025, .5, .975)], chance_48_s_beats_45_s=round(more48/N, 3),
  tailwind_growth_that_would_undo_48_s_mps=round((R48[N//2]**.5-1)*d["speed_kmh"]/3.6, 1),
  weakest_point="The speed and height at T+1:03 are partly covered by a caption. They come from one picture. The reading at T+0:48 is clear.",
  late_by_s=dict(staging=[ev["separation_s"][0]+.5-144, ev["separation_s"][1]], splashdown=[ev["splash_s"][0]+.5-3926, ev["splash_s"][1]], landing_engines=[ev["flip_ignition_s"][0]+.5-3906, ev["flip_ignition_s"][1]]), planned="SpaceX planned timeline, Flight 12: max Q 45, staging 144, landing flip 3906, splashdown 3926")
print(json.dumps(out, indent=1))
if "--write" in sys.argv: json.dump(out, open(H/"late.json", "w"), indent=1)
