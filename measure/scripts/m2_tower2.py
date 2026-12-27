"""Joint adjustment: Wet-dress camera, Flight-13 picture camera and the already fitted Lift camera all see one tower
(square, equal bays h, faces s apart, gusset lines w apart) at distance d from the vehicle axis."""
import sys,pickle,numpy as np
from m2_tower import *
liftp,k1,zz=pickle.load(open(sys.argv[1],'rb')); CL=Cam(*liftp,12125,6820,k1); domeL=zz[0]+1.808
WL=[(3150,105),(3155.4,247.8),None,(3170,539),(3172.3,696.5),(3179.6,858),(3184.7,1026)]
WR=[(3441,110),(3452,251.5),(3465.5,397),(3476.5,546),(3487.5,701.6),(3497,865),(3508,1029)]
LL=[(9927,297),(10018,1154),(10070,2029),(10123,2938),None,(10227.5,4879),(10297,5894)]
LR=[None,(11441,672),(11539,1644),(11641,2658),None,(11850,4799),(11966,5939)]  # same level numbering as LL (beam tilts up to the right)
nW=len(wet['x0'])
def obs(d,x):
    c=Cam(np.exp(x[0]),*x[1:4],np.exp(x[4]),d['W'],d['H']+2*x[6]); r=[(x[0]-np.log(d['f0']))/d['sf'],x[6]/d['spy']]; sig=d['sig']
    for side,pts in d['edges']:
        a=c.tang(side)
        for px,py in pts:
            zq=np.nan_to_num(c.oncyl([(px,py)])[0,1]); P=c.cyl([a,a],np.array([zq-1,zq+1])); r.append((px-P[0,0]-(py-P[0,1])*(P[1,0]-P[0,0])/(P[1,1]-P[0,1]))/sig)
    for z,pts in d['rings']:
        p=np.array(pts,float); th=np.clip(np.nan_to_num(c.oncyl(p)[:,0]),-80,80); r+=list((c.cyl(th,z+x[5])[:,1]-p[:,1])/sig)
    for z,(px,py) in d['axispts']: q=c.proj([[0,0,z+x[5]]])[0]; r+=[(q[0]-px)/sig,(q[1]-py)/sig]
    r+=list((c.ray(np.array(d['hor'],float))[:,2]+.005)*c.p[0]/d['sigh']); return c,r
def pts3(T,phi,psi,d,s,face,off,z0,h):
    n=np.array([i for i,t in enumerate(T) if t]); e=np.array([np.cos(phi),np.sin(phi)]); e2=np.array([np.cos(phi+psi),np.sin(phi+psi)]); nA=np.array([e2[1],-e2[0]])
    P=(d*e-e2*s/2+off*nA) if face==0 else (d*e+face*nA*s/2+off*e2)  # face 0 = the side towards the vehicle
    return np.stack([np.full(len(n),P[0]),np.full(len(n),P[1]),z0-n*h],1),np.array([t for t in T if t],float)
def res(q,full=False):
    h,d,s,w,psi,z0,pw,pf,pl,dzl,zlift=q[:11]; out={}
    cw,rw=obs(wet,q[11:18]); cf,rf=obs(f13,q[18:25]); r=[np.array(rw),np.array(rf)]
    def add(name,c,T,phi,face,off,zz0,sx,sy,ps=None):
        # Lift: booster hangs on arms that may be swung, so that view has its own angle dzl
        P,p=pts3(T,phi,psi if ps is None else ps,d,s,face,off,zz0,h); e=(c.proj(P)-p); out[name]=np.round(e,1).tolist(); r.append((e/[sx,sy]).ravel())
    add('wetC',cw,Tw,pw,1,0,z0+q[16],8,3); add('wetL',cw,WL,pw,1,-w/2,z0+q[16],5,3); add('wetR',cw,WR,pw,1,w/2,z0+q[16],5,3)
    add('f13C',cf,Tf,pf,-1,0,z0+q[23]+q[25]*h,3,1)
    add('liftL',CL,LL,pl,0,-w/2,zlift,8,6,dzl); add('liftR',CL,LR,pl,0,w/2,zlift,8,6,dzl)
    r=np.concatenate(r)
    return (r,out,cw,cf) if full else r
if __name__=='__main__':
    best=[]
    for m in [int(a) for a in sys.argv[2].split(',')]:
      for h0 in (5.8,):
        q0=[h0,30,11,8,.75,50,-.7,2.4,.6,.2,domeL+25,*wet['x0'],*f13['x0'],m]
        lo=np.full(25,-np.inf);hi=np.full(25,np.inf);lo[:4]=(3,10,4,3);hi[:4]=(9,60,20,16);lo[15]=np.log(50);hi[15]=np.log(300);lo[22]=np.log(120);hi[22]=np.log(900);lo[11]=np.log(2500);hi[11]=np.log(5000);lo[18]=np.log(900);hi[18]=np.log(9000)
        fr=lambda q:res(np.r_[q,m])
        s=least_squares(fr,q0[:-1],loss='soft_l1',x_scale=np.maximum(np.abs(np.array(q0[:-1])),.1)*.1,max_nfev=200,bounds=(lo,hi)); q=np.r_[s.x,m]
        r,out,cw,cf=res(q,True); C=np.sqrt(np.abs(np.diag(np.linalg.pinv(s.jac.T@s.jac))))
        print('m',m,'cost %.0f'%s.cost,'h %.3f+-%.3f d %.2f+-%.2f s %.2f w %.2f psi %.1fdeg z0 %.2f'%(q[0],C[0],q[1],C[1],q[2],q[3],np.degrees(q[4]),q[5]),'psiLift %.1f'%np.degrees(q[9]),'phi',np.round(np.degrees(q[6:9]),1),'wet f %.0f D %.0f domez %.1f'%(cw.p[0],cw.p[4],q[16]),'f13 f %.0f D %.0f domez %.1f'%(cf.p[0],cf.p[4],q[23])); best.append((s.cost,q,out))
    b=min(best,key=lambda t:t[0]); [print(k,v) for k,v in b[2].items()]; pickle.dump(b[1],open(sys.argv[1].replace('lift0','tower%s'%sys.argv[2]),'wb'))
