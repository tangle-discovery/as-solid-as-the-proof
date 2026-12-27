# Flight 12, read off its own broadcast

SpaceX showed a clock, speed, height and engine dials on screen during Starship Flight 12, 22 May 2026. We could not open the webcast. We found pieces of it in public pictures and read the figures off those. This page says how, what is missing, and how to finish the job.

| File | What it holds |
|---|---|
| `telemetry_f12.json` | Every figure we read, with the address of the picture it came from |
| `seen.json` | Which seconds a picture shows, and what is in it |
| `check_seen.py` | Checks both files. Add `--net` to ask whether each picture in `seen.json` still answers |

## How the pictures were found

News channels replayed parts of the webcast. The Internet Archive's TV News Archive keeps one small public picture for every five seconds of many channels. We searched its captions for "starship" from 22 May to 24 July 2026, and for "spacex rocket", "spacex test flight" and "musk rocket" from 24 May to 24 July. We looked at pictures around the hits, then had a program search them all for the words "STARSHIP FLIGHT TEST" under the clock. It can miss a picture where a caption hides those words. For the last three phrases we left out C-SPAN, whose titles list no Flight 12 broadcast, and China's CCTV, whose pictures are garbled there. We also looked at 64 channels at up to four moments of the climb itself. None of those pictures showed it live.

The pictures stay at the Archive. We link to them and keep no copies here.

## How the figures were read

- **Clock.** `clock_s` is the figure on the screen, which counts whole seconds. The true time is about half a second later, give or take half; before lift-off, half a second earlier.
- **Two vehicles.** Before the stages part, speed and height belong to the whole stack and are filed under `booster`. After that the booster's figures are on the left and the ship's on the right. Later the ship has the screen to itself and its speed and height move to the left.
- **Clear or partly.** `clear` means every figure given is in the open. `partly` means a caption or logo touches it. If more than one figure could fit, the field is `null`, sometimes with a range beside it.
- **Engines.** Counted from the lit dots, only when the whole dial shows.
- **Ring.** A bright ring round each engine dial shortens as the engines burn. We take it for propellant left; the broadcast does not say so. It starts 122 degrees left of the top and ends 122 degrees right. We measure how much of that is bright. Good to 0.01 or 0.02. It is not a number of tonnes. For the first ten seconds the booster's ring stands still near 0.95, so its top is not a true reading of the tank.
- **Height** reads 0.1 km on the pad.

## Who checked

No person has checked these readings. Two AI readers have, both Claude.

- The first read every picture twice, the second time out of order, and mostly without labels.
- The second opened about 50 of the first 99 readings: 26 before seeing any of our values, and most of the rest knowing only the clock. Every clear value agreed. It threw out the time we had given one picture, and that picture now has none.
- The 39 readings added later have had only the first reader, twice each.

## What we did not see

SpaceX says one booster engine and one ship engine went out on the way up. We did not see either happen. We have no clear reading in these stretches:

| Seconds after lift-off | What we missed |
|---|---|
| 44 to 62 | Climbing |
| 64 to 152 | Most of the booster's engines shut down; the ship's light |
| 171 to 369 | The booster turns, tries to burn, and falls |
| 371 to 389 | The booster hits the sea |
| 391 to 587 | The ship's engines stop |
| 589 to 2,866 | Coasting. Four readings, all half covered |
| 2,867 to 3,957 | Entry and the long fall. Two pictures, no speed |

An empty stretch means we found no picture. The webcast may well show it.

## What the readings already show

The flight ran behind its plan. SpaceX says all its planned times are approximate.

| Moment | Planned | Read off the broadcast | |
|---|---|---|---|
| The air pushes hardest | 0:45 | later; the push at 0:48 beats the most it could have been at 0:45 by 6 to 11%, and at 1:03 by 7 to 15% | `late.py`; 0:48 is clear, 1:03 is half covered |
| Stages part | 2:24 | 2:34, within 2 s | |
| Landing engines light | 1:05:06 | 1:06:07, within 2 s | |
| Ship meets the sea | 1:05:26 | 1:06:24, within 3 s | |

SpaceX's plans for the next two flights put the hardest push at 0:58. Our fitted flight puts it near 0:56, from the same readings.

