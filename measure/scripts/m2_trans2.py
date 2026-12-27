"""Transport camera with free principal point (picture may be cropped); seam spacing FIXED at the ring height measured in B19_Lift_Pad2 (1.834 m), so nothing about ring height comes from here."""
import sys,os,pickle,cv2,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from m2_cam import *; import m2_trans as T
Z=np.array([0,-1.808]+[-1.808-1.834*i for i in range(1,8)])
def fit2(edges,seams,x0,sig=3,pp=True,k=False):
    def un(x): return Cam(np.exp(x[0]),*x[1:4],np.exp(x[4]),T.W+2*x[6],T.H+2*x[7],x[8] if k else 0)
    def res(x):
        c=un(x); r=[]
        for side,pts in edges:
            pts=np.asarray(pts,float); a=c.tang(side); q=c.oncyl(pts)[:,1]; m=np.median(q); P=c.cyl([a,a],np.array([m-6,m+6])); d=P[1]-P[0]; d/=np.hypot(*d)
            r+=list(((pts-P[0])@np.array([-d[1],d[0]]))/sig)
        for zi,p in zip(Z,seams):
            p=np.asarray(p,float); th=c.oncyl(p)[:,0]; r+=list((c.cyl(th,zi+x[5])[:,1]-p[:,1])/sig)
        r+=[x[6]/(2000 if pp else 1e-3),x[7]/(2000 if pp else 1e-3),x[8]/.1]
        return np.array(r)
    s=least_squares(res,x0,loss='soft_l1',x_scale=[.1,.1,.1,.1,.1,1,500,500,.1],max_nfev=3000); return un(s.x),s.x,res(s.x)*sig
if __name__=='__main__':
    g=cv2.imread(os.path.join(os.environ.get('PHOTO_DIR','photos'),'B19_Transport_2603083576_1cc29f2c4f.jpg'),0); g=cv2.createCLAHE(3,(24,24)).apply(g)
    x0=np.array([np.log(10150),-.23,0,0,np.log(35.2),-3.6,0,0,0]); seams=T.seams
    for it in range(4):
        for pp,k in ((False,False),(True,False),(True,True)):
            c,x,r=fit2(T.edges,seams,x0,pp=pp,k=k); print(it,pp,k,'f %.0f pitch %.2f roll %.2f yaw %.2f D %.2f z0 %.3f'%(c.p[0],*np.degrees(c.p[1:4]),c.p[4],x[5]),'pp',np.round(x[6:8]),'k1 %.3f'%c.k1,'rms %.2f med %.2f'%(np.sqrt(np.mean(r**2)),np.median(abs(r))),'edges',np.round(r[:9],1))
            if (pp,k)==(True,False): keep=(c,x); pickle.dump((c.p,c.k1,c.w,c.h,x),open(sys.argv[1]+'/transpp.pkl','wb'))
        c,x=keep; x0=x; half=(.15,.08,.06,.05)[it]; new=[]
        for zi,old in zip(Z+x[5],seams):
            ppm=100; u=unwrap(g,c,zi-half-.15,zi+half+.15,-76,76,ppm).astype(np.float32); hh,ww=u.shape
            r=cv2.blur(np.abs(cv2.blur(u,(1,3))-cv2.blur(u,(1,31))),(35,1)); pts=[]
            for t in range(-72,73,4):
                seg=r[int(.15*ppm):hh-int(.15*ppm),int((t+76)/152*ww)]; j=seg.argmax()
                if 0<j<len(seg)-1 and seg[j]>2.2*np.median(seg)+1.5: pts.append(c.cyl([t],zi+half-j/ppm)[0])
            pts=[p for p in pts if 0<p[0]<T.W and 0<p[1]<T.H]; new.append(pts if len(pts)>4 else old)
        seams=new
    from m2_unw import draw
    draw(cv2.imread(os.path.join(os.environ.get('PHOTO_DIR','photos'),'B19_Transport_2603083576_1cc29f2c4f.jpg')),c,x[5]-8,x[5]+3.6,-84,84,110,sys.argv[1]+'/ut.jpg',gamma=1.8)
