"""m1: transfer tube in the B18 photo (5259x2958). Camera fitted to the open 9 m barrel rim; the tube is taken
as vertical and centred on it."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from m1_cylcam import *
W,H=5259,2958
rim=[(2637,2221),(2926,2229),(2371,2466),(3180,2466),(2800,2768),(2532,2708),(2984,2737),(3100,2655),(2458,2642),(2442,2324),(3137,2360)]
top=[(2656,493),(2997,493)];low=[(2642,2445),(2905,2445)]
ring=[(2648,448),(2745,482),(2830,487.5),(2915,482),(3008,448)]; fl=[(2641.7,288),(2827,320),(3023,290)]
th=np.linspace(-np.pi,np.pi,241)
def dist(c,R,Z,pts,xy=(0,0)):
    P=c.proj(np.c_[xy[0]+R*np.sin(th),xy[1]-R*np.cos(th),np.full_like(th,Z)]); o=[]
    for p in pts:
        A=P[:-1];B=P[1:];t=np.clip(((p-A)*(B-A)).sum(1)/((B-A)**2).sum(1),0,1);d=np.hypot(*(A+(B-A)*t[:,None]-p).T);k=d.argmin()
        cr=np.sign((B[k]-A[k])[0]*(p-A[k])[1]-(B[k]-A[k])[1]*(p-A[k])[0]); o.append(cr*d[k])
    return o
def tubeedge(c,R,y,sd,xy):
    Zs=np.linspace(-45,8,107); a=np.arccos(min(1,R/c.D)); P=c.proj(np.c_[np.full(107,xy[0]+sd*R*np.sin(a)),np.full(107,xy[1]-R*np.cos(a)),Zs]); s=np.argsort(P[:,1]); return np.interp(y,P[s,1],P[s,0])
def res(v,f0=None):
    c=Cam(v[:5],W,H); ox=v[11:13]
    o=dist(c,4.5,v[5],rim); 
    for pts in (top,low): o+=[tubeedge(c,v[6],pts[0][1],-1,ox)-pts[0][0],tubeedge(c,v[6],pts[1][1],1,ox)-pts[1][0]]
    o+=dist(c,v[8],v[7],ring,ox)+dist(c,v[10],v[9],fl,ox); o+=list(np.array(ox)/.05)
    if f0: o.append((v[0]-f0)/5)
    return np.array(o)
def go(f0=None,s=None):
    b=None
    for f,D,Z in ((3500,28,-24),(5000,40,-34),(2500,20,-17)):
        r=least_squares(res,np.r_[f0 or f,D,-.45,-.0,0,Z,1.5,Z*.25,1.6,Z*.2,1.65,0,0],kwargs=dict(f0=f0),x_scale=np.r_[1000,10,.1,.1,.05,5,.3,5,.3,5,.3,.05,.05],loss='soft_l1',f_scale=3)
        if b is None or r.cost<b.cost: b=r
    return b
b=go(); v=b.x; e=res(v); cov=np.linalg.pinv(b.jac.T@b.jac)*max(1,2*b.cost/(len(e)-13)); s=np.sqrt(np.diag(cov))
print('f,D,p,y,r',v[:5].round(3),s[:5].round(3)); print('tube body dia %.2f +- %.2f  stiffener ring dia %.2f  top flange dia %.2f'%(2*v[6],2*s[6],2*v[8],2*v[10])); print('visible length rim to flange %.2f ring %.2f'%(v[9]-v[5],v[7]-v[5]),'resid',np.abs(e).max().round(1),np.abs(e).mean().round(2))
for f0 in (v[0]*.9,v[0]*1.1): q=go(f0); print('f',round(f0),'dia',round(2*q.x[6],2),'len',round(q.x[9]-q.x[5],2),'cost',round(q.cost,1),'vs',round(b.cost,1))
