"""Scores prediction.md: does ice grow inside a bare steel fuel pipe standing in chilled oxygen? python3 frontier/edge/icepipe/run.py [--write]
Two still liquids, each stirred only by its own warm and cold; steel; a growing skin of solid methane. The methane in the pipe cools as one body. Heat in = heat out + freezing."""
import json, math, pathlib, random, sys
H = pathlib.Path(__file__).resolve().parent; TF, LF, RS, G = 90.67, 58.5e3, 520., 9.81        # K; J/kg and kg/m3 of solid methane (textbook values, rounded)
L, D = 39., 2.95; A = math.pi*D*L; VOL = math.pi*D*D/4*L
def table(f): return [[float(x) for x in l.split("\t")] for l in open(H/f).read().splitlines()[1:]]
if not (H/"nist-oxygen-3bar.tsv").exists(): sys.exit("First fetch the two NIST tables: python3 frontier/edge/icepipe/fetch_nist.py")
CH4, O2 = table("nist-methane-3bar.tsv"), table("nist-oxygen-3bar.tsv")
def at(T, tab):                                   # density, cp J/kgK, viscosity, conductivity, straight lines between rows
    T = min(max(T, tab[0][0]), tab[-1][0]-1e-6); i = min(int((T-tab[0][0])/(tab[1][0]-tab[0][0])), len(tab)-2); a, b = tab[i], tab[i+1]; u = (T-a[0])/(b[0]-a[0]); r, c, m, k = (a[j]+u*(b[j]-a[j]) for j in (1, 2, 3, 4)); return r, c*1e3, m, k
def h(T1, T2, tab):                               # still liquid on a tall wall, turbulent: Nu = 0.10 Ra^(1/3). Height drops out.
    t = (T1+T2)/2; r, c, m, k = at(t, tab); b = -(at(t+1, tab)[0]-at(t-1, tab)[0])/2/r; return .10*k*(G*abs(b*(T1-T2))*r*r*c/(m*k))**(1/3)
def solve(f, a, b):                               # root of a function that rises
    for _ in range(24):
        c = (a+b)/2
        if f(c) > 0: b = c
        else: a = c
    return (a+b)/2
def run(To, Tm, wall, ks, fo, fm, minutes, kw=8., dt=20.):
    r, c = at(Tm, CH4)[:2]; heat = r*VOL*c; d = 0.; T = Tm; first = None; trace = []
    out = lambda Tw: fo*h(Tw, To, O2)*(Tw-To)                                                     # wall's outer face to oxygen
    for i in range(int(minutes*60/dt)):
        if d == 0:                                # no ice yet: how cold is the face the methane touches?
            q = lambda Ti: fm*h(T, Ti, CH4)*(T-Ti)
            Tw = solve(lambda x: out(x)-q(min(T, x+out(x)*wall/kw)), To, T); Ti = Tw+out(Tw)*wall/kw; qi = qo = out(Tw)
            if Ti < TF: first = i*dt; d = 1e-6
        if d > 0:                                 # the skin and the wall face at the END of the step, so a long step cannot overshoot
            qi = fm*h(T, TF, CH4)*(T-TF) if T > TF else 0; skin = lambda x: ks*((TF-x)/max(out(x), 1e-9)-wall/kw); T0 = solve(lambda x: out(x)*wall/kw-(TF-x), To, TF)
            if d+(out(T0)-qi)*dt/(RS*LF) <= 0: d = 0.; qo = out(T0)
            else: Tw = solve(lambda x: d+(out(x)-qi)*dt/(RS*LF)-skin(x), To, T0); qo = out(Tw); d = max(1e-9, skin(Tw))
        T -= qi*A*dt/heat; trace.append((round((i+1)*dt/60, 2), d))
    return dict(ice_mm=d*1e3, first_s=first, cooled_K=Tm-T, ice_kg=d*A*RS, flux=qo, trace=trace)
def spread(n=1200):
    random.seed(1); U = random.uniform; R = []
    for _ in range(n):
        p = dict(To=U(66, 80), Tm=U(95, 111), wall=U(.003, .010), ks=U(.2, .5), fo=2**U(-1, 1), fm=2**U(-1, 1), minutes=U(15, 35)); R.append((p, run(**p)))
    return R
if __name__ == "__main__":
    mid = dict(To=73, Tm=103, wall=.0065, ks=.35, fo=1, fm=1); one = {m: run(**mid, minutes=m) for m in (1, 5, 10, 20, 25, 40)}; R = spread()
    q = lambda k, L_: [round(sorted(L_)[min(len(L_)-1, int(len(L_)*x))], k) for x in (.025, .5, .975)]
    ice = [r for _, r in R if r["ice_mm"] > .01]; import statistics as S
    def pull(k):                                  # rank correlation of ice with one input
        x = [p[k] for p, _ in R]; y = [r["ice_mm"] for _, r in R]; rk = lambda v: {i: n for n, i in enumerate(sorted(range(len(v)), key=v.__getitem__))}; a, b = rk(x), rk(y); n = len(x); return round(1-6*sum((a[i]-b[i])**2 for i in range(n))/(n*(n*n-1)), 2)
    o = dict(what="a skin of methane ice inside a bare steel fuel pipe in chilled oxygen", label="computed, on assumed temperatures and an assumed bare wall", script="frontier/edge/icepipe/run.py",
      chance_of_ice=round(len(ice)/len(R), 3), ice_mm=q(2, [r["ice_mm"] for _, r in R]), ice_kg=q(0, [r["ice_kg"] for _, r in R]), first_ice_s=q(0, [r["first_s"] for r in ice]), methane_cooled_K=q(1, [r["cooled_K"] for _, r in R]),
      middle_case_mm={f"{m} min": round(r["ice_mm"], 2) for m, r in one.items()}, twice_the_time=round(one[40]["ice_mm"]/one[20]["ice_mm"], 2), middle_case_kW_per_m2=round(one[20]["flux"]/1e3, 1), pull_of_each_input={k: pull(k) for k in R[0][0]})
    won = [o["chance_of_ice"] > .9, 1 <= o["ice_mm"][1] <= 5, o["twice_the_time"] < 2]; o["bets"] = dict(zip(("ice in nine of ten", "middle 1 to 5 mm", "twice the time, less than twice the ice"), ["won" if w else "lost" for w in won]))
    if abs(o["chance_of_ice"]-.9) < .01: o["bets"]["ice in nine of ten"] = "too close to call"      # 1,200 tries cannot tell 90.1 from 89.9; other random draws gave 89.7 to 91.6
    print(json.dumps(o, indent=1))
    if "--write" in sys.argv: json.dump(o, open(H/"results.json", "w"), indent=1)
