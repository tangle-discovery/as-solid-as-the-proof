"""m1: nosecone profile from the ship turntable, on the side where the outline is plain tile.
usage: m1_nose.py <framedir>"""
import sys,numpy as np,cv2
from scipy.optimize import least_squares
d=sys.argv[1]; k=15.46; y0=892.9; xc=351.3
fr=list(range(118,133,3))
im=np.mean([cv2.imread(f'{d}/SHIP_{i:04d}.png',0).astype(float) for i in fr],0)
P=[]
for y in range(87,400):
    p=im[y]; bg=np.median(p[200:260]); a=[x for x in range(262,352) if abs(p[x]-bg)>4]
    bg2=np.median(p[440:500]); b=[x for x in range(352,440) if abs(p[x]-bg2)>4]
    if a and b: P.append((y,min(a)-.0,max(b)+.0))
P=np.array(P,float); Z=(y0-P[:,0])/k; hw=(P[:,2]-P[:,1]+.0)/2/k
for z in np.arange(52,36,-1.0):
    j=np.argmin(abs(Z-z)); print(round(z,1),'left',round((xc-P[j,1])/k,2),'right',round((P[j,2]-xc)/k,2),'half',round(hw[j],3))
R=np.median(hw[Z<37]); print('barrel half width',R)
# tangent ogive with spherical-ish blunt tip: r = sqrt(rho^2-(z-zt)^2)+R-rho for z>zt, use only r>1 m
s=(hw>1.0)
def f(q):
    zt,rho=q; dz=np.maximum(Z[s]-zt,0); return np.sqrt(np.maximum(rho**2-dz**2,1e-6))+R-rho-hw[s]
r=least_squares(f,(38,25),loss='soft_l1',f_scale=.03); print('ogive tangent Z',r.x,'rms',np.std(f(r.x)),'sharp apex Z',r.x[0]+np.sqrt(r.x[1]**2-(r.x[1]-R)**2))
for dr in (.01,.02,.05,.1): 
    k_=[z for z,h in zip(Z,hw) if h>R-dr]; print('width within',dr,'m of barrel up to Z',round(max(k_),2))
