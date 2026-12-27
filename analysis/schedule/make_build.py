#!/usr/bin/env python3
"""Source table for the build order of Ship 39 / Booster 19. Writes ../../build.json (then run cpm.py).
Every edge is a real dependency: (id, kind). kinds: physical = cannot be done in another order;
resource = shares a bay, stand, pad or vehicle; documented = a source says it waited; role = change of flight assignment;
test sequence = the order the test campaign ran in, a choice and not a necessity (also leaving a site once its tests were done).
Things that merely came later are NOT edges; the notable ones are listed under 'happened_later'."""
import json, os, datetime as D
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,'..','..','build.json')
N='https://www.nasaspaceflight.com/'
SRC={
'SX':("SpaceX, Flight 12 record",'https://www.spacex.com/launches/starship-flight-12'),
'RW':("Ringwatchers, The History of S39 & B19",'https://ringwatchers.com/article/s39-b19-history'),
'DK':("Starship Desk, build history",'https://starshipdesk.com/strips/'),
'WP':("Wikipedia, Starship flight test 12 (saved copy)",'https://en.wikipedia.org/wiki/Starship_flight_test_12'),
'N18':("NASASpaceflight, 21 Nov 2025",N+'2025/11/booster-18-anomaly-proof-testing/'),
'N19':("NASASpaceflight, 28 Nov 2025",N+'2025/11/booster-19-stacking-spacex-forward/'),
'NDEC':("NASASpaceflight, 23 Dec 2025",N+'2025/12/flight-12-vehicles-2026/'),
'NFAC':("NASASpaceflight, From Steel Rolls to Starship, 13 Mar 2026",N+'2026/03/steel-rolls-to-starship/'),
'NSEP':("NASASpaceflight, Sep 2025",N+'2025/09/ship-38-pad-1-static-fire-masseys-rebuild/'),
'NFEB3':("NASASpaceflight, 3 Feb 2026",N+'2026/02/booster-19-masseys-cryogenic-testing/'),
'NFEB11':("NASASpaceflight, 11 Feb 2026",N+'2026/02/booster-19-testing-upgraded-masseys/'),
'NFEB17':("NASASpaceflight, 17 Feb 2026",N+'2026/02/starbase-pad-2-booster-19/'),
'NFEB27':("NASASpaceflight, 27 Feb 2026",N+'2026/02/ship-39-masseys-testing/'),
'NMAR3':("NASASpaceflight, 3 Mar 2026",N+'2026/03/ship-39-preflight-test-objectives/'),
'NMAR9':("NASASpaceflight, 9 Mar 2026",N+'2026/03/spacexs-booster-19-pad-2/'),
'NMAR18':("NASASpaceflight, 18 Mar 2026",N+'2026/03/booster-19-initial-test-pad-2/'),
'NAPR8':("NASASpaceflight, 8 Apr 2026",N+'2026/04/spacex-refinements-starbase-pad-2-booster-19/'),
'NAPR16':("NASASpaceflight, 16 Apr 2026",N+'2026/04/ship-39-booster-19-static-fire/'),
'NMAY1':("NASASpaceflight, 1 May 2026, relaying SpaceX's 'Test Like You Fly' video",N+'2026/05/spacex-mid-may-starship-flight-12-revised-trajectory/'),
'NMAY8':("NASASpaceflight, 8 May 2026",N+'2026/05/booster-19-33-ship-39-rollout/'),
'NMAY15':("NASASpaceflight, 15 May 2026",N+'2026/05/fligth12-debut-spacex-ship-evolution/'),
'NMAY20':("NASASpaceflight, 20-22 May 2026",N+'2026/05/starship-flight-12-block-3-pad-2/'),
'NTIME':("NASASpaceflight, V3 build and test timelines, 1 Dec 2026",N+'2026/12/starship-v3-build-timelines/'),
'FW':("Fan wiki (Fandom), seen only as a search summary by an earlier team; not re-read",'https://starship-spacex.fandom.com/wiki/Booster_19_(B19)'),
}
S=[]
def s(id,name,veh,parts,place,after,start,end,basis,grade,src,why,alt=None,**k):
    src=src.split(); d=dict(id=id,name=name,vehicle=veh,parts=parts,place=place,
      after=[a.split(':')[0] for a in after.split()],start=start,end=end or start,
      duration_days=(D.date.fromisoformat(end or start)-D.date.fromisoformat(start)).days,duration_basis=basis,grade=grade,
      source='; '.join(SRC[x][0] for x in src),url=SRC[src[0]][1],urls=[SRC[x][1] for x in src],parallel_with=[],why=why,
      edge_kind={a.split(':')[0]:{'p':'physical','r':'resource','d':'documented','o':'role','t':'test sequence'}[a.split(':')[1]] for a in after.split()})
    d['guessed']=basis=='assumed'   # at least one date placed by us; bounds taken from neighbouring logged events are not guesses
    if alt: d['other_dates']=alt
    d.update(k); S.append(d)
def day(x,n): return (D.date.fromisoformat(x)+D.timedelta(n)).isoformat()
P,C,A='published','computed','assumed'
SF,MB1,MB2,MAS,PAD='Starfactory','Mega Bay 1','Mega Bay 2',"Massey's test site",'Pad 2'
sh,bo='ship.structure.','booster.structure.'

# ---- factory steps: the order is reported, the dates are placed by one rule -------------------------------------
RULE=("Date assumed by rule: finished 7 days before the section's first logged move, 21 days of welding and fitting out, 7 days of ring making "
      "and 14 of dome making before that. Dated factory-window footage would settle it.")
def fab(v,code,n,part,out,dome=None,what=''):
    veh='ship' if v=='S39' else 'booster'; g=('S' if v=='S39' else 'B')+code; a=day(out,-21)
    s(f'{v}.rings.{code}',f'Steel coil cut and closed into {n} rings ({v} {code})',veh,[g,veh+'.structure.ring'],SF,'',day(a,-7),a,A,'D','NFAC',
      'Every section starts as a roll of stainless steel, cut by robots and welded into hoops.',date_note=RULE)
    af=f'{v}.rings.{code}:p'
    if dome:
        s(f'{v}.dome.{code}',f'{dome.capitalize()} made ({v} {code})',veh,[g,f"{veh}.tanks.{dome.replace(' ','-')}"],SF,'',day(a,-14),a,A,'D','NTIME NFAC',
          'The dome is made separately and then fitted inside its barrel, so both must exist first.',date_note=RULE); af+=f' {v}.dome.{code}:p'
    s(f'{v}.section.{code}',f'{n} rings joined into a barrel and fitted out{what} ({v} {code})',veh,[g,part],SF,af,a,out,A,'D','NTIME NFAC',
      'Barrels get stiffeners, domes'+(' and tiles' if veh=='ship' else '')+' in the factory because it is far easier there than up in the bay.',date_note=RULE)
