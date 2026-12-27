"""Code two: FEniCSx, 6-node triangles, own mesh and own load assembly, finite strain (St Venant-Kirchhoff) or small strain. Runs in the FEniCSx python.
usage: python fenaxi.py spec.json out.json"""
import json, sys, os
import numpy as np, ufl, gmsh
from mpi4py import MPI
from petsc4py import PETSc
from dolfinx import fem, geometry
from dolfinx.io import gmsh as gio
import dolfinx.fem.petsc as fp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import axigeo
def solve(sp):
    names = getattr(axigeo, sp["geo"])("tri", *sp["args"]); md = gio.model_to_mesh(gmsh.model, MPI.COMM_SELF, 0, gdim=2); gmsh.finalize()
    msh, ft = md.mesh, md.facet_tags; V = fem.functionspace(msh, ("Lagrange", 2, (2,))); u = fem.Function(V); v = ufl.TestFunction(V)
    r, z = ufl.SpatialCoordinate(msh); E, nu = sp["E"], sp["nu"]; lam, mu = E*nu/(1+nu)/(1-2*nu), E/2/(1+nu)
    P = fem.Constant(msh, 0.); T = fem.Constant(msh, 0.); ds = ufl.Measure("ds", msh, subdomain_data=ft, metadata={"quadrature_degree": 5}); n0 = ufl.FacetNormal(msh); n = ufl.as_vector((n0[0], n0[1], 0))
    dx = ufl.Measure("dx", msh, metadata={"quadrature_degree": 4}); I = ufl.Identity(3)
    G = lambda w: ufl.as_tensor(((w[0].dx(0), w[0].dx(1), 0), (w[1].dx(0), w[1].dx(1), 0), (0, 0, w[0]/r)))
    nl = sp["nlgeom"]; F = I+G(u); C = .5*(F.T*F-I) if nl else ufl.sym(G(u)); S = lam*ufl.tr(C)*I+2*mu*C
    vv = ufl.as_vector((v[0], v[1], 0)); press = [names[k] for k in names if k.startswith("pin") or k == "step"]
    R = (ufl.inner(F*S, G(v)) if nl else ufl.inner(S, ufl.sym(G(v))))*r*dx
    tr = -P*(ufl.det(F)*ufl.inv(F).T*n if nl else n); rr = r
    for k in press: R -= ufl.dot(tr, vv)*rr*ds(k)
    if sp.get("end"): R -= T*v[1]*r*ds(names[sp["end"][0]])
    bcs = [fem.dirichletbc(PETSc.ScalarType(0), fem.locate_dofs_topological(V.sub(1), 1, ft.find(names["fix"])), V.sub(1))]
    if "axis" in names: bcs.append(fem.dirichletbc(PETSc.ScalarType(0), fem.locate_dofs_topological(V.sub(0), 1, ft.find(names["axis"])), V.sub(0)))
    J = fem.form(ufl.derivative(R, u)); Rf = fem.form(R); A = fp.create_matrix(J); ks = PETSc.KSP().create(MPI.COMM_SELF); ks.setOperators(A); ks.setType("preonly"); ks.getPC().setType("lu"); ks.getPC().setFactorSolverType("mumps")
    du = fem.Function(V)
    for f in ([.02, .1, .3, .6, 1.] if nl else [1.]):
        P.value = sp["p"]*f; T.value = (sp["end"][1] if sp.get("end") else 0)*f
        for it in range(30):
            A.zeroEntries(); fp.assemble_matrix(A, J, bcs=bcs); A.assemble(); b = fp.assemble_vector(Rf); b.assemble(); fem.set_bc(b.array_w, bcs, x0=u.x.array, alpha=-1.) if False else None
            bc_d = np.concatenate([bc.dof_indices()[0] for bc in bcs]); b.array_w[bc_d] = u.x.array[bc_d]
            ks.solve(b, du.x.petsc_vec); u.x.array[:] -= du.x.array
            if np.linalg.norm(du.x.array) < 1e-9*np.linalg.norm(u.x.array)+1e-15: break
        else: raise RuntimeError("no convergence")
        if not nl: pass
    sig = (F*S*F.T/ufl.det(F)) if nl else S
    W = fem.functionspace(msh, ("DG", 1, (4,))); s = fem.Function(W)
    s.interpolate(fem.Expression(ufl.as_vector((sig[0, 0], sig[1, 1], sig[2, 2], sig[0, 1])), W.element.interpolation_points))
    out = {}; msh.topology.create_connectivity(1, 2); msh.topology.create_connectivity(1, 0); fc = msh.topology.connectivity(1, 2); x = msh.geometry.x; gd = msh.geometry.dofmap
    for k, tg in names.items():
        rows = []
        for f in ft.find(tg):
            c = fc.links(f)[0]; vs = fem.locate_dofs_topological(fem.functionspace(msh, ("Lagrange", 2)), 1, np.array([f])) if False else None
            fv = msh.topology.connectivity(1, 0).links(f); co = msh.topology.connectivity(2, 0).links(c) if msh.topology.connectivity(2, 0) else None
            xv = x[[gd[c][list(co).index(q)] for q in fv]]; mid = xv.mean(0)
            st = s.eval(np.vstack([xv, mid]), np.full(3, c)); uu = u.eval(np.vstack([xv, mid]), np.full(3, c))
            for q in (0, 1, 2): rows.append([*(np.vstack([xv, mid])[q, :2]), *st[q], *uu[q]])
        out[k] = rows
    return dict(faces=out, cells=int(msh.topology.index_map(2).size_local), dofs=int(len(u.x.array)))
if __name__ == "__main__":
    sp = json.load(open(sys.argv[1])); json.dump([solve(q) for q in sp], open(sys.argv[2], "w"))
