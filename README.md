# As solid as the proof: Starship, drawn from what the public record shows

![A tall rocket, black tiles above and bare steel below, leaves its launch tower in daylight on a bank of white steam](renders/hero.png)

*A computer picture, not a photograph. The rocket, tower and pad are our own solids. Frost, steam, fire, sky and light are drawn by eye.*

Open [`page/index.html`](page/index.html) in a browser. It is one file and needs no network.

This is Starship as it flew on 22 May 2026, Flight 12: Ship 39 on Booster 19, 124 metres tall, about 30 metres more than the Statue of Liberty on its base. Every piece is drawn only as solid as the evidence for it: steel where the public record shows it, thin lines where we inferred it, an empty amber outline where we found nothing public. The page builds the rocket from its first steel in 2025, flies it, and ends at the questions we could not answer; tap a piece to see its proof.

**Calculated and drawn, never built or tested.** Made by AI agents. No engineer has reviewed it. SpaceX has no part in this and has not checked it; Starship, Super Heavy and Raptor are its names. What we know of the rocket comes from public pages, filings and pictures, which we link to. Nothing here says how to make, fuel, light or run a rocket.

<table>
<tr><td width="50%"><img src="renders/closeup-truss.png" alt="Forty steel struts in a zigzag ring between the black-tiled ship and the bare steel booster, with two toothed black fins below"><br>The lattice ring between the two stages</td><td width="50%"><img src="renders/rounds/round-6-engines-smooth-bells.png" alt="Thirty-three dark engine bells seen from below, numbered in white, pipes packed above them"><br>The 33 engines of the booster</td></tr>
<tr><td><img src="renders/open.png" alt="Both stages lie cut open in a dark hall with a person beside them for size"><br>Both stages cut open, from the first, thinner model</td><td><img src="renders/closeup-mount.png" alt="The foot of the booster held by black clamps on a sloping steel launch mount"><br>The launch mount</td></tr>
</table>

## What came out

- **By our sums the wall at the foot of the booster's oxygen tank should burst.** The only public figure we found is Wikipedia's 3.97 mm, and it names no version. We took 6 bar of gas in the tank. 40.6 metres of liquid oxygen, pushed at 1.44 g, adds 7.1 bar: 13.1 bar in all, a stress of 1,483 MPa. A test tank burst in 2020 at about 956 MPa. The rocket flew, so one of our assumptions is wrong. If the steel is no stronger than that tank's, the lowest rings need at least 6.2 mm before any margin. A later tank of 2020 held a little more; by its figure 5.8 mm would do.
- **The official masses leave little room.** 5,533 t at lift-off, less 3,650 t and 1,600 t of propellant, leaves 283 t for both empty stages and the cargo. The steel and engines we can count already weigh 175 t.
- **Our booster tanks hold 3,557 t, not 3,650 t.** An earlier version matched to one tonne. Then photographs showed one ring fewer than we had drawn and the middle dome lower, and the match was gone.
- **137 readings of the flight, at 84 different seconds, off small pictures.** We could not open SpaceX's broadcast. We read its clock, speed and height off thumbnails of news channels at the Internet Archive. At 0:48 our flight does 984 km/h where the broadcast says 993.
- **Of 195 parts, 3 are on the public record in every way we asked:** that they exist, their shape and their place. 44 rest on what we saw or measured in a picture, 98 are inferred, and for 50 we found nothing public.

We also wrote down four bets before doing the sums. Two were lost, one was won in part, one settled nothing:

| bet | what we said | what came out | |
|---|---|---|---|
| [Weld seams](frontier/edge/result.md) | seams 1.83 m apart ignore each other in an empty tank and weaken each other under pressure | the other way round: 18 % weaker when empty, about 1 % at 2 bar, for steel that never yields | lost |
| [Ice in the fuel pipe](frontier/edge/icepipe/result.md) | 1 to 5 mm of methane ice grows in a bare steel pipe standing in colder oxygen | 1.3 mm in the middle case, 1.2 mm in a second sum. One of its three parts won, one lost, one too close to call | in part |
| [The weight of the ship](frontier/edge/weigh/result.md) | the broadcast fixes it to within 40 t | 165 t with cargo, but anything from 68 to 269 t fits | settled nothing |
| [Hardest push of the air on Flight 13](frontier/edge/maxq13/result.md) | between 0:52 and 1:04 | 1:05, by our method; the plan was 0:58 | lost |

