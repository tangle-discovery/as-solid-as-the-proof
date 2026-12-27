# The detailed model

234,199 placed pieces of 2,702 kinds, in fifteen groups. Every shape is a closed solid made by a program in `parts/`. Repeated pieces are stored once and placed many times: 3.5 million triangles stored, 34.5 million placed. Metres; z points up, 0 is the mouth of the booster's engines, the tower stands at +x and the heat shield faces -x.

**Most of what you cannot see from outside is a guess.** Each piece has a grade: A published, B seen or measured in a photograph, C reasoned, D guessed. Do not read a D as a fact about the real rocket.

| group | what it is | pieces | A | B | C | D |
|---|---|---|---|---|---|---|
| `arms` | the tower's two catch arms, their carriage, and the arm that fuels the ship | 7,306 |  | 568 | 832 | 5,906 |
| `booster_engines` | the 33 engines and what is packed round them | 19,262 |  | 6,585 | 8,393 | 4,284 |
| `booster_ext` | the booster's outside fittings: chines, cable run, fuelling plates | 13,706 | 14 | 5,548 | 1,806 | 6,338 |
| `booster_hull` | the booster's rings, seams, ribs and bands | 22,589 | 62 | 11,037 | 388 | 11,102 |
| `flaps` | the ship's four flaps, hinges and drives | 11,798 |  | 3,172 | 2,584 | 6,042 |
| `gridfins` | the three grid fins, shafts and drives | 5,981 |  | 2,205 | 230 | 3,546 |
| `heatshield` | the ship's black tiles, pins and felt | 26,846 | 8,171 | 3,388 | 12,491 | 2,796 |
| `hotstage` | the lattice ring between the stages | 10,336 |  | 5,569 | 1,946 | 2,821 |
| `mount` | the launch mount with its clamps, hoods and rails | 18,121 |  | 3,046 | 6,035 | 9,040 |
| `payload` | the payload bay: floor, dispenser, 22 dummy satellites, door | 6,230 |  |  | 47 | 6,183 |
| `plant` | ground, roads, tank farm, crane, second tower | 25,294 |  | 108 | 6,020 | 19,166 |
| `ship_engines` | the ship's six engines and their bay | 11,479 |  | 1,838 | 255 | 9,386 |
| `ship_hull` | the ship's rings, ribs, nose and outside fittings | 8,497 | 2,379 | 1,273 | 2,272 | 2,573 |
| `tanks` | domes, fuel pipe, header tanks and baffles of both stages | 14,883 | 89 | 900 | 1,053 | 12,841 |
| `tower` | the launch tower with floors and stairs | 31,871 |  | 24,707 | 2,901 | 4,263 |

## Look at it

`ready/` has three groups as `.glb` files: the lattice ring between the stages, the grid fins and the booster's engines. The others take a few seconds each:

```
python3 rebuild/take_out.py tanks "" tanks.glb                 # a whole group
python3 rebuild/take_out.py all "" starship.glb                # everything, about 90 MB
python3 rebuild/take_out.py hotstage,gridfins strut --grade AB # list the well-known struts only
```

`solids/mod/<group>.npz` holds the shapes: `0v` corners, `0f` triangles, `0a` places (4 x 4) for the first kind, then `1v` and so on. `<group>.json` holds name, material, grade and count in the same order.

## Change it

You need numpy and manifold3d (`pip install numpy manifold3d`).

| file | what it is |
|---|---|
| `layout.py` | every shared size, marked P published, M measured, A assumed |
| `kit.py` | closed shapes, bolts, flanges, clamps, placing |
| `parts/*.py` | one program per group: `def build(m): m.add(name, shape, material, places, grade)` |
| `run.py` | builds one group and checks it: `python -m rebuild.run hotstage` |
| `whole.py` | counts everything, finds pieces that float and groups that stand in the same space: `python -m rebuild.whole`, with `--build` to make all of it again |
| `shot.py` | a quick picture: `blender -b -P rebuild/shot.py -- out=x.png mods=hotstage,gridfins az=218 el=2 at=0,0,68 wide=16 px=700 spp=8` |
| `pictures.py`, `look.py` | the pictures in `renders/`, their light and materials |
| `LOOK.md` | what public photographs show of the real one, and what we got wrong |

Pictures were made with Blender 4.2; 4.0 is too old. First run `python rebuild/pictures.py steam .33` once for the steam, then for example `blender -b -P rebuild/pictures.py -- hero out=hero.png px=900 spp=12`. That took about 100 seconds on a large machine.

Results go to `rebuild/solids/`, or to the folder named in `STARSHIP_OUT`.

**Not tested since we moved it.** The programs wrote to a folder outside the repository. For publication we pointed them here. `whole.py` was run after that, with a stand-in for manifold3d, which it loads but does not use; it gave the count above. `take_out.py` was run on every group. The builders and the picture maker were not run again, because manifold3d and Blender 4.2 were not at hand.

## Weakest, worst first

1. The insides of the cutaway glitter like foil, so ribs and baffles cannot be read. A calmer version is in the code but was never rendered.
2. The exploded view is too dark, and the mount is cut off.
3. Lift-off picture: scrub like folded paper, pale fire on one side only, a smooth blue-grey lump of smoke left of the mount, frost like card, tiles too speckled and too pale. The catch arms are open 17 degrees but still seem to close round the ship.
4. Engines: some bells came out as chrome (`bell_hot` in `look.py`) and the mouths are black.
5. Tiles: the white chips are too many and too big.
6. The outer engine bells are 1.20 m wide, not 1.30. A ring radius of about 4.16 m would fit the full size.
7. Groups that stand in the same place: skirt ribs in `ship_engines` and `ship_hull`; the fuelling flaps and the ship's skirt ribs; the feet of the front flaps and the nose ribs; the fuelling plate at 340 degrees and a chine. The booster's skin has no holes for the fin shafts. One rib of a flap touches nothing.
8. Ports on the booster scale to 0.7 m in photographs, not 1.4. The ribbed band shows 80 to 95 ribs, not the 140 built.
9. Plain faces that want work: the sides of the chines, the housing of the upper cable run, the large bells of the ship, the tops of the dummy satellites, the bay door, the tower's armour.
