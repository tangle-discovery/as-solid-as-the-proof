# What came out

24 December 2026. The prediction was fixed in commit 9db353b before anything here was run, and has not been edited since. Two test cases were run too early; see "Out of order" below.

**We were wrong, and on the point we cared about most.** We said seams 1.83 m apart would ignore each other in an empty hull, and start to affect each other under pressure. It is the other way round.

- **With no pressure they hurt each other badly.** With a dent one wall deep, a seam every 1.834 m carries 18% less than one dent alone. With two walls, 35% less. We had said under 0.1%. Three separate methods agree on this within one point.
- **Pressure mostly ends it, in a wall that never yields.** By 2 bar the loss is about 1% for one wall. For two walls it is still 3 to 4% at 3 bar, and about 1% by 6.
- **Real steel would yield first.** At 2 bar our sums put about 700 MPa in the wall beside a seam as it buckles. Ordinary stainless gives way well below that. Silo engineers know that failure too: an outward bulge near the foot, called elephant's foot. So the pressure half is about an ideal wall. The empty half is safe: the stress there stays under 70 MPa.
- **Half of this is old news.** Silo engineers knew about 25 years ago that neighbouring ring welds weaken each other without pressure. That half is a rediscovery, and our prediction was wrong on something they already knew. The half about pressure we have **not found in what we could open**. Two listed papers, Teng and Rotter 1992 and Rotter 1996, are about ring dents under pressure, and may hold it.

This is a textbook cylinder. The dent depths are **assumed**; nobody outside knows the real ones. It is history and evidence, not advice for anybody's vehicle.

## The table

Strength is the net squeeze when the wall buckles, over the textbook value for a perfect cylinder. 1.00 means the dents cost nothing. "Ours" is our own shell code; CalculiX is a public program using a different method (solid blocks, large displacement). "Third" is a model our skeptic wrote separately to break the result, with fuller shell equations ([third.py](third.py), [third.json](third.json)).

| dent | pressure | one dent alone, ours | seam every 1.834 m, ours | neighbours cost, ours | neighbours cost, CalculiX | third | stress beside the seam |
|---|---|---|---|---|---|---|---|
| 1 wall | 0 | 0.305 | 0.249 | **18%** | **19%** | 18% | 66 MPa |
| 1 wall | 0.5 bar | 0.687 | 0.638 | 7% | | | |
| 1 wall | 1 bar | 0.806 | 0.770 | 4.4% | 4.2% | 4.4% | 403 MPa |
| 1 wall | 2 bar | 0.882 | 0.874 | 0.9% | 0.5% | 1.1% | 704 MPa |
| 1 wall | 6 bar | 0.959 | 0.951 | 0.9% | gains 1.5% | 0.9% | 1,645 MPa |
| 2 walls | 0 | 0.235 | 0.153 | **35%** | **35%** | 35% | 64 MPa |
| 2 walls | 0.05 bar | 0.348 | 0.207 | 41% | | | |
| 2 walls | 1 bar | 0.756 | 0.632 | 16% | 17% | 16% | 423 MPa |
| 2 walls | 2 bar | 0.825 | 0.770 | 6.6% | | 7.0% | 721 MPa |
| 2 walls | 3 bar | 0.862 | 0.836 | 3.1% | | 4.1% | 1,003 MPa |
| 2 walls | 6 bar | 0.920 | 0.910 | 1.1% | | | |
| 0.25 wall | 0 | 0.579 | 0.560 | 3.3% | | | |
| 0.25 wall | 6 bar | 0.994 | 0.988 | 0.6% | | | |

**Read every row from 1 bar up as sums, not as strength.** The last column is why. Already at 1 bar the steel beside a one-wall dent reaches about 400 MPa, with only 113 of it from the hoop pull. At 6 bar the hoop pull alone is 680. We left yielding out. All rows, for drawing: [neighbours.json](neighbours.json).

Pressure does not simply switch it off. With deep dents a trace of pressure first makes it worse (41% at 0.05 bar), because the lone dent gains strength faster than the row does.

