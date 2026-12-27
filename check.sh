#!/bin/sh
# Reruns the headline numbers and the fit check, three jobs at a time. Needs python with numpy, scipy, gmsh and trimesh, the ccx command (CalculiX),
# and a second python with FEniCSx: set FENICSX_PYTHON to it. Fails if a number has moved from expected.json.
cd "$(dirname "$0")" || exit 2
export OMP_NUM_THREADS="${OMP_NUM_THREADS:-1}"
exec python analysis/check.py "$@"
