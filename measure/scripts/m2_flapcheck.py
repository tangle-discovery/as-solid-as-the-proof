"""Flaps, slot, raceway on the real S39 (Wet dress photo) with the camera from m2_tower2.py. args: lift0.pkl 0 tower1.pkl"""
import sys,os,pickle,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from m2_tower2 import *
q=pickle.load(open(sys.argv[3],'rb')); r,out,cw,cf=res(q,True); zw=q[16]; D=cw.p[4]; sk=zw+3.04
print('camera f %.0f D %.0f'%(cw.p[0],D),'px/m at axis %.1f'%(cw.p[0]/D))
def onplane(px,a):
    a=np.radians(a); u=np.array([np.sin(a),-np.cos(a),0]); n=np.array([np.cos(a),np.sin(a),0]); v=cw.ray(px)[0]; o=np.array([0,-D,0]); k=-(o@n)/(v@n); X=o+v*k; return round(float(X@u),2),round(float(X[2]-sk),2)
X=lambda px,py:(2350+px/1.2414,500+py/1.2414)
pts={'aft tip top':(118,1312),'aft tip bottom':(110,1563),'aft root top':(208,1190),'aft root bottom':(208,1588),'fwd tip top':(218,180),'fwd tip bottom':(218,240),'fwd root top':(330,135)}
for a in (-60,-70,-80,-90,-100): print('left',a,{k:onplane(X(*v),a) for k,v in pts.items()})
rt={'aft tip bottom':(578,1678),'fwd tip bot':(594,407),'fwd tip top':(594,350)}
for a in (90,100,110,120): print('right',a,{k:onplane(X(*v),a) for k,v in rt.items()})
for k,v in {'slot top':(400,455),'slot bottom':(400,483),'slot left end':(320,470),'raceway top':(410,500),'raceway tail':(400,1455),'raceway2 top':(487,527),'tile edge':(260,1000)}.items():
    t=cw.oncyl([X(*v)])[0]; print(k,'theta %.1f z above skirt %.2f'%(t[0],t[1]-sk))
