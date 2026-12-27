# One file per machine

```
python3 vehicles/check.py vehicles/mine.json     # what is wrong, in plain words
python3 make.py vehicles/mine.json               # writes page/mine.html
```

## The smallest file that works
```json
{
 "id": "mine", "name": "My machine", "tagline": "What it is, in one line.",
 "disclaimer": "Independent work.", "start": "2020-01-01", "launch": "2021-06-01T12:00:00Z", "height_m": 8,
 "parts": [
  { "id": "tank", "name": "Tank", "count": "1", "why": "Holds the water.", "material": "steel",
    "grades": {"exists": "A", "count": "C", "shape": "B", "position": "B", "material": "D"},
    "proof": [{"for": "exists", "kind": "photo", "title": "Site photo", "url": "https://example.org/photo", "date": "2020-03-01", "says": "The tank on its stand."},
              {"for": "shape", "kind": "photo", "title": "Site photo", "url": "https://example.org/photo", "date": "2020-03-01", "says": "Twice as wide as the ladder is long, within 5 cm."},
              {"for": "position", "kind": "photo", "title": "Site photo", "url": "https://example.org/photo", "date": "2020-03-01", "says": "It stands on the one-metre plinth."}],
    "settle": "A photo with a person beside it for scale.", "alt": "It could stand a metre higher.",
    "appears": "2020-03-01", "appears_basis": "reported",
    "shapes": [{"type": "lathe", "profile": [[2, 0], [2, 6], [0, 7]], "at": [0, 0, 1], "finish": "steel", "skin": true}] }
 ]
}
```
Metres, z up, z = 0 at the bottom. A part is drawn at the worst of `exists`, `shape` and `position`: A and B solid, C thin lines, D amber outline.

## Shapes
| type | needs |
|---|---|
| `lathe` | `profile`: `[[radius, z], …]` turned round the z axis; `seg` for smoothness |
| `cyl` | `r`, `h` |
| `box` | `size`: `[x, y, z]`, centred |
| `prism` | `points`: `[[x, y], …]`, `h` |
| `strut` | `from`: `[x, y, z]`, `to`: `[x, y, z]`, `r`. A round bar between two points: use these for lattices |
| `mesh` | `name` in the file named by `meshes`. Starship uses this for its CAD parts |

Each can also have:
- `at` `[x, y, z]`, and `rot` `[x, y, z]` in degrees. The shape turns about z first, then y, then x
- `ring` `{"n": 5, "r": 3, "start_deg": 0}`: copies in a circle, each turned to face outwards, after `rot`
- `finish`: steel, steel2, dome, tube, dark, bell, power, white, black, gold, red, concrete, tower
- `skin: true`: an outer wall, which opens so people can see in. Leave it off a bowl or a wing
- `draw`: a grade for this shape alone
- `appears`: a date for this shape alone

## Optional
- `launch`: the date everything leads up to; the last date in the file if left out. `launch_words` says it your way.
- `grade_words`: four sentences, for A, B, C and D, if yours differ from the usual. A is for the makers or a public authority; a good book is a B.
- `cutaway`: `{"centre_deg": 62, "half_width_deg": 46}`, where skins open. The camera starts near 34 to 70 degrees round from x. Use 0 for closed.
- A part with `"shapes": []` is listed under "All parts" but not drawn.
- `frontier`: a file of rows like those in `frontier/README.md`. Old lessons speak at the moment you give them, and open questions make the ending.
- `record_seconds`: how long the build takes to play, 30 if left out.
- `steps`: `[{"id", "name", "start", "end", "grade", "guessed", "source", "url", "key"}]`. The caption at each date, with its link. Point a shape at one with `"step": "id"`. `"key": true` makes sure a turning point gets its moment, even if nothing is drawn.
- `numbers`: `[{"title", "text", "columns", "rows"}]`, tables behind "Numbers and method".
- `flight`: a trajectory file. Leave it out and the page ends when the machine is complete.
- `python3 page/poster.py mine` makes the picture shown while the page loads (needs playwright).

## Grades are the point
Grade what you can show, not what you believe. Where you cannot show it, say what would settle it.
