"""Starship Flight 12 parametric model. python cad/build.py [--step]
Reads cad/params.json. Writes cad/out/model.glb (one node per unique shape), cad/out/placements.json
(every object: which shape, where, which part id, what order it comes apart in) and, with --step, cad/out/starship.step.
Metres. z up, z=0 at the booster engine exit plane; +x is the steel (leeward) side, -x the tiled side."""
import json,sys,math,pathlib
from build123d import *
import numpy as np, trimesh
H=pathlib.Path(__file__).parent; OUT=H/'out'; OUT.mkdir(exist_ok=True)
P={k:v['v'] for k,v in json.load(open(H/'params.json')).items() if isinstance(v,dict)}
for a in sys.argv[1:]:                      # e.g. dia=8.5 ring_h=1.9 : quick remix without editing the file
    if '=' in a:
        k,v=a.split('='); P[k]=json.loads(v)
R=P['dia']/2; T=P['skin_t']; RH=P['ring_h']; DH=P['dome_h']
shapes={}; objs=[]
def shape(name,s): shapes[name]=s; return name
def put(id,part,shp,pos=(0,0,0),rz=0,rx=0,ry=0,ex=(0,0,0),grp='',col='steel',g=None):
    objs.append(dict(id=id,part=part,shape=shp,pos=[round(float(x),4) for x in pos],rot=[rx,ry,rz],ex=list(ex),grp=grp,col=col,g=g))
def rev(pts):                                # closed r,z profile revolved about z
    with BuildPart() as b:
        with BuildSketch(Plane.XZ):
            with BuildLine(): Polyline(*pts,close=True)
            make_face()
        revolve(axis=Axis.Z)
    return b.part
def tube(ro,ri,h,z=0): return Pos(0,0,z+h/2)*(Cylinder(ro,h)-Cylinder(ri,h+1))
def shell(prof,t):                           # open r,z curve thickened to a shell
    p=np.array(prof,float); d=np.gradient(p,axis=0); n=np.stack([d[:,1],-d[:,0]],1); n/=np.linalg.norm(n,axis=1)[:,None]
    q=p-n*t; q[:,0]=np.maximum(q[:,0],0); q[p[:,0]<1e-6,0]=0
    return rev([tuple(x) for x in p]+[tuple(x) for x in q[::-1]])
def box(x,y,z,c=(0,0,0)): return Pos(*c)*Box(x,y,z)
def strut(a,b,r0,r1=None):                   # tapered-end strut between two points
    a,b=Vector(*a),Vector(*b); d=b-a; L=d.length; r1=r1 or r0
    s=rev([(0,0),(r1,0),(r0,L*.16),(r0,L*.84),(r1,L),(0,L)]) if r1!=r0 else Pos(0,0,L/2)*Cylinder(r0,L)
    return Plane(origin=a,z_dir=d).location*s
def pol(r,deg,z=0): a=math.radians(deg); return (r*math.cos(a),r*math.sin(a),z)
def poly3(pts,t):                            # flat plate in r,z plane (x=r), thickness t along y
    with BuildPart() as b:
        with BuildSketch(Plane.XZ):
            with BuildLine(): Polyline(*pts,close=True)
            make_face()
        extrude(amount=t/2,both=True)
    return b.part
# ------------------------------------------------------------------ shared shapes
shape('ring',tube(R,R-T*1,RH-.012))
el=lambda s,h=DH:[(R*.998*math.cos(a),s*h*math.sin(a)) for a in np.linspace(0,math.pi/2,16)]
shape('dome_up',shell(el(1),.02)); shape('dome_dn',Rotation(180,0,0)*shapes['dome_up'])
def engine(D,Hh,vac=False):
    k=Hh/2.9 if not vac else 1.; bell=Hh*(.40 if not vac else .62); r=D/2; rt=.13
    prof=[(r-(r-rt*1.9)*(u**1.9),bell*u) for u in np.linspace(0,1,12)]
    zt=bell+.18*1; body=[(0,zt+.0),(rt*1.15,zt),(rt*2.2,zt+.22),(rt*2.4,zt+.5),(rt*3.2,zt+.52),(rt*3.2,zt+.66),(rt*2,zt+.68),(rt*1.7,Hh-.42),(rt*1.9,Hh-.4),(rt*1.9,Hh-.3),(rt*1.05,Hh-.28),(rt*.9,Hh),(0,Hh)]
    nz=shell(prof,.02); pw=rev(body); neck=shell([(rt*1.9,bell),(rt*1.1,zt)],.02)
    ox=.47; pump=Pos(ox,0,zt+.62)*(Cylinder(.17,.5)+Pos(0,0,.28)*Cylinder(.22,.12)+Pos(0,0,-.42)*Cylinder(.12,.4))
    duct=sweep(Plane(origin=(ox,0,zt+.2),z_dir=(0,0,-1))*Circle(.1),path=Spline((ox,0,zt+.2),(ox*.55,.12,zt-.02),(rt*1.4,.14,zt+.2),tangents=[(0,0,-1),(-.4,0,1)]))
    line=sweep(Plane(origin=(-.24,0,Hh-.55),z_dir=(-1,0,0))*Circle(.06),path=Spline((-.24,0,Hh-.55),(-.44,0,Hh-.9),(-.4,0,zt+.1),(-rt*1.9,0,bell+.05),tangents=[(-1,0,0),(1,0,-.2)]))
    return nz+neck, Compound([pw,pump,duct,line])
for n,(q,v) in {'sl':(P['raptor_sl'],False),'vac':(P['raptor_vac'],True)}.items():
    a,b=engine(q['exit_d'],q['h'],v); shape('bell_'+n,a); shape('power_'+n,b)
