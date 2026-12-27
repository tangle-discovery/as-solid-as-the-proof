"""Code two for buckling: FEniCSx and SLEPc, axisymmetric wall as a 2D solid, uniform axial compression, symmetry at both ends. python fenbuck.py spec.json out.json"""
import json, sys, numpy as np, ufl
from mpi4py import MPI
from slepc4py import SLEPc
from petsc4py import PETSc
from dolfinx import fem, mesh
import dolfinx.fem.petsc as fp
def solve(s):
    R, t, L, E, nu = s["R"], s["t"], s["L"], s["E"], s["nu"]; msh = mesh.create_rectangle(MPI.COMM_SELF, [[R-t/2, 0], [R+t/2, L]], [s["nt"], s["nz"]], mesh.CellType.quadrilateral); V = fem.functionspace(msh, ("Lagrange", 2, (2,)))
    u, v = ufl.TrialFunction(V), ufl.TestFunction(V); r = ufl.SpatialCoordinate(msh)[0]; lam, mu = E*nu/(1+nu)/(1-2*nu), E/2/(1+nu)
    e = lambda w: ufl.as_tensor(((w[0].dx(0), .5*(w[0].dx(1)+w[1].dx(0)), 0), (.5*(w[0].dx(1)+w[1].dx(0)), w[1].dx(1), 0), (0, 0, w[0]/r))); sg = lam*ufl.tr(e(u))*ufl.Identity(3)+2*mu*e(u)
    fc = mesh.locate_entities_boundary(msh, 1, lambda x: np.isclose(x[1], 0) | np.isclose(x[1], L)); bc = fem.dirichletbc(PETSc.ScalarType(0), fem.locate_dofs_topological(V.sub(1), 1, fc), V.sub(1))
    K = fp.assemble_matrix(fem.form(ufl.inner(sg, e(v))*r*ufl.dx), bcs=[bc], diag=1.); K.assemble(); G = fp.assemble_matrix(fem.form(E*(u[0].dx(1)*v[0].dx(1)+u[1].dx(1)*v[1].dx(1))*r*ufl.dx), bcs=[bc], diag=0.); G.assemble()
    ep = SLEPc.EPS().create(MPI.COMM_SELF); ep.setOperators(G, K); ep.setProblemType(SLEPc.EPS.ProblemType.GHEP); ep.setWhichEigenpairs(SLEPc.EPS.Which.LARGEST_REAL); ep.setDimensions(2); st = ep.getST(); st.getKSP().setType("preonly"); st.getKSP().getPC().setType("lu"); st.getKSP().getPC().setFactorSolverType("mumps"); ep.setTolerances(1e-8, 500); ep.solve()
    return E/ep.getEigenvalue(0).real
if __name__ == "__main__": json.dump([solve(s) for s in json.load(open(sys.argv[1]))], open(sys.argv[2], "w"))
