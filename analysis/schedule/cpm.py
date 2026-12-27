#!/usr/bin/env python3
"""Critical path of Flight 12 from build.json. Standard library only. Usage: python3 make_build.py && python3 cpm.py
As flown: every step keeps its real length, and the unexplained gap ('lag') after its last-finishing predecessor.
Critical path = from launch, keep stepping back to the predecessor that finished last.
Total float = days a step could have finished later without moving launch, with all lengths and lags held."""
import json, os, datetime as D
HERE=os.path.dirname(os.path.abspath(__file__)); BJ=os.path.join(HERE,'..','..','build.json')
o=lambda s:D.date.fromisoformat(s).toordinal(); iso=lambda n:D.date.fromordinal(n).isoformat()
B=json.load(open(BJ)); S={x['id']:x for x in B['steps']}; END='F12.launch'
st={i:o(x['start']) for i,x in S.items()}; en={i:o(x['end']) for i,x in S.items()}; pre={i:x['after'] for i,x in S.items()}
# checks -------------------------------------------------------------------------------------------------------
bad=[(i,p) for i in S for p in pre[i] if st[i]<en[p]]; neg=[i for i in S if en[i]<st[i]]
order=[]; mark={}
def visit(i,trail=()):
    if i in trail: raise SystemExit(f'cycle at {i}')
    if i in mark: return
    for p in pre[i]: visit(p,trail+(i,))
    mark[i]=1; order.append(i)
for i in S: visit(i)
suc={i:[j for j in S if i in pre[j]] for i in S}
key=lambda p:(en[p],S[p].get('day_order',0),S[p]['duration_basis']!='assumed',st[p])
drv={i:max(pre[i],key=key) if pre[i] else None for i in S}
lag={i:st[i]-max(en[p] for p in pre[i]) if pre[i] else 0 for i in S}
path=[END]
while drv[path[-1]]: path.append(drv[path[-1]])
path.reverse()
ties={i:[p for p in pre[i] if p!=drv[i] and en[p]==en[drv[i]]] for i in path if pre[i]}; ties={k:v for k,v in ties.items() if v}
# float --------------------------------------------------------------------------------------------------------
LF={}
for i in reversed(order):
    # the lag belongs to the link from the driving predecessor; a step that never leads to launch has no float
    LF[i]=en[END] if i==END else min((LF[j]-(en[j]-st[j])-(lag[j] if drv[j]==i else 0) for j in suc[i] if LF[j] is not None),default=None)
flt={i:None if LF[i] is None else LF[i]-en[i] for i in S}
# what-if forward pass ----------------------------------------------------------------------------------------
def run(shift={},dur={}):
    a,b={},{}
    for i in order:
        a[i]=max(b[p]+(lag[i] if p==drv[i] else 0) for p in pre[i]) if pre[i] else st[i]
        if i in shift: a[i]=shift[i]
        b[i]=a[i]+dur.get(i,en[i]-st[i])
    return a,b
a,b=run(); assert all(a[i]==st[i] and b[i]==en[i] for i in S),'baseline must reproduce the real dates'
FREE={'G.faa':o('2025-11-01')}   # what-if only: assume the licence would have followed readiness
def show(a,b): return {'launch':iso(b[END]),'days_earlier':en[END]-b[END],'booster_and_pad_ready_to_stack':iso(max(b['B19.sf3'],b['G.skate'])),'ship_ready_to_leave_bay':iso(b['S39.close'])}
b18=o(S['B18.roll']['start']); gap=st['B19.roll1']-b18
wi={}
for name,close in (('ship closeout 15 days (Ship 42 rate, assumed)',15),('ship closeout 0 days (extreme)',0),('ship closeout 23 days (all of the time it had)',23)):
    r=run({'B19.roll1':b18,**FREE},{'S39.close':close}); wi['Booster 18 survives and then behaves like Booster 19; '+name]=dict(show(*r),booster_rollout_2=iso(r[0]['B19.roll2']),booster_rollout_2_driver=max(pre['B19.roll2'],key=lambda p:r[1][p]))
r=run({**FREE,'B19.roll1':b18,'S39.roll1':b18,'B19.roll2':b18+st['B19.roll2']-st['B19.roll1']}); wi["Booster 18 survives, and the ship, Massey's and Pad 2 are also ready (upper limit)"]=show(*r)
slack={'at first stack, 9 May 2026':{'ship_back_in_bay':S['S39.back2']['end'],'booster_passes_full_firing':S['B19.sf3']['end'],
   'max_ship_slack_days':st['S39.roll3']-en['S39.back2'],'ship_slack_days_if_closeout_took_15':flt['S39.close']},
 'at final stack, 19 May 2026':{'booster_mounted':S['B19.mount5']['end'],'ship_arrives':S['S39.roll5']['end'],'slack_days':flt['B19.mount5'],'note':'Same day; the log lists the ship arriving after the booster was mounted.'}}
# sensitivity: sections finish on the day of their first logged move ----------------------------------------------
from collections import Counter
MV={i:o(x['first_logged_move']) for i,x in S.items() if 'first_logged_move' in x}
e2={**en,**MV}; join={i:suc[i][0] for i in MV}
def walk(pick):
    w=[END]
    while pre[w[-1]]: w.append(pick(w[-1]))
    return w[::-1]