# ------------------------------------------------------------------ booster hull
HB=P['booster_h']; top=HB-P['hull_top_gap']; nB=sum(n for _,n in P['booster_sections']); zb=top-nB*RH; Z={}
B='booster.structure.'; secid={'AX':'section-ax','CX':'section-cx','FX':'section-fx','F3':'section-ch4','F2':'section-ch4'}
z=zb; k=0
for s,n in P['booster_sections']:
    Z['B'+s]=(z,z+n*RH)
    for i in range(n): put(f'b.{s}.{i+1}',B+secid.get(s,'section-lox'),'ring',(0,0,z),grp='B'+s,ex=(0,0,k*4.2)); z+=RH
    k+=1
def grp(g): return next(o['ex'][2] for o in objs if o['grp']==g)
def bput(*a,sec,**k): e=k.pop('ex',(0,0,0)); put(*a,grp='B'+sec,ex=(e[0],e[1],e[2]+grp('B'+sec)),**k)
bput('b.dome.fwd','booster.tanks.forward-dome','dome_up',(0,0,top-.1),sec='FX',ex=(0,0,3),col='dome')
shape('dome_layer',shell(el(1,DH+.05),.008)); bput('b.dome.layer','booster.staging.dome-steel-layer','dome_layer',(0,0,top-.05),sec='FX',ex=(0,0,8),col='dome')
zc=Z['BCX'][1]-P['booster_common_edge']; bput('b.dome.common','booster.tanks.common-dome','dome_dn',(0,0,zc),sec='CX',ex=(0,0,1.1),col='dome')
za=min(zb+DH+.3,Z['BAX'][1]-.2);   # the log puts the aft dome in AX, so its edge cannot sit above that section
bput('b.dome.aft','booster.tanks.aft-dome','dome_dn',(0,0,za),sec='AX',ex=(0,0,-1.5),col='dome'); shape('thrust_plate',rev([(0,0),(2.9,0),(3.0,.28),(0,.28)])); bput('b.thrust','booster.engines.thrust-plate','thrust_plate',(0,0,zb+.12),sec='AX',ex=(0,0,-2),col='dark')
rt=P["transfer_tube_d"]/2; zt0=za-DH+1.1; Lt=zc-DH-zt0
shape('xfer',tube(rt,rt-.01,Lt)); bput('b.xfer','booster.plumbing.transfer-tube','xfer',(0,0,zt0),sec='CX',ex=(0,14,0),col='tube')
shape('xband',tube(rt+.03,rt,.08)); 
for i in range(1,int(Lt/RH)): bput(f'b.xband.{i}','booster.plumbing.transfer-tube','xband',(0,0,zt0+i*RH),sec='CX',ex=(0,14,0),col='tube')
shape('manifold',rev([(rt*.75,0),(rt,.9),(rt-.03,.9),(rt*.72,.03),(0,.03),(0,0)])+Pos(0,0,.05)*Torus(2.6,.16)); bput('b.manifold','booster.plumbing.methane-manifold','manifold',(0,0,zb+.5),sec='AX',ex=(0,0,-1),col='tube',g='D')
# ------------------------------------------------------------------ hot stage
nn=P['truss_nodes']; ht=P['truss_h']; zr=HB-P['rim_h']
shape('rim',tube(R,R-.22,P['rim_h'])); bput('b.rim','booster.staging.truss-ring','rim',(0,0,zr),sec='FX',ex=(0,0,10))
da=360/nn/2; dl=1.1
f=lambda sg:strut(pol(R-.12,sg*dl,top+.05),pol(R-.12,sg*(da-dl),zr),.085,.035)
shape('strutL',f(1)); shape('strutR',f(-1)); shape('fitting',box(.12,.34,1.1,(R+.03,0,-.45)))
for i in range(nn):
    a=360/nn*i
    for q in 'LR': bput(f'b.strut.{i}{q}','booster.staging.truss-struts','strut'+q,rz=a,sec='FX',ex=(0,0,10))
    bput(f'b.fit.{i}','booster.staging.truss-feet','fitting',(0,0,top),rz=a,sec='FX',ex=(0,0,6),col='dark')
shape('ia',box(.5,.28,.35,(R-.35,0,0)))
for i in range(4): bput(f'b.ia.{i}','booster.staging.interstage-actuators','ia',(0,0,zr-.25),rz=45+90*i,sec='FX',ex=(0,0,10),g='D',col='unk')
# ------------------------------------------------------------------ grid fins
G=P['gridfin']; sp,ch,dp,nc=G['span'],G['chord'],G['depth'],0
def gridfin():
    from shapely.geometry import LineString,Polygon as SP
    x0=.35; wl,wv=G['wall'],G['wave']; o=[(x0,-ch*.30),(x0+sp*.22,-ch/2),(x0+sp*.68,-ch/2),(sp,-ch*.28),(sp,ch*.28),(x0+sp*.68,ch/2),(x0+sp*.22,ch/2),(x0,ch*.30)]
    pg=SP(o); A=[]
    def wall(p,q,t,h,wave):
        p,q=np.array(p),np.array(q); L=np.hypot(*(q-p)); d=(q-p)/L; n=max(1,round(L/wl)); up=[(0,h),(L,h)]; lo=[(L*(1-i/(2*n)),(-wave if i%2 else 0)) for i in range(2*n+1)] if wave else [(L,0),(0,0)]
        with BuildPart() as b:
            with BuildSketch(Plane(origin=(p[0],p[1],0),x_dir=(d[0],d[1],0),z_dir=(d[1],-d[0],0))):
                with BuildLine(): Polyline(*up,*lo,close=True)
                make_face()
            extrude(amount=t/2,both=True)
        return b.part
    for i in range(8): A.append(wall(o[i],o[(i+1)%8],.05,dp+.06,wv*.8))
    for sg in (1,-1):
        for k in range(-40,41):
            c=k*wl*math.sqrt(2); g=LineString([(-9,sg*-9+c),(9,sg*9+c)]).intersection(pg)
            if g.length>.3: (p,q)=list(g.coords)[:2]; A.append(wall(p,q,.03,dp,wv))
    return Compound(A)
