"""Code two for tile conduction: FEniCSx, quadratic line elements, Crank-Nicolson, own time step and own element grading. python fentile.py spec.json out.json"""
import json, sys, os, numpy as np, ufl
from mpi4py import MPI
from petsc4py import PETSc
from dolfinx import fem, mesh
import dolfinx.fem.petsc as fp
SIG = 5.670374e-8
def solve(s):
    P = s["props"]; edges = np.cumsum([0]+[h for _, h in s["layers"]]); X = [0.]
    for (m, h), a in zip(s["layers"], edges):
        n = max(2, int(round(s["n"]*h/edges[-1]))); x = np.linspace(0, 1, n+1)[1:]; X += list(a+h*(x**1.3 if a == 0 else x))
    X = np.array(X); import basix.ufl as bu
    msh = mesh.create_mesh(MPI.COMM_SELF, np.c_[np.arange(len(X)-1), np.arange(1, len(X))], bu.element("Lagrange", "interval", 1, shape=(1,)), X[:, None])
    V = fem.functionspace(msh, ("Lagrange", 2)); Q = fem.functionspace(msh, ("DG", 1)); T, To, Tk = fem.Function(V), fem.Function(V), fem.Function(V); T.x.array[:] = s["T0"]; To.x.array[:] = s["T0"]; Tk.x.array[:] = s["T0"]
    k, c, ko = fem.Function(Q), fem.Function(Q), fem.Function(Q); qx = Q.tabulate_dof_coordinates()[:, 0]; own = np.zeros(len(qx), int); cm = Q.dofmap.list
    for r in cm: own[r] = np.searchsorted(edges, qx[r].mean())-1
    tq = fem.Function(Q); ip = fem.Expression(Tk, Q.element.interpolation_points)
    def props(kf, pa):
        tq.interpolate(ip); v = tq.x.array; lp = np.log10(max(pa, 1e-5))
        for i, (m, _) in enumerate(s["layers"]):
            w = own == i; M = P[m]; tab = np.array(M["tab"]); row = np.array([np.interp(lp, M["lp"], tab[:, j]) for j in range(tab.shape[1])]); kf.x.array[w] = np.interp(v[w], M["Tk"], row); c.x.array[w] = M["rho"]*np.interp(v[w], M["Tc"], M["cpt"])
    ft = mesh.meshtags(msh, 0, np.array(sorted([mesh.locate_entities_boundary(msh, 0, lambda x: np.isclose(x[0], 0))[0], mesh.locate_entities_boundary(msh, 0, lambda x: np.isclose(x[0], X[-1]))[0]])), np.array([1, 2], dtype=np.int32)) if True else None
    i0 = mesh.locate_entities_boundary(msh, 0, lambda x: np.isclose(x[0], 0))[0]; i1 = mesh.locate_entities_boundary(msh, 0, lambda x: np.isclose(x[0], X[-1]))[0]
    o = np.argsort([i0, i1]); ft = mesh.meshtags(msh, 0, np.array([i0, i1], dtype=np.int32)[o], np.array([1, 2], dtype=np.int32)[o]); ds = ufl.Measure("ds", msh, subdomain_data=ft)
    u, v = ufl.TrialFunction(V), ufl.TestFunction(V); dt = fem.Constant(msh, s["dt"]); a_, b_ = fem.Constant(msh, 0.), fem.Constant(msh, 0.); th = .55; ga = fem.Constant(msh, 0.); sk = s["skin"]
    A = fem.form(c*u*v/dt*ufl.dx+th*k*ufl.dot(ufl.grad(u), ufl.grad(v))*ufl.dx+th*b_*u*v*ds(1)+sk*u*v/dt*ds(2)); L = fem.form(c*To*v/dt*ufl.dx-(1-th)*ko*ufl.dot(ufl.grad(To), ufl.grad(v))*ufl.dx+th*a_*v*ds(1)+(1-th)*ga*v*ds(1)+sk*To*v/dt*ds(2))
    d0 = fem.locate_dofs_topological(V, 0, [i0])[0]; d1 = fem.locate_dofs_topological(V, 0, [i1])[0]; tn = s["t"][0]; out = [[tn, s["T0"], s["T0"]]]; eps = s["eps"]; Tr = s.get("Trec"); sky = s.get("Tsky", 0.)
    ks = PETSc.KSP().create(MPI.COMM_SELF); ks.setType("preonly"); ks.getPC().setType("lu"); f = lambda T, q, R: q*(1-T/R)-eps*SIG*(T**4-sky**4); gold = None
    while tn < s["tend"]-1e-9:
        tn += s["dt"]; q = float(np.interp(tn, s["t"], s["q"])); pa = float(np.interp(tn, s["t"], s["patm"])); R = float(np.interp(tn, s["t"], Tr)) if Tr else 1e12
        if gold is None: ga.value = f(s["T0"], float(s["q"][0]), R); props(ko, pa)
        for it in range(25):
            props(k, pa); Ts = Tk.x.array[d0]; h = q/R+4*eps*SIG*Ts**3; b_.value = h; a_.value = f(Ts, q, R)+h*Ts
            M = fp.assemble_matrix(A); M.assemble(); b = fp.assemble_vector(L); ks.setOperators(M); ks.solve(b, T.x.petsc_vec); e = abs(T.x.array-Tk.x.array).max(); Tk.x.array[:] = T.x.array; M.destroy(); b.destroy()
            if e < 1e-3: break
        To.x.array[:] = T.x.array; gold = 1; ga.value = f(T.x.array[d0], q, R); ko.x.array[:] = k.x.array; out.append([tn, float(T.x.array[d0]), float(T.x.array[d1])])
    return out
if __name__ == "__main__": json.dump([solve(s) for s in json.load(open(sys.argv[1]))], open(sys.argv[2], "w"))
