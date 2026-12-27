"""After the fact: how far does the buckling wave itself reach away from a dent? Slowest-dying root of the undented shell equation at the buckling load."""
import json, os, numpy as np; from shell import *; H = os.path.dirname(os.path.abspath(__file__)); q = q_of(4.5, .00397)
def tail(s, mu, P):                            # (k2+m2)^4 + k2^2 - 2 s k2 (k2+m2)^2 + 2 P m2 (k2+m2)^2 = 0, k2 = k^2
    K = np.poly1d([1, 0]); a = (K+mu*mu)**2; r = (a*a+K*K-2*s*K*a+2*P*mu*mu*a).roots; return float(min(abs(np.sqrt(r.astype(complex)).imag)))
if __name__ == "__main__":
    o = []
    for r in json.load(open(f"{H}/parts/2.json"))["rows"]+json.load(open(f"{H}/parts/3.json"))["rows"]:
        d = tail(r["strength"], r["waves_round"]/(q*4.5), pbar(r["bar"]*1e5, 200e9, 4.5, .00397)); o.append(dict(depth=r["depth"], bar=r["bar"], falls_to_a_third_in_m=round(1.0986/d/q, 2), left_at_next_seam=round(float(np.exp(-d*q*1.834)), 3), ripple_left_at_next_seam=round(float(np.exp(-q*1.834*np.sqrt((1-r["strength"])/2))), 4))); print(o[-1])
    json.dump(o, open(f"{H}/tails.json", "w"), indent=1)
