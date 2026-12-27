"""Check seen.json (which seconds of Flight 12 a public picture shows) and
telemetry_f12.json (the figures read off those pictures).

Run: python3 analysis/flight/check_seen.py [file] [--net]
--net also asks each picture address whether it answers.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def problems(d):
    bad = []
    start, end = d["start_s"], d["splash_s"]
    last = start
    for n, v in enumerate(d["intervals"]):
        tag = "interval %d (%s to %s)" % (n, v.get("from_s"), v.get("to_s"))
        a, b = v["from_s"], v["to_s"]
        if not a < b:
            bad.append(tag + ": does not run forward")
        if a < last:
            bad.append(tag + ": out of order or overlaps the one before")
        if a < start or b > end:
            bad.append(tag + ": outside the flight")
        last = max(last, b)
        if v["what"] not in ("ship", "booster", "both"):
            bad.append(tag + ": what is " + repr(v["what"]))
        if v["grade"] not in ("A", "B", "C"):
            bad.append(tag + ": grade is " + repr(v["grade"]))
        for k in ("camera", "says", "title"):
            if not v.get(k):
                bad.append(tag + ": no " + k)
        if not str(v.get("url", "")).startswith("https://"):
            bad.append(tag + ": no url")
        if not v.get("quote") and not str(v.get("image", "")).startswith("https://"):
            bad.append(tag + ": neither a quote nor a picture")
        times = [f["clock_s"] for f in v.get("frames", [])]
        if any(not a <= t <= b for t in times):
            bad.append(tag + ": a picture lies outside it")
        # An unseen stretch inside an interval may not exceed the 5 s picture
        # spacing (6 with rounding), except where the clock itself is in doubt.
        if v["grade"] != "C" and "error_s" not in v:
            edge = [a] + sorted(times) + [b]
            gap = max(y - x for x, y in zip(edge, edge[1:]))
            if gap > 6:
                bad.append(tag + ": %g s with no picture" % gap)
    if re.search(r"/home/|/Users/|@[a-z]+\.[a-z]", json.dumps(d)):
        bad.append("a private path or address is in the file")
    return bad


def telemetry_problems(d):
    bad = []
    last = -1e9
    for n, p in enumerate(d["points"]):
        tag = "point %d (%s s, %s)" % (n, p.get("clock_s"), p.get("vehicle"))
        for k in ("clock_s", "clock_error_s", "vehicle", "speed_kmh", "altitude_km",
                  "engines_lit", "propellant_bars", "url", "legible", "read_by"):
            if k not in p:
                bad.append(tag + ": no field " + k)
        if p["clock_s"] < last:
            bad.append(tag + ": out of order")
        last = p["clock_s"]
        if p["vehicle"] not in ("ship", "booster") or p["legible"] not in ("clear", "partly"):
            bad.append(tag + ": vehicle or legible has an unknown word")
        if not str(p["url"]).startswith("https://"):
            bad.append(tag + ": no picture address")
        for k, hi in (("speed_kmh", 30000), ("altitude_km", 300), ("engines_lit", 33)):
            if p[k] is not None and not 0 <= p[k] <= hi:
                bad.append(tag + ": %s is %r" % (k, p[k]))
        for v, (x, e) in (p["propellant_bars"] or {}).items():
            if not (0 <= x <= 1 and 0 < e < 1):
                bad.append(tag + ": ring for " + v + " is not a part of 1 with an error")
        r = p.get("speed_range_kmh")
        if r and (p["speed_kmh"] is not None or r[0] > r[1]):
            bad.append(tag + ": a range goes with an empty speed, low then high")
    # Two pictures of one second may differ by what the vehicle gains in it.
    c = [p for p in d["points"] if p["legible"] == "clear" and p["speed_kmh"] is not None]
    for a, b in zip(c, c[1:]):
        if a["vehicle"] == b["vehicle"] and b["clock_s"] - a["clock_s"] <= 5:
            if abs(b["speed_kmh"] - a["speed_kmh"]) > 40 * (b["clock_s"] - a["clock_s"] + 1):
                bad.append("the speed jumps between %s and %s s" % (a["clock_s"], b["clock_s"]))
    if re.search(r"/home/|/Users/|@[a-z]+\.[a-z]", json.dumps(d)):
        bad.append("a private path or address is in the telemetry file")
    return bad


def main():
    args = [a for a in sys.argv[1:] if a != "--net"]
    with open(args[0] if args else os.path.join(HERE, "seen.json")) as f:
        d = json.load(f)
    bad = problems(d)
    with open(os.path.join(HERE, "telemetry_f12.json")) as f:
        t = json.load(f)
    bad += telemetry_problems(t)
    if "--net" in sys.argv:
        import urllib.request
        for u in sorted({f["image"] for v in d["intervals"] for f in v["frames"]}):
            try:
                r = urllib.request.Request(u, method="HEAD", headers={"User-Agent": "evidence-check/1.0"})
                ok = urllib.request.urlopen(r, timeout=40).status == 200
            except Exception as e:
                ok = False
                u += " " + str(e)
            if not ok:
                bad.append("no answer: " + u)
    for b in bad:
        print("BAD", b)
    seen = {w: sum(v["to_s"] - v["from_s"] for v in d["intervals"] if v["what"] in (w, "both")) for w in ("ship", "booster")}
    print("%d intervals; ship seen %g s, booster %g s, of %g" % (len(d["intervals"]), seen["ship"], seen["booster"], d["splash_s"] - d["start_s"]))
    print("%d readings, %d of them clear" % (len(t["points"]), sum(p["legible"] == "clear" for p in t["points"])))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
