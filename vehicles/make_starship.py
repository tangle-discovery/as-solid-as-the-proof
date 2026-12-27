"""Write vehicles/starship.json from the record: parts.csv, sources/dossier.json, build.json and the CAD placements.
The page and make.py never look at those files; they read only the vehicle file, so another vehicle needs only another file."""
import csv,json,re,pathlib,datetime as dt
M=pathlib.Path(__file__).resolve().parent.parent; J=lambda p,d=None: json.loads((M/p).read_text()) if (M/p).exists() else d
P={r['id']:r for r in csv.DictReader(open(M/'parts.csv'))}; dos=J('sources/dossier.json',{}); B=J('build.json'); pl=J('cad/out/placements.json'); S={s['id']:s for s in B['steps']}
g=lambda x:(x or 'D')[0]
end=lambda i:(S[i].get('end') or S[i]['start'],i); start=lambda i:(S[i]['start'],i)
# which step in build.json puts each drawn object in place
JOIN=dict(SPL='S39.N3',SFX='S39.N7',SCX='S39.N10',SA2='S39.N13',SA3='S39.N17',SAX='S39.stacked',BCX='B19.M7',BA2='B19.M7',BA3='B19.M11',BA4='B19.M15',BA5='B19.M19',BA6='B19.M23',BAX='B19.A25',BF2='B19.F7',BFX='B19.F7',BF3='B19.F11')
RULE=[(r'^s\.sim','S39.payload'),(r'^s\.(pez|pcol|plift|pdrv)','S39.pez'),(r'^s\.hdr\.lox','S39.lox_in_nose'),(r'^s\.hdr\.c','S39.ch4_in_nose'),(r'^s\.downcomer|^s\.[lm]line','S39.downcomer'),(r'^s\.(fwd|cover\.fwd|hinge\.fwd|act\.fwd)','S39.fwdflaps'),(r'^s\.(aft|cover\.aft|hinge\.aft|act\.aft)','S39.aftflaps'),(r'^s\.(race|patch|qdp)','S39.tiles2'),(r'^s\.(sl|vac|rvd)','S39.eng'),(r'^b\.land\.ch4','B19.ch4landing'),(r'^b\.land\.lox','B19.loxlanding'),(r'^b\.(press|raceway|qd)','B19.outfit'),(r'^s\.(puck|drogue)','S39.stacked'),(r'^b\.(xfer|xband|manifold)','B19.tube'),(r'^b\.(chine|copv|av)','B19.chines'),(r'^b\.(fin|catch)','B19.fins'),(r'^b\.eng\.(pow|bell)[0-9]$','B19.eng10'),(r'^b\.(eng|shield)','B19.eng33'),(r'^g\.','B19.mount1')]
def when(o):
    for r,i in RULE:
        if re.match(r,o['id']) and i in S: return end(i)
    if o['grp']=='SN' or o['id']=='s.nstr': return end('S39.nosecone')
    if o['grp'] in JOIN: return start(JOIN[o['grp']])
    z=o['pos'][2]
    for k,(a,b) in pl['Z'].items():
        if a-.01<=z<b: return start(JOIN[k])
    return start('B19.F7')
