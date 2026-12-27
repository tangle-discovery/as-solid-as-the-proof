"""Interference and fit checks on the built model (placements.json + model.glb). Exit 1 on a clash."""
import json,pathlib,math,sys,numpy as np,trimesh
O=pathlib.Path(__file__).parent/'out'; d=json.load(open(O/'placements.json')); sc=trimesh.load(O/'model.glb',process=False)
P=d['params']; DH=P['dome_h']; R=P['dia']/2; ob={o['id']:o for o in d['objects']}; bad=0
def top(i): o=ob[i]; return o['pos'][2]+sc.geometry[o['shape']].bounds[1][2]
def say(ok,m): global bad; bad+=not ok; print('ok  ' if ok else 'BAD ',m)
def dome(ze,r): return ze-DH*math.sqrt(max(0,1-(r/R)**2))
for k,(ze) in dict(s=d['tanks']['s_lox'][0],b=d['tanks']['b_lox'][0]).items():
    w=1e9
    for i,o in ob.items():
        if i[0]==k and '.pow' in i:
            v=sc.geometry[o['shape']].vertices; r=np.hypot(v[:,0]+math.hypot(*o['pos'][:2]),v[:,1]); r=np.minimum(r,R); z=v[:,2]+o['pos'][2]; w=min(w,(ze-DH*np.sqrt(1-np.minimum(1,(r/R)**2))-z).min())
    say(w>-.02,f"{'ship' if k=='s' else 'booster'} engines to aft dome: {w*1000:.0f} mm clear")
Z=d['Z']; t=d['tanks']
for n,z,s in (('ship aft dome',t['s_lox'][0],'SAX'),('ship common dome',t['s_lox'][1],'SCX'),('ship forward dome',t['s_ch4'][1],'SFX'),('booster common dome',t['b_lox'][1],'BCX'),('booster forward dome',t['b_ch4'][1],'BFX'),('booster aft dome',t['b_lox'][0],'BAX')): say(Z[s][0]<=z<=Z[s][1]+.01,f"{n} edge sits in logged section {s}")
apex=t['s_ch4'][1]+DH; say(apex<ob['s.pez']['pos'][2],f"dispenser stands {1000*(ob['s.pez']['pos'][2]-apex):.0f} mm above the forward dome")
h=max(top(i) for i in ob if i[0]=='s'); say(abs(h-P['stack_h'])<.3,f"stack height {h:.2f} m against {P['stack_h']}")
o=ob['g.arm.L']; say(abs(o['pos'][1])>R,'arms pass outside the hull'); 
sys.exit(bad>0)