shape('gridfin',gridfin()); zg=HB-P['gridfin_below_top']
shape('finshaft',Pos(-.5,0,dp/2)*Rotation(0,90,0)*Cylinder(.42,2.0)); shape('finact',box(1.5,1.3,1.1,(-1.9,0,dp/2)))
shape('finfix',Pos(-.75,0,dp/2)*Rotation(0,90,0)*(Cylinder(.75,1.1)-Cylinder(.45,1.2)))
for i,a in enumerate(G['angles_deg']):
    p=pol(R,a,zg-dp/2); e=pol(5,a)
    fz=dict(rz=a,sec='FX')
    bput(f'b.fin.{i}','booster.gridfins.fin','gridfin',p,ex=e,col='fin',**fz)
    bput(f'b.finshaft.{i}','booster.gridfins.shaft','finshaft',p,ex=pol(3,a),g='D',col='unk',**fz)
    bput(f'b.finfix.{i}','booster.gridfins.fixed-structure','finfix',p,ex=(0,0,0),g='D',col='unk',**fz)
    bput(f'b.finact.{i}','booster.gridfins.actuator','finact',p,ex=(0,0,0),g='D',col='unk',**fz)
shape('catchpin',box(.5,.35,.5,(1.6,0,-.2)))
for i,a in enumerate(G['angles_deg'][:2]): bput(f'b.catch.{i}','booster.catch.fin-catch-point','catchpin',pol(R,a,zg-dp/2),rz=a,sec='FX',ex=pol(5,a),g='D',col='unk')
# ------------------------------------------------------------------ chines, raceways, quick disconnects
C=P['chines']
for nm in ('long','short'):
    a0,a1=C[nm]; L=a1-a0; pr,w=C['proud'],C['w']
    shape('chine_'+nm,poly3([(R-.05,0),(R+pr*.55,0),(R+pr,.9),(R+pr,L-1.6),(R-.05,L)],w))
    for i,a in enumerate(C['angles_'+nm]):
        put(f'b.chine.{nm}{i}','booster.structure.chines','chine_'+nm,(0,0,a0),rz=a,ex=pol(6,a),grp='Bext',col='steel2')
shape('copv',Cylinder(.3,2.4)+Pos(0,0,1.2)*Sphere(.3)+Pos(0,0,-1.2)*Sphere(.3)); shape('avbox',box(.55,.8,1.2))
for nm in ('long','short'):
    for i,a in enumerate(C['angles_'+nm]):
        for j in range(4): put(f'b.copv.{nm}{i}{j}','booster.plumbing.copvs','copv',pol(R+.42,a,C[nm][0]+3+j*3.6),rz=a,ex=pol(3.5,a),grp='Bext',g='D',col='unk')
        for j in range(2): put(f'b.av.{nm}{i}{j}','booster.avionics.chine-units','avbox',pol(R+.42,a,C[nm][0]+17+j*2),rz=a,ex=pol(3.5,a),grp='Bext',g='D',col='unk')
_b=P['booster_raceway']; _L=_b['z'][1]-_b['z'][0]-.3; shape('brace',poly3([(R-.02,0),(R+.22,0),(R+.22,_L),(R-.02,_L+.3)],.5)); put('b.raceway','booster.avionics.raceway','brace',(0,0,_b['z'][0]),rz=_b['angle'],ex=pol(6,_b['angle']),grp='Bext',col='steel2')
shape('qd',box(.35,1.0,1.1,(R+.1,0,0)))
for i,(a,n) in enumerate(((20,'lox'),(340,'methane'))): put('b.qd.'+n,'booster.plumbing.qd-'+n,'qd',(0,0,zb+1.2),rz=a,ex=pol(4,a),grp='Bext',g='D',col='unk')
# ------------------------------------------------------------------ booster engines
def eng(pfx,part,k,r,a,zz,sh,sec,put_=put,grp_='',e=(0,0,0)):
    p=pol(r,a,zz)
    put_(f'{pfx}.bell{k}',part,'bell_'+sh,p,rz=a+180,ex=e,grp=grp_,col='bell'); put_(f'{pfx}.pow{k}',part,'power_'+sh,p,rz=a+180,ex=e,grp=grp_,col='power')
RE=[(3,1.0,30,'center'),(10,2.45,0,'center'),(20,3.92,9,'outer')]; j=0
for n,r,a0,q in RE:
    for i in range(n): eng('b.eng',f'booster.engines.raptor3-{q}',j,r,a0+360/n*i,0,'sl','AX',grp_='Beng',e=(0,0,-6-(r<3.5)*4-(r<2)*4)); j+=1
hs=Cylinder(R*.99,.05)
for n,r,a0,q in RE:
    for i in range(n): hs-=Pos(*pol(r,a0+360/n*i))*Cylinder(.42,.2)