That each bet stood before its sum is the team's own word. The history that would show it is not public.

## Sizes

The ones that matter most. [`SIZES.csv`](SIZES.csv) has 53, each with its grade, its source and its name in the two parameter files.

| | size | grade | from |
|---|---|---|---|
| whole rocket, booster, ship | 124, 72, 52 m | A | SpaceX |
| hull, outside | 9 m | A | SpaceX |
| one welded ring | 1.834 m high, ± 0.010 | B | photograph |
| rings | 35 in the booster, ± 1; 21 in the ship | C | public stacking logs, photograph |
| wall | 3.97 mm | C | Wikipedia, which names no version |
| dome depth | 2.36 m, ± 0.25 | B, for the one we can see | photograph |
| lattice ring | 40 struts in 20 pairs, 2.70 m open, ± 0.03 | B | photograph |
| grid fin | reaches out 4.07 m, 3.53 m wide, 0.46 m deep | B | photograph |
| fuel pipe through the oxygen tank | 2.95 m wide, ± 0.3 | B | photograph of Booster 18 |
| sea-level engine | nozzle 1.3 m, height 2.9 m | A | SpaceX |
| vacuum engine | nozzle 2.3 m, height 4.4 m | A | SpaceX |
| heat tile | 253 mm across, ± 10 | B | photograph |
| tiles cover | 156 of 360 degrees | B | SpaceX's computer image, checked in a photograph |
| launch tower | 146 m high, 27 m from the rocket | C | older figure; distance unmeasured |

**A** SpaceX, NASA or the FAA says so. **B** seen or measured by us in a picture. **C** inferred, with the reasoning and another possibility. **D** we found nothing public that shows it. A piece is drawn at the worst of three grades: is it there, is it that shape, is it in that place. The grades are ours. The hull is the one exception: its surface is drawn as steel because photographs show it, its seams as lines unless somebody counted them.

## Two models

| | the page's model | the detailed model |
|---|---|---|
| where | `cad/`, `vehicles/starship.json` | `rebuild/` |
| pieces | 602, in 195 parts | 234,199, in fifteen groups |
| made with | build123d, exact solids | numpy and manifold3d, closed triangle meshes |
| grades | 3 A, 44 B, 98 C, 50 D (parts) | 10,715 A, 69,944 B, 47,253 C, 106,287 D (pieces) |
| on the page | yes | **no**; all pictures here but `open.png` and `round-0` show it |
| as files | [`cad/out/model.glb`](cad/out/model.glb), [`cad/out/starship-earlier.step`](cad/out/starship-earlier.step) | [`rebuild/solids/`](rebuild/solids), three groups ready in [`rebuild/ready/`](rebuild/ready) |

The detailed model came last, in one night. Nearly half its pieces are guesses: they do a sensible job in a sensible place, and nobody outside the company can say more.

The STEP file is **earlier than the page's model**: 36 booster rings instead of 35, the booster's middle dome 0.8 m higher, and the launch mount before it was corrected. We could not run the CAD program again before publishing. `make step` writes the present one.

## Take a part out

```
python3 rebuild/take_out.py                                   # the fifteen groups
python3 rebuild/take_out.py gridfins                          # every kind of piece in one group, with size and grade
python3 rebuild/take_out.py hotstage strut struts.glb         # the struts, where they stand
python3 rebuild/take_out.py booster_engines "" one.stl --one  # one copy of each kind
```

This needs Python 3 and numpy. The `.glb` files open in Blender, three.js and most viewers. More in [`rebuild/README.md`](rebuild/README.md).

## Change a size

