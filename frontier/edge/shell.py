"""Buckling of a long thin cylinder with ring dents, under net axial squeeze and internal pressure. Donnell equations, elastic.
Lengths along the hull are multiplied by q = (12(1-nu^2))^(1/4)/sqrt(R t); heights are in walls; s = net squeeze / perfect-cylinder value.
Step 1: ring-shaped ripple, exact for each s:   w'''' + 2s w'' + w = -2s w0''
Step 2: smallest s at which a wave cos(m y) round the hull can start. Waves along the hull are a Fourier series over one seam-to-seam cell,
with a phase shift phi from cell to cell (Bloch), so neighbours may move together, against each other, or anything between."""
import math, os
for _v in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(_v, "1")
import numpy as np
from scipy.linalg import eigh
NU = .3; COUNT = [0]; GRID = [.05*i for i in range(1, 19)]+[.92, .94, .96, .97, .98, .985, .99, .993, .996, .998, .999]
q_of = lambda R, t, nu=NU: (12*(1-nu*nu))**.25/math.sqrt(R*t)
pbar = lambda p, E, R, t, nu=NU: math.sqrt(3*(1-nu*nu))*p/E*(R/t)**2
def dentA(k, width=1., nu=NU):                 # transform of exp(-bx)(cos bx + sin bx), b = pi/(2.44 sqrt(Rt)) in q units
    b = math.pi/2.44/(12*(1-nu*nu))**.25/width; k = np.asarray(k, float); a, c = b+k, b-k; return (b+a)/(b*b+a*a)+(b+c)/(b*b+c*c)
def bell(k, a=1.2): return a*math.sqrt(2*math.pi)*np.exp(-(np.asarray(k)*a)**2/2)
class Shell:
    def __init__(S, depth, cell, P, shape=dentA, nu=NU, kmax=5., wave=None):
        S.c2 = math.sqrt(12*(1-nu*nu)); S.P = P; S.cell = cell; S.J = max(3, int(math.ceil(kmax*cell/2/math.pi))) if wave is None else 3
        j = np.arange(0, 4*S.J+3); S.kd = 2*math.pi*j/cell; S.w0 = -depth*shape(S.kd)/cell
        if wave is not None: S.w0 = np.zeros(len(j)); S.w0[1] = -wave/2      # endless wave w0 = -wave*cos(x), cell = 2 pi
        S.w0[0] = 0.; n = 2*S.J+2; S.ix = abs(np.subtract.outer(np.arange(n), np.arange(n)))
    def low(S, s, mu, phi, modes=None, sign=False):        # lowest eigenvalue; zero means it can buckle
        k2 = S.kd**2; w = 2*s*k2*S.w0/(k2*k2-2*s*k2+1); kap = -k2*(S.w0+w); jj = np.arange(-S.J, S.J+2) if modes is None else np.asarray(modes)
        k = (2*math.pi*jj+phi)/S.cell; ix = S.ix if modes is None else abs(np.subtract.outer(jj, jj)); L = (k*k+mu*mu)**2; jf = np.arange(-S.J-1, S.J+3)
        kf = (2*math.pi*jf+phi)/S.cell; Lf = (kf*kf+mu*mu)**2; A = S.c2*mu*mu*kap[abs(np.subtract.outer(jf, jj))]; A[np.equal.outer(jf, jj)] -= k*k
        M = mu*mu*S.c2*w[ix]+A.T@(A/Lf[:, None]); M[np.diag_indices(len(k))] += L-2*s*k*k+2*S.P*mu*mu; COUNT[0] += 1
        if sign:
            try: np.linalg.cholesky(M); return True
            except np.linalg.LinAlgError: return False
        return eigh(M, eigvals_only=True, subset_by_index=[0, 0])[0]
    def ok(S, s, mu, phi, modes=None): return S.low(s, mu, phi, modes, True)
    def at(S, mu, phi, modes=None, top=1., tol=1e-6):
        """first s that buckles, coming up from zero in steps no larger than STEP; top if none below top. The lowest eigenvalue can turn positive again at
        higher s (a large ripple is itself stiff), so the climb starts at the bottom, never at the top."""
        lo = 0.; hi = None
        for x in [x for x in GRID if x < top]+[min(top, .99999)]:
            if not S.ok(x, mu, phi, modes): hi = x; break
            lo = x
        if hi is None: return top
        while hi-lo > tol: m = (lo+hi)/2; lo, hi = (m, hi) if S.ok(m, mu, phi, modes) else (lo, m)
        return hi
    def scan(S, mu, phi, n=200, modes=None): return [x for x in np.linspace(0, .9999, n) if not S.ok(x, mu, phi, modes)][:1]
    def strength(S, phis=(0., math.pi/2, math.pi), modes=None, mus=None):
        """smallest over waves round the hull (mu, refined) and phase shifts. Returns strength, mu, phi"""
        best = (1., 0., 0.); G = np.geomspace(.06, 1.6, 24) if mus is None else np.asarray(mus)
        for ph in phis:
            for m in G:
                x = S.at(m, ph, modes, best[0])
                if x < best[0]: best = (x, m, ph)
        r = G[1]/G[0]
        for _ in range(4):
            if best[1] == 0: break
            for m in best[1]*r**np.array([-.6, -.3, .3, .6]):
                x = S.at(m, best[2], modes, best[0])
                if x < best[0]: best = (x, m, best[2])
            r = r**.4
        return best
def hutch29(xi, P, nu=1/3):                    # Hutchinson equation (29), page 14, smallest over gamma
    c = math.sqrt(3*(1-nu*nu)); best = 1.
    for g in np.geomspace(.1, 2., 400):
        a = (1+g*g)**2; b = (9+g*g)**2; e = c*g*g*xi; f = lambda l: (1-l)**2*(a/4+4/a+2*P*g*g-2*l)-e*(1-l)*(l+8/a)+4*e*e*(1/a+1/b); x = np.linspace(0, .99999, 2001); y = f(x); i = np.argmax(y <= 0)
        if y[i] <= 0: best = min(best, x[i] if i == 0 else x[i-1]+(x[i]-x[i-1])*y[i-1]/(y[i-1]-y[i]))
    return best
