"""m1: fit a pinhole camera to a photo of an upright cylinder of known radius (4.5 m) from the outlines and
the ring seams. Heights of the seams come out in metres. No official length is used."""
import numpy as np
from scipy.optimize import least_squares
RAD=4.5
def rot(p,y,r):
    # yaw about vertical, pitch, roll; camera looks along +Y, x right, z up
    cy,sy,cp,sp,cr,sr=np.cos(y),np.sin(y),np.cos(p),np.sin(p),np.cos(r),np.sin(r)
    Rz=np.array([[cy,-sy,0],[sy,cy,0],[0,0,1]]);Rx=np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]]);Ry=np.array([[cr,0,sr],[0,1,0],[-sr,0,cr]])
    return Rz@Rx@Ry
class Cam:
    def __init__(s,q,W,H,cx=None,cy=None):
        s.f,s.D,s.p,s.y,s.r=q[:5]; s.W,s.H=W,H; s.R=rot(s.p,s.y,s.r); s.C=np.array([0,-s.D,0.]) # camera at Z=0
    def proj(s,P):
        c=(np.atleast_2d(P)-s.C)@s.R; return np.c_[s.W/2+s.f*c[:,0]/c[:,1], s.H/2-s.f*c[:,2]/c[:,1]]
    def ray(s,x,y):
        d=s.R@np.array([(x-s.W/2)/s.f,1,-(y-s.H/2)/s.f]); return d/np.linalg.norm(d)
    def on_cyl(s,x,y,R=RAD):
        """point where the ray meets the near side of the cylinder"""
        d=s.ray(x,y);a=d[0]**2+d[1]**2;b=-2*s.D*d[1]/2;c=s.D**2-R*R;q=b*b-a*c
        if q<0: return np.array([np.nan]*3)
        return s.C+d*((-b-np.sqrt(q))/a)
    def tangent(s,Z,side,R=RAD):
        a=np.arccos(R/s.D); return np.array([side*R*np.sin(a),-R*np.cos(a),Z])
    def on_plane(s,x,y,Z): d=s.ray(x,y); return s.C+d*((Z)/d[2])
def fit(seams,left,right,W,H,q0,free_r=(),wt=1.):
    names=list(seams); n=len(names)
    def res(v):
        c=Cam(v[:5],W,H); o=[]
        for i,k in enumerate(names):
            R=v[5+n] if k in free_r else RAD
            for x,y in seams[k]:
                # height error in px: intersect ray at that x with circle at Z
                a=v[5+i]; 
                th=np.linspace(-1.45,1.45,117); P=c.proj(np.c_[R*np.sin(th),-R*np.cos(th),np.full_like(th,a)])
                o.append(np.interp(x,P[:,0],P[:,1])-y)
        for pts,sd in ((left,-1),(right,1)):
            for x,y in pts:
                Zs=np.linspace(-40,40,41); P=c.proj(np.array([c.tangent(z,sd) for z in Zs])); s=np.argsort(P[:,1]); o.append(np.interp(y,P[s,1],P[s,0])-x)
        return np.array(o)
    r=least_squares(res,q0,loss='soft_l1',f_scale=6,x_scale=np.r_[1000,5,.05,.05,.02,np.ones(len(q0)-5)])
    J=r.jac; e=res(r.x); s2=(e**2).sum()/max(1,len(e)-len(r.x)); cov=np.linalg.pinv(J.T@J)*s2
    return r.x,np.sqrt(np.diag(cov)),e,names