T=', tiles included'
fab('S39','PL',3,sh+'section-pl','2025-08-09',what=T)
fab('S39','FX',4,sh+'section-fx','2025-10-13','forward dome',T)
fab('S39','CX',3,sh+'section-cx','2025-10-21','common dome',T)
fab('S39','A2',3,sh+'section-a2','2025-10-25',what=T)
fab('S39','A3',4,sh+'section-a3','2025-10-28',what=T)
fab('S39','AX',4,sh+'section-ax','2025-11-08','aft dome',T)
fab('B19','CX',3,bo+'section-cx','2025-11-19','common dome')
for c,o in (('A2','2025-11-18'),('A3','2025-11-21'),('A4','2025-11-23'),('A5','2025-11-25')): fab('B19',c,4,bo+'section-lox',o)
fab('B19','A6',4,bo+'section-lox','2025-08-11')
S[-1].update(grade='C',source=SRC['RW'][0],url=SRC['RW'][1],urls=[SRC['RW'][1],SRC['NFAC'][1]],date_note='End date is the first sighting of this section, 11 August 2025 (Ringwatchers): it existed by then. Start is assumed.')
fab('B19','AX',2,bo+'section-ax','2025-12-06','aft dome')
fab('B19','F2',4,bo+'section-ch4','2025-12-09'); fab('B19','F3',4,bo+'section-ch4','2025-12-13')
fab('B19','FX',3,bo+'section-fx','2025-12-11','forward dome',' with the built-in hot stage')

# ---- Ship 39, nose to stacked ---------------------------------------------------------------------------------
s('S39.ch4header','Methane header tank first recorded','ship',['ship.tanks.ch4-header'],SF,'','2025-01-11',None,P,'C','DK','The small landing-fuel tank is one of the first parts made, because the nose is closed around it.')
s('S39.loxheader','Oxygen header tank seen, labelled V3 LOX CONE','ship',['ship.tanks.lox-header'],SF,'','2025-03-16',None,P,'C','WP DK',
  'This tank forms the landing oxygen supply in the nose and is the first part anyone tied to a V3 ship.',
  alt=[{'date':'2025-04-07','source':SRC['RW'][0],'use':'Kept as the next event: on 7 April the tank moved to the nosecone line, which is when Ringwatchers first saw it.'}])
s('S39.nosecone','Nosecone bent, formed and welded from coil','ship',['SN',sh+'nosecone'],SF,'','2025-03-10','2025-04-07',A,'D','NFAC DK','The header tanks need a nosecone to go into.',date_note='Seen in the factory on 9 April 2025 (Starship Desk). The four weeks before the tank arrived are assumed.')
s('S39.lox_in_nose','Oxygen header tank moved to the nose line and fitted','ship',['ship.tanks.lox-header',sh+'nosecone'],SF,'S39.loxheader:p S39.nosecone:p','2025-04-07','2025-04-09',P,'C','WP DK RW','It goes in while the nose is still open and reachable.')
s('S39.ch4_in_nose','Methane header tank and its gas bottles fitted','ship',['ship.tanks.ch4-header','ship.tanks.header-struts'],SF,'S39.ch4header:p S39.nosecone:p S39.lox_in_nose:r','2025-04-09','2025-04-23',A,'D','NFAC','Both header tanks go in at the same factory stand before the tile pins.',date_note='Only the order is reported; two weeks assumed.')
s('S39.nosepins','Tile pins, backup layer and first tiles on the nosecone','ship',['ship.hs.tile-pin','ship.hs.ablative','ship.hs.tile-hex'],SF,'S39.ch4_in_nose:p','2025-04-23','2025-08-16',A,'D','NFAC','Pins must be set before tiles can clip on.',date_note='Window between two dated events; the real work may be much shorter.')
s('S39.N3','Nosecone stacked on the payload bay (piece N:3, nose plus 3 rings)','ship',['SN','SPL'],SF,'S39.lox_in_nose:p S39.ch4_in_nose:p S39.section.PL:p S39.nosecone:p','2025-08-16',None,P,'C','RW DK WP','First join of the ship, done indoors in the factory.')
s('S39.n3tiles','Heat shield completed on nose and payload bay','ship',['ship.hs.tile-hex','ship.hs.tile-nosetip'],SF,'S39.N3:p S39.nosepins:p','2025-08-16','2025-10-12',C,'C','NSEP DK','Finishing the shield across the new joint is easier indoors.',date_note='NASASpaceflight saw the work under way in late September. End is an upper bound: the piece left the factory on 13 October.')
s('S39.fwdflaps','Forward flaps and their covers fitted','ship',['ship.flaps.fwd','ship.flaps.fwd-aero','ship.flaps.fwd-actuator'],SF,'S39.N3:p','2025-09-22','2025-10-06',A,'D','NFAC NFEB3','The nose is within easy reach on the factory floor.',date_note='No date found. They were on by 3 February 2026. Placed in the factory because the described flow puts them there; Ship 40 got its flaps after the same join.')
s('S39.pez','Nose piece moved to the bay and satellite dispenser put inside','ship',['ship.payload.dispenser','SPL','SN'],MB2,'S39.N3:p S39.n3tiles:r','2025-10-12','2025-10-13',P,'C','DK NTIME','The dispenser goes in from below, before the forward dome closes the payload bay.')
s('S39.N7','Forward dome section joined to the nose piece (section FX:4, makes N:7)','ship',['SFX'],MB2,'S39.pez:p S39.section.FX:p','2025-10-21','2025-10-28',C,'C','DK NTIME NFAC','Each new section is lifted to the bottom of the hanging stack and welded on a turntable.',alt=[{'date':'2025-10-20','source':SRC['NTIME'][0],'use':'Rolled out 20 October, stacked 21 October; we use the stacking date.'}])
WE='Start is the logged lift. End is the next lift, by which time the weld must have been finished, so the length is an upper bound.'
s('S39.N10','Section with the dome between the two tanks joined (common dome CX:3, makes N:10)','ship',['SCX'],MB2,'S39.N7:p S39.section.CX:p','2025-10-28','2025-11-01',C,'C','DK NTIME','This dome closes the methane tank and starts the oxygen tank.')
s('S39.N13','First oxygen tank barrel joined (A2:3, makes N:13)','ship',['SA2'],MB2,'S39.N10:p S39.section.A2:p','2025-11-01','2025-11-05',C,'C','DK NTIME','Next barrel of the oxygen tank.')
s('S39.N17','Second oxygen tank barrel joined (A3:4, makes N:17)','ship',['SA3'],MB2,'S39.N13:p S39.section.A3:p','2025-11-05','2025-11-07',C,'C','DK NTIME','Last plain barrel before the pipe goes in.',alt=[{'date':'2025-11-04','source':SRC['NTIME'][0],'use':'One day earlier; two dated entries at Starship Desk say 5 November.'}])
s('S39.downcomer','Long methane pipe put through the oxygen tank (downcomer)','ship',['ship.plumbing.methane-downcomer'],MB2,'S39.N17:p','2025-11-07','2025-11-09',P,'C','DK NTIME','The long fuel pipe must go up through the oxygen tank before the aft dome closes it.',alt=[{'date':'2025-11-08','source':SRC['DK'][0],'use':'Lifted clear of the jig on the 8th; NASASpaceflight gives the 9th. We span both.'}])
s('S39.stacked','Engine section joined: Ship 39 fully stacked (AX:4)','ship',['SAX'],MB2,'S39.downcomer:p S39.section.AX:p','2025-11-15',None,P,'C','NTIME N18 DK','The engine end goes on last and closes the oxygen tank.',alt=[{'date':'2025-11-13','source':SRC['RW'][0],'use':'Not used: four NASASpaceflight articles and Starship Desk say 15 November. The 13th may be the section arriving.'}])

