"""m1: sub-cm seam heights from the developed B19 lift photo. usage: m1_seams.py lift_dev.npy"""
import sys,numpy as np
from scipy.ndimage import gaussian_filter1d as G
u=np.load(sys.argv[1]).astype(float)   # 200 rows/m from Z=17, 0.1 deg/col from -75
z0=[11.739,9.894,8.085,6.242,4.415,2.596,.77,-1.094,-2.916,-4.73]
H=[]
for z in z0:
    k=int((17-z)*200); c=[]
    for a in range(150,1000,50):           # blocks of 5 deg
        p=np.median(u[k-24:k+25,a:a+50],1); q=np.abs(G(p,1.5)-G(p,6)); j=int(np.argmax(q[4:-4]))+4
        if q[j]>2.5*np.median(q): c.append(j-24)
    c=np.array(c); m=np.median(c); s=1.48*np.median(np.abs(c-m)); H.append(17-(k+m)/200); print(z,'->',round(H[-1],3),'spread',round(s/200,3),'n',len(c))
d=-np.diff(H); print('pitch',d.round(3),'mean',d.mean().round(4),'sd',d.std(ddof=1).round(4),'overall',((H[0]-H[-1])/9).__round__(4))