shape('shield_b',hs); put('b.shield','booster.engines.aft-shielding','shield_b',(0,0,zb-.25),ex=(0,0,-3.5),grp='Beng',col='dark')
# ------------------------------------------------------------------ ship
ZS=HB; S='ship.structure.'; sid={'AX':'section-ax','A3':'section-a3','A2':'section-a2','CX':'section-cx','FX':'section-fx','PL':'section-pl'}
z=ZS; k=0; ez=52
for s,n in P['ship_sections']:
    Z['S'+s]=(z,z+n*RH)
    for i in range(n): put(f's.{s}.{i+1}',S+sid[s],'ring',(0,0,z),grp='S'+s,ex=(0,0,ez+k*4.6)); z+=RH
    k+=1
zn=z; NH=ZS+P['ship_h']-zn
def sput(*a,sec,**k): e=k.pop('ex',(0,0,0)); put(*a,grp='S'+sec,ex=(e[0],e[1],e[2]+grp('S'+sec)),**k)
rho=(R*R+NH*NH)/(2*R); og=lambda zz:math.sqrt(max(rho*rho-zz*zz,0))-(rho-R)     # tangent ogive radius at height zz
cap=min(max(ZS+P['nose_cap_z']-zn,NH*.4),NH*.9)
nose=[(og(u),u) for u in np.linspace(0,cap,18)]; tip=[(max(og(u),0),u) for u in np.linspace(cap,NH*.9985,10)]
tip[-1]=(0,NH*.9985)
en=ez+k*4.6
shape('nose',shell(nose,T*2)); put('s.nose',S+'nosecone','nose',(0,0,zn),grp='SN',ex=(0,0,en))
shape('nosetip',shell(tip,.03)); put('s.nosetip','ship.hs.tile-nosetip','nosetip',(0,0,zn),grp='SN',ex=(0,0,en+3),col='tile')
hd=P['header']; zh=ZS+hd['lox_z']
shape('hlox',rev([(0,-1.5),(.8,-1.35),(hd['lox_r'],-.5),(hd['lox_r'],.2),(.9,1.6),(.35,2.1),(0,2.2)])); put('s.hdr.lox','ship.tanks.lox-header','hlox',(0,0,zh),grp='SN',ex=(0,0,en+1),g='D',col='unk')
SD=P['ship_domes']; zcs=ZS+SD['common']; zfs=ZS+SD['fwd']+.6; zas=ZS+SD['aft']-DH*.55  # zas/zfs keep their old offsets below
sput('s.dome.fwd','ship.tanks.forward-dome','dome_up',(0,0,zfs-.6),sec='FX',col='dome',ex=(0,0,1.2)); sput('s.dome.common','ship.tanks.common-dome','dome_dn',(0,0,zcs),sec='CX',col='dome',ex=(0,0,1.2)); sput('s.dome.aft','ship.tanks.aft-dome','dome_dn',(0,0,zas+DH*.55),sec='AX',col='dome',ex=(0,0,1.5))
shape('hch4',Sphere(hd['ch4_r'])); zc4=zh-1.6-hd['ch4_r']-1.0; put('s.hdr.ch4','ship.tanks.ch4-header','hch4',(0,0,zc4),grp='SN',ex=(0,0,en-2),g='D',col='unk'); rc=lambda q:og(q-zn)-.03; shape('hcone',shell([(hd['ch4_r']*.98,0),(rc(zc4+1.5),1.5)],.02)); put('s.hdr.cone','ship.tanks.ch4-header-cone','hcone',(0,0,zc4),grp='SN',ex=(0,0,en-2),g='D',col='unk')
zd=zas+DH*.55-DH; Ld=zcs-DH-zd; shape('sdown',tube(.45,.43,Ld)); sput('s.downcomer','ship.plumbing.methane-downcomer','sdown',(0,0,zd),sec='CX',ex=(0,9,0),g='D',col='unk')
shape('puck',rev([(0,0),(2.2,0),(2.4,.35),(0,.35)])); put('s.puck','ship.engines.thrust-puck','puck',(0,0,zas+DH*.55-DH-.36),grp='Seng',ex=(0,0,ez-3),col='dark',g='C')
zse=.06+ZS; zv=zse
for i in range(3): eng('s.sl','ship.engines.raptor3-sl',i,1.05,30+120*i,ZS+.65,'sl','AX',grp_='Seng',e=(0,0,ez-6))
for i in range(3): eng('s.vac','ship.engines.raptor3-vac',i,3.0,90+120*i,zse,'vac','AX',grp_='Seng',e=(0,0,ez-9))
# flaps
def flap(q): return poly3([tuple(x) for x in q['root']]+[tuple(x) for x in q['tip']],q['t'])
for nm,part in (('fwd','ship.flaps.fwd'),('aft','ship.flaps.aft')):
    q=P[nm+'_flap']; rr=q['root']; shape('flap_'+nm,flap(q)); a0=P['flap_angle_deg'][nm]
    hv=np.array(rr[1])-np.array(rr[0]); hp=[]
    for u in (.06,.36,.66,.94): c=np.array(rr[0])+hv*u; hp.append(Pos(c[0]-.12,0,c[1])*Rotation(0,math.degrees(math.atan2(-hv[0],-hv[1])),0)*Cylinder(.12,.55))
    shape('hinge_'+nm,Compound(hp))
    cv={'fwd':[(R*.93,38.0),(R+.32,39.2),(R+.32,41.4),(R*.93,42.3)],'aft':[(R*.98,.35),(5.12,.35),(5.12,12.5),(R*.99,14.3)]}[nm]
    shape('cover_'+nm,poly3(cv,1.2)); shape('act_'+nm,box(.8,.7,1.4,(R-.55 if nm=='aft' else 3.3,0,(6.0 if nm=='aft' else 43.5))))
    for sg in (1,-1):
        a=sg*a0; e=pol(5,a,en if nm=='fwd' else ez); sd='LR'[sg<0]; gp='Sfl'
        put(f's.{nm}.{sd}',part,'flap_'+nm,(0,0,ZS),rz=a,ex=e,grp=gp,col='flap')
        put(f's.hinge.{nm}.{sd}','ship.flaps.hinge-aft' if nm=='aft' else 'ship.flaps.hinge-fwd','hinge_'+nm,(0,0,ZS),rz=a,ex=pol(3,a,e[2]),grp=gp,col='steel2')
        put(f's.cover.{nm}.{sd}',f'ship.flaps.{nm}-aero','cover_'+nm,(0,0,ZS),rz=a,ex=pol(1.6,a,e[2]),grp=gp,col='tile')
        put(f's.act.{nm}.{sd}',f'ship.flaps.{nm}-actuator','act_'+nm,(0,0,ZS),rz=a,ex=pol(-1,a,e[2]),grp=gp,g='D',col='unk')
