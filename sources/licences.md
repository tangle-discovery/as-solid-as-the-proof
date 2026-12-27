# Sources and their licences

Every source is listed in `sources.jsonl`, with its address and a fingerprint of the saved text.

| Source | Licence | How it is used here |
|---|---|---|
| SpaceX web pages, flight pages, prospectus | All rights reserved | Short quotes and links |
| SpaceX photos and videos | All rights reserved | Measured and linked. No image is copied here |
| FAA environmental documents | US government work, public domain | Quotes and links |
| Wikipedia | CC BY-SA 4.0 | Quotes, credited to Wikipedia contributors, with links |
| Ringwatchers, Starship Desk, Space.com, Tesla Oracle | All rights reserved, as far as we can tell | Short quotes and links |

Saved page texts live in `sources/raw/`, which is not in the repository because most of them are copyrighted.
`fetch_sources.py` downloads them again. `raw_hashes.json` holds the fingerprint of the copies we read.

## How the record is made

- `record_parts.txt`: names and plain descriptions.
- `record_claims.txt`: each claim with its grade, source and quote.
- `build_record.py`: turns them into `claims.jsonl`, `sources.jsonl` and `parts.csv`. Grades in `parts.csv` come from the claims.
- `check_quotes.py`: finds every quote in its saved text and checks the grading rules. It fails if anything is wrong.

`check_quotes.py` skips the quotes, says how many, and still passes when no texts are saved. Run `fetch_sources.py` first for the full check.

## Reading parts.csv

- **Our explanation, not graded:** why_it_exists, located_by, held_by, access, process and mass. The column text_basis says so on every row. "(Block 2)" or "Details come from earlier vehicles" means it is not confirmed on V3.
- **b_basis:** what a B grade was measured on. `photo` is a picture of the real vehicle. `render` is SpaceX's computer image, which differs from the real vehicle in places. A photo is used where both exist.
- **exists_url, count_url, shape_url, position_url, material_url:** the source behind each grade. Empty means unknown.
- **A** needs an official source about V3, or about Ship 39 or Booster 19. Official statements about Starship in general, or about another vehicle, give C.
- Lengths written from `measure/m1.csv` and `measure/m2.csv` are read from those files at each build.

## The dossier

`dossier.json` holds, for every part, the proof behind each grade, what public evidence would settle it, and what else it could be. `settle` and `alt` are written by hand in `record_dossier.txt`. `python3 sources/build_dossier.py` rebuilds it after `build_record.py`, and `--check` tests it. Dates are publication dates; `null` means we do not know. Only public photos, filings and statements are wanted.