OURS={'power_sl','power_vac','ribF','ribC','ribA','ribB'}   # seen, but the detail drawn is ours: engine upper works beyond width and height, and how many ribs
KEY=re.compile(r'explodes|lost|bursts|destroyed|fired|Cold strength|First trip|whole|first time|called off|FAA clears|pin dealt|fully stacked|for flight|rehearsal|fresh set|Nosecone',re.I)
SKIN={'ring','nose','nosetip','dbl','paint','ribF','ribC','ribA','ribB','hatch','patch_up','patch_low'}
def main():
    parts=[]; by={}
    for i,r in P.items():
        d=dos.get(i,{}); pr=d.get('proof') or [dict({'for':k},kind='source',title=None,url=r[k+'_url'],date=None,says=None) for k in('exists','count','shape','position','material') if r.get(k+'_url')]
        e=dict(id=i,name=r['name'],count=r['count'],why=r['why_it_exists'],material=r['material'],process=r['process'],mass=r['mass'],located_by=r['located_by'],held_by=r['held_by'],access=r['access'],buy=r['supplier_part'],
            grades={k:g(r[k+'_grade']) for k in('exists','count','shape','position','material')},from_render=r['b_basis']=='render',proof=pr,settle=d.get('settle',''),alt=d.get('alt',''),shapes=[])
        parts.append({k:v for k,v in e.items() if v not in('',None,'unknown')}); by[i]=parts[-1]
    for o in pl['objects']:
        i=o['part']
        if i=='ground': continue
        if o['shape']=='ring': i=('ship' if o['id'][0]=='s' else 'booster')+'.skin.ring' if 'ship.skin.ring' in by else i
        q=by[i]['grades']; dg='D' if o['g']=='D' else max(q['exists'],q['shape'],q['position'])
        seam=False
        if o['shape'] in OURS or (o['id'][0]=='g' and o['grp'] in 'TAQ'): dg=max(dg,'C')   # everything on the tower inherits its unmeasured distance
        if o['shape']=='ring':           # the steel surface is seen in photos and 9 m across; where each seam falls is a separate question
            z=o['pos'][2]+.9; seam=not any(r['z0']<=z<r['z1'] and r['grade']=='B' for r in dos.get(i,{}).get('rings',[])); dg='B'
        day,step=when(o); s=dict(type='mesh',name=o['shape'],id=o['id'],at=[round(x,4) for x in o['pos']],rot=[round(x,3) for x in o['rot']],finish=o['col'],draw=dg,on={'b':'booster','s':'ship','g':'ground'}[o['id'][0]],appears=day,step=step)
        if o['shape'] in SKIN: s['skin']=True
        if seam: s['seam']='inferred'
        by[i]['shapes'].append(s)
    prm=pl['params']; ts,te=S['S39.nosepins']['start'],S['S39.tiles2']['end']
    v=dict(id='starship',name='Starship',tagline='Flight 12, 22 May 2026. Ship 39 on Booster 19.',disclaimer='Made by AI agents. SpaceX has no part in this.',height_m=124.0,start=min(s['start'] for s in B['steps'] if s.get('start')),launch='2026-05-22T22:30:00Z',launch_words='22 May 2026, 5:30 pm in Texas',
        meshes='starship.meshes.json',
        tiles=dict(part='ship.hs.tile-hex',on='ship',pitch=prm['tile_af'],half_angle_deg=prm['tile_half_angle_deg'],strip_deg=prm.get('black_strip_to_deg',prm['tile_half_angle_deg']),z0=pl['ZS']+.3,z1=pl['ZS']+prm['nose_cap_z'],zn=pl['zn'],rho=pl['rho'],R=prm['dia']/2,starts=ts,ends=te),
        steps=[dict(id=s['id'],name=s['name'],start=s['start'],end=s.get('end') or s['start'],grade=g(s.get('grade')),guessed=bool(s.get('guessed')),source=s.get('source'),url=s.get('url'),key=bool(KEY.search(s['name']))) for s in B['steps'] if s.get('start')],
        critical_path=B['critical_path'],record_seconds=64,frontier='../frontier.jsonl',grade_words=['Official: SpaceX, NASA or the FAA says so','Measured or seen by us in pictures','Inferred, with reasons','Unknown. We found nothing public that shows it'],parts=parts,flight='../analysis/flight/trajectory.json',flight_shape=dict(cam='starship',sep_z=72),numbers='../analysis/headline.json',measured='../measure/comparison.json')
    (M/'vehicles/starship.json').write_text(json.dumps(v,indent=1,ensure_ascii=False))
    from collections import Counter
    print(len(parts),'parts',sum(len(p['shapes']) for p in parts),'shapes; drawn as',Counter(s['draw'] for p in parts for s in p['shapes'])); print('parts by draw',Counter(max(s['draw'] for s in p['shapes']) for p in parts if p['shapes']))
if __name__=='__main__': main()