# ---- Booster 18 -----------------------------------------------------------------------------------------------
s('B18.build','Booster 18, the booster first meant for this flight, is built','B18',[],MB1,'','2025-05-19','2025-11-05',P,'C','DK NTIME N18','Flight 12 was planned as Ship 39 on Booster 18.',alt=[{'date':'2025-05-14','source':SRC['NTIME'][0],'use':'First section rolled in on 14 May; first join about 19-20 May.'}])
s('B18.roll',"Booster 18 goes to Massey's for proof testing",'B18',[],MAS,'B18.build:p','2025-11-20',None,P,'C','N18 WP DK','A booster is proof tested before its engines go in.')
s('B18.loss','Booster 18 is destroyed in a gas pressure test','B18',[],MAS,'B18.roll:p','2025-11-21',None,P,'C','N18 WP','Its oxygen tank burst; a pressure bottle in a chine is the suspected cause. Booster 19 became the Flight 12 booster.',spacex_says="22 Nov 2025: 'The Starbase team plans to have the next Super Heavy booster stacked in December' (post quoted by NASASpaceflight)")

# ---- Booster 19, stacking -------------------------------------------------------------------------------------
s('B19.M7','First oxygen barrel and the dome between the tanks joined (A2:4 and CX:3, makes M:7)','booster',['BA2','BCX'],MB1,'B18.loss:o B19.section.A2:p B19.section.CX:p','2025-11-25','2025-11-28',C,'C','DK RW N19 WP','The oxygen tank is built from its top dome downwards.',
  alt=[{'date':'2025-11-25','source':SRC['NTIME'][0],'use':'First section moved in. Used as the start.'},{'date':'2025-11-26','source':SRC['RW'][0],'use':'Common dome moved in, called the start of stacking.'},{'date':'2025-11-27','source':SRC['WP'][0]+'; '+SRC['DK'][0],'use':'Used as the date of the first join.'}],
  date_note='Three events, not one disagreement. '+WE)
for a,b,c,i,o,m in (('A3','M7','M11','2025-11-28','2025-11-30',11),('A4','M11','M15','2025-11-30','2025-12-02',15),('A5','M15','M19','2025-12-02','2025-12-04',19),('A6','M19','M23','2025-12-04','2025-12-06',23)):
    s('B19.'+c,f'Next oxygen tank barrel joined ({a}:4, makes M:{m})','booster',['B'+a],MB1,f'B19.{b}:p B19.section.{a}:p',i,o,C,'C','DK NFAC','The stack is lifted, the next barrel goes underneath and is welded.')
s('B19.ch4landing','Methane landing tank delivered and fitted','booster',['booster.tanks.ch4-landing'],MB1,'B19.M19:r','2025-12-04','2025-12-11',C,'C','DK NDEC','It sits inside the oxygen tank, so it goes in before the bottom is closed.',date_note='Only the delivery is logged. End is an upper bound.')
s('B19.tube','Giant fuel pipe put through the oxygen tank (transfer tube)','booster',['booster.plumbing.transfer-tube'],MB1,'B19.M23:p','2025-12-06','2025-12-11',C,'C','DK NFAC NDEC','It runs the full length of the oxygen tank and must be in place before the aft section closes it.',date_note='Delivery logged 6 December. End is an upper bound: the oxygen landing tank came next, on the 11th.')
s('B19.loxlanding','Oxygen landing tank installed','booster',['booster.tanks.lox-header'],MB1,'B19.M23:p B19.tube:r','2025-12-11','2025-12-13',C,'C','DK NFAC','Mounted to the 23-ring stack before the aft section.')
s('B19.A25','Engine section joined: oxygen tank complete (AX:2, makes A:25)','booster',['BAX'],MB1,'B19.M23:p B19.tube:p B19.ch4landing:p B19.loxlanding:p B19.section.AX:p','2025-12-13','2025-12-16',C,'C','DK NFAC','The 23-ring tank is craned over the engine section; only one turntable in the bay can carry it.')
s('B19.F7','Methane tank begun: top section set on its first barrel (FX:3 on F2:4, makes F:7)','booster',['BF2','BFX','booster.staging.integrated-hot-stage'],MB1,'B19.A25:r B19.section.F2:p B19.section.FX:p','2025-12-16','2025-12-20',C,'C','DK NFAC NTIME','The methane tank starts from its top, which carries the built-in hot stage. The factory account puts it after the oxygen tank.',alt=[{'date':'2025-12-17','source':SRC['FW'][0],'use':'F2:4 arriving on the 17th; we use the 16th from the log we opened.'}])
s('B19.F11','Last barrel joined: methane tank complete (F3:4, makes F:11)','booster',['BF3'],MB1,'B19.F7:p B19.section.F3:p','2025-12-20','2025-12-23',C,'C','DK NDEC','Last barrel; it goes underneath the other two.')
s('B19.stacked','Methane tank set on oxygen tank: Booster 19 fully stacked','booster',['BF3','BCX'],MB1,'B19.A25:p B19.F11:p','2025-12-23','2025-12-24',P,'C','NDEC RW DK WP','The two halves meet and are welded by hand.',
  alt=[{'date':'2025-12-23','source':SRC['RW'][0]+'; '+SRC['DK'][0],'use':'Used as the start of the join.'},{'date':'2025-12-24','source':SRC['WP'][0]+'; '+SRC['NTIME'][0],'use':'Used as the end.'},{'date':'2025-12-26','source':SRC['NFEB3'][0],'use':'Given as the start of outfitting.'}],
  date_note="At 16:21 local time on the 23rd NASASpaceflight posted that the lifting stand had just moved in; SpaceX posted 'Stack complete' at 10:53 on the 24th. Times computed from the post numbers. The join falls between them.",spacex_says="24 Dec 2025: 'Stack complete'")

