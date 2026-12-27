# Is our sum for the hardest push any good? A bet on the next flight

Written 24 December 2026, before anybody here read a speed or a height off Flight 13's broadcast for this. Committed before the reading began.

**Why.** On Flight 12 our sum says the air pushed hardest later than SpaceX's plan of 0:45. That rests on one method: speed and height read off news pictures of the broadcast, still air from the textbook, and a height figure that lags by 2.6 seconds. We have never tried that method on another flight. If it is wrong, the Flight 12 row is wrong.

**The test.** Flight 13, 24 July 2026, the same kind of rocket. SpaceX's page before that flight gave 0:58 for the hardest push.

**What we bet.** Done the same way, with nothing tuned, the push on Flight 13 peaks between 0:52 and 1:04.

**How we decide.**
- The push at each reading is half the density of the textbook air at that height, times the speed squared. The height is taken 2.6 seconds late, as on Flight 12.
- We need at least two readings of both figures between 0:36 and 0:52, and two between 1:04 and 1:25. With fewer, the answer is "not enough to say", and we print that.
- We draw the smoothest curve we can through speed and height, a cubic in time each, and take the peak of the push along it. The spread comes from moving every reading within its rounding and its second.
- We win only if the middle value falls between 0:52 and 1:04 and the push is seen to rise before and fall after.

**If we lose.** Then the method or the plan is off by more than we thought, and the row about Flight 12 must say so on its first line.

**What we had already seen.** SpaceX's planned times for Flights 11 to 14. Some news pictures of Flight 13 passed through our reader's hands while it looked for Flight 12, and were set aside by their date. We have used none of their figures. The person reading will not be told what we bet.

## Added before the reading: the script tried on an answer we knew

`run.py` was run on our own computed Flight 12, sampled as a broadcast would show it. The peak there is at 0:56. With 11, 4 and 7 readings the script said 0:59, 0:56 and 0:58. So it can come out up to 3 seconds late. We leave it as it is and the bet as it stands.
