"""Tower bay height from two opposite views (Wet dress; Flight 13 website picture).
Each camera is fitted to the vehicle (hull edges, tip, skirt line, known seams). World z=0 at booster dome edge, axis x=y=0.
Tower levels in one picture fix the tower only up to its depth; requiring the same rocket-tower distance and the same level phase in both views fixes the bay height h."""
import sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from m2_cam import *
SH=52.5
def vfit(W,H,edges,rings,axispts,hor,f0,sf,x0,sig,spy,sigh):
    def un(x): return Cam(np.exp(x[0]),*x[1:4],np.exp(x[4]),W,H+2*x[6])
    def res(x):
        c=un(x); r=[(x[0]-np.log(f0))/sf,x[6]/spy]
        for side,pts in edges:
            a=c.tang(side)
            for px,py in pts:
                zq=c.oncyl([(px,py)])[0,1]; zq=zq if np.isfinite(zq) else 0
                zz=np.array([zq-1,zq+1]); P=c.cyl([a,a],zz); xx=P[0,0]+(py-P[0,1])*(P[1,0]-P[0,0])/(P[1,1]-P[0,1]); r.append((px-xx)/sig)
        for z,pts in rings:
            p=np.array(pts,float); th=c.oncyl(p)[:,0]; th=np.clip(np.nan_to_num(th,nan=0),-80,80); r+=list((c.cyl(th,z+x[5])[:,1]-p[:,1])/sig)
        for z,(px,py) in axispts: q=c.proj([[0,0,z+x[5]]])[0]; r+=[(q[0]-px)/sig,(q[1]-py)/sig]
        d=c.ray(np.array(hor,float)); r+=list((d[:,2]+.005)*c.p[0]/sigh)
        return np.array(r)
    s=least_squares(res,x0,loss='soft_l1',x_scale=[.1,.1,.1,.1,.1,5,300],max_nfev=4000); return un(s.x),s.x[5],res(s.x)*sig,s
wet=dict(W=5272,H=3948,edges=[(-1,[(2537,800),(2528,1000),(2517,1400),(2509.5,1790),(2467,3410),(2458,3830)]),(1,[(2764,900),(2766,1200),(2766.5,1400),(2765,1790)])],
  rings=[(3.04,[(2511,1782),(2592,1774),(2656,1770.5),(2705,1773),(2760,1793)])],axispts=[(3.04+SH,(2653,558))],hor=[(100,3037),(4980,3095)],f0=3750,sf=.15,x0=[np.log(3750),.3,0,0,np.log(130),40,0],sig=3,spy=5,sigh=15)
f13=dict(W=2600,H=1200,edges=[(-1,[(1304,700)]),(1,[(1381.5,300),(1380.5,700),(1380.5,900)])],
  rings=[(3.04,[(1303,537),(1340,529.5),(1379,536)]),(0,[(1340,556)]),(-5.45,[(1304,609),(1340,603.5),(1378,607.5)]),(-12.79,[(1304,676),(1340,670),(1378,673.5)])],axispts=[(3.04+SH,(1343,101))],hor=[(1150,1072),(1420,1072)],f0=2600,sf=.5,x0=[np.log(2600),.2,0,0,np.log(300),40,0],sig=1,spy=300,sigh=6)
Tw=[(3300.6,108.5),(3311.6,253),(3319,399.6),(3326,551),(3330,706),(3333.6,869),(3345,1034.6),(3358.5,1207.8),(3366.5,1382.6),(3376,1563.9),(3384,1755.6),(3396,1954.6),(3402.8,2156),(3410.8,2365.4),(3417,2580.6),(3430,2804),(3443,3034.7),(3451.5,3272.9),(3459,3515.4),(3466,3764.8)]
Tf=[(1175.6,171.1),(1177.8,211.1),(1175.6,254.4),(1174,296.7),(1173.3,338.9),(1172.5,381.1),(1173,424.4),(1171.1,467.8),(1171,514),None,None,(1167.8,646.7),(1167.8,692.2),(1167.8,737.8),(1164,785.6)]
def tower(c,T,h,sig):
    n=np.array([i for i,t in enumerate(T) if t]); p=np.array([t for t in T if t],float)
    def res(x): return ((c.proj(np.stack([np.full(len(n),x[0]),np.full(len(n),x[1]),x[2]-n*h],1))-p)/[3*sig,sig]).ravel()
    s=least_squares(res,[0,0,c.p[4]*.3],loss='soft_l1',x_scale=[10,10,10]); return s.x,res(s.x).reshape(-1,2)*[3*sig,sig]
if __name__=='__main__':
    cs={}
    for n,d in (('wet',wet),('f13',f13)):
        c,z0,r,s=vfit(**d); cs[n]=(c,z0); print(n,'f %.0f pitch %.2f roll %.2f yaw %.2f D %.1f dome z %.2f ppdy %.0f'%(c.p[0],*np.degrees(c.p[1:4]),c.p[4],z0,(c.h-d['H'])/2),'res',np.round(r,1))
    for h in (5.6,5.8,6.0,6.2,6.4,6.6):
        o=[]
        for n,T,sg in (('wet',Tw,3),('f13',Tf,1)):
            c,z0=cs[n]; x,r=tower(c,T,h,sg); o.append((round(x[0],2),round(x[1],2),'level0 above dome %.2f'%(x[2]-z0),'dist %.2f'%np.hypot(x[0],x[1]),'yres %.1f'%np.std(r[:,1])))
        print(h,o)
    for n,T,sg in (('wet',Tw,3),('f13',Tf,1)):
        x,r=tower(cs[n][0],T,5.6,sg); print(n,'y residuals',np.round(r[:,1],1).tolist())