shape('catch_s',poly3([(R-.05,0),(R+.45,0),(R-.05,.8)],.5))
for i,sg in enumerate((1,-1)): put(f's.catch.{i}','ship.catch.catch-point','catch_s',(0,0,ZS+38.6),rz=sg*90,ex=pol(2.5,sg*90,en),grp='SN',col='dark')
# leeward side: raceways, door, drogues, vents
q=P['raceway']; L=q['z'][1]-q['z'][0]; shape('race',Pos(0,0,L/2)*Cylinder(q['d']/2,L)+Pos(0,0,L-.7)*Cylinder(q['d']*.72,1.4))
for i,sg in enumerate((1,-1)): put(f's.race.{i}','ship.avionics.raceway','race',(math.sqrt(R*R-q['offset']**2)+.1,sg*q['offset'],ZS+q['z'][0]),ex=(7,sg*1.5,ez+8),grp='Sext',col='steel2')
q=P['door']; ang=q['w']/R/2
shape('door',(Pos(0,0,0)*(Cylinder(R+.03,q['h'])-Cylinder(R-.03,q['h']+1)))&box(6,2*R*math.sin(ang),3,(R,0,0))); sput('s.door','ship.payload.door','door',(0,0,ZS+q['z']),sec='PL',ex=(5,0,0),col='dark')
shape('drogue',Rotation(0,90,0)*(Cylinder(.33,.5)-Pos(0,0,.1)*Cylinder(.22,.5)))
for i,(a,zz) in enumerate(((32,33.6),(-32,33.6),(32,3.2),(-32,3.2))): put(f's.drogue.{i}','ship.payload.drogues','drogue',pol(R+.2,a,ZS+zz),rz=a,ex=pol(4,a,ez+(0 if zz<9 else 12)),grp='Sext',col='steel2')
# payload
zp=zfs-.6+DH+.35
shape('pezframe',Compound([box(.12,.12,3.6,(x,y,1.8)) for x in (-1.75,1.75) for y in (-3.0,3.0)]+[box(3.6,.1,.1,(0,y,zz)) for y in (-3,3) for zz in (.05,3.55)]+[box(.1,6.1,.1,(x,0,zz)) for x in (-1.75,1.75) for zz in (.05,3.55)]))
sput('s.pez','ship.payload.dispenser','pezframe',(.6,0,zp),sec='PL',ex=(12,0,0),col='steel2',g='C')
shape('sim',box(2.9,5.6,.12)); 
for i in range(22): sput(f's.sim.{i}','ship.payload.simulators' if i<20 else 'ship.payload.inspector-sats','sim',(.6,0,zp+.2+i*.15),sec='PL',ex=(12+i*.0,0,i*.25),col='sat' if i<20 else 'sat2',g='C')
# ------------------------------------------------------------------ ground: mount, tower, arms (drawn on the -y side, then turned to +x, the steel side the tower serves)
mh=P['mount_h']; W=P['tower']; X='ground.pad.'
shape('mount',rev([(5.2,0),(5.9,0),(18,-mh),(16.6,-mh)])); 
def mount():   # after SpaceX's picture of 15 April 2026: a flat-topped block with sloping sides; two doors, two low hoods and one tall housing on the face away from the tower; the fire leaves by the two faces beside it
    w=17.; t=6.4; k=(w-t)/(mh-.6); face=lambda z:-(t+k*(-.6-z))        # x of the sloping face at height z
    with BuildPart() as b:
        with BuildSketch(Plane.XY.offset(-mh)): Rectangle(2*w,2*w)
        with BuildSketch(Plane.XY.offset(-.6)): Rectangle(2*t,2*t)
        loft()
    m=b.part-Pos(0,0,-mh/2)*Cylinder(5.1,mh+4)-box(9.6,60,mh*.62,(0,0,-mh+mh*.31))
    for y in (-3.1,3.1): x0=face(-mh)-.05; m+=box(2.6,2.9,3.7,(x0+1.3,y,-mh+1.85)); m-=box(.5,2.4,3.2,(x0,y,-mh+1.6))      # upright doors in the slope
    for y in (-6.6,6.6): m+=box(1.9,2.7,1.6,(face(-mh+5.2)+.55,y,-mh+6.0)); m-=box(.8,2.3,1.2,(face(-mh+5.2)-.4,y,-mh+5.9))      # low hoods
    m+=box(2.6,2.7,7.6,(face(-4.2)+.4,0,-2.6))                                                                                       # tall housing
    return m