# ---- Booster 19, proof ----------------------------------------------------------------------------------------
s('B19.chines','Long side covers and gas bottles fitted (chines and COPVs)','booster',[bo+'chines','booster.plumbing.copvs','booster.avionics.chine-units'],MB1,'B19.stacked:p','2025-12-24','2026-01-30',C,'C','RW NFEB3','The chines run across the joint between the tanks, so they follow stacking.',date_note='Window only. Ringwatchers says chines and other hardware were fitted between stacking and testing.')
s('B19.outfit','Other outfitting for the proof test','booster',['booster.plumbing.aft-lines','booster.avionics.raceway'],MB1,'B19.stacked:p','2025-12-24','2026-01-30',C,'C','NFEB3 RW','Lines, wiring and valves must be in before the tanks can be pressurised.',date_note='Window only; it may contain waiting. NASASpaceflight thought the extra time was care taken after Booster 18.')
s('B19.sim','Booster 19 lifted onto the stand that imitates engine thrust (thrust simulator)','booster',[],MB1,'B19.chines:p B19.outfit:p','2026-01-31',None,P,'C','RW DK','The stand pushes on the engine section to imitate thrust.')
s('B19.roll1',"First trip out: Booster 19 to the proof site (rollout 1, Massey's)",'booster',[],MAS,'B19.sim:p','2026-02-01',None,P,'C','RW NFEB3 DK WP','Proof testing happens away from the factory.')
s('B19.ambient','Gas pressure test at room temperature (ambient test)','booster',[],MAS,'B19.roll1:p','2026-02-01','2026-02-02',P,'C','NFEB3 DK','Leaks and valves are checked with gas first. This is the test that destroyed Booster 18.',alt=[{'date':'2026-02-01','source':SRC['DK'][0],'use':'Start; NASASpaceflight says 2 February. We span both.'}])
s('B19.cryo1','Cold strength test 1, part full (cryogenic proof)','booster',[],MAS,'B19.ambient:t','2026-02-02',None,P,'C','RW DK','A small cold load before a full one. A chine panel near where Booster 18 failed was removed and refitted just before.')
s('B19.cryo2','Cold strength test 2, both tanks full (cryogenic proof)','booster',[],MAS,'B19.cryo1:t','2026-02-04',None,P,'C','RW DK','First full cold load.')
s('B19.cryo3','Cold strength test 3 (cryogenic proof)','booster',[],MAS,'B19.cryo2:t','2026-02-06',None,P,'C','RW DK','Repeat with simulated thrust.')
s('B19.cryo4','Cold strength test 4 (cryogenic proof)','booster',[],MAS,'B19.cryo3:t','2026-02-07',None,P,'C','RW DK','Last proof load.',spacex_says="'Cryoproof operations complete for the first time with a Super Heavy V3 booster'")
s('B19.back1','Booster 19 back to its bay (rollback 1, Mega Bay 1)','booster',[],MB1,'B19.cryo4:t','2026-02-08','2026-02-09',P,'C','RW NFEB11 DK','Engines and fins go on after the tanks are proven.',alt=[{'date':'2026-02-08','source':SRC['RW'][0],'use':'An overnight move: left on the 8th, home by the morning of the 9th.'}])
s('B19.fins','Three grid fins fitted','booster',['booster.gridfins.fin','booster.gridfins.shaft'],MB1,'B19.back1:p','2026-02-13','2026-02-27',A,'C','NFEB27 NMAR9 RW','They were not needed for the proof test.',date_note='Not on during proof testing, all on by 8 March; a fin was seen being lifted shortly before 27 February. The window within that is assumed.')
s('B19.eng10','First ten engines fitted (Raptor 3)','booster',['booster.engines.raptor3-center','booster.engines.raptor3-outer'],MB1,'B19.back1:p','2026-02-17','2026-03-07',C,'C','NFEB17 NFEB27 NMAR9','Ten engines in all three rings are enough to wake up the new pad.',alt=[{'date':'2026-02-21','source':SRC['FW'][0],'use':'First two engines; a lead we could not re-read.'}],date_note="Reported under way on 17 February. End is the day before rollout, an upper bound.")
s('G.pad2ready','Pad 2 water test and clearing of the launch mount','ground',['ground.pad.mount','ground.pad.flame-diverter'],PAD,'','2026-02-16','2026-02-27',P,'C','NFEB17 NFEB27','No booster could stand on the mount while the scaffold floor was in its opening.',date_note='Full top-deck water test on 16 February; scaffold reported gone on 27 February.')

