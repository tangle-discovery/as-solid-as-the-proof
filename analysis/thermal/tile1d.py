"""Code one: 1D transient conduction, implicit finite volumes, layered wall with temperature- and pressure-dependent properties (properties.json).
Outer face: heating in, radiation out. Inner face: thin metal skin, insulated behind. Also the shared wall definitions for code two."""
import json, os, math, sys
import numpy as np; from scipy.linalg import solve_banded
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../lib")); PR = json.load(open(os.path.join(H, "properties.json")))
SIG = 5.670374e-8; KU, CU, RU = 1.730735, 4186.8, 16.018463   # Btu/ft hr R, Btu/lbm R, lbm/ft3 to SI
def mat(name):
    m = PR[name]; ps = PR["p_atm"]; Tk = np.array(m.get("kT_R", m["T_R"]))/1.8; tab = np.array([m["k"][str(p) if p not in (0,) else "0"] for p in ps])*KU; lp = np.log10(np.maximum(ps, 1e-5))
    Tc, cp = np.array(m["Tc_R"])/1.8, np.array(m["cp"])*CU
    def k(T, patm):
        w = np.array([np.interp(np.log10(max(patm, 1e-5)), lp, tab[:, j]) for j in range(tab.shape[1])]); return np.interp(T, Tk, w)
    return dict(rho=m["rho_lbft3"]*RU, k=k, cp=lambda T: np.interp(T, Tc, cp), Tk=Tk, tab=tab, lp=lp, Tc=Tc, cpt=cp)
def march(t, q, patm, layers, skin, T0, eps=.85, Trec=None, dt=1., n=40, tend=None, Tsky=0., keep=()):
    """layers: [(material, thickness)] outside in; skin: (rho*c*thickness J/m2K). q in W/m2 at times t; cold-wall if Trec given."""
    L = sum(h for _, h in layers); dx, M = [], []
    for m, h in layers: k_ = max(3, int(round(n*h/L))); dx += [h/k_]*k_; M += [m]*k_
    dx = np.array(dx); N = len(dx); T = np.full(N+1, float(T0)); Ts = float(T0); out = []; prof = {}; ms = list(dict.fromkeys(M)); mk = [np.array([a == b for b in M]) for a in ms]; MM = {a: mat(a) for a in ms}
    tn = t[0]; tend = tend or t[-1]; out.append((tn, Ts, T[-1]))
    while tn < tend-1e-9:
        tn += dt; Q = float(np.interp(tn, t, q)); pa = float(np.interp(tn, t, patm)); Tr = float(np.interp(tn, t, Trec)) if Trec is not None else 1e12; To = T.copy()
        for _ in range(4):
            k = np.zeros(N); c = np.zeros(N)
            for a, w in zip(ms, mk): k[w] = MM[a]["k"](T[:-1][w], pa); c[w] = MM[a]["rho"]*MM[a]["cp"](T[:-1][w])
            g0 = 2*k[0]/dx[0]
            for _ in range(8): Ts -= (Q*(1-Ts/Tr)-eps*SIG*(Ts**4-Tsky**4)-g0*(Ts-T[0]))/(-Q/Tr-4*eps*SIG*Ts**3-g0)
            G = np.r_[1/(dx[:-1]/2/k[:-1]+dx[1:]/2/k[1:]), 2*k[-1]/dx[-1]]; C = np.r_[c*dx, skin]/dt
            A = np.zeros((3, N+1)); A[1] = C; A[1, :-1] += G; A[1, 1:] += G; A[1, 0] += g0; A[0, 1:] = -G; A[2, :-1] = -G; b = C*To; b[0] += g0*Ts
            T = solve_banded((1, 1), A, b)
        out.append((tn, Ts, T[-1]))
        if any(abs(tn-x) < dt/2 for x in keep): prof[tn] = T.copy()
    return np.array(out)
STEEL_RC = 7900*500.   # J/m3K, handbook austenitic stainless near room temperature (assumed)
def starship_inputs(t, alt, v):
    from common import atmosphere
    A = [atmosphere(z) for z in alt]; pa = np.array([(a[1]+.9*a[0]*u*u)/101325 for a, u in zip(A, v)]); Tr = np.array([max(a[2]+.9*u*u/2/1005., 250.) for a, u in zip(A, v)]); return pa, Tr
def starship(t, q, alt, v, tile, skin_t, dt=1., n=40, T0=290.):
    pa, Tr = starship_inputs(t, alt, v); return march(np.array(t, float), np.array(q), pa, [("LI900", tile)], STEEL_RC*skin_t, T0, Trec=Tr, dt=dt, n=n)