shape('mount',mount()); put('g.mount',X+'mount','mount',(0,0,zb-1.2),grp='G',col='concrete')
shape('deck',Pos(0,0,-.3)*(Cylinder(6.6,.6)-Cylinder(4.9,2))); put('g.deck',X+'mount-deck','deck',(0,0,zb-1.2),grp='G',col='steelwork')
shape('clamp',box(1.0,.7,1.2,(5.1,0,0)))
for i in range(20): put(f'g.clamp.{i}',X+'support-arms','clamp',(0,0,zb-.6),rz=18*i,grp='G',col='steelwork',g='D')
zg0=zb-1.2-mh
shape('ground',Pos(0,0,-.1)*Cylinder(70,.2)); put('g.ground','ground','ground',(0,0,zg0),grp='G',col='sand')
shape('diverter',Pos(0,0,0)*Rotation(0,0,90)*poly3([(-13,0),(13,0),(0,7)],9.4)); put('g.diverter',X+'flame-diverter','diverter',(0,0,zg0),grp='G',col='steelwork',g='C')
w=W['w']/2; bay=W['bay']; nb=int(W['h']/bay); yt=-W['dist']
shape('towercol',box(1.5,1.5,W['h'],(0,0,W['h']/2)))
for i,(sx,sy) in enumerate(((1,1),(1,-1),(-1,1),(-1,-1))): put(f'g.col.{i}',X+'tower','towercol',(sx*w,yt+sy*w,zg0),grp='T',col='tower')
bf=[strut((-w,w,0),(w,w,0),.28)]+[strut((-w,w,bay*0),(0,w,bay),.2)]+[strut((w,w,0),(0,w,bay),.2)]
shape('towerbay',Compound(bf))
for i in range(nb):
    for r4 in range(4): put(f'g.bay.{i}.{r4}',X+'tower','towerbay',(0,yt,zg0+i*bay),rz=90*r4,grp='T',col='tower')
c=P['chopstick']; cl=c['len']; y0=yt+w+1.5
def arm():
    n=int(cl/3); seg=cl/n; A=[]
    for zz in (0,4.2): A.append(strut((0,0,zz),(0,cl,zz),.42)); A.append(strut((2.4,0,zz),(1.0,cl*.8,zz),.3))
    for i in range(n): A+= [strut((0,i*seg,0),(0,(i+1)*seg,4.2) ,.2),strut((0,(i+1)*seg,0),(0,(i+1)*seg,4.2),.2),strut((0,(i+.5)*seg,4.2),(1.7,(i+.5)*seg,4.2),.15)]
    return Compound(A)
AL=(-y0)+4.5
if cl<AL: raise SystemExit(f'chopstick.len {cl} m cannot reach past the booster centre line from a tower {W["dist"]} m away; needs {AL:.1f} m')
shape('arm',arm()); shape('armM',mirror(shapes['arm'],about=Plane.YZ)); xg=c['gap']/2+.2
put('g.arm.L',X+'chopsticks','arm',(xg,y0,ZS*0+c['z']),grp='A',col='arm'); put('g.arm.R',X+'chopsticks','armM',(-xg,y0,c['z']),grp='A',col='arm')
shape('carriage',Compound([box(15,1.6,1.2,(0,0,-1)),box(15,1.6,1.2,(0,0,6)),box(1.2,1.6,8,(-6.8,0,2.5)),box(1.2,1.6,8,(6.8,0,2.5))])); put('g.carriage',X+'chopstick-carriage','carriage',(0,y0-.6,c['z']),grp='A',col='arm')
Lq=-y0-R; 
def sqd():
    A=[strut((sx,0,zz),(sx*.6,Lq,zz-.6*(zz>0)+.4),.2) for sx in (-1.6,1.6) for zz in (0,3.6)]
    for i in range(7): y=Lq*i/7; y2=Lq*(i+1)/7; A+=[strut((sx*(1-.4*i/7),y,0),(sx*(1-.4*(i+1)/7),y2,3.2),.13) for sx in (-1.6,1.6)]
    return Compound(A+[box(2.6,Lq,.1,(0,Lq/2,3.8)),box(1.8,.7,1.8,(0,Lq-.35,2))])
shape('sqd',sqd()); put('g.sqd',X+'sqd-arm','sqd',(3.2,y0,ZS+1.5),grp='Q',col='arm')
shape('bqd',box(1.6,1.2,2.4,(R+1.6,0,0)))
for i,(a,n) in enumerate(((20,'oxygen'),(340,'methane'))): put('g.bqd.'+n,X+'bqd-'+n,'bqd',(0,0,zb+.6),rz=a,grp='G',col='steelwork',g='D')
# ------------------------------------------------------------------ skin detail and inside stiffening
def ribs(n,r,h,rad,w=.03): # n ribs in one shape, standing 'rad' proud of radius r (negative = inside)
    return Compound([Rotation(0,0,360/n*i)*box(abs(rad),w,h,(r+rad/2,0,h/2)) for i in range(n)])
