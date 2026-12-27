# How a row gets in

`frontier.jsonl` holds what two working lifetimes learned about machines like this one, and what nobody knows yet. One JSON object a line. A dozen good rows beat two hundred. An empty row beats a false one.

**The test:** would somebody who spent a life on this ask "How did you know that?" If a search finds it in a minute, leave it out.

| field | what goes in it |
|---|---|
| `id` | short-slug |
| `kind` | `craft`, `settled`, `disputed`, `lost` or `open` |
| `claim` | one plain sentence a stranger understands |
| `who`, `when` | the earliest person we found saying it, and the year; "not known" is allowed. Earliest we found is not first |
| `how` | how they found out, usually a failure |
| `physics` | why it is so, in two or three plain sentences |
| `model` | `{"verdict": "agrees" / "disagrees" / "cannot say", "file": "path in this repo", "says": "the number or the reason"}`. Run it or read it; never guess |
| `source` | `{"title", "author", "year", "page", "url", "quote", "lang", "english"}`. `quote` is copied exactly from the text you opened. `english` is our translation if it is not in English |
| `more` | further sources in the same shape. A second, independent one is wanted |
| `sides` | disputed only: two or more `{"who", "case", "source"}`, each at its strongest, plus `separates`: the calculation or test that would tell them apart |
| `lost_how` | lost only: the evidence that later people did not know it. "I had not heard of it" is not evidence |
| `tried`, `stopped`, `settles` | open only: what was tried, what stopped them, and the exact public document, photograph or measurement that would close it |
| `looked` | where you searched, for `lost`, `open` and anything called new |
| `meet` | `{"where": "a part id from parts.csv, or a moment such as 2026-02-04, staging, entry", "line": "under 20 words, what a visitor reads there"}`. Add `"quiet": true` to keep it on the part's card only. A `moved` row may add `"head"`, the two or three words shown large |
| `moved` | true only for a bet we wrote down before running and then ran. The machine ends on it. Its prediction and result sit in `edge/` |
| `doubt` | the weakest point of this row, in one sentence |

History and evidence only. Nothing that would guide anybody to design, make, fuel or run a rocket.

## What the labels mean

- `settled`: known, and the sources agree. A true old fact that people still know is settled, and just as good to read.
- `craft`: what hands know, told by people who did it.
- `disputed`: two people truly contradict each other about the same thing. Two builders who each solved it their own way are not a dispute, and neither is a plan against what happened.
- `lost`: you looked in a modern textbook and in recent papers, and it is not there. We have none.
- `open`: you searched for the answer and found none published. Say what you searched. Our own reading of one photograph is open, however sure we are.

Never write "the first", "nobody", "always" or "more than" unless the source does. Keep what the source says apart from what you worked out. If the source gives its reason, give that one.

After a row is written, somebody who did not write it opens every source again. [What they changed last time](fact-check.md).