## How it goes with spacing

The natural ruler is √(radius × wall), here 0.134 m. In thin-shell theory the answer depends only on three things: dent depth in walls, spacing on that ruler, and the pressure number *(p/E)(R/t)²*, which is 0.64 per bar here. So it can be tested on a much smaller tube, if the tube is made of something that stays elastic. A steel tube of these proportions yields at any size.

Loss against one dent alone, our code:

| spacing ÷ √(radius × wall) | 0.25 wall, 0 bar | 1 wall, 0 bar | 2 walls, 0 bar | 1 wall, 1 bar | 1 wall, 6 bar |
|---|---|---|---|---|---|
| 4 | 10% | 16% | 27% | 30% | 11% (at 3.7) |
| 7.5 | 7.5% | 20% | 34% | 18% | 4% |
| 9 | 7% | 20% | 35% | 14% | about 1% |
| **14 (1.834 m)** | 3% | 18% | 35% | 4% | 0.9% |
| 20 | 0.7% | 13% | 32% | 0.1% | 0.2% |
| 30 | 0.1% | 3% | 27% | 0 | 0 |
| 60 | 0 | 0.1% | 8% | 0 | not run |

- Without pressure there is no sharp worst spacing: with a one-wall dent, anything from 5 to 14 on this ruler costs 18 to 20%. Closer than about 3, dents overlap and the hull gets stronger.
- Search listings say Pircher and Bridge compare the ring height with the bending half-wavelength, 2.44 on this ruler. On that measure our seams are 5.6 half-waves apart. Our worst cases for one and two walls with no pressure, 3.7 and 4.6, are at no clean multiple. The valley is too flat for that to mean much.
- At 6 bar there **is** a clean pattern. The worst spacings, 0.5, 0.9 and 1.3 m, sit near one, two and three whole ripples of 0.46 m. In between, the neighbours cost little or even help.

## Why, and why we missed it

Two different things can carry news from one seam to the next.

1. **The ripple** beside a dent, the same all round the hull. We worked this out and nothing else. With no pressure and a one-wall dent, it has died to less than one part in ten thousand at the next seam. That part of our reasoning was right.
2. **The buckling wave itself.** When the wall lets go, it goes in and out round the hull, about 19 waves for a one-wall dent. A wave like that cannot die quickly along the hull. Bending the wall mostly round the hoop, with little stretch, costs almost nothing, so the wave runs on. Thin-shell theory gives its fade: over each 0.55√(radius × wall) it shrinks by about *e^(−(m²/√2)(1 + 2P/m²)^¼)*. Here *m* is the waves round the hull divided by 61, and *P* is the pressure number times 1.65. Fewer waves, longer reach. We forgot this one.

With no pressure and a one-wall dent, the wave takes 1.24 m to fall to a third, so a fifth of it is left at the next seam. The seams then buckle together, one in where the next is out, and each helps the other over. A deeper dent buckles at a lower load in fewer, broader waves. Those take 3.1 m to fall to a third, so it is worse.

Pressure pulls the hoop tight. Any wave round the hull now has to push against that pull, so it dies in about half the distance: 0.55 m at 1 bar. Losses drop to about 3 or 4% once seams are more than roughly three of these fall-to-a-third lengths apart. That rule was drawn after the fact, from these runs only.

What we predicted does exist, but it is the small leftover: 0.6 to 1% in our code at 2 bar and above, for dents up to one wall.

## Every prediction, scored

The prediction did not say whether the first five rows meant one dent or a row of seams. We score both.

