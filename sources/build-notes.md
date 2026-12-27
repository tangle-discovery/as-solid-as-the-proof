# Build order notes: Ship 39 and Booster 19

Rebuild: `python3 analysis/schedule/make_build.py && python3 analysis/schedule/cpm.py`. The first writes `build.json`, the second checks it, adds the critical path, floats and parallels, and writes `analysis/schedule/results.json`.

## Sources read on 23 December 2026
- Ringwatchers, "The History of S39 & B19": the backbone from February 2026 on.
- NASASpaceflight: 17 articles read whole and 7 searched for these two vehicles, September 2025 to December 2026. The earlier team could not open them. They supply the factory flow, the stacking rules and most of the reasons for waiting.
- Starship Desk build history: the only opened log with a date for every section.
- Wikipedia, Starship flight test 12, from a copy saved by the earlier team. A fresh fetch was refused.
- SpaceX's Flight 12 record, for the launch.
- Not opened: the Fandom wiki. Four details rest on an earlier search summary of it: aft flap days, first two booster engines, F2:4 on 17 December, flight termination fitting on 16 May. Each is marked.

Post times (such as "Stack complete", 10:53 on 24 December) are computed from X post numbers, which contain the time. Check: NASASpaceflight's launch post computes to 17:31 on 22 May 2026, one minute after liftoff.

## Waited for, or only later
`after` holds real dependencies, each with a kind in `edge_kind`: physical, resource (shared bay, stand, pad or vehicle), documented, role (change of flight assignment), or test sequence (the order the tests ran in, a choice). Of 175 links, 124 are physical and 29 are test sequence. Everything else that merely came later is unlinked; notable cases are in `happened_later`. Documented delays are in `waits`.

## Where dates disagree
| Event | Dates | Used | Why |
|---|---|---|---|
| B19 stacking starts | 25, 26, 27 Nov 2025 | all three | First section in, dome in, first join |
| B19 build length | 25, 26, 28, 30 days | none | Each matches its own start, end and way of counting: 25 Nov to 20 Dec; 27 Nov to 23 Dec; 26 Nov to 23 Dec counting both ends; 25 Nov to 24 Dec counting both ends |
| B19 fully stacked | 23, 24, 26 Dec 2025 | 23 to 24 Dec | Lifting stand moved in by 16:21 on the 23rd; SpaceX announced it at 10:53 on the 24th |
| S39 oxygen header tank | 16 Mar, 7 Apr, 9 Apr 2025 | all three | Seen, moved to the nose line, fitted |
| S39 fully stacked | 13, 15 Nov 2025 | 15 Nov | NASASpaceflight and Starship Desk against Ringwatchers alone |
| S39 cold tests 2 and 3 | 2 and 3 Mar, or 3 and 4 Mar | both | Overnight tests |
| B19 first spin prime | 11, 12 Mar | 11 Mar | Two logs against Wikipedia |
| B19 ten-engine firing | 0.37, about 1, 2.135 s | 2.135 s | SpaceX video, as relayed by NASASpaceflight |
| B19 second firing | 1.88, about 3 s | 1.88 s | Ringwatchers citing SpaceX |
| B19 engines after March | 23 added, half replaced, all 33 replaced | all 33 | SpaceX video, as relayed: half were damaged, all were swapped |
| S39 firing | 52, 60 s | 52 s | NASASpaceflight timing |
| Loading test, 20 May | completed, stopped | stopped | NASASpaceflight and Starship Desk |

## Placed by us
- All ring, dome and barrel work (grade D for date, except the end of A6:4). Rule: finished 7 days before the section's first move, after 21 days of fitting out, 7 of ring making and 14 of dome making. A6:4 ends on its first sighting, 11 August 2025.
- Nosecone forming, methane header fitting, nose tile pins and forward flaps: order reported, dates ours.
- Gas bottle swap, grid fins, ship engine change and the 15 days of ship closeout: something is reported, the exact days are ours.
- Weld lengths run from one lift to the next, so they are upper bounds.
- Outfitting windows between two dated events may hide idle time.

## What the critical path cannot show
Factory work cannot be tested by this graph. The rule above finishes every section 7 days before it moves, so no section can ever be the last thing waited for. The path holds among dated events only.

`cpm.py` also runs the opposite case, with each section finishing on the day it first moved. Seven of the ten booster sections then tie with the work before them, and three (CX, A2, FX) finish last. The path could start in the factory, and Booster 18's loss need not be on it. From the join of the last barrel on 20 December 2025 to launch, the path is the same in both cases. Dated photos through the factory windows would settle it.

`guessed` is true on 47 steps where we placed at least one date.

## Reading the what-if
If Booster 18 had survived and then behaved exactly like Booster 19, the model launches 9 days earlier, on 13 May, because Pad 2 was not clear until about 27 February. If the pad, the ship and Massey's had also been ready, the limit is 73 days earlier, 10 March. Both assume the FAA date would have moved too; if it stayed at 15 May the gain is 6 days. The model repeats every fault Booster 19 met, which nobody can know.

## Useful to others
- Stacking order bottom to top is confirmed by the build method. Booster: AX, A6, A5, A4, A3, A2, CX, F3, F2, FX. Ship: AX, A3, A2, CX, FX, PL, nose.
- NASASpaceflight gives the booster transfer tube as 50 m long and 3 m wide.
