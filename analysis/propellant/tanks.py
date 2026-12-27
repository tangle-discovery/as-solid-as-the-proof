"""How much fits: tank volumes from the CAD's dome positions, three ways, against the official 3,650 t and 1,600 t. Then backwards."""
import sys, os, json; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../lib"))
import numpy as np; from common import *
from scipy.optimize import brentq
SC = "analysis/propellant/tanks.py"; pr = params(); t = pr["skin_t"]; Ri = pr["dia"]/2-t; h = pr["dome_h"]; ht = h-t; rh = pr["ring_h"]
TK = json.load(open(f"{ROOT}/cad/out/placements.json"))["tanks"]; dt_ = pr["transfer_tube_d"]
NIST = {"lox": {60: 1282.48, 66: 1255.70, 70: 1237.52, 76: 1209.86, 80: 1191.12, 90: 1142.77}, "ch4": {92: 449.993, 96: 444.622, 100: 439.164, 106: 430.789, 112: 422.151}}
T_LOX, T_CH4, ULL = 70., 100., .03; rho = {"lox": NIST["lox"][70], "ch4": NIST["ch4"][100]}
dome = 2/3*math.pi*Ri**2*ht       # half-ellipsoid inside volume
def tube_v(a, c, tube, up): return math.pi/4*tube**2*max(0, (c-(-ht if up else ht))-(a-ht+BOT)) if tube else 0
BOT = 1.1      # the main stops this far above the bottom of the aft dome (CAD)
def vols(z, tube, up=False, steps=0):
    """z: aft, common, forward dome edges. Aft dome bulges down, forward dome up. The common dome bulges down as the CAD draws it, or up (the alternative). Methane in the feed main counts as methane."""
    a, c, f = z; A = math.pi*Ri**2; vt = tube_v(a, c, tube, up); s = 1 if up else -1
    if not steps: lox = A*(c-a)+dome*(1+s)-vt; ch4 = A*(f-c)+dome*(1-s)+vt
    else:   # disc by disc
        zz = np.linspace(a-ht, f+ht, steps+1); zm = (zz[1:]+zz[:-1])/2; dz = zz[1]-zz[0]; el = lambda z0: Ri*np.sqrt(np.clip(1-((zm-z0)/ht)**2, 0, 1))
        hull = np.where(zm < a, el(a), np.where(zm > f, el(f), Ri)); top = np.where(zm < c, hull, np.where(zm < c+ht, el(c), 0)) if up else np.where(zm < c, np.sqrt(np.clip(hull**2-np.where(zm > c-ht, el(c), 0)**2, 0, None)), 0)
        lox = (math.pi*top**2*dz).sum()-vt; ch4 = (math.pi*(hull**2-top**2)*dz).sum()+vt
    return lox, ch4
def gmsh_vol(z, tube, up=False):
    import gmsh; a, c, f = z; gmsh.initialize(); gmsh.option.setNumber("General.Verbosity", 0); o = gmsh.model.occ
    def ell(zc):
        s = o.addSphere(0, 0, 0, 1); o.dilate([(3, s)], 0, 0, 0, Ri, Ri, ht); o.translate([(3, s)], 0, 0, zc); return s
    body, _ = o.fuse([(3, o.addCylinder(0, 0, a, 0, 0, f-a, Ri))], [(3, ell(a)), (3, ell(f))])
    if up: low, _ = o.fuse([(3, o.addCylinder(0, 0, a, 0, 0, c-a, Ri))], [(3, ell(a)), (3, ell(c))])
    else: low, _ = o.fuse([(3, o.addCylinder(0, 0, a, 0, 0, c-a, Ri))], [(3, ell(a))]); low, _ = o.cut(low, [(3, ell(c))])
    vt = tube_v(a, c, tube, up); o.synchronize(); vb, vl = sum(o.getMass(*x) for x in body), sum(o.getMass(*x) for x in low); gmsh.finalize(); return vl-vt, vb-vl+vt
