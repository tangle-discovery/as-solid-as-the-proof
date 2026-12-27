"""Grid fin size from B19_Lift_Pad2: octagon planform + thickness + pitch about its shaft, fitted to marked corners of two fins."""
import sys,os,pickle,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from m2_cam import *
def corners(p,th,al,z0):
    """8 planform corners (inner+,a+,b+,outer+,outer-,b-,a-,inner-) ; top and bottom. p=(rin,ra,rb,rout,win,wm,wout,t) full widths"""
    rin,ra,rb,ro,wi,wm,wo,t=p; T=np.radians(th); u=np.array([np.sin(T),-np.cos(T),0]); v=np.array([np.cos(T),np.sin(T),0]); k=np.array([0,0,1.])
    if v[1]>0: v=-v   # v side faces the camera
    v2=np.cos(al)*v+np.sin(al)*k; k2=np.cos(al)*k-np.sin(al)*v
    L=[(rin,wi/2),(ra,wm/2),(rb,wm/2),(ro,wo/2),(ro,-wo/2),(rb,-wm/2),(ra,-wm/2),(rin,-wi/2)]
    b=np.array([r*u+w*v2 for r,w in L])+z0*k
    return b+k2*t/2,b-k2*t/2
if __name__=='__main__':
    p,k1,z=pickle.load(open(sys.argv[1],'rb')); c=Cam(*p,12125,6820,k1)
    for th,al in ((-38,0),(-38,.2),(-38,-.2),(52.5,0)):
        a,b=corners((5.2,6.8,8,9.4,1.5,3,1.5,.5),th,al,9.66)
        print(th,al);print(np.round(c.proj(a)).astype(int).tolist());print(np.round(c.proj(b)).astype(int).tolist())
    # joint fit. args: lift.pkl transpp.pkl
    from scipy.optimize import least_squares
    L=c; zL=z[1]+1.834-.009
    p,k1,w,h,x=pickle.load(open(sys.argv[2],'rb')); T=Cam(*p,w,h,k1); zT=x[5]-3.642
    # corner index: 0 inner+,1 a+,2 b+,3 outer+,4 outer-,5 b-,6 a-,7 inner-
    # (+ = tangential side toward the camera)
    # Transport: the outer tip is hidden by the door frame, so only outer+, b+, a+, a-, inner+ are usable
    obsT=dict(top=[(3,4157,3356.8),(2,4546,3355),(1,5036,3219),(6,4256,3010),(0,4990.6,3073.5)],bot=[(3,4166,3520),(2,4549,3518),(1,5048,3371.6)])
    A={'hyp1':dict(top=[(4,5588,2816),(3,5968,2725.6),(2,6254,2731),(1,6613,2836)],bot=[(4,5562,2922),(3,5943,2830),(2,6230,2836),(1,6596,2940)]),
       'hyp2':dict(top=[(3,5588,2816),(2,5968,2725.6),(1,6254,2731),(0,6613,2836)],bot=[(3,5562,2922),(2,5943,2830),(1,6230,2836),(0,6596,2940)])}
    B={'hyp1':dict(top=[(1,8054,2852),(2,8522,2756),(3,8814,2755),(4,9078,2848)],bot=[(1,8055,2972),(2,8525,2872),(4,9086,2972)]),
       'hyp2':dict(top=[(0,8054,2852),(1,8522,2756),(2,8814,2755),(3,9078,2848)],bot=[(0,8055,2972),(1,8525,2872),(3,9086,2972)])}
    def R1(cam,obs,p,th,al,z0):
        a,b=corners(p,th,al,z0); a,b=cam.proj(a),cam.proj(b)
        return np.concatenate([[(a[i][0]-X),(a[i][1]-Y)] for i,X,Y in obs['top']]+[[(b[i][0]-X),(b[i][1]-Y)] for i,X,Y in obs['bot']])
    def run(sets,free_th=True):
        def f(q):
            p=q[:8]; r=[]
            for i,(cam,obs,th,z0) in enumerate(sets): r+=list(R1(cam,obs,p,th+q[8+3*i],q[9+3*i],z0+q[10+3*i])/4); r+=[q[8+3*i]/2,q[10+3*i]/.1]
            r+=[(q[0]-5)/.5,(q[4]-1.5)/1]
            return np.array(r)
        best=None
        for a0 in (0,.25,-.25):
            s=least_squares(f,[5,6,7.7,8.7,1.4,3.6,1.5,.7]+[0,a0,0]*len(sets),loss='soft_l1')
            if best is None or s.cost<best.cost: best=s
        s=best; q=s.x; C=np.linalg.pinv(s.jac.T@s.jac)
        print('cost %.1f'%s.cost,'rin ra rb rout | win wm wout t:',np.round(q[:8],2),'sd',np.round(np.sqrt(np.diag(C))[:8],2)); print('   dth,al(deg),dz',[(round(q[8+3*i],2),round(np.degrees(q[9+3*i]),1),round(q[10+3*i],3)) for i in range(len(sets))]); 
        for i,(cam,obs,th,z0) in enumerate(sets): print('   res px',np.round(R1(cam,obs,q[:8],th+q[8+3*i],q[9+3*i],z0+q[10+3*i])).astype(int).tolist())
        return q
    print('Transport only');run([(T,obsT,-39,zT)])
    for h1 in ['hyp1']:
        print('fin1',h1);run([(L,A[h1],-38,zL)])
    for h2 in ['hyp1']:
        print('fin2',h2);run([(L,B[h2],52.5,zL)])
    print('L1+L2');run([(L,A['hyp1'],-38,zL),(L,B['hyp1'],52.5,zL)])
    print('ALL');run([(T,obsT,-39,zT),(L,A['hyp1'],-38,zL),(L,B['hyp1'],52.5,zL)])
