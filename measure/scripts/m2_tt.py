"""Turntable videos: hull width (sub-pixel), overall height, chosen frames. usage: m2_tt.py VIDEO"""
import cv2,sys,numpy as np
def frames(path):
    v=cv2.VideoCapture(path); o=[]
    while 1:
        ok,f=v.read()
        if not ok: break
        o.append(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY))
    return np.array(o)
def cross(p,lvl,first=True):
    i=np.where(p>lvl)[0]
    if len(i)==0: return np.nan
    if first:
        j=i[0]; return j-(p[j]-lvl)/(p[j]-p[j-1]) if j>0 else 0
    j=i[-1]; return j+(p[j]-lvl)/(p[j]-p[j+1])
if __name__=='__main__':
    # cache a gray crop round the vehicle: argv = video x0 x1 out.npy
    x0,x1=int(sys.argv[2]),int(sys.argv[3]); v=cv2.VideoCapture(sys.argv[1]); o=[]
    while 1:
        ok,f=v.read()
        if not ok: break
        o.append(cv2.cvtColor(f[:,x0:x1],cv2.COLOR_BGR2GRAY))
    F=np.array(o); np.save(sys.argv[4],F); d=np.abs(F[::1,::4,::4].astype(np.int16)-F[0,::4,::4]).mean((1,2)); print(F.shape,'nearest to frame 0',[(int(i),round(float(d[i]),2)) for i in np.argsort(d)[:4]])
    M=F.max(0).astype(float); H=M.shape[0]
    for y in range(20,H,H//20): p=M[y]; l=p[:5].mean()+35; print(y,'max-envelope %.2f %.2f'%(cross(p,l),cross(p,l,False)))
