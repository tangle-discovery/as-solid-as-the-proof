"""Joins the researchers' files into frontier.jsonl in the order a visitor meets them. QUIET rows live only on the card of their part. python3 frontier/merge.py"""
import json,pathlib
CUT={'shell-quarrel-1934'}   # true, but every shell engineer knows it
H=pathlib.Path(__file__).resolve().parent; R={}
for f in sorted((H/'in').glob('*.jsonl')):
    for l in open(f):
        if l.strip():
            r=json.loads(l)
            if r['id'] not in CUT: R[r['id']]=r
QUIET={'common-dome-hangs-down','tile-metal-in-brittle-tile','tile-rainproofing-loosened-tiles','shell-quarrel-1934','pressure-irons-half','what-holds-v3-tiles','atlas-forty-leaks','tank-builders-below-the-line','tile-three-fastenings-1972'}
FIRST=['tile-listen-while-pulling','swinghammer-popped-the-dome','common-dome-hangs-down','half-built-is-weakest','springs-back-weaker','oxygen-pipe-geyser','spent-stage-burst-on-film','certified-tile-wigglers','batch-test-proves-the-wrong-thing','apollo10-dome-popped-back','n1-two-dead-engines-hid-the-roll','max-q-came-late','n1-engine-two-not-twelve','booster-turned-wrong-way','guard-stops-the-healthy-engine','n1-last-flight-what-the-shock-shows','sponge-that-sped-corrosion','stage-burst-in-orbit-1966','tile-step-one-millimetre','gauge-average-read-low','spinning-lander-ran-dry','hull-thickness-low-down','booster-35-rings','missing-107-tonnes','fuel-pipe-in-colder-oxygen','tile-gap-cold-steel','do-33-engines-fail-alone','seams-talk-until-pressed','ship-weighed-from-its-broadcast']
o=[i for i in FIRST if i in R]+[i for i in R if i not in FIRST]
with open(H.parent/'frontier.jsonl','w') as f:
    for i in o:
        r=R[i]
        if i in QUIET: r['meet']['quiet']=True
        f.write(json.dumps(r,ensure_ascii=False)+'\n')
print(len(o),'rows,',sum(i not in QUIET for i in o),'met on the way; not placed by hand:',[i for i in o if i not in FIRST and i not in QUIET])
