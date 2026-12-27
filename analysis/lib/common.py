"""Shared constants, US Standard Atmosphere 1976, results writer. SI units."""
import json, math, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
G0 = 9.80665; MU = 3.986004418e14; RE = 6371.0e3; OMEGA = 7.2921159e-5
TF = G0 * 1e3  # newtons per tonne-force

def params():
    return {k: v["v"] for k, v in json.load(open(f"{ROOT}/cad/params.json")).items() if isinstance(v, dict)}

# US76 layers to 84.852 km geopotential
_H = [0, 11000, 20000, 32000, 47000, 51000, 71000, 84852]
_L = [-.0065, 0, .001, .0028, 0, -.0028, -.002]
_T = [288.15, 216.65, 216.65, 228.65, 270.65, 270.65, 214.65, 186.946]
_P = [101325.0]
_R = 287.053
for i in range(7):
    dh = _H[i+1]-_H[i]
    _P.append(_P[i]*math.exp(-G0*dh/(_R*_T[i])) if _L[i] == 0 else _P[i]*(_T[i]/_T[i+1])**(G0/(_R*_L[i])))
# US76 table densities above 86 km (kg/m3), log interpolated
_Z = [86, 90, 95, 100, 105, 110, 115, 120, 130, 140, 150, 180, 200, 250]
_D = [6.958e-6, 3.416e-6, 1.393e-6, 5.604e-7, 2.325e-7, 9.708e-8, 4.289e-8, 2.222e-8, 8.152e-9,
      3.831e-9, 2.076e-9, 5.194e-10, 2.541e-10, 6.073e-11]
_TZ = [186.87, 186.87, 188.42, 195.08, 208.84, 240, 300, 360, 469.27, 559.63, 634.39, 790.07, 854.56, 941.33]

def atmosphere(z):
    """density, pressure, temperature, sound speed at geometric altitude z (m)."""
    if z < 0: z = 0.0
    if z <= 86000:
        h = 6356766.0*z/(6356766.0+z)
        i = 6
        while i and h < _H[i]: i -= 1
        T = _T[i]+_L[i]*(h-_H[i])
        p = _P[i]*math.exp(-G0*(h-_H[i])/(_R*T)) if _L[i] == 0 else _P[i]*(_T[i]/T)**(G0/(_R*_L[i]))
        return p/(_R*T), p, T, math.sqrt(1.4*_R*T)
    k = z/1e3
    if k >= 250: return 0.0, 0.0, 941.0, 600.0
    i = 0
    while k > _Z[i+1]: i += 1
    f = (k-_Z[i])/(_Z[i+1]-_Z[i])
    rho = math.exp(math.log(_D[i])*(1-f)+math.log(_D[i+1])*f)
    T = _TZ[i]*(1-f)+_TZ[i+1]*f
    return rho, rho*_R*T, T, math.sqrt(1.4*_R*min(T, 200))

def save(path, results, script):
    """results: name -> (value, unit, label, inputs)"""
    out = {k: dict(value=v[0], unit=v[1], label=v[2], inputs=v[3], script=script) for k, v in results.items()}
    json.dump(out, open(path, "w"), indent=1, allow_nan=False)
    for k, v in results.items():
        x = v[0]; print(f"{k:46s} {x:.5g} {v[1]}" if isinstance(x, (int, float)) else f"{k:46s} {str(x)[:90]} {v[1]}")
