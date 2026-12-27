"""Pinhole camera fitted to a vertical cylinder of radius R=4.5 m (the hull).
World: z up, cylinder axis at x=y=0, z=0 at camera height. Camera on the -y side at distance D.
Unknown: f(px), pitch, roll, yaw offset (rad), D (m), seam heights. Principal point = image centre.
Observations: left/right silhouette points, seam points, optional horizon points."""
import numpy as np
from scipy.optimize import least_squares
R=4.5
class Cam:
    def __init__(s,f,pitch,roll,yaw,D,w,h,k1=0): s.p=(f,pitch,roll,yaw,D); s.w,s.h=w,h; s.k1=k1
    def rot(s):
        f,p,r,y,D=s.p
        # camera axes: right, down, forward
        fw=np.array([np.sin(y)*np.cos(p),np.cos(y)*np.cos(p),np.sin(p)])
        rt=np.array([np.cos(y),-np.sin(y),0.]); dn=np.cross(fw,rt)
        rr=np.cos(r)*rt+np.sin(r)*dn; dd=-np.sin(r)*rt+np.cos(r)*dn
        return np.stack([rr,dd,fw])
    def proj(s,P,point=True):
        P=np.atleast_2d(P).astype(float); f,_,_,_,D=s.p
        q=(P-np.array([0,-D,0]) if point else P)@s.rot().T
        u=q[:,0]/q[:,2]; v=q[:,1]/q[:,2]; c=1+s.k1*(u*u+v*v)
        return np.stack([s.w/2+f*u*c,s.h/2+f*v*c],1)
    def ray(s,px):
        px=np.atleast_2d(px).astype(float); f=s.p[0]
        u=(px[:,0]-s.w/2)/f; v=(px[:,1]-s.h/2)/f; uu,vv=u,v
        for _ in range(8 if s.k1 else 0):
            c=1+s.k1*(uu*uu+vv*vv); uu,vv=u/c,v/c
        d=np.stack([uu,vv,np.ones(len(px))],1)@s.rot()
        return d/np.linalg.norm(d,axis=1)[:,None]
    def oncyl(s,px,r=R,far=False):
        """pixel -> (theta deg from the camera-facing line, z) on cylinder r"""
        d=s.ray(px); D=s.p[4]; a=d[:,0]**2+d[:,1]**2; b=-D*d[:,1]; c=D*D-r*r
        disc=np.sqrt(np.maximum(b*b-a*c,0)); t=(-b+(disc if far else -disc))/a
        X=d[:,0]*t; Y=-D+d[:,1]*t; return np.stack([np.degrees(np.arctan2(X,-Y)),d[:,2]*t],1)
    def cyl(s,th,z,r=R):
        th=np.radians(np.asarray(th,float)); z=np.broadcast_to(z,th.shape)
        return s.proj(np.stack([r*np.sin(th),-r*np.cos(th),z],1))
    def tang(s,side):
        return side*np.degrees(np.arccos(R/s.p[4]))
def fit(w,h,edges,seams,horizon=None,x0=(9000,0.1,0,0,30),sig=3.,sighor=8.,k1=False,fixf=None):
    n=len(seams)
    # horizon: list of px points; dip parameter fixed small
    def unpack(x):
        f=fixf if fixf else np.exp(x[0]); return Cam(f,x[1],x[2],x[3],np.exp(x[4]),w,h,x[5] if k1 else 0),x[6:]
    def res(x):
        c,z=unpack(x); r=[]
        for side,pts in edges:
            pts=np.asarray(pts,float); a=c.tang(side)
            zz=np.array([-200/9*0-60,60]); 
            # silhouette line through two generator points in front of camera
            q=c.oncyl(pts)[:,1]
            m=np.median(q[np.isfinite(q)]); P=c.cyl([a,a],np.array([m-3,m+3])); d=P[1]-P[0]; d/=np.hypot(*d)
            r+=list(((pts-P[0])@np.array([-d[1],d[0]]))/sig)
        for zi,pts in zip(z,seams):
            pts=np.asarray(pts,float)
            th=c.oncyl(pts)[:,0]; r+=list((c.cyl(th,zi)[:,1]-pts[:,1])/sig)
        if horizon is not None:
            d=c.ray(horizon); r+=list((d[:,2]+0.005)*c.p[0]/sighor)
        if k1: r.append(x[5]/0.05)
        return np.array(r)
    x=np.array([np.log(x0[0]),*x0[1:4],np.log(x0[4]),0]+[0]*n,float)
    c,_=unpack(x)
    for i,p in enumerate(seams): x[6+i]=np.median(c.oncyl(np.asarray(p,float))[:,1])
    s=least_squares(res,x,loss='soft_l1',x_scale='jac',max_nfev=2000); c,z=unpack(s.x)
    J=s.jac; C=np.linalg.pinv(J.T@J); 
    return c,z,res(s.x),np.sqrt(np.diag(C)),s
def unwrap(img,c,z0,z1,th0,th1,ppm=100,r=R,far=False):
    import cv2
    W=int(np.radians(th1-th0)*r*ppm); H=int((z1-z0)*ppm)
    T,Z=np.meshgrid(np.linspace(th0,th1,W),np.linspace(z1,z0,H))
    P=c.cyl(T.ravel(),Z.ravel(),r).astype(np.float32)
    return cv2.remap(img,P[:,0].reshape(H,W),P[:,1].reshape(H,W),cv2.INTER_AREA if 0 else cv2.INTER_LINEAR)