| what we said | accepted range | one dent alone | seams at 1.834 m |
|---|---|---|---|
| 1 wall, 0 bar: 0.35 | 0.28 to 0.45 | 0.305 **hit** | 0.249 **miss** |
| 1 wall, 1 bar: 0.60 | 0.45 to 0.75 | 0.806 **miss** | 0.770 **miss** |
| 1 wall, 6 bar: 0.94 | 0.85 to 0.97 | 0.959 **hit** | 0.951 **hit**; CalculiX says 0.975, just outside |
| 2 walls, 6 bar: 0.83 | 0.70 to 0.90 | 0.920 **miss** | 0.910 **miss** |
| 0.25 wall, 6 bar: 0.99 | 0.97 to 1.00 | 0.994 **hit** | 0.988 **hit** |
| cost won back at 6 bar, 1 wall: 90% | 77 to 96% | 94% **hit** | 93% **hit**; CalculiX 96.7%, just outside |

| what we said | what came out | |
|---|---|---|
| neighbours at 6 bar, 1 wall: 0.3% weaker, under 1% | ours and the third 0.9% weaker, CalculiX 1.5% stronger | **probably a hit** |
| largest neighbour effect, any case at 1.834 m: 0.7%, under 2% | 35%; fifty times our figure | **miss** |
| it comes with shallow dents and high pressure | deep dents and no pressure | **miss** |
| no pressure, 1 wall: under 0.1% | 18% | **miss** |
| falls as one over spacing squared | true at 6 bar (11% at 0.5 m, 4.8% at 0.9, 0.9% at 1.83, 0.5% at 2.3); false without pressure | **half** |
| reaches 5% closer than about 0.7 m, give or take 1.7 times | about 3.7 m, with no pressure; about 0.9 m only at 6 bar | **miss** |

**What we said would prove us wrong:**

- Strength at 6 bar outside 0.85 to 0.97: no by our code, yes by a hair in CalculiX.
- A neighbour effect above 2% anywhere: **yes. Our main claim is dead,** as we said it would be.
- Neighbours making it stronger at 6 bar: not in our code nor in the third model, which both say 0.9% weaker. CalculiX says stronger, but its lone dent scatters by 1% from one wave number to the next, so its sign means little.
- Largest effect with the deepest dent: **yes.**
- The two methods more than 3% apart: no. The widest gap is 2.6%, at 6 bar with seams.

## How far to trust it

- **The two methods.** Where both ran without pressure or at 1 to 2 bar they agree within 2.5%. At 6 bar with seams they differ by 2.6%, more than the effect we were after. We ran CalculiX on a wall ten times thinner, everything else scaled to match: the gap closed to 0.7%. So most of the gap is what thin-shell theory leaves out. At 6 bar we can say the neighbour effect is under 2%, and not which way it goes.
- **Mesh.** Three times the elements moved CalculiX by 0.3% or less with seams. For one dent alone at 6 bar it moved up to 1.5%, so we used the finer mesh there. Doubling the number of waves in our code changed nothing in the fourth digit.
- **Shape.** Halving the dent's width, doubling it, or making it a plain bell all leave 15 to 19% lost to neighbours without pressure.
- **One dent alone** was modelled as dents 7 to 22 m apart. For a one-wall dent that is alone. For two walls with no pressure it is not quite: the figure moves between 0.235 and 0.247 at 11 m, so read its 35% as 35 to 38%.

## Checks against other people's work, two of them failed

| check | result |
|---|---|
| Perfect cylinder | 1.000 at every pressure. **Passed** |
| Hutchinson's formula, 1964, his one wave | same to four digits. **Passed** |
| Ours never above his with all waves | always just below. **Passed** |
| NACA Report 1027, seven crushed cylinders | **Failed.** Pass mark 20%, worst miss 27% |
| German tests plotted by Hutchinson, read by eye, added after the failure | ours is up to a quarter too high once pressure is on |

In the NACA tests the real tubes gained strength faster with pressure than our ring dent does. That is what Hutchinson's account expects if their dents also varied round the hull, since pressure irons those out. So a hull with only ring dents, as here, is a model of the seams and not of a whole real tank.

## Judgement calls, and how many runs

