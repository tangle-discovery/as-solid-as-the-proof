# Weighing the ship from its own broadcast: what came out

24 December 2026. The plan, the errors and the pass marks were fixed in [prediction.md](prediction.md), commit 527deb1, before the sum.

**The error is too large to say.** The ship and its cargo come out at **165 t, and could be anything from 68 to 269 t** (95 chances in 100). The most SpaceX's own totals can leave them is 163 t. So this neither breaks those totals nor clears them. It also fails our own mark for a useful test.

## We broke our own rule first

The plan says which climb angles we may use: those of flights that also meet the reading at T+158, or else anything from 0 to 8 degrees. Our first try used nine flights that miss that reading by 21 to 34 km/h. It gave 144 t with a spread of 39 t, one tonne inside our mark. (With the engine time we use now, below, it gives 143 t.) A second reader, also Claude, checked the flights against the plan and caught it. Done by the rule, the spread is 52 t.

The second reader's own sum, by the same rule, gives 134 t, spread 50 t, 40 to 234 t. The 31 t between us comes from one choice: how far the engines may point off the path. They took 15 to 30 degrees. We work it out from how fast the nose is coming down. Neither is on the screen.

## The engine quit six seconds later than we first had it

We first took the lost engine to stop 36 s after lighting, as Wikipedia says. SpaceX's [own page](https://web.archive.org/web/20260711230753/https://content.spacex.com/api/spacex-website/missions/starship-flight-13), archived on 11 July 2026, says it was "Approximately 40 seconds after stage separation". That is T+3:14, not 3:08. Before we changed it we wrote down what should move ([decisions.jsonl](../../../decisions.jsonl), commit 8ad2355). The planned weighing does not use this time, so it did not move. The whole-burn row went from 276 to 286 t. The sums below use SpaceX's time.

## The three sums

| readings used | ship, all in | propellant left | ship + cargo | spread | our 40 t mark |
|---|---|---|---|---|---|
| **T+370 and 390 s, five engines: the test we planned** | 869 t | 704 t | **165 t** | 52 t | fails |
| T+158, 160, 165, 170 s, six engines | 1,513 t | 1,520 t | -7 t | 172 t | fails |
| the whole burn, from parting to T+588 s, *if the nose comes down smoothly* | 1,848 t | 1,562 t | 286 t | 69 t | fails |

The second row's answer is nonsense, as a weighing with that error can be. Three of its four readings reached us after the prediction was written, and the third row was added after it.

The third row looks like news: 97 chances in 100 that the ship is heavier than the official totals allow. **It is not news.** It rests on the nose coming down smoothly, and nobody has seen that.

## What happens if the nose is left free

This was added last, to test the third row. We asked for a flight with steady engines, at the 97% the ring gives, and let the nose point where it liked at seven moments.

| ship + cargo | worst miss at the six speeds, T+158 to 390 | engines stop | propellant left |
|---|---|---|---|
| 80 t | 3 km/h | T+9:11 | 160 t |
| 100 t | 3 km/h | T+9:11 | 154 t |
| 130 t | 3 km/h | T+9:14 | 137 t |
| 150 t | 3 km/h | T+9:18 | 119 t |
| 163 t | 3 km/h | T+9:21 | 108 t |
| 200 t | 4 km/h | T+9:34 | 64 t |
| 240 t | 17 km/h | T+9:48, the latest we allow | 18 t |
| 280 t | 88 km/h | T+9:48, the latest we allow | 7 t |

