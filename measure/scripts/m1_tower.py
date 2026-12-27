"""m1: tower bay height from two fitted cameras (lift + wet dress). usage: run in the folder holding lift2.npy and wet.npy"""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from m1_cylcam import *
q=np.load('lift2.npy');cl=Cam(q[:5],12125,6820);w=np.load('wet.npy');cw=Cam(w[:5],5272,3948)
def be(c,p): d=c.ray(*p); return np.arctan2(d[0],d[1]),d[2]/np.hypot(d[0],d[1])
A={'lL':(cl,[(10027,264),(10100,1127),(10173,2005),(10236,2927)]),'lR':(cl,[(11573,673),(11673,1636),(11778,2658)]),
'wL':(cw,[(3171,540),(3181,699.5),(3186,862),(3192,1028),(3200,1199.5),(3205,1378.5),(3209.5,1561),(3214,1753),(3222,1948)]),
'wR':(cw,[(3471,545),(3486,702),(3493,866),(3509.5,1034),(3521,1205),(3528.6,1383),(3543,1572),(3557,1762),(3562,1955)])}
o={}
for k,(c,P) in A.items():
  b=np.array([be(c,p) for p in P]); t=np.polyfit(np.arange(len(P)),b[:,1],1)[0]; o[k]=(np.mean(b[:,0]),-t,c.D); print(k,'bearing',np.degrees(b[:,0]).round(2)[[0,-1]],'dt',(-np.diff(b[:,1])).round(4),round(-t,4))
for p in (5,5.5,6,6.5,7,7.5):
  X={k:np.array([p/t*np.sin(b),p/t*np.cos(b)-D]) for k,(b,t,D) in o.items()}
  print(p,{k:(np.hypot(*v).round(1),np.degrees(np.arctan2(v[0],-v[1])).round(0)) for k,v in X.items()},'face l',np.hypot(*(X['lL']-X['lR'])).round(2),'w',np.hypot(*(X['wL']-X['wR'])).round(2))
print('--- p=6')
for p in (5.7,6.0,6.3):
  b,t,D=o['wL'];d=p/t; base=np.mean([cw.on_cyl(x,y,4.5)[2] for x,y in [(2508,3897.8),(2611,3907.8),(2716.7,3904)]])
  ys=[(3150+i,y) for i,y in ((0,125),(5,250),(10,395),(21,540))]
  print(p,'dist',round(d,1),'node Z above mount ring',[round(d*be(cw,q)[1]-base,1) for q in A['wL'][1]],'joint above ring',round(w[6]-base,1))
  H=np.array([d*np.sin(b),d*np.cos(b)-D]);
  for az in (30,38,46):
    u=np.array([-np.sin(np.radians(az)),np.cos(np.radians(az))]); bt=be(cw,(2281,190))[0]; bh=be(cw,(2985,250))[0]
    # hinge on bearing bh at the column's distance; tip on ray bt
    h=np.array([d*np.sin(bh),d*np.cos(bh)-D]); s=np.linalg.solve(np.c_[u,-np.array([np.sin(bt),np.cos(bt)])],-(h+[0,D])); print('  arm dir az',az,'length',round(s[0],1),'tip XY',(h+s[0]*u).round(1))
