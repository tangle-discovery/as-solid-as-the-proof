# Written before the run

24 December 2026. Nothing that bears on the answer has been run. The numbers below are hand sums. What others already settled is in [search.md](search.md).

## The question

A thin steel cylinder built from welded rings has a shallow dent running round it at every seam. Squeeze it end to end and the dents cost it strength. Fill it with gas pressure and it gets some back.

1. How much of the dents' cost does pressure win back?
2. **The part we could not find answered:** does pressure make neighbouring seams affect each other, when they are 1.83 m apart?

Hutchinson showed in about 1964 that pressure does not iron out ring-shaped waves. So we expect "only part" for the first. The second is our real bet.

## What we measure

**Strength** here is the net squeeze in the wall when it buckles, after taking off the pull that the pressure itself puts there, divided by the textbook value for a perfect cylinder. 1.00 means the dents cost nothing. Pressure does not change the textbook value.

**Cost won back** = (strength with pressure − strength without) ÷ (1 − strength without).

**Neighbour effect** = strength with a seam every 1.834 m, against the same dent alone in a very long cylinder.

## The cases

- Radius 4.5 m, wall 3.97 mm, steel at 200 GPa, Poisson 0.3. Elastic only. The wall is this project's drawing, inferred from older vehicles.
- Dent shape: the common silo form, *w = d · e^(−πx/ℓ) (cos πx/ℓ + sin πx/ℓ)* with ℓ = 2.44 √(radius × wall) = 0.33 m.
- Dent depth *d*: 0.25, 0.5, 1 and 2 walls. **Assumed. Nobody outside knows the real depth.**
- Pressure: 0, 1, 2, 4 and 6 bar. These mark out a range; they are not a statement about any vehicle.
- Spacing: one dent alone, 1.834 m, and a sweep from 0.4 to 4 m.
- Then other shapes: half and double the width, and a plain bell-shaped dent with no outward ripple.

## Method

- **Ours:** thin-shell (Donnell) equations. Solve the ring-shaped ripple exactly at each load, then find the lowest load where a wave round the hull can start. Repeating seams, with every phase shift between neighbours allowed.
- **Second:** CalculiX or FEniCSx on the same shapes, for at least the 1-wall dent at 0 and 6 bar, spaced and alone.
- Both checked first on published tests. Mesh halved until strength moves less than 0.5%.

## The predictions

| case | strength, best guess | range we would accept |
|---|---|---|
| dent 1 wall, no pressure | 0.35 (from memory of the silo papers, so not a real test) | 0.28 to 0.45 |
| dent 1 wall, 1 bar | 0.60 | 0.45 to 0.75 |
| **dent 1 wall, 6 bar** | **0.94** | **0.85 to 0.97** |
| dent 2 walls, 6 bar | 0.83 | 0.70 to 0.90 |
| dent 0.25 wall, 6 bar | 0.99 | 0.97 to 1.00 |

- **Cost won back** at 6 bar, 1-wall dent: **90%, range 77 to 96%.** Most, not all.
- **Neighbour effect** at 1.834 m, 6 bar, 1-wall dent: **0.3% weaker, and under 1%.**
- **The largest neighbour effect at 1.834 m, for any depth and pressure in the list: 0.7%, and under 2%.** It should come where the dent is shallow and the pressure high, not where the dent is worst.
- Without pressure and with a 1-wall dent: no neighbour effect we can see, under 0.1%.
- The largest effect should fall as one over the spacing squared. It should reach 5% only when seams are closer than about 0.7 m, give or take a factor of 1.7.

In one line: **pressure does let the seams talk to each other, but by the time they can hear, there is almost nothing left to lose.**

## Why we think so

Let *s* be strength, *q* = 1.818/√(radius × wall) = 13.6 per metre, and *L* the seam spacing.

1. A dent grows under load. For this shape a hand sum gives a ripple about *d · s/√(1−s)* high at the seam.
2. The hull wrinkles when the ripple is high enough to beat the pull of the pressure round the hoop. At 6 bar, Hutchinson's short formula puts that near 2.7 walls for an endless wave. A single dent should need more. We take 4, and accept 3 to 5. Solving *d·s/√(1−s)* = 4 walls gives the 6 bar rows.
3. The ripple fades with distance as *e^(−qx√((1−s)/2))*. The nearer the load gets to perfect, the farther it reaches. Flügge saw this in 1932 for ripples from the ends.
4. One ring away, *qL* = 25. Two neighbours change the ripple by about 2*e^(−25√((1−s)/2))*, and that changes *s* by about 4(1−s)*e^(−25√((1−s)/2))*. This has a peak: 4.3/(*qL*)² = 0.7%. A deep dent buckles before its ripple reaches the next seam. A shallow one reaches it but costs little.
5. The spacing happens to be almost exactly four ripple lengths, so neighbours should add up, not cancel. Hence weaker, not stronger. This depends on the assumed wall.

The weakest steps are 2, which stretches a formula for one shape to another, and 1 bar, which is a guess.

## What would prove us wrong

- Strength at 6 bar with a 1-wall dent below 0.85 or above 0.97.
- A neighbour effect at 1.834 m above 2% anywhere in the list. Then ring height matters and our main claim is dead.
- Neighbours making the hull *stronger* by more than 0.1% at 6 bar with a 1-wall dent. Then step 5 is wrong.
- The largest neighbour effect coming with the deepest dent. Then step 4 is wrong.
- Our two methods differing by more than 3%. Then we have no result.

## What it cannot say, whatever comes out

At the higher pressures the hoop pull alone is near what such steel can bear, and real steel yields. Silo studies report that yielding at the seam can take back what pressure gives. We leave that out, and also locked-in weld stress, lengthwise seams, ribs, and dents that vary round the hull. This is a textbook cylinder. It is not advice for anybody's vehicle.
