"""m1: grid fin planform from corner picks in the two B19 photos, using the fitted cylinder cameras.
Fin azimuth is held to the shaft hole seen on the hull; the planform is shared by the two fins in the lift photo.
usage: m1_fin.py <lift cam.npy> <transport best cam.npy: [centre shift, cam...]>"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from m1_cylcam import *
a=np.load(sys.argv[1]); cl=Cam(a[:5],12125,6820); hl=a[5]
# corner order: tip far corner, tip near corner, wide outer, wide inner (three upright plates with 4, 3 and 4 teeth)
L=np.array([(5586,2818),(5961,2726),(6255,2731),(6616,2839)],float); Rr=np.array([(9080,2849),(8816,2755),(8521,2756),(8054,2854)],float)
def pt(r,w,az,Z): e=np.array([np.sin(az),-np.cos(az)]); t=np.array([np.cos(az),np.sin(az)]); return np.r_[r*e+w*t,Z]
def model(s,Z,az,cam,side): rt,wt,r1,r2,w=s; return cam.proj([pt(r,side*ww,az,Z) for r,ww in((rt,-wt),(rt,wt),(r1,w),(r2,w))])
n='tip r,tip half w,outer r,inner r,half width,Ztop,az1,az2'.split(',')
def report(name,f,q0,lo,hi,h):
    s=least_squares(f,q0,bounds=(lo,hi),loss='soft_l1',f_scale=4); e=f(s.x); cov=np.linalg.pinv(s.jac.T@s.jac)*max(1,(e@e)/max(1,len(e)-len(q0)))
    q=s.x;sd=np.sqrt(np.diag(cov)); print(name,'max resid',np.abs(e).max().round(1)); print({k:(round(float(x),2),round(float(y),2)) for k,x,y in zip(n,q,sd)}); print('  fin top below lip %.2f'%(h-q[5]),'az',np.degrees(q[6:]).round(1)); return q
lo=[7,.4,6,4,1.]; hi=[10,2,9,7,2.6]; s0=[8.5,1.,7.7,5.7,1.8]
sh=[cl.on_cyl(6490,3010),]; print('left shaft centre seen on hull: az',np.degrees(np.arctan2(sh[0][0],-sh[0][1])).round(1),'below lip',(hl-sh[0][2]).round(2))
for da in (90,180,None):
    if da is None: g=lambda q:np.r_[(model(q[:5],q[5],q[6],cl,1)-L).ravel(),(model(q[:5],q[5],q[7],cl,-1)-Rr).ravel()]; q0=s0+[hl-2,-.9,.9]; l,h=lo+[hl-4,-1.6,.3],hi+[hl-1,-.3,1.6]
    else: g=lambda q:np.r_[(model(q[:5],q[5],q[6],cl,1)-L).ravel(),(model(q[:5],q[5],q[6]+np.radians(da),cl,-1)-Rr).ravel()]; q0=s0+[hl-2,-.8]; l,h=lo+[hl-4,-1.6],hi+[hl-1,-.1]
    report('lift, fins %s deg apart'%da,g,q0,l,h,hl)
if len(sys.argv)>2:
    b=np.load(sys.argv[2]); dy=b[0]; ct=Cam(b[1:6],11316,6365); ht=b[6]
    # the door frame hides both tip-side corners on the left, so hold the planform to the lift result and fit height and azimuth
    T=np.array([(4162,3358),(4550,3355),(5046,3218),(4254,3010)],float); T[:,1]+=dy; s=[8.51,1.01,7.71,5.67,1.74]
    g=lambda q:(ct.proj([pt(s[0],s[1],q[1],q[0]),pt(s[2],s[4],q[1],q[0]),pt(s[3],s[4],q[1],q[0]),pt(s[3],-s[4],q[1],q[0])])-T).ravel()
    r=least_squares(g,[ht-3,-.7]); print('transport, lift planform held: top below lip %.2f az %.1f residuals px'%(ht-r.x[0],np.degrees(r.x[1])),g(r.x).round(0))
# depth of the upright plates at corners: drop from top corner to tooth foot, at the fitted 3D corner
def depth(cam,top,foot,r,w,az,Z):
    p=pt(r,w,az,Z); z=np.linspace(0,1.2,241); P=cam.proj(np.array([p-[0,0,d] for d in z])); return z[np.argmin(np.hypot(P[:,0]-P[0,0]-(foot[0]-top[0]),P[:,1]-P[0,1]-(foot[1]-top[1])))]
print('plate depth, lift:',[round(depth(cl,t,f,r,w,-.66,hl-3.43),3) for t,f,r,w in (((5961,2726),(5943,2834),8.51,1.01),((6255,2731),(6232,2839),7.71,1.74),((6616,2839),(6593,2937),5.67,1.74))])