- Out of order: two cases that bear on the answer (one wall, 6 bar, alone and with seams) were run while timing the code, before the checks were finished.
- The two methods first seemed to differ by up to 6.7% under pressure. We were stopping CalculiX too early and drawing a straight line to the answer. We changed to climbing until it buckles. The 3% pass mark was not touched.
- CalculiX was run at one to six wave numbers per case, chosen near our code's worst one; the lowest answer is reported. A first try with shell elements gave wrong answers on known cases and was dropped.
- The NACA fit uses the shallowest dent that matches the unpressurised test. A deeper one also fits, because strength does not fall steadily with depth.
- Dropped for time: lone dents of 0.25 and 0.5 walls at the longest cell (done with a shorter one), and spacing at 6 bar beyond 4 m. The rows at 0.05 to 0.5, 1.5 and 3 bar, and the spacing sweeps at 0 and 1 bar, were added after we saw the first answers.
- About 264,000 trial solutions in our code for what is reported here, about 88,000 more in earlier and exploratory runs, and 185 CalculiX runs plus about 60 while finding the fault.

## What others already had

Seen only as a search listing; we could not open any of these, so nothing here is quoted from them.

- Martin Pircher and Russell Bridge, 2001, *Journal of Structural Engineering* 127(10), page 1129: neighbouring weld dents interact, depending on ring height against the bending half-wavelength, and on depth. A companion paper of 2001 in the *Journal of Constructional Steel Research* is said to report lower strength.
- Michael Rotter, 1996, is said to have proposed a way to allow for it.
- Rotter and Jin-Guang Teng, 1989, covered weld dents with internal pressure, by the listing for one dent.
- Teng and Rotter, 1992, on pressurised cylinders with ring dents; Hübner, Teng and Saal, 2006, on many welds at once.

Any of these may already hold the part about pressure. If you know that one does, that ends our claim to have not found it.

## What it cannot say

- What any real vehicle's seams are like. Dent depth is assumed and the wall is inferred.
- What happens when the steel yields, or with welding stress locked in, lengthwise seams, ribs, or dents that vary round the hull.

## The test that would settle it

Crush two sets of long thin tubes in a material that stays elastic, such as polyester film. One set has nine ring grooves, one wall deep and 14√(radius × wall) apart. The other has a single groove. Do it empty, then at a pressure number of 1.3 (2 bar here). We say about 18% between the sets when empty and about 1% under pressure. **If the gap stays under 5% when empty, or over 5% under pressure, we are wrong.**

The number of grooves matters. By our skeptic's count two grooves give 10%, three 14%, five 16% and nine 18%.

## Another way to count, less kind to us

In points of strength, neighbours take 5.6 points when empty and about 1 at 2 bar. As a share of everything the dents cost, that is about 8% both times. So pressure shrinks the whole bill, and the neighbours' part of it shrinks along with the rest.

## What the skeptic changed

- Found that our search began at 7 waves round the hull, and so missed the weakest shape, 6 waves, for two walls at 3 bar. We had printed 1.0%. It is 3.1%, or 4.1% by the fuller model. All 90 cases that used that search were run again from 2 waves; one other moved, in the third digit.
- Found that we warned of yielding only at 6 bar. It starts to matter at 1.
- Found that our own search notes named a paper that may hold the answer, and that this page had left the warning out.

## Appendix: pass marks, set before the checks were run

| check | what it tests | pass if |
|---|---|---|
| Perfect cylinder, no dent, 0 to 6 bar | the equations are coded right | strength is 1.000 within 0.2% at every pressure |
| Hutchinson's own approximation, using his one wave shape | same physics as the 1964 paper | our code, held to his single wave, matches his formula within 1% |
| Hutchinson's curves, using our full set of waves | his method gives an upper limit | ours is never above his by more than 1% |
| NACA Report 1027, seven crushed cylinders, 0 to 0.10 on their pressure scale | real metal | dent depth fitted to the unpressurised test only; the six pressurised tests then within 20% each |

The NACA cylinders' dents were never measured, so the last check is weaker than a test on a measured weld dent. We found no such test in what we could open.
