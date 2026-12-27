#!/usr/bin/env python3
"""Fetches the two tables that run.py and second.py need, from the NIST Chemistry WebBook, and saves them beside this file.
python3 frontier/edge/icepipe/fetch_nist.py
Liquid methane from 91 to 121 K and liquid oxygen from 60 to 92 K, both at 3 bar, in steps of 1 K: density kg/m3, heat capacity J/(g K), viscosity Pa s, conductivity W/(m K).
The tables are not in this repository because NIST holds the copyright in its standard reference data; ask NIST before you pass them on. Needs the curl command."""
import pathlib, subprocess, urllib.parse
H = pathlib.Path(__file__).resolve().parent; WANT = ("Temperature (K)", "Density (kg/m3)", "Cp (J/g*K)", "Viscosity (Pa*s)", "Therm. Cond. (W/m*K)")
def fetch(name, code, lo, hi):
    q = dict(Action="Data", Wide="on", ID=code, Type="IsoBar", Digits=5, P=3, TLow=lo, THigh=hi, TInc=1, RefState="DEF", TUnit="K", PUnit="bar", DUnit="kg/m3", HUnit="kJ/kg", WUnit="m/s", VisUnit="Pa*s", STUnit="N/m")
    t = subprocess.run(["curl", "-fsS", "-m", "60", "https://webbook.nist.gov/cgi/fluid.cgi?"+urllib.parse.urlencode(q)], capture_output=True, text=True, check=True).stdout; rows = [l.split("\t") for l in t.splitlines() if l.strip()]
    k = [rows[0].index(w) for w in WANT]; seen, out = set(), []
    for l in rows[1:]:
        if l[k[0]] in seen or l[-1].strip() != "liquid": continue
        seen.add(l[k[0]]); out.append([l[i] for i in k])
    if len(out) != hi-lo+1: raise SystemExit(f"{name}: expected {hi-lo+1} rows of liquid, got {len(out)}")
    (H/f"nist-{name}-3bar.tsv").write_text("\n".join("\t".join(r) for r in [list(WANT)]+out)+"\n"); print(f"nist-{name}-3bar.tsv", len(out), "rows")
if __name__ == "__main__": fetch("methane", "C74828", 91, 121); fetch("oxygen", "C7782447", 60, 92)