# ---- Ship 39, outfitting and proof ----------------------------------------------------------------------------
s('G.s36loss',"Ship 36 explodes and wrecks the ship stand at Massey's",'ground',[],MAS,'','2025-06-18',None,P,'C','NMAY1 RW','It closed the only ship static-fire stand for months.')
s('G.masseys',"Ship test stand rebuilt, with a frame that pushes on the ship (Massey's)",'ground',[],MAS,'G.s36loss:p','2025-06-18','2026-02-25',C,'C','NFEB27 NFEB11','Ship 39 was tested here because the normal ship stand was taken.',date_note="Reported ready 'as of this past week' on 27 February; the exact day is assumed.",guessed=True)
s('G.s391',"Short test copy of the ship's tail occupies the ship proof stand (S39.1)",'ground',[],MAS,'','2025-11-25','2026-02-26',P,'C','NFEB3 N19 DK','A short copy of the new ship tail was being tested on the only ship thrust simulator.',date_note='Away 23 December to 12 January, then back; still there when Ship 39 went out. Not a predecessor: Ship 39 used another stand.')
s('S39.copv','High-pressure gas bottles swapped (COPVs)','ship',['ship.plumbing.copvs'],MB2,'S39.stacked:p','2025-12-09','2025-12-23',A,'C','NDEC','A burst bottle had destroyed Ship 36 and probably Booster 18. No source gives the reason for this swap.',date_note="Reported as recent on 23 December. The two weeks are assumed.")
s('S39.aftflaps','Aft flaps fitted','ship',['ship.flaps.aft','ship.flaps.aft-aero','ship.flaps.aft-actuator'],MB2,'S39.stacked:p','2026-01-19','2026-01-20',P,'C','NTIME NFEB3 FW','The flaps cross from A3 to AX, so both must be joined first.',date_note='January 2026 is published by NASASpaceflight. The exact days come from the fan-wiki lead.')
s('S39.roll1',"First trip out: Ship 39 to the proof site (rollout 1, Massey's)",'ship',[],MAS,'S39.stacked:p S39.aftflaps:p S39.fwdflaps:p S39.copv:p G.masseys:d','2026-02-26',None,P,'C','RW NFEB27 WP DK',"NASASpaceflight says it sat in the bay waiting for test equipment to be ready.")
s('S39.ambient','Gas pressure test at room temperature (ambient test)','ship',[],MAS,'S39.roll1:p','2026-02-27','2026-02-28',P,'C','NMAR3 DK','Gas first, then cold liquid.')
s('S39.cryo1','Cold strength test 1 (cryogenic proof)','ship',[],MAS,'S39.ambient:t','2026-02-28','2026-03-01',P,'C','RW NMAR3 WP DK','First cold load, run overnight.')
s('S39.cryo2','Cold strength test 2, squeezed as in a tower catch (cryogenic proof)','ship',[],MAS,'S39.cryo1:t','2026-03-02','2026-03-03',P,'C','RW DK NMAR3','The frame squeezes the ship as the tower arms would in a catch.',alt=[{'date':'2026-03-03','source':SRC['DK'][0],'use':'Overnight tests: Ringwatchers dates the evening, Starship Desk the morning after.'}])
s('S39.cryo3','Cold strength test 3, squeezed again (cryogenic proof)','ship',[],MAS,'S39.cryo2:t','2026-03-03','2026-03-04',P,'C','RW DK NTIME','Repeat of the second test.',alt=[{'date':'2026-03-04','source':SRC['DK'][0],'use':'Same reason as test 2.'}])
s('S39.loads','Flap load tests and end of campaign','ship',['ship.flaps.fwd','ship.flaps.aft'],MAS,'S39.cryo1:t','2026-03-02','2026-03-07',C,'C','NAPR16 NMAR9','The frame also pushes on the flaps.',date_note='Test days not itemised. SpaceX announced completion on the evening of 7 March (time computed from the post number).',spacex_says="'Ship 39 cryoproof operations complete'")
s('S39.back1','Ship 39 back to its bay (rollback 1, Mega Bay 2)','ship',[],MB2,'S39.cryo3:t S39.loads:t','2026-03-08',None,P,'C','RW NMAR9 DK WP','Engines go in back at the bay.')
s('S39.eng','Six engines fitted (Raptor 3)','ship',['ship.engines.raptor3-sl','ship.engines.raptor3-vac'],MB2,'S39.back1:p','2026-03-22','2026-04-08',P,'C','RW DK NAPR8','Fitted only after the tanks were proven.',date_note='First engine seen on 22 March; both vehicles reported to have all engines on 8 April.')
s('S39.tiles2','Covers over the outside pipes and cables, and remaining tiles (raceways)','ship',['ship.avionics.raceway','ship.hs.tile-hex','ship.hs.tile-aftflap','ship.hs.adhesive'],MB2,'S39.back1:p','2026-03-08','2026-04-10',C,'C','NAPR16','Raceways were bare on the first rollout and covered on the second.',date_note='Window only.')
s('S39.stand','Ship 39 lifted onto its engine-firing stand (static-fire stand)','ship',[],MB2,'S39.eng:p S39.tiles2:r','2026-04-10',None,P,'C','RW','The stand travels with the ship.')
s('S39.roll2',"Second trip out: Ship 39 with engines to the test site (rollout 2, Massey's)",'ship',[],MAS,'S39.stand:p','2026-04-11',None,P,'C','RW NAPR16 WP DK','Ships fire their engines here, not on the launch pad.')
s('S39.spin','Fuelling and probable pump spin-up without fire (tanking, spin prime)','ship',[],MAS,'S39.roll2:p','2026-04-11',None,P,'C','RW DK NAPR16','Pumps are spun without lighting the engines.',date_note='What was achieved on 11, 12 and 13 April is read from vents, not announced.')
s('S39.t2','Fuelling test, purpose unknown','ship',[],MAS,'S39.spin:t','2026-04-12',None,P,'C','RW DK','A further loading before firing.')
s('S39.t3','Part-full fuelling test, possibly of the igniters','ship',[],MAS,'S39.t2:t','2026-04-13',None,P,'C','RW DK NAPR16','A further loading before firing.')
s('S39.sf','All six engines fired while held down (static fire)','ship',['ship.engines.raptor3-sl','ship.engines.raptor3-vac'],MAS,'S39.t3:t','2026-04-14',None,P,'C','RW NAPR16 DK','Full rehearsal of the ship engines, held down. NASASpaceflight timed 52 seconds; Starship Desk lists 60.')
s('S39.back2','Ship 39 back to its bay (rollback 2, Mega Bay 2)','ship',[],MB2,'S39.sf:t','2026-04-15',None,P,'C','RW NAPR16 DK','Final checks happen in the bay.')
s('S39.close','Final checks and covers closed (closeout)','ship',[],MB2,'S39.back2:p','2026-04-15','2026-04-30',A,'D','NAPR16 NTIME','Covers go on and systems are checked before the pad.',date_note='Work length not reported. 15 days assumed from Ship 42, which had 15 days between its last static fire (28 October) and leaving for flight on about 12 November 2026. The ship then stood ready.')

