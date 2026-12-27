# Do the tools match real experiments?

We ran every method on tests other people measured before using it on the ship. Hits and misses are both here. The data files in `data/` hold the points we read, by eye, from the scanned figures, with their pages. Figures are not copied.

| test | what we compared | result | verdict |
|---|---|---|---|
| Pressurised tube with a mismatched weld. [NASA TN D-3608](https://ntrs.nasa.gov/citations/19660026833), 1966, figure 9(a), page 14 | 53 strain-gauge readings against hand theory, CalculiX and FEniCSx | Typical error 4 to 5% of the main stress in all three. The two codes agree with each other to 0.14%. | Hit |
| Same tube, right at the step (0.1 inch away, outside face) | the highest reading | We predict 13 to 14% more stress than the gauge read, in all three methods | **Miss** |
| Crushing plain cylinders. [NACA Report 473](https://ntrs.nasa.gov/citations/19930091547), 1933, figure 9, page 11 | 34 tests, up to a radius 1,416 times the wall (Starship's is about 1,130) | NASA's design rule ([SP-8007](https://ntrs.nasa.gov/citations/19690013955), 1968, equation 5) is below every test: 44 to 80% of the measured strength | Hit for these 34 careful aluminium-alloy cylinders. Not a floor for welded steel: eight shop-welded cylinders (Illinois, 1933), radius 450 to 990 times the wall, failed at or below the rule |
| Same tests, perfect-shell theory | what CalculiX and FEniCSx solve | Real cylinders carried only 23 to 62% of it. Two codes agreeing says nothing about real strength here. | **Miss** |
| Crushing with gas pressure inside. [NACA Report 1027](https://ntrs.nasa.gov/citations/19930090955), 1951, table 1, page 3 | 7 tests on one kind of cylinder, most on one that had already buckled once | The rule gives 66 to 92% of the measured strength | Hit: safe |
| Shuttle tile in flight, STS-5. [NASA TP-2657](https://ntrs.nasa.gov/citations/19870020362), 1986, figures 18, 27, 31, pages 31, 39, 43 | tile face temperature | Peak 821 C, flight 794 C. Typical error 40 C, worst 71 C | Hit |
| Same tile, metal skin until landing | skin temperature | Typical error 6 C, worst 18 C | Hit, but see below |
| Same tile, metal skin after landing | peak skin temperature | We say 104 C. The flight sensor peaked at 43 C | **Miss** |
| Flight 6 entry (webcast overlay, [read by software](https://github.com/SofieBrink/StarshipTelemetryExtractor)) | height and speed | Within 0.6 km and 60 km/h | Not a test: lift was fitted to it |
| Flight 12 planned times ([SpaceX](https://www.spacex.com/launches/starship-flight-12)) | when it slows through, then below, the speed of sound | 18 s late and 8 s early, over a 65 minute flight | Fair: both left free, though splashdown time was fitted |

## What is weak

- **The skin after landing.** NASA's own model missed the same way, and its authors blame cool outside air entering the wing (pages 11 and 12). We do not model that. We also guessed the skin's effective thickness, 3 mm; 2 mm gives a peak of 138 C and 4.5 mm gives 73 C. The skin result before landing is therefore only partly a test.
- **Strain pad.** Nomex felt properties stand in for the pad under the tile.
- **Peak heating.** The Sutton-Graves formula ([NASA TR R-376](https://ntrs.nasa.gov/citations/19720003329), 1971) is used as published. We did not test it against a flight.
- **Dome stress.** The weld test above is the nearest experiment we found. We have no measured strains from a shallow dome joined to a ring.
- **Shell folding at the dome edge.** We compute the squeeze, not whether the edge wrinkles.
- **Reading figures by eye** adds 1 to 3% to every comparison.

Run them: `python validation/validate_mismatch.py`, `validate_buckling.py`, `validate_tile.py`. Results land beside them as `.json`.