- **On the page, with Python alone.** Edit `vehicles/starship.json` and run `python3 make.py vehicles/starship.json`. `python3 vehicles/check.py vehicles/starship.json` tells you in plain words what is wrong. The format is in [`vehicles/README.md`](vehicles/README.md).
- **In the page's model.** Every dimension stands in [`cad/params.json`](cad/params.json) with its source beside it. `python cad/build.py dia=8.5` tries a change, `python cad/check_fit.py` says whether the engines still fit under the domes, `make` rebuilds the page. This needs build123d, numpy, scipy and trimesh.
- **In the detailed model.** Shared sizes are in [`rebuild/layout.py`](rebuild/layout.py), each group in `rebuild/parts/`. `python -m rebuild.run hotstage` builds one group and checks that every solid is closed. This needs numpy and manifold3d.
- **Another machine.** `vehicles/saturn-v.json` and `vehicles/lovell-telescope.json` run through the same program. No CAD is needed: turned shapes, boxes and bars will do. The telescope was made by an agent that had only this repository; its facts come from search summaries, as its cards say. The skeptic did not check the Saturn V file.

## What is calculated and what is assumed

**Calculated:** the flight, fitted to the broadcast readings and in part to Flight 6; stress in the tank wall and at the domes; crushing of the hull; heat in the tiles; how much the tanks hold; how the building errors add up; the order of the build. Hand sums, our own programs, CalculiX and FEniCSx. [`analysis/gaps.md`](analysis/gaps.md) sets every number beside the official one and says which were fitted. [`validation/README.md`](validation/README.md) has the tests against other people's experiments, misses included.

**Assumed:** 6 bar of gas in the tanks; a wall of 3.97 mm all the way down; 270 t for the empty booster, 160 t for the empty ship and 40 t of cargo, where only their sum can be held against official figures; the depth of the weld dents; the temperatures of the liquids; a 3.5 g limit for the ship; all building tolerances; nearly everything inside the engine bays, the tanks, the chines and the payload bay.

## Every fault we know of

**The page**

- It still draws the thin first model and opens on an older picture.
- Its lift-off time, engine failures and stage events mix what was seen, what was reported and what SpaceX had planned. The page says which is which.
- Most of the flight between 0:43 and the landing was seen only in short glimpses. Nobody's picture showed the ship's engines stopping.
- Our flight is 55 km/h slow at 2:40 to 2:50 and 146 km/h slow at 6:30.
- 53 of the dates in the build rest on one news site. 47 of the 152 steps have guessed dates.
- One quote, about the steel of the lattice struts, is about something else (F41 in [`faults.md`](faults.md)).

**The sizes**

- SpaceX's computer image gives the two long chines as 31.4 m. A photograph of the next booster reads 28.5 m, ± 1.5. We draw 31.4 and have not settled it.
- Our two measurers disagree on how far the front flaps reach: 2.65 m or 3.35 m. We draw the second.
- The distance from the rocket to the tower is unmeasured, so every size read at the tower is weak.

**The sums**

- As drawn, the oxygen tank would burst, and the ship's skirt carries 15 times what its bare skin can take. The ribs must do the work, and we have not modelled the ribs.
- Our two finite element programs agree on how strong a perfect cylinder is. Real ones carried only 23 to 62 % of that.
- The seam sums missed a published set of seven crushed cylinders by up to 27 %; the pass mark was 20 %. They also need a wall that never yields.
- The tile sums give 104 °C for the skin after landing, where the Shuttle's sensor peaked at 43 °C.
- At a step in a weld we predict 13 to 14 % more stress than was measured.
- On Flight 13 our way of finding the hardest push of the air came out seven seconds later than SpaceX's plan. On Flight 12 it is eleven.
- The full rerun of the numbers (`check.sh`) was last run before the launch mount was corrected.

**The detailed model**

- 106,287 of its 234,199 pieces are guesses, and most of what is hidden is one.
- The outer engine bells are 1.20 m wide, not the published 1.30. At full size they touch at the ring radius we chose.
- Some pieces run into each other: skirt ribs in the ship's engine bay and in its hull; the fuelling flaps and those ribs; the feet of the front flaps and the nose ribs; one fuelling plate and a chine.
- The booster's skin has no holes for the shafts of the fins. One rib of a flap touches nothing.
- The ribbed band at the booster has 140 ribs; photographs suggest 80 to 95.
- In the lift-off picture the scrub looks like folded paper, the fire is too pale and on one side only, the tiles are too speckled, and a lorry stands where none would. In the engine picture some bells look like chrome and the mouths are black. The cutaway glitters and the exploded view is dark and cut off.