So anything from 80 to 200 t fits, and 240 t only by burning to the last second allowed. (This table used to say that 100 t misses by 26 km/h. That was our search stopping too early. Each weight now also starts from its neighbour's answer.) Our assumption of a smooth nose is enough to explain why the three sums disagree. The ship need not have done anything odd. The second reader wrote a [separate version](steer_check.py), without seeing ours, and finds the same: 130 to 200 t all fit within 25 km/h, with the engines stopping between 9:01 and 9:14. There, 240 t misses by 39 km/h. It did not try less than 130 t.

Do not read too much into the good fits. There are nine free numbers and eight readings. Most of these flights part at 19 degrees of climb, the lowest we allowed; our main flight has 24. And to fit, the engines must push up to 50 degrees off the path, nose high first and low later. That is possible. It is not shown.

Two things do come out of it. A ship of the official weight, 130 t with its cargo, can meet every reading within 7 km/h, even leaving the booster at the 24 degrees our main flight gives. Our main flight does not meet them: that one is up to 71 km/h slow at T+158 to 170 and 146 km/h slow at T+390. And 280 t with full tanks does not fit: it runs out of propellant.

## Against what we wrote down

| we said | came out | |
|---|---|---|
| ship + cargo about 160 t, range 90 to 230 | 165 t | hit, but the target was wide |
| the early readings are useless as a weighing | spread 172 t | hit |
| too close to call | too close to call | hit |

The plan also notes that the ring falls at the published rate for five engines. We knew that when we wrote it, so it does not count.

## Where the error comes from

Tonnes each unknown adds to the planned test. They combine as squares.

| unknown | adds |
|---|---|
| climb angle, and how fast it changes | 37 t |
| how hard the engines ran (92 to 102% of published) | 26 t |
| the clock, whole seconds at both ends | 16 t |
| what a full ring stands for | 16 t |
| reading the ring | 11 t |

**Separate cases.** If the 11,073 km/h at T+370 were 11,173, one digit out, the answer would be 251 t. A second reader, shown only the picture, also reads 11,073. If all six engines had been lit it would be 342 t. SpaceX says one had quit.

**Is the ring straight in tonnes?** Nothing here shows a bend, but nothing here could show a small one. Its fall, 0.96 to 0.42 in 232 s, matches five engines at 97% of the published rate if a full ring is 1,600 t.

## A side result: the booster

Added after the prediction, so it proves nothing. The booster's ring fell from full to 0.13 by T+153. The official masses need it to burn 85% of its load to reach the speed shown; the ring says about 87%. Read as a weight, both empty stages plus cargo come to about 420 t, against 283 t by subtraction. The spread is about 110 t. It leans the same way as our own estimate of 470 t, and it does not settle it.

## The readings that would settle it

In order of worth:

1. **T+8:00 to cutoff.** Speed, height and ring, frames 30 s or more apart. The ship is lightest then, so the same few percent of error is fewer tonnes: about 20 by our head sum, if the engines are not being turned down.
2. **The ship's height, three times or more between T+5:50 and 6:50.** That fixes the climb angle, the largest error above, and would bring the spread to about 37 t.
3. **The moment of cutoff,** and the last ring reading before it. We put it at T+9:35, but anything from about 9:00 to 9:40 fits.
4. **Speed and height between T+170 and T+370.** They would show what the nose did.

## Has somebody done this before?

Yes, for earlier versions. Our fact-checkers found the best of it, not our own search. Moritz Herberhold and others at the German Aerospace Center (DLR) took a reading every second from the broadcasts of flights 2, 3 and 4 and held a full model of both stages against them ([CEAS Space Journal, 2025](https://link.springer.com/article/10.1007/s12567-025-00625-8)). They hit the same wall: "the simulation model is highly underdetermined". For the second version of the rocket they put the empty ship at 126 t and the empty booster at 319 t. Those are models, not weighings. But the pair makes 445 t, well over the 283 t that SpaceX's totals leave for the third version with its cargo.

A contributor to r/SpaceX posted weights for both stages worked out from broadcast figures of flights 3 to 6 in December 2024. We have seen this only as a search listing, so we do not quote the numbers. We make no claim to the method.

For this version we found nobody who weighed it from a broadcast, in what we could open: two web searches and an arXiv search on 24 December 2026. The arXiv search returned nothing for Starship with "telemetry", "dry mass" or "webcast". Forums, video channels and social media, where such work usually appears, we could not search.

## What it cannot say

Acceleration only gives thrust divided by mass. A ship 5% lighter with engines 5% weaker would look the same. Empty ship and cargo cannot be told apart. And 1,600 t is SpaceX's figure for the propellant; it may be what the tanks hold, not what was in them that day.

The sums: [weigh.py](weigh.py) and [results.json](results.json); [family.json](family.json), the nine smooth flights; [steer.py](steer.py) and [steer.json](steer.json), the free nose; [steer_check.py](steer_check.py) and [steer_check.json](steer_check.json), the second reader's.