# ---- Booster 19 at the pad ------------------------------------------------------------------------------------
s('B19.roll2','Booster 19 to the launch pad with ten engines (rollout 2, Pad 2)','booster',[],PAD,'B19.fins:r B19.eng10:p G.pad2ready:p','2026-03-08',None,P,'C','RW NMAR9 WP DK','First vehicle on the new pad.')
s('B19.mount1','Booster set on the launch mount (mount 1)','booster',[],PAD,'B19.roll2:p','2026-03-08',None,P,'C','RW NMAR9 DK','The booster must sit on the mount to be fuelled.')
s('B19.tank','First fuelling and pad water trial (tanking test)','booster',[],PAD,'B19.mount1:p','2026-03-10',None,P,'C','RW NMAR9 DK WP','First cold propellant from the new tank farm into a vehicle.')
s('B19.spin','Spin prime (pumps spun up, no fire)','booster',[],PAD,'B19.tank:t','2026-03-11',None,P,'C','RW DK','Pumps turned without ignition.',alt=[{'date':'2026-03-12','source':SRC['WP'][0],'use':'Not used; two logs say the evening of 11 March.'}])
s('B19.off1','Booster lifted off the mount for inspection (dismount 1)','booster',[],PAD,'B19.spin:t','2026-03-13',None,P,'C','RW NMAR18 DK','Pad 2 had no work platform under the engines, so the booster was lifted off for access.')
s('B19.mount2','Booster set back on the mount (mount 2)','booster',[],PAD,'B19.off1:p','2026-03-14',None,P,'C','RW NMAR18 DK','Back on after about 26 hours.')
s('B19.ign','Igniters fired without the engines (igniter test)','booster',[],PAD,'B19.mount2:p','2026-03-15',None,P,'C','RW NMAR18 DK','Igniters are checked before firing.')
s('B19.sf1','Ten engines fired while held down, cut short (static fire 1)','booster',['booster.engines.raptor3-center','booster.engines.raptor3-outer'],PAD,'B19.ign:t','2026-03-16',None,P,'C','RW NMAY1 NMAR18 DK WP','A fault in the pad water system stopped it at 2.135 seconds; about half the engines were damaged.',date_note='Length: 2.135 s (SpaceX video, via NASASpaceflight) used; Wikipedia says about 0.37 s, NASASpaceflight first said about 1 s.',spacex_says="'the 10-engine static fire ended early due to a ground-side issue'")
s('B19.off2','Booster lifted off the mount (dismount 2)','booster',[],PAD,'B19.sf1:t','2026-03-17',None,P,'C','RW','It had to go home for engines.')
s('B19.back2','Booster 19 back to its bay (rollback 2, Mega Bay 1)','booster',[],MB1,'B19.off2:p','2026-03-18',None,P,'C','RW NMAR18 DK','Engine work needs the bay.',alt=[{'date':'2026-03-17','source':SRC['NTIME'][0],'use':'Removed from the mount on the 17th, home on the 18th.'}])
s('B19.eng33','A fresh set of all 33 engines fitted','booster',['booster.engines.raptor3-center','booster.engines.raptor3-outer'],MB1,'B19.back2:p','2026-03-18','2026-04-08',P,'C','NMAY1 NAPR16 NAPR8','SpaceX replaced every engine, using ones meant for Booster 20.',date_note='Ringwatchers and Wikipedia say the 23 missing engines were added. We follow SpaceX, as relayed: half were damaged and all 33 were swapped.')
s('G.deluge1','Pad 2 water system worked on and tested','ground',['ground.pad.flame-diverter','ground.pad.mount-deck'],PAD,'B19.off2:r','2026-03-17','2026-04-04',C,'C','NMAY1 NAPR8','The water system had caused the cut-off.',date_note='Repair dates not published. End is the visible top-deck water test on 4 April (time computed from the post number).')
s('B19.roll3','Booster 19 to the launch pad with all 33 engines (rollout 3, Pad 2)','booster',[],PAD,'B19.eng33:p G.deluge1:r','2026-04-11',None,P,'C','RW NAPR16 DK WP','A full firing needs a full set. It left in the same road closure as Ship 39.')
s('B19.mount3','Booster set on the mount (mount 3)','booster',[],PAD,'B19.roll3:p','2026-04-11',None,P,'C','RW DK','Back on the mount.')
s('B19.spin2','All 33 engines: pumps spun up, no fire (spin prime)','booster',[],PAD,'B19.mount3:p','2026-04-12',None,P,'C','NAPR16 DK RW','All pumps turned together for the first time.')
s('B19.ign2','All 33 engines: igniters only (igniter test)','booster',[],PAD,'B19.spin2:t','2026-04-13',None,P,'C','RW NAPR16 DK','Last check before firing.')
s('B19.abort','Engine firing called off during fuelling (static fire attempt)','booster',[],PAD,'B19.ign2:t','2026-04-14',None,P,'C','RW NAPR16 DK','A ground problem stopped it.')
s('B19.sf2','All 33 engines fired while held down, cut short (static fire 2)','booster',['booster.engines.raptor3-center','booster.engines.raptor3-outer'],PAD,'B19.abort:t','2026-04-15',None,P,'C','RW NMAY1 NAPR16 DK','A pressure sensor in the pad water system ended it at 1.88 seconds.',date_note='Length: 1.88 s (Ringwatchers, citing SpaceX) used; others say about 3 s.')
s('B19.wdr','Booster-only wet dress rehearsal (full countdown, no launch)','booster',[],PAD,'B19.sf2:t','2026-04-16',None,P,'C','RW NAPR16 DK','A full practice fuelling while the booster was still on the mount.')
s('B19.back3','Booster lifted off and taken back to its bay (dismount 3, rollback 3)','booster',[],MB1,'B19.wdr:t','2026-04-17',None,P,'C','RW DK','Home for further work.')
s('B19.work','Paint, extra stiffeners, line covers and checks','booster',['booster.plumbing.aft-lines',bo+'stringers','booster.staging.truss-struts'],MB1,'B19.back3:p','2026-04-17','2026-05-05',C,'C','NMAY8 RW','Changes seen on the booster when it next came out.',date_note='Window only; it may contain waiting.')
s('G.deluge2','Pad 2 water system modified and pad systems rehearsed','ground',['ground.pad.flame-diverter','ground.pad.support-arms','ground.pad.sqd-arm'],PAD,'B19.back3:r','2026-04-17','2026-04-30',C,'C','NMAY1','Another firing was needed to prove the water system changes.',date_note='Repair dates not published. Combined retraction tests were filmed on 30 April.')
s('B19.roll4','Booster 19 to the launch pad again (rollout 4, Pad 2)','booster',[],PAD,'B19.work:r G.deluge2:d','2026-05-05','2026-05-06',P,'C','RW DK','Third try at a full firing.',alt=[{'date':'2026-05-06','source':SRC['DK'][0],'use':'Overnight move across both dates.'}])
s('B19.mount4','Booster set on the mount and leak checked (mount 4, pressure test)','booster',[],PAD,'B19.roll4:p','2026-05-06',None,P,'C','RW DK','A leak check comes before fuelling.')
s('B19.sf3','All 33 engines fired, full length and full thrust (static fire 3)','booster',['booster.engines.raptor3-center','booster.engines.raptor3-outer'],PAD,'B19.mount4:p','2026-05-07',None,P,'C','RW NMAY8 DK','The last big proof of booster and pad, about 14 seconds.',spacex_says="7 May 2026: 'Full duration and full thrust 33-engine static fire with Super Heavy V3'")
s('G.skate','Damaged guide for the tower arms replaced (skate: part of the carriage that slides up the tower)','ground',['ground.pad.chopstick-skate'],PAD,'B19.sf3:p','2026-05-07','2026-05-08',P,'C','NMAY8','The tower arms that lift the ship were damaged, possibly by the firing.',day_order=2,date_note='Fitted late on Friday 8 May, which cleared the way for stacking.')