[`faults.md`](faults.md) holds the skeptic's list, with what was fixed.

## Who has checked it

Only other AI agents, copies of the same one. Nobody has built, measured or flown anything for this.

- **Measured twice.** Two agents measured the same photographs without seeing each other's figures. Of 32 things both measured, [31 agree](measure/comparison.md) within twice their stated errors. The one that does not is the reach of the front flaps.
- **Recomputed.** The skeptic did nine sums again by hand, thrust over weight, the 283 t and the wall stress among them. Eight came out the same and one looked plausible; one match with an official figure turned out to have been tuned. The ice had a second sum by an agent that saw only the bet, the seams a separate one by the skeptic.
- **Sources read again.** Four agents opened the sources behind 27 of our notes on older rockets, tanks and tiles. Five held, 21 said more than their source, one was wrong. [Every change](frontier/fact-check.md) is listed. A fifth reader then took eleven rewritten notes: one held, nine said more than their source, one was wrong. A last one took five more and found all five a little too strong.
- **For this publication** we rebuilt the page from its data, counted the solids again, and checked that all 12,177 stored shapes are closed. We did not run the solvers, the CAD program or the picture maker again.
- **A second reader**, an AI agent that made none of this, then read the files and did these again from them, with programs of its own where it could:
  - 13.1 bar and 1,483 MPa at the foot of the oxygen tank; 6.2 mm and 5.8 mm as the wall that would hold; 8.4 bar as the most a 3.97 mm wall holds;
  - the booster's 3,557 t, by dropping 20 million random points into the tank shape (3,556.6 t); the shape and the liquid temperatures were taken as given;
  - 283 t left for both empty stages and the cargo; 1.49 as thrust over weight at lift-off;
  - 3, 44, 98 and 50 parts by grade; 234,199 pieces and their grades; 12,177 stored shapes, none open and none inside out;
  - 1,037 claims, 152 build steps with 47 guessed dates, 53 on one news site, 137 readings at 84 seconds;
  - 1:05 for the hardest push on Flight 13, by running the team's own program again.

  All came out as printed. It also found mistakes, now corrected and listed in [`NOT-INCLUDED.md`](NOT-INCLUDED.md): the table of the two measurers was out of date, and it called them people.

**Nobody has checked** the guessed parts, whether the detailed groups fit each other closely, most of the 1,037 claims against their sources a second time, or anything against the real rocket.

## Go on from here

1. Put the detailed model on the page.
2. Open SpaceX's broadcast of Flight 12, which we could not. [This list](analysis/flight/README.md) names the seconds that would close our gaps.
3. Find one public sentence on how thick the lowest rings are.
4. Take one group in `rebuild/parts/`, find a photograph of it, and turn its Ds into Bs.
5. Fix the clashes above. `python -m rebuild.whole` lists them.

Fork it, change what you like, and publish what came out, misses too.

## What is where

| | |
|---|---|
| `page/` | the finished pages and the viewer they are made from (`view/`) |
| `vehicles/` | one data file per machine |
| `cad/`, `rebuild/` | the two models |
| `renders/` | the pictures, and earlier rounds of them |
| `sources/` | 1,037 claims, each with grade, quote and link; `parts.csv` lists the 195 parts |
| `measure/` | the two sets of measurements |
| `frontier/`, `frontier.jsonl` | what older machines taught, open questions, the four bets |
| `analysis/`, `validation/`, `tolerances/` | the sums, and how they did against real experiments |
| `build.json` | the build as 152 linked steps |
| `faults.md`, `decisions.jsonl`, `making/` | what was found wrong, what was chosen and why, how it went |

What is left out, and what we changed: [`NOT-INCLUDED.md`](NOT-INCLUDED.md). Whose work is in here: [`CREDITS.md`](CREDITS.md). Checksums: `shasum -a 256 -c CHECKSUMS.sha256`.

## Licence

Our own work is under [MIT](LICENSE-MIT) or [Apache 2.0](LICENSE-APACHE), as you like. Quotes, data and the typeface that are not ours keep their own terms, listed in [`CREDITS.md`](CREDITS.md).