`late.py` uses the readings and a standard atmosphere, not our fitted flight. It borrows one number from the fit: the height on screen trails the speed by 2.6 seconds. It leaves out the wind.

## Four readings the path never saw

On 24 December, after the path was fixed and committed, more pictures turned up. They are kept apart in `unseen.json` and never used in a fit. `unseen.py` scores the path against them.

| Clock | Broadcast | Our path, fixed before | |
|---|---|---|---|
| 0:29 | 497 km/h, 1.5 km | 500 km/h, 1.4 km | near readings we had fitted |
| 0:34 | 620 km/h, 2.2 km | 619 km/h, 2.1 km | near readings we had fitted |
| 0:39 | 754 km/h, 3.1 km | 748 km/h, 2.9 km | near readings we had fitted |
| 0:48 | 993 km/h, 5.0 km | 984 km/h, 4.9 km | five seconds past the last clear one: a real test |

The clock shows whole seconds. In half a second the rocket gains about ten km/h, so all four are within the reading. The two misses further on, at 2:40 and at 6:30, stay as they are.

## When the ship's engine quit

Nobody's picture shows it. SpaceX's own page, archived on 11 July 2026, says: "Approximately 40 seconds after stage separation, Starship lost one of its three Raptor vacuum optimized engines" ([archived page](https://web.archive.org/web/20260711230753/https://content.spacex.com/api/spacex-website/missions/starship-flight-13)). That puts it near T+3:14, good to a few seconds. Our flight uses it. All six ship engines are still lit in the picture at T+2:50, which fits.

We used to take 36 s after lighting, T+3:08, from Wikipedia. Six seconds more on six engines changes little, and makes our flight fit slightly worse:

| | engine quits T+3:08 | T+3:14 |
|---|---|---|
| Ship's engines, share of published thrust | 91.4% | 90.9% |
| Ship's engines stop | T+9:34 | T+9:35 |
| Our flight at T+6:30, too slow by | 141 km/h | 146 km/h |
| Our flight at T+2:40 to 2:50, too slow by | 54 km/h | 55 km/h |

So SpaceX's time does not explain why our ship is slow at T+6:30. It hurts a little, and more than the 1 km/h we had written down beforehand. We make the ship right at T+6:10, so more push early means less push later. Whatever is wrong with our flight there, it is not the moment this engine quit.

## If you can open the webcast

You could fill every gap. It is about 330 readings. At half a minute each that is some three hours, and twice that to read them all twice. SpaceX's page for the flight carries it, hosted on X: https://www.spacex.com/launches/starship-flight-12. Pause it on the figures, in this order:

1. **391 to 587 s, every 5 s.** Ship speed, height, ring, engines lit. Then step through the end: the last second with an engine lit, the first with none, the speed, and where the ring stops. This is worth more than all the rest.
2. **171 to 389 s, every 5 s.** The same for the ship. If an engine goes out, note the second. For the booster: speed, height, engines lit, and the second its height reaches 0.0.
3. **44 to 152 s, every 5 s.** Speed, height, ring, engines lit. Note the second when one engine goes out, when most go out, when the ship's light, and when the stages part.
4. **2,867 to 3,957 s, every 10 s.** Ship speed and height.
5. **3,958 to 3,990 s, every second.** Speed, height, engines lit.
6. **589 to 2,866 s, once a minute.** Speed and height.

Add each reading to `points` in `telemetry_f12.json`, in order of clock. This is one of ours:

```json
{
 "clock_s": 165,
 "clock_error_s": 0.5,
 "vehicle": "ship",
 "speed_kmh": 6043,
 "altitude_km": null,
 "engines_lit": 6,
 "propellant_bars": {"ship": [0.945, 0.01]},
 "url": "https://...",
 "legible": "clear",
 "read_by": "your name or initials, once or twice"
}
```

For `url`, give the webcast's address with the time in it. Write `null` for anything you cannot read. Put the single moments in `events` as `[seconds, error, "what you saw"]`. If you think one of our readings is wrong, say so and leave ours in place beside yours.

Then run:

```
python3 analysis/flight/check_seen.py
```

Please read each figure twice, some time apart, before you look at our model. We fitted that model to some of these readings and kept others back to test it. Yours would test it where we have nothing at all.