def factory_first(i):
    top=max(e2[p] for p in pre[i]); c=[p for p in pre[i] if e2[p]==top]; f=[p for p in c if p in MV]
    return f[0] if f else (drv[i] if drv[i] in c else c[0])
alt=walk(factory_first); common=[i for i in path if i in alt]
dated=lambda i:max((en[p] for p in pre[i] if p not in MV),default=None)
sens={'case':'every section finishes on the day of its first logged move',
 'joins':[{'section':i,'joined_in':join[i],'rule_finish':S[i]['end'],'case_finish':iso(MV[i]),'last_dated_event_before_join':iso(dated(join[i])) if dated(join[i]) else None,
   'result':'no dated rival' if dated(join[i]) is None else 'tie: cannot tell' if MV[i]==dated(join[i]) else 'section is last' if MV[i]>dated(join[i]) else 'dated event still last'} for i in MV],
 'path_if_factory_wins_ties':alt,'booster_18_loss_on_that_path':'B18.loss' in alt,'path_unchanged_from':common[0],'launch_date_change_days':0,
 'reading':'Launch does not move because these are the real dates; only the explanation changes. Before the first unchanged step the critical path rests on our factory rule.'}
sens['counts']=dict(Counter(j['result'] for j in sens['joins']))
kinds=dict(Counter(k for x in S.values() for k in x['edge_kind'].values())); pk=dict(Counter(S[i]['edge_kind'][drv[i]] for i in path if drv[i]))
waits=sorted([dict(w,days=st[w['to']]-en[w['from']],start=S[w['from']]['end'],end=S[w['to']]['start'],on_critical_path=w['from'] in path and w['to'] in path) for w in B['waits']],key=lambda w:-w['days'])
q=lambda i:'assumed' if S[i]['duration_basis']=='assumed' else S[i]['duration_basis']
res={'checks':{'steps':len(S),'edges':sum(map(len,pre.values())),'steps_starting_before_a_predecessor_ends':bad,'negative_durations':neg,'cycles':0,'baseline_reproduces_dates':True,
  'links_by_kind':kinds,'links_by_kind_on_critical_path':pk,'guessed_steps':sum(S[i]['guessed'] for i in S),'guessed_on_critical_path':[i for i in path if S[i]['guessed']],
  'path_length_days':en[END]-st[path[0]],'path_sum_check':sum(en[i]-st[i] for i in path)+sum(lag[i] for i in path)},
 'critical_path':[{'id':i,'name':S[i]['name'],'start':S[i]['start'],'end':S[i]['end'],'days':en[i]-st[i],'gap_before':lag[i],'edge':S[i]['edge_kind'].get(drv[i]) if drv[i] else None,'basis':q(i)} for i in path],
 'ties_on_critical_path':ties,'factory_sensitivity':sens,'waits':waits,'ship_booster_slack':slack,
 'booster_18':{'days_between_first_booster_reaching_proof_site_and_replacement':gap,'what_if':wi,
   'what_if_if_faa_date_is_kept':dict(show(*run({'B19.roll1':b18},{'S39.close':15})),note='Same as the first case but clearance stays at 15 May 2026.'),
   'reading':'The loss put the booster 73 days back, but Pad 2 was not clear until about 27 February and the ship reached testing only on 26 February, so most of that delay was hidden. These are model results, not history.'},
 'float_days':{i:flt[i] for i in S},'gap_after_last_predecessor':{i:lag[i] for i in S if lag[i]}}
assert res['checks']['path_length_days']==res['checks']['path_sum_check']
json.dump(res,open(os.path.join(HERE,'results.json'),'w'),indent=1,ensure_ascii=False)
# write path and parallels back --------------------------------------------------------------------------------
anc={}
for i in order: anc[i]=set(pre[i]).union(*[anc[p] for p in pre[i]]) if pre[i] else set()
def overlap(i,j): return max(st[i],st[j])<min(en[i],en[j]) or (st[i]==en[i] and st[j]<st[i]<en[j]) or (st[j]==en[j] and st[i]<st[j]<en[i]) or (st[i]==en[i]==st[j]==en[j])
for i in S: S[i]['parallel_with']=[j for j in S if j!=i and i not in anc[j] and j not in anc[i] and overlap(i,j)]; S[i]['float_days']=flt[i]
B['critical_path']=path; json.dump(B,open(BJ,'w'),indent=1,ensure_ascii=False)
if __name__=='__main__':
    print(json.dumps(res['checks'],indent=1)); print(' > '.join(path)); print('ties',ties); print(json.dumps({k:v for k,v in sens.items() if k!='joins'},indent=1)); [print(j) for j in sens['joins']]
    for w in waits: print(w['days'],w['basis'],w['caused_by_booster_18_loss'],w['from'],'->',w['to'],'critical' if w['on_critical_path'] else '')
    print(json.dumps(slack,indent=1)); print(json.dumps(res['booster_18'],indent=1))
    raise SystemExit(1 if bad or neg else 0)