shape('ribF',ribs(215,R,.75,.05)); shape('ribC',ribs(106,R,.55,.05)); shape('ribA',ribs(231,R,1.1,.05)); shape('ribB',ribs(180,R,.6,.05))
sput('s.rib.fwd',S+'ext-stringers-fwd','ribF',(0,0,zfs-1.0),sec='FX',col='steel2',g='C'); sput('s.rib.com',S+'ext-stringers-common','ribC',(0,0,zcs-.3),sec='CX',col='steel2',g='C'); sput('s.rib.aft',S+'ext-stringers-aft','ribA',(0,0,zas+DH*.55-.5),sec='AX',col='steel2',g='C')
bput('b.rib.com',B+'external-stringers','ribB',(0,0,zc-.3),sec='CX',col='steel2',g='C'); bput('b.rib.aft',B+'external-stringers','ribB',(0,0,za-.3),sec='AX',col='steel2',g='C')
shape('strB',ribs(74,R-.005,RH-.25,-.07)); shape('strP',ribs(120,R-.005,RH-.2,-.07))
for o in [x for x in objs if x['shape']=='ring']:
    v=o['id'][0]; z0=o['pos'][2]
    if v=='b': objs.append(dict(o,id=o['id']+'.str',part=B+'stringers',shape='strB',pos=[0,0,z0+.12],col='steel2',g='C'))
    if o['grp']=='SPL': objs.append(dict(o,id=o['id']+'.str',part=S+'payload-bay-stringers',shape='strP',pos=[0,0,z0+.1],col='steel2',g='C'))
    i=int(o['id'].split('.')[-1]); 
    if v=='b': objs.append(dict(o,id=o['id']+'.dbl',part=B+'seam-doublers',shape='dbl',pos=[0,0,z0+RH/2],rot=[0,0,160+12*(i%2)],col='steel2',g='B'))
shape('dbl',box(.012,.2,RH-.1,(R+.006,0,0)))
shape('nstr',Compound([Rotation(0,0,6*i)*poly3([(og(u)-.02,u) for u in (.3,2.2,4.2,5.8)]+[(og(u)-.1,u) for u in (5.8,4.2,2.2,.3)],.03) for i in range(60)])); put('s.nstr',S+'nosecone-stringers','nstr',(0,0,zn),grp='SN',ex=(0,0,en),col='steel2',g='C')
shape('baf',tube(R-.02,R-.5,.03))
for i,(q,zz) in enumerate([('lox',zas+2.6),('lox',zas+4.6),('lox',zas+6.6),('ch4',zcs+1.2),('ch4',zcs+2.8),('ch4',zcs+4.4)]):
    if q=='lox': sput(f's.baf.{i}','ship.tanks.lox-baffles','baf',(0,0,zz),sec='A3',col='steel2',g='C')
    else: sput(f's.baf.{i}','ship.tanks.ch4-baffles','baf',(0,0,zz),sec='FX',col='steel2',g='C')
shape('paint',tube(R+.012,R+.004,2.0)); bput('b.paint',B+'aft-paint','paint',(0,0,zb),sec='AX',col='dark',g='B')
shape('closeout',tube(R,R-.004,zb-3.1)); bput('b.closeout',B+'closeout','closeout',(0,0,3.1),sec='AX',col='unk',g='D')   # from the engine tops to the last ring we can count: dark in flight, nobody says what it is
shape('pline',Pos(R+.22,0,13)*Cylinder(.12,26)); put('b.press','booster.plumbing.press-line','pline',(0,0,36.9),rz=11,ex=pol(6,11),grp='Bext',col='steel2',g='B')
shape('port',Rotation(0,90,0)*(Cylinder(.42,.1)-Cylinder(.2,.3)))
for i in range(4): bput(f'b.port.{i}','booster.plumbing.forward-ports','port',pol(R+.02,45+90*i,top-1.45),rz=45+90*i,sec='FX',col='dark',g='B')
shape('hatch',Rotation(0,90,0)*Cylinder(.38,.08))
for i,(a,zz,k) in enumerate(((150,Z['SA3'][0]+1.0,'A3'),(30,zcs+1.6,'FX'))): sput(f's.hatch.{i}',S+'tank-hatches','hatch',pol(R+.02,a if False else 48,zz),rz=48,sec=k,col='steel2',g='C')
for i,a in enumerate((90,270)): sput(f's.stab.{i}',S+'stabiliser-sockets','port',pol(R+.02,a,zcs+.5),rz=a,sec='CX',col='dark',g='C')
q=P['patches']
for nm in ('up','low'):
    zz,h,w=q[nm]; w2=w/R/2; shape('patch_'+nm,(Cylinder(R+.05,h)-Cylinder(R+.01,h+1))&box(5,2*R*math.sin(w2),h,(R,0,0)))
    for sg in (1,-1): put(f's.patch.{nm}{sg}','ship.hs.leeward-patches','patch_'+nm,(0,0,ZS+zz),rz=sg*q['angle'],ex=pol(3,sg*q['angle'],ez+(12 if nm=='up' else 4)),grp='Sext',col='tile',g='B')
