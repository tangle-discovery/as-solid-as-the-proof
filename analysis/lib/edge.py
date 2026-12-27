"""Hand theory: thin shells of revolution meeting at a circle, as beams on an elastic foundation with axial tension.
Each piece: D w'''' - N w'' + k (w-w0) = 0,  k = E t/R^2,  D = E t^3/12(1-nu^2). N>0 (pressure) stiffens the edge; N=0 is the textbook case (Timoshenko, Hetenyi).
x runs away from the joint. Solve displacement and rotation continuity plus shear and moment balance."""
import numpy as np
class Piece:
    def __init__(s, E, nu, R, t, N, w0, Nhoop, ecc=0., side=1, linear=False):
        s.E, s.nu, s.R, s.t, s.N, s.w0, s.Nh, s.ecc, s.side = E, nu, R, t, N, w0, Nhoop, ecc, side
        s.D = E*t**3/12/(1-nu**2); s.k = E*t/R**2; Ng = 0. if linear else N
        q = np.roots([s.D, 0, -Ng, 0, s.k]).astype(complex)
        q[np.abs(q.real) < 1e-9*np.abs(q)] *= 1
        s.lam = sorted([z for z in q if z.real > 0], key=lambda z: z.imag)[:2]
        if len(s.lam) == 2 and abs(s.lam[0]-s.lam[1]) < 1e-6*abs(s.lam[0]): s.lam[1] *= 1.0001
        s.Ng = Ng
    def rows(s):
        """per unit coefficient: w, slope along global axis, shear on joint, moment on joint"""
        L = np.array(s.lam)
        return np.ones(2, complex), -L*s.side, (-(s.D*(-L**3))+s.Ng*(-L)), s.D*L**2*s.side
    def stress(s, x):
        e = np.exp(-np.outer(x, s.lam)); w = (e@s.c).real; w2 = (e@(s.c*np.array(s.lam)**2)).real
        M = s.D*w2; sm = s.N/s.t; b = 6*M/s.t**2           # M>0: curvature w''>0, inner face in ... sign: outer face stress = sm - b
        hoop = s.Nh/s.t+s.E*w/s.R
        return dict(w=w+s.w0, mer_in=sm+b, mer_out=sm-b, hoop_in=hoop+s.nu*b, hoop_out=hoop-s.nu*b)
def solve(pieces):
    """pieces meet at one circle. ecc: radial offset of the piece mid-surface; its axial force N acts there and leaves a moment N*ecc."""
    n = len(pieces); A = np.zeros((2*n, 2*n), complex); b = np.zeros(2*n, complex); r = [p.rows() for p in pieces]; row = 0
    for i in range(1, n):
        for q in (0, 1):
            A[row, 0:2] = r[0][q]; A[row, 2*i:2*i+2] = -r[i][q]
            b[row] = (pieces[i].w0-pieces[0].w0) if q == 0 else 0; row += 1
    for i, p in enumerate(pieces):
        A[row, 2*i:2*i+2] = r[i][2]; A[row+1, 2*i:2*i+2] = r[i][3]
        b[row+1] += -p.side*p.N*p.ecc*(-1)
    c = np.linalg.solve(A, b)
    for i, p in enumerate(pieces): p.c = c[2*i:2*i+2]
    return pieces