# ---- together -------------------------------------------------------------------------------------------------
s('S39.roll3','Ship 39 to the launch pad (rollout 3, Pad 2)','ship',[],PAD,'S39.close:r B19.sf3:d','2026-05-08',None,P,'C','RW NMAY8 DK','It came the day after the booster passed; the booster has to finish firing before a ship can sit on it.')
s('F12.stack1','Ship lifted onto booster for the first time (full stack)','stack',['stack.vehicle'],PAD,'S39.roll3:p B19.sf3:d G.skate:d','2026-05-09',None,P,'C','RW NMAY8 DK','Rehearsal of the whole rocket.')
s('F12.wdr0','Practice countdown stopped before fuelling (wet dress rehearsal attempt)','stack',['stack.vehicle'],PAD,'F12.stack1:p','2026-05-09',None,P,'C','RW NMAY8','Reason not published.')
s('F12.wdr1','Wet dress rehearsal (full countdown, no launch)','stack',['stack.vehicle'],PAD,'F12.wdr0:t','2026-05-11',None,P,'C','RW NMAY8 DK','A full countdown with propellant, stopped before ignition.')
s('F12.destack','Ship lifted off the booster again (destack)','stack',['stack.vehicle'],PAD,'F12.wdr1:t','2026-05-12',None,P,'C','RW DK','Both vehicles had bay work left.')
s('S39.back3','Ship 39 back to its bay (rollback 3, Mega Bay 2)','ship',[],MB2,'F12.destack:p','2026-05-12',None,P,'C','RW DK','For engine work.')
s('S39.engswap','Engine change','ship',['ship.engines.raptor3-sl','ship.engines.raptor3-vac'],MB2,'S39.back3:p','2026-05-12','2026-05-14',A,'C','NMAY15',"NASASpaceflight read the extra igniter test as 'very likely confirmation' of an engine change.",date_note='Inferred, not announced. Alternative: a retest with no change. The change could also have been made between 15 April and 8 May.')
s('S39.roll4',"Ship 39 to the test site again (rollout 4, Massey's)",'ship',[],MAS,'S39.engswap:p','2026-05-14','2026-05-15',P,'C','RW NMAY15 DK','A changed engine has to be checked.')
s('S39.ign','Igniters fired without the engines (igniter test)','ship',[],MAS,'S39.roll4:p','2026-05-15',None,P,'C','NMAY15 RW DK','Check of the engine set.')
s('S39.back4','Ship 39 back to its bay (rollback 4, Mega Bay 2)','ship',[],MB2,'S39.ign:t','2026-05-16',None,P,'C','RW DK','Payload goes in at the bay.')
s('S39.payload','22 satellites loaded: 20 simulators, 2 modified Starlinks','ship',['ship.payload.simulators','ship.payload.inspector-sats'],MB2,'S39.back4:p','2026-05-16','2026-05-18',C,'C','NMAY15 RW WP','NASASpaceflight said the ship had to go back for payload before the pad.',date_note='Window only: not aboard on 15 May, aboard at rollout on the 19th.')
s('B19.back4','Booster lifted off and taken back to its bay (dismount 4, rollback 4)','booster',[],MB1,'F12.destack:p','2026-05-12',None,P,'C','RW DK','Final preparation in the bay.')
s('B19.final','Final preparation','booster',['stack.flight-termination'],MB1,'B19.back4:p','2026-05-12','2026-05-17',C,'C','RW FW','Last work before flight.',date_note='Window only. The fan-wiki lead puts flight termination fitting on 16 May; not re-read.')
s('G.faa','FAA clears the flight','ground',[],'Washington','','2026-05-15',None,P,'C','RW','No launch without it. It was not what the launch waited for.',date_note='Reported by Ringwatchers; the FAA notice itself has not been opened.')
s('B19.roll5','Booster 19 to the launch pad for flight (rollout 5, Pad 2)','booster',[],PAD,'B19.final:r','2026-05-18',None,P,'C','RW DK','The booster goes first because the ship stands on it.')
s('B19.mount5','Booster set on the mount for flight (mount 5)','booster',[],PAD,'B19.roll5:p','2026-05-19',None,P,'C','RW DK','Final mounting.',day_order=1)
s('S39.roll5','Ship 39 to the launch pad for flight (rollout 5, Pad 2)','ship',[],PAD,'S39.payload:p','2026-05-19',None,P,'C','RW NTIME DK','Final trip.',day_order=2)
s('F12.stack2','Ship 39 stacked on Booster 19 for flight','stack',['stack.vehicle'],PAD,'B19.mount5:p S39.roll5:p','2026-05-19',None,P,'C','RW DK','Final stack.',day_order=3)
s('F12.wdr2','Last practice fuelling of the whole rocket, stopped part way (propellant loading test)','stack',['stack.vehicle'],PAD,'F12.stack2:p','2026-05-20',None,P,'C','RW NMAY20 DK','Last practice before the attempt.',date_note="Sources disagree on the result. NASASpaceflight says it 'appeared to halt operations mid-load' and Starship Desk calls it aborted; we use that.")
s('F12.scrub','First launch attempt called off (scrub)','stack',['stack.vehicle'],PAD,'F12.wdr2:t G.faa:d','2026-05-21',None,P,'C','NMAY20 WP DK','A hydraulic pin holding the ship fuelling arm would not retract.')
s('G.pin','Stuck hydraulic pin dealt with','ground',['ground.pad.sqd-arm'],PAD,'F12.scrub:p','2026-05-21','2026-05-22',P,'C','NMAY20','Elon Musk said launch the next day depended on it.')
s('F12.launch','Flight 12 lifts off, 5:30 pm local time','stack',['stack.vehicle'],PAD,'F12.scrub:t G.pin:d G.faa:d F12.stack2:p','2026-05-22',None,P,'A','SX NMAY20 WP','First flight of V3 and first from Pad 2.')