def mass(v): return tuple(q*(1-ULL)*rho[k]/1e3 for q, k in zip(v, ("lox", "ch4")))
def main():
    st = {"booster": (TK["b_lox"][0], TK["b_lox"][1], TK["b_ch4"][1], dt_, 3650.), "ship": (TK["s_lox"][0], TK["s_lox"][1], TK["s_ch4"][1], .9, 1600.)}; r = {}; fill = {}
    inp = f"cad/out/placements.json tanks; dome depth {h} m (measured); ullage 3% (assumed); oxygen 70 K, methane 100 K at 4 bar (assumed), densities NIST WebBook (published). The ship dome edges were chosen by the CAD to give 1,600 t near 3.6 to 1, so the ship row is fitted; the booster edges came from the ring log and photos"
    def add(k, v, u="t", l="computed", i=inp): r[k] = (v, u, l, i)
    for s, (a, c, f, tb, off) in st.items():
        z = (a, c, f); v1, v2, v3 = vols(z, tb), vols(z, tb, steps=20000), gmsh_vol(z, tb); m = mass(v1)
        for k, v in (("hand", v1), ("discs", v2), ("gmsh_solid", v3)): add(f"{s}_total_{k}", sum(mass(v)))
        add(f"{s}_official", off, l="published", i="www.spacex.com/vehicles/starship"); add(f"{s}_difference", sum(m)-off); add(f"{s}_difference_pct", 100*(sum(m)/off-1), "%")
        add(f"{s}_lox", m[0]); add(f"{s}_ch4", m[1]); add(f"{s}_lox_m3", v1[0], "m3"); add(f"{s}_ch4_m3", v1[1], "m3"); add(f"{s}_mixture", m[0]/m[1], "-"); vt = tube_v(a, c, tb, False); add(f"{s}_tube_methane", vt*(1-ULL)*rho["ch4"]/1e3)
        no = vols(z, 0); add(f"{s}_mixture_without_tube", mass(no)[0]/mass(no)[1], "-"); u = min(m[0]*(1+1/3.6), m[1]*4.6); add(f"{s}_usable_at_3.6", u)
        alt = mass(vols(z, tb, True)); add(f"{s}_total_common_dome_up", sum(alt), i=inp+"; common dome bulging up instead"); add(f"{s}_mixture_common_dome_up", alt[0]/alt[1], "-", i=inp+"; common dome bulging up instead")
        # backwards
        L = f-a; add(f"{s}_dome_depth_for_official_m", (lambda g: brentq(g, .5, 6) if g(.5)*g(6) < 0 else None)(lambda d: ((math.pi*Ri**2*(c-a)-vt)*rho["lox"]+(math.pi*Ri**2*(f-c)+4/3*math.pi*Ri**2*(d-t)+vt)*rho["ch4"])*(1-ULL)/1e3-off), "m")
        add(f"{s}_extra_tank_height_for_official_m", brentq(lambda x: sum(mass(vols((a, c+x*.72, f+x), tb)))-off, -8, 8), "m", i=inp+"; height shared 72:28 between oxygen and methane")
        cs = brentq(lambda x: (lambda q: q[0]/q[1]-3.6)(mass(vols((a, x, f), tb))), a+1, f-1); add(f"{s}_common_dome_edge_for_3.6_m", cs, "m"); add(f"{s}_common_dome_shift_for_3.6_m", cs-c, "m"); add(f"{s}_total_at_3.6", sum(mass(vols((a, cs, f), tb))))
        add(f"{s}_rings_between_aft_and_forward_domes", L/rh, "rings")
        lo = [sum((1-ul)*x*NIST[k][T_] for x, k, T_ in zip(v1, ("lox", "ch4"), TT))/1e3 for ul, TT in ((.05, (76, 106)), (.02, (66, 92)))]; add(f"{s}_range_density_ullage", [round(x) for x in lo], i="76 K / 106 K / 5% ullage to 66 K / 92 K / 2%")
        fill[f"{s}_lox"] = (v1[0]*(1-ULL)+vt)/(math.pi*Ri**2)+ht*.5; fill[f"{s}_ch4"] = (v1[1]*(1-ULL)-vt)/(math.pi*Ri**2)+ht*.5
    r["fill_heights_m"] = ({k: round(v, 2) for k, v in fill.items()}, "m", "computed", inp); r["nist_density"] = (NIST, "kg/m3", "published", "NIST Chemistry WebBook, isobar 4 bar, webbook.nist.gov/cgi/fluid.cgi (O2 C7782447, CH4 C74828)")
    r = {k: (v[0], v[1], "fitted" if k.startswith("ship_") and v[2] == "computed" else v[2], v[3]) for k, v in r.items()}   # ship dome edges were placed to suit the official figure
    save(os.path.join(H, "results.json"), r, SC)
main()
