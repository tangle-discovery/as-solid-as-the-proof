# Whose work is in here

Our own work is `MIT OR Apache-2.0`. What is listed below is not ours, is not relicensed by us, and keeps its own terms.

**Starship, Super Heavy, Raptor and SpaceX are names of Space Exploration Technologies Corp.** We use them to say which machine we mean. SpaceX has no part in this. No picture, drawing or model of SpaceX's, or of any news site, is in this repository.

## Quoted

Short quotes stand beside the claims they support, each with its link, in `sources/claims.jsonl`, `sources/sources.jsonl`, `parts.csv`, `vehicles/starship.json`, `frontier.jsonl` and on the page. The longest has about 250 characters. They belong to their authors.

| source | terms | what it gave us |
|---|---|---|
| [SpaceX](https://www.spacex.com/vehicles/starship/): vehicle and flight pages, prospectus of 5 June 2026 | all rights reserved | sizes, thrust, masses, planned times, what happened on the flights |
| SpaceX photographs, turntables and broadcast | all rights reserved; linked and measured, never copied | every B grade; speed and height during the flight |
| [FAA](https://www.faa.gov/space/stakeholder_engagement/spacex_starship) environmental papers and mishap pages | US government work | tanks, tiles, the loss of the booster |
| [Internet Archive](https://archive.org/details/tv): the TV news archive's small public pictures, and old copies of SpaceX's pages in the Wayback Machine | the stations' and SpaceX's; linked, and the numbers read off | 137 readings of the flight, sentences no longer on SpaceX's pages |
| [Wikipedia](https://en.wikipedia.org/wiki/SpaceX_Starship) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), Wikipedia contributors | history, wall thickness of older vehicles, the 2020 tank test |
| [Ringwatchers](https://ringwatchers.com), [Starship Desk](https://starshipdesk.com), NASASpaceflight, Space.com, Tesla Oracle | all rights reserved, as far as we can tell | stacking logs, dates of the build |
| NASA reports and histories, NASA oral histories, OSTI papers | mostly US government work; people quoted by name in public interviews keep their words | what older rockets, tanks and tiles taught |
| Books and journal papers named in `frontier.jsonl` and `frontier/` | their publishers' | open questions and older knowledge |

`python3 sources/fetch_sources.py` downloads the pages again; `sources/raw_hashes.json` has the fingerprints of the copies we read.

## Data

| file | whose | terms |
|---|---|---|
| `validation/data/flight6_telemetry_5s.csv` | [Starship Telemetry Extractor](https://github.com/SofieBrink/StarshipTelemetryExtractor), which read Flight 6's broadcast by software; we keep one reading every five seconds | MIT, notice below |
| `validation/data/lundquist_1933_fig9.csv` | Eugene Lundquist, [NACA Report 473](https://ntrs.nasa.gov/citations/19930091547), 1933; read by eye from figure 9 | US government work |
| `validation/data/lo_crate_schwartz_1951_table1.csv` | Lo, Crate and Schwartz, [NACA Report 1027](https://ntrs.nasa.gov/citations/19930090955), 1951, table 1 | US government work |
| `validation/data/bizon_morgan_1966_fig9a.csv` | Bizon and Morgan, [NASA TN D-3608](https://ntrs.nasa.gov/citations/19660026833), 1966; read by eye from figure 9(a) | US government work |
| `validation/data/sts5_ws240_bay3.csv` | [NASA TP-2657](https://ntrs.nasa.gov/citations/19870020362), 1986; read by eye | US government work |
| a few densities in `analysis/propellant/tanks.py`, and the triple points and heat of melting in `frontier/edge/icepipe/` | [NIST Chemistry WebBook](https://webbook.nist.gov/chemistry/), SRD 69 | NIST's; quoted as facts. The full tables are not here |

The design rule for crushed cylinders is NASA's [SP-8007](https://ntrs.nasa.gov/citations/19690013955), 1968. John Hutchinson's formula of 1964 is used as a check on the seam sums. That neighbouring ring welds weaken each other was known to silo engineers before us: Rotter, Teng, Pircher, Bridge, Hübner and Saal are named in [`frontier/edge/result.md`](frontier/edge/result.md).

## Typeface

The large date numerals are cut from **Noto Sans Khmer**, Copyright 2022 The Noto Project Authors, under the SIL Open Font License 1.1. The cut is `page/view/tall.woff2.b64`, and it is inside `page/shell.html` and all pages. Its licence is [`page/view/OFL.txt`](page/view/OFL.txt).

## Programs we used, not included

[build123d](https://github.com/gumyr/build123d) and Open CASCADE, [manifold3d](https://github.com/elalish/manifold), numpy, scipy, trimesh, [gmsh](https://gmsh.info), [CalculiX](http://www.calculix.de), [FEniCSx](https://fenicsproject.org), [Blender](https://www.blender.org), esbuild. The page uses no library.

## Notice: Starship Telemetry Extractor

```
MIT License

Copyright (c) 2024 Sofie

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

```
