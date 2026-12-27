"""Refine a cylinder camera: unwrap with the current fit, snap seam points to the local ridge (bright or dark weld line), refit; repeat."""
import sys,os,numpy as np,cv2,pickle
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from m2_cam import *
def refine(img,W,H,edges,seams,c,z,hor=None,it=3,ppm=120,half=(.2,.1,.06),ths=np.arange(-72,73,4),sig=3,k1=False):
    g=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)
    g=cv2.createCLAHE(3,(24,24)).apply(g)
    for k in range(it):
        new=[]
        for zi in z:
            u=unwrap(g,c,zi-half[k]-.15,zi+half[k]+.15,-76,76,ppm).astype(np.float32); hh,ww=u.shape
            base=cv2.blur(u,(1,31)); r=cv2.blur(np.abs(cv2.blur(u,(1,3))-base),(int(.35*ppm)|1,1))
            sd=cv2.blur(np.abs(u-base),(int(.35*ppm)|1,31))
            pts=[]
            for t in ths:
                x=int((t+76)/152*ww); col=r[:,x]; m=int(.15*ppm); seg=col[m:hh-m]
                j=seg.argmax()
                if 0<j<len(seg)-1 and seg[j]>2.2*np.median(seg)+1.5:
                    y=m+j; pts.append(c.cyl([t],zi+half[k]+.15-y/ppm)[0])
            pts=[p for p in pts if 0<p[0]<W and 0<p[1]<H]
            new.append(pts if len(pts)>=4 else None)
        S2=[n if n is not None else list(map(tuple,o)) for n,o in zip(new,seams)]
        c,z,r,sd,s=fit(W,H,edges,S2,hor,(c.p[0],*c.p[1:4],c.p[4]),sig=sig,sighor=15,k1=k1)
        # robust: drop > 4 sig and refit
        for _ in range(2):
            S3=[]
            for zi,p in zip(z,S2):
                p=np.array(p); th=c.oncyl(p)[:,0]; d=np.abs(c.cyl(th,zi)[:,1]-p[:,1]); q=p[d<max(3*np.median(d),5)]; S3.append(q)
            S2=S3; c,z,r,sd,s=fit(W,H,edges,S2,hor,(c.p[0],*c.p[1:4],c.p[4]),sig=sig,sighor=15,k1=k1)
        print(k,[len(p) for p in S2],'f %.0f pitch %.2f roll %.2f yaw %.2f D %.2f k1 %.3f'%(c.p[0],*np.degrees(c.p[1:4]),c.p[4],c.k1),'medres',np.round(np.median(np.abs(r))*sig,2),'rms',np.round(np.sqrt(np.mean(r**2))*sig,2))
        print('  z',np.round(z,3),'dz',np.round(-np.diff(z),3),'mean',round((z[0]-z[-1])/(len(z)-1),4),'edges res',np.round(r[:sum(len(e[1]) for e in edges)]*sig,1))
    return c,z
if __name__=='__main__':
    n=sys.argv[1]
    if n=='lift':
        import m2_lift as L; f='B19_Lift_Pad2_2603083611_083bb17256.jpg'; hor=np.array(L.hor,float); c,z,*_=L.cam()
    else:
        import m2_trans as L; f='B19_Transport_2603083576_1cc29f2c4f.jpg'; hor=None; c,z,*_=L.cam()
    img=cv2.imread(os.path.join(os.environ.get('PHOTO_DIR','photos'),''+f))
    for k in (False,True):
        c2,z2=refine(img,L.W,L.H,L.edges,L.seams,c,z,hor,k1=k)
        if len(sys.argv)>2: pickle.dump((c2.p,c2.k1,z2),open(sys.argv[2]+'/%s%d.pkl'%(n,k),'wb'))
