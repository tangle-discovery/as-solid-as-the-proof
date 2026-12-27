# What is not in this repository

## Never made

- The detailed model on the page. The page still draws the first, thin one.
- Shape files with exact surfaces (STEP) of the detailed model. Its solids are closed triangle meshes.
- A STEP file of the page's model as it is now. `cad/out/starship-earlier.step` is older, see the README; `make step` writes the present one.
- The ribs of the hull in the strength sums.
- The film of the lift-off that the team had planned.

## Left out

- The recordings and conversations of the agents, and their working instructions to each other: `NEXT.md` and `rebuild/BUILDERS.md`. What `NEXT.md` said about weak points and open work is in `README.md` and `rebuild/README.md`.
- `rebuild/slot.py`, which made programs wait for each other on the computer they were written on.
- An earlier version of the page, from the evening before. It held mistakes that this one corrects: 36 booster rings, tanks that matched the official figure to one tonne, an engine that quit six seconds too early.
- Copies of other people's web pages, photographs and broadcast pictures. They are linked. `sources/raw/` is where `python3 sources/fetch_sources.py` puts the pages it downloads.
- The two NIST tables that the ice sums read. NIST holds the copyright in its standard reference data. `python3 frontier/edge/icepipe/fetch_nist.py` fetches them; what it fetched on 27 December 2026 was the same, number for number, as what the team used.
- The history of the work. `faults.md`, the predictions and the results name commits by number; those are not public. So that a bet was written before its sum is the team's own word.
- One note about a tank that caved in in 1978. Nobody had checked it against its source.

## Changed

No size of the rocket and no step of a calculation about it was changed.

- **The page**, `page/index.html`: it named the author of a forum post by account. It now says "A contributor to r/SpaceX". What else differs from the team's last version is under "Found by the second reader" below. The same words were changed in `frontier.jsonl`, `frontier/in/weigh.jsonl`, `frontier/fact-check.md` and `frontier/edge/weigh/result.md`.
- `page/starship-framed.html` is made from it by `page/make_post_page.py`, for sites that show a page inside a sealed frame. It forgets your claims when you close it; otherwise it is the same.
- `making/moments.md` and `decisions.jsonl`: "a reviewer" for a working title, and one person's words taken out.
- `faults.md`: folder names of a private computer taken out of row F39.
- `rebuild/kit.py`, `shot.py`, `pictures.py`, `run.py`, `whole.py`: they read and write `rebuild/solids/` now, not a folder outside the repository, and no longer wait for each other.
- `rebuild/solids/mod/`: packed smaller. Every array is the same.
- `frontier/edge/icepipe/run.py` says what to do when the NIST tables are missing.
- `README.md`, `rebuild/README.md` and `renders/README.md` were written for this publication, on the basis of the team's own.
- The licence. The team had written MIT for code and CC BY 4.0 for text; all of it is now `MIT OR Apache-2.0`.

### Found by the second reader

- **The table of the two measurers** (`measure/comparison.md`, `.json`, and the same table on the page) was older than the measurements it compares. Made again, it has 32 shared rows and 31 agree; it said 29 and 28. `measure/compare.py` also paired two rows that carry the same number but measure different things (14c and 30). They are kept apart now.
- **Agents, not people.** The page and seven of our 1,037 claims said "two people" measured or counted. They were AI agents. So said `faults.md`, `making/moments.md` and `measure/`. All now say so, and the page says on its first screen that AI agents made it, as do the two other machines.
- The page gave the depth of the oxygen as 42 m in one place and 40.6 m in another. It is 40.6 m, at 1.44 g, in both. The pressure was right.
- "137 moments of the flight" were 137 readings at 84 different seconds.
- `tolerances/README.md` said 36 booster rings where its sum uses 35.
- `SIZES.csv` now mentions the photograph that disagrees about the long chines, and the README lists that and the reach of the front flaps as faults.

## Added

`rebuild/take_out.py`, `rebuild/ready/`, `SIZES.csv`, `CREDITS.md`, `page/view/OFL.txt`, `frontier/edge/icepipe/fetch_nist.py`, `page/make_post_page.py`, `CHECKSUMS.sha256`, this file.
