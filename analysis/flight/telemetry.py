"""Flight 12 as its own broadcast showed it: which readings the flight is fitted to, and which are kept back to test it.
The split was written down before any fit was run, and is locked in split_f12.json. python telemetry.py prints it."""
import json, os; H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(f"{H}/telemetry_f12.json")); EV = D["events"]
PAD_KM = .1                                          # the height reads 0.1 km on the pad
S = json.load(open(f"{H}/split_f12.json")); KEY = {(v, c, u): k for k in ("held", "fit", "check") for v, c, u in S[k]}
def rows():
    """(clock + 0.5 s, vehicle, speed m/s or None, height km or None, use). use: fit, held (clear, kept back before the first fit), check (partly hidden), or later (arrived after the fit began)."""
    return [(p["clock_s"]+.5, p["vehicle"], None if p["speed_kmh"] is None else p["speed_kmh"]/3.6, None if p["altitude_km"] is None else max(0., p["altitude_km"]-PAD_KM), KEY.get((p["vehicle"], p["clock_s"], p["url"]), "later"))
            for p in D["points"] if p["clock_s"] > 0 and (p["speed_kmh"] is not None or p["altitude_km"] is not None)]
def ring(v): return [(p["clock_s"]+.5, *p["propellant_bars"][v], p["legible"]) for p in D["points"] if p["propellant_bars"] and v in p["propellant_bars"]]
if __name__ == "__main__": [print(f"{t:7.1f} {v:8s} {'' if s is None else round(s*3.6):>6} km/h {'' if z is None else round(z, 1):>5} km  {u}") for t, v, s, z, u in rows()]
