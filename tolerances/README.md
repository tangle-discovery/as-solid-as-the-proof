# How far off could it be built?

No SpaceX tolerance is public. Every input here is our assumption, listed with its reason in the `inputs` field of `results.json`. Run `python tolerances/stack.py`.

- **Straightness.** 35 booster rings and 21 ship rings, each with its own height error, weld shrinkage, tilt and sideways step. Worst case adds every error the same way. The statistical case draws 200,000 builds and reports the value that 99.7% stay within. It assumes the errors are independent; a jig that is always off the same way would push the result toward the worst case.
- **Tile gap.** Neighbouring tiles 253 mm apart (measured from a photo), on a hull that shrinks when cold and is not perfectly round. In the worst case the gap closes and the tiles touch; statistically it stays open.
- **Not included.** Bending of the stack under its own weight or wind, dents, local waviness beside welds, heating of the hull during entry.