MOVES={'S39.section.PL':'2025-08-16','S39.section.FX':'2025-10-20','S39.section.CX':'2025-10-28','S39.section.A2':'2025-11-01','S39.section.A3':'2025-11-04','S39.section.AX':'2025-11-15',
 'B19.section.A2':'2025-11-25','B19.section.CX':'2025-11-26','B19.section.A3':'2025-11-28','B19.section.A4':'2025-11-30','B19.section.A5':'2025-12-02','B19.section.A6':'2025-12-04',
 'B19.section.AX':'2025-12-13','B19.section.F2':'2025-12-16','B19.section.FX':'2025-12-18','B19.section.F3':'2025-12-20'}
for x in S:
    if x['id'] in MOVES: x['first_logged_move']=MOVES[x['id']]
WAITS=[ # from-event end -> to-event start
('S39.stacked','S39.roll1','Ship 39 waited in the bay for test equipment: its normal stand was taken by test tank S39.1 and the rebuilt static-fire stand was not ready until late February','documented','no',"Flaps, a gas bottle swap and tile checks were done meanwhile. The stand rebuild traces to the loss of Ship 36. Neither cause is Booster 18. NASASpaceflight noted in November that the ship was not needed soon anyway."),
('B19.stacked','B19.sim','Booster 19 outfitting before proof testing','inferred','partly',"NASASpaceflight thought the longer stay was care after Booster 18. Booster 18 itself took 14 days for this step."),
('B19.back1','B19.roll2','Booster 19 waited for its first ten engines, grid fins and a cleared pad','documented','no','Work normal for any booster.'),
('B19.back2','B19.roll3','Booster 19 waited for a full set of engines','documented','no','Caused by the cut-short firing of 16 March.'),
('S39.back2','S39.roll3','Ship 39 waited for Booster 19 to pass a full firing','physical','no','The booster fell behind because the pad water system cut short two firings.'),
('B19.back3','B19.roll4','Booster 19 stayed in for changes while the pad water system was modified','documented','no','The split between booster work and pad work is not published.'),
('S39.N3','S39.pez','Nose piece stayed in the factory','inferred','no',"Its tiles were still being finished in late September, and a test tank stood on the bay's turntable. No source says which one held it."),
]
LATER=[
{'what':'B19 A6:4 seen 11 August 2025, joined 4 December','days':115,'say':'Happened later. No source says the section waited for anything; Booster 18 was in the same bay until November.'},
{'what':'Ship 39 nose piece entered the bay on 13 October, the day Flight 11 flew','say':'Same day, no reported link. Ship 38 had left that bay two days before.'},
{'what':'Ship 39 engines started 14 days after its rollback on 8 March','days':14,'say':'No source gives the reason. Left as an unexplained gap.'},
{'what':'Ship 39 and Booster 19 both rolled out on 11 April','say':'One road closure, two separate campaigns.'},
{'what':'FAA clearance on 15 May','say':'Needed for launch, but it came a week before launch and held nothing up.'}]
B18=[
{'claim':'Booster 19 became the Flight 12 booster','basis':'documented','note':'That its build then set the pace holds among dated events only; factory work cannot be tested.'},
{'claim':'Booster 19 reached the proof site on 1 February, 73 days after Booster 18 had','basis':'computed'},
{'claim':"Pad 2 lost its first test booster, so commissioning with a vehicle waited for Booster 19",'basis':'documented','note':'The pad itself was not clear until about 27 February, so the pad stood ready for only about 9 days.'},
{'claim':'Extra outfitting time and the chine inspection on 2 February','basis':'inferred by NASASpaceflight','note':'SpaceX has not said so.'}]
def main():
    ids={x['id'] for x in S}; assert len(ids)==len(S)
    for x in S:
        for a in x['after']: assert a in ids,(x['id'],a)
    json.dump({'steps':S,'critical_path':[],'waits':[dict(zip(('from','to','what','basis','caused_by_booster_18_loss','note'),w)) for w in WAITS],
      'happened_later':LATER,'booster_18_loss_effects':B18,
      'notes':["FACTORY WORK CANNOT BE TESTED BY THIS GRAPH. Ring, dome and barrel dates are placed by a rule that finishes them 7 days before the section moves, so they can never be the last thing waited for. The critical path is the path among dated events only.",
       "If each section instead finished on the day it first moved, 7 of the 10 booster sections tie with the work before them, so no public date says which was waited for, and the other 3 (CX, A2, FX) finish last. Then the path back from 20 December 2025 could run into the factory at any booster section, and Booster 18's loss need not be on it. From the last barrel's join on 20 December to launch the critical path is the same either way.",
       "'guessed': true means at least one of the step's dates was placed by us. Bounds taken from neighbouring logged events are not marked; see date_note.",
       "Link kinds are counted in analysis/schedule/results.json. 'test sequence' links show the order the tests ran in, which was a choice.",
       "'after' lists dependencies and test order. Steps that merely came later are not linked.",
       "Dates are Texas local dates. A step may start on the day its predecessor ends. Overnight events span two dates.",
       "Section codes in 'parts' match the model: S or B for ship or booster, then the section, for example SA2 and BF3. Other entries are ids in parts.csv.",
       "Grade C covers dates reported by camera watchers and news sites. SpaceX's own words, where quoted by those pages, are in 'spacex_says'; only the launch is graded A because its SpaceX page was opened directly.",
       "Factory steps before the first sighting of a section are grade D for date: the order is reported, the timing is a rule."]},open(OUT,'w'),indent=1,ensure_ascii=False)
if __name__=='__main__': main()