for i,sg in enumerate((1,-1)): put(f's.qdp.{i}','ship.plumbing.qd-plates','qd',(0,0,ZS+2.4),rz=sg*9,ex=pol(3,sg*9,ez),grp='Sext',col='dark',g='C')
for i in range(10): sput(f's.vent.{i}','ship.engines.skirt-vents','hatch',pol(R+.02,-80+17.8*i,ZS+.9),rz=-80+17.8*i,sec='AX',col='dark',g='C')
Ll=zc4-(zas+.3); shape('lline',Pos(-R+.35,0,Ll/2)*Cylinder(.11,Ll)); sput('s.lline','ship.plumbing.lox-header-line','lline',(0,0,zas+.3),sec='CX',ex=(-7,0,0),g='D',col='unk')
shape('mline',Pos(.62,0,Ll/2)*Cylinder(.09,Ll)); sput('s.mline','ship.plumbing.ch4-header-line','mline',(0,0,zas+.3),sec='CX',ex=(7,0,0),g='D',col='unk')
for i in range(3): p=pol(3.0,90+120*i); shape('rvd',Cylinder(.16,3.0)); sput(f's.rvd.{i}','ship.plumbing.rvac-downcomers','rvd',(p[0]*.62,p[1]*.62,zas+.6),sec='AX',ex=(0,0,3),g='D',col='unk')
# booster landing tanks: published to exist, size and place not
shape('ltl',tube(rt+.75,rt+.05,9)); bput('b.land.lox','booster.tanks.lox-header','ltl',(0,0,za+.6),sec='AX',ex=(0,-14,0),g='D',col='unk')
shape('ltc',Pos(0,0,3)*Cylinder(rt*.6,6)); bput('b.land.ch4','booster.tanks.ch4-landing','ltc',(0,0,zc-DH-7),sec='CX',ex=(0,-14,0),g='D',col='unk')
# flap tiles (windward face)
for nm in ('fwd','aft'):
    q=P[nm+'_flap']; shape('ftile_'+nm,poly3([tuple(x) for x in q['root']]+[tuple(x) for x in q['tip']],.05))
    for sg in (1,-1):
        a=sg*P['flap_angle_deg'][nm]; off=pol(q['t']/2+.03,a+sg*90); put(f"s.{nm}.tile.{'LR'[sg<0]}",'ship.hs.tile-aftflap' if nm=='aft' else 'ship.hs.tile-hex','ftile_'+nm,(off[0],off[1],ZS),rz=a,ex=pol(5,a,en if nm=='fwd' else ez),grp='Sfl',col='tile')
# dispenser internals
shape('pcol',box(.22,.22,3.7,(0,0,1.85))); shape('plift',box(.35,.35,.5)); shape('pdrv',box(3.4,.14,.2))
for i,(x,y) in enumerate(((-1.75,3),(1.75,3),(-1.75,-3),(1.75,-3))):
    sput(f's.pcol.{i}','ship.payload.dispenser.columns','pcol',(.6+x,y,zp),sec='PL',ex=(12,0,0),col='steel2',g='C'); sput(f's.plift.{i}','ship.payload.dispenser.lifts','plift',(.6+x,y*1.06,zp+.5),sec='PL',ex=(12,0,0),g='D',col='unk')
for i,y in enumerate((2.7,-2.7)): sput(f's.pdrv.{i}','ship.payload.dispenser.drives','pdrv',(.6,y,zp+.1),sec='PL',ex=(12,0,0),g='D',col='unk')
# tower fittings
shape('rail',box(.35,cl*.62,.5,(0,cl*.62-1,.75)))
for i,sg in enumerate((1,-1)): put(f'g.rail.{i}',X+'catch-rails','rail',(sg*(xg-.2),y0,c['z']+4.2),grp='A',col='dark',g='B')
shape('cable',Cylinder(.07,W['h']-(c['z']-zg0)-6))
for i in range(4): put(f'g.cable.{i}',X+'tower-cables','cable',(-1.5+i,y0-.6,(zg0+W['h']+c['z']+6)/2),grp='A',col='dark',g='B')
shape('actu',Rotation(0,90,0)*Cylinder(.4,5))
for i,sg in enumerate((1,-1)): put(f'g.actu.{i}',X+'chopstick-actuators','actu',(sg*3.4,y0+.6,c['z']+2),grp='A',g='D',col='unk')
shape('bunker',box(8,6,4)); put('g.bunker',X+'service-bunker','bunker',(21,6,zg0+2),grp='G',col='concrete',g='C')
shape('deckd',Pos(0,0,0)*(Cylinder(8.2,.15)-Cylinder(6.6,.4))); put('g.deckd',X+'deck-deflector','deckd',(0,0,zb-1.25),grp='G',col='steelwork',g='C')
# ------------------------------------------------------------------ export
for o in objs:                                # turn tower, arms and ship fuelling arm to the steel side
    if o['grp'] in 'TAQ' and o['id'][0]=='g': x,y,zz=o['pos']; o['pos']=[-y,x,zz]; o['rot'][2]+=90
if __name__=='__main__':
    sc=trimesh.Scene(); tris=0
    for n,s in shapes.items():
        v,f=s.tessellate(*((.06,1.1) if n in('towerbay','arm','armM','sqd','cable','strutL','strutR') else (.04,.55) if n[:5] in('power','bell_','shiel','copv','xband','hatch','port') else (.02,.28))); v=np.array([tuple(x) for x in v]); m=trimesh.Trimesh(v,np.array(f),process=False); tris+=len(f)
        sc.add_geometry(m,node_name=n,geom_name=n)
    sc.export(OUT/'model.glb')
    used=set(o['shape'] for o in objs)
    json.dump(dict(params=P,Z={k:[round(x,3) for x in v] for k,v in Z.items()},zn=zn,zb=zb,ZS=ZS,zg0=zg0,NH=NH,rho=rho,top=top,
        tanks=dict(b_lox=[za,zc],b_ch4=[zc,top-.1],s_lox=[zas+DH*.55,zcs],tube=[zt0,zt0+Lt,rt],s_ch4=[zcs,zfs-.6]),objects=objs),open(OUT/'placements.json','w'))
    print(len(shapes),'shapes',tris,'unique triangles',len(objs),'objects; unused',set(shapes)-used)
    if '--step' in sys.argv:
        ch=[]
        for o in objs:
            c=Location(tuple(o['pos']),tuple(o['rot']))*shapes[o['shape']]; c.label=o['id']; ch.append(c)
        export_step(Compound(label='starship_flight12',children=ch),str(OUT/'starship.step'))
