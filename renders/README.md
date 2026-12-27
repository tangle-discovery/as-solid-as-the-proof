# Pictures, not photographs

Every picture here is a render, made in Blender's Cycles from our own solids. No picture or model from anywhere else is in them. SpaceX has no part in this.

| file | what it shows |
|---|---|
| `hero.png` | the whole machine leaving its mount, from 1,500 m with a long lens |
| `closeup-truss.png` | the lattice ring between the stages, from 300 m, before fuelling |
| `closeup-engines.png` | the 33 bells and what is packed above them |
| `closeup-tiles.png` | the edge of the heat shield |
| `closeup-mount.png` | the deck and the hold-down ring |
| `cutaway.png` | both stages lying in a hall, a slice of 124 degrees taken out of each |
| `exploded.png` | every group floating apart |
| `open.png` | both stages cut open, from the first, thinner model |
| `rounds/` | earlier versions, kept; `round-6-engines-smooth-bells.png` is newer than `closeup-engines.png`: smoother bells and better numbers |

**From the solids in `rebuild/`:** rocket, tower, arms, mount and site. 234,199 placed pieces, each a closed solid with a grade: A published, B read off a photograph, C reasoned, D guessed. Nearly half are D. What sits inside the chines, above the bells, in the payload bay and in the tanks is mostly D: it does a sensible job in a sensible place, and nobody outside the company can say more.
**Drawn by eye:** frost, stains, fire, steam, sky, water, light, the hall and its cradles. None of it is computed. Frost and steam follow what SpaceX's own pictures of 15 April, 11 May and 22 May 2026 show.
**Not how it was:** Flight 12 left at 5:30 in the afternoon. The light here is chosen, not worked out for that hour.

Pieces too small to see, or hidden behind the skin, are left out of a picture to save memory. They are in the solids. How to make a picture: [`rebuild/README.md`](../rebuild/README.md).

## What is still wrong in them

An agent that built nothing compared them with photographs of the real rocket. In the lift-off picture the scrub looks like folded paper, the fire is pale and strong on one side only, the frost is as smooth as card, and a lorry stands on the road in front of the mount, where none would be. The solids no longer have that lorry; the picture was made before. In the cutaway the insides glitter so much that ribs are hard to read. The exploded view is too dark and cuts off the mount. In the picture of the mount there is a black patch of ground at the left edge, cause unknown.

## The old model

`rounds/round-0-hero-old-model.png` and `open.png` came from the thin model in `cad/` (602 pieces now), with `prepare.py`, `hero.py`, `open.py`. The interactive page still opens on that older picture.
