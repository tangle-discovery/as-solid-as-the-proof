"""m1: snap the hand-picked seams to the weld lines and refit the cylinder camera.
usage: m1_refine.py lift|transport <photo.jpg> <start.npy> <out.npy>"""
import sys,os,importlib;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from m1_cylcam import *
from PIL import Image;Image.MAX_IMAGE_PIXELS=None
import cv2
mode=sys.argv[1]; M=importlib.import_module('m1_'+mode); W,H=M.W,M.H
im=np.asarray(Image.open(sys.argv[2]).convert('L')).astype(np.float32)
v=np.load(sys.argv[3]); seams={k:p for k,p in M.seams.items() if k!='rim top'}; off=1 if 'rim top' in M.seams else 0
q=np.r_[v[:5],v[5+off:5+off+len(seams)]]
th=np.radians(np.arange(-80,80.1,.25)); names=list(seams)
def snap(q,names,half):
    c=Cam(q[:5],W,H); out={}
    for i,k in enumerate(names):
        P=c.proj(np.c_[RAD*np.sin(th),-RAD*np.cos(th),np.full_like(th,q[5+i])]); xs=[p[0] for p in seams[k]]
        pts=[]
        for j in range(12,len(th)-12,6):
            if not (min(xs)-60<P[j,0]<max(xs)+60): continue
            w=P[j-8:j+9]; o=np.arange(-half,half+1); X=np.repeat(w[:,0][:,None],len(o),1); Y=w[:,1][:,None]+o
            s=cv2.remap(im,X.astype(np.float32),Y.astype(np.float32),cv2.INTER_LINEAR); p=np.median(s,0)
            p=p-cv2.GaussianBlur(p[None].astype(np.float32),(0,0),7)[0]; a=np.abs(p); m=int(np.argmax(a[4:-4]))+4
            noise=np.median(a)+.3
            if a[m]>4*noise: pts.append((P[j,0],P[j,1]+o[m]))
        out[k]=pts
    return out
for it,half in enumerate((30,30,26,26)):
    s=snap(q,names,half)
    # reject outliers from a smooth quadratic in the residual
    keep={}
    c=Cam(q[:5],W,H)
    for i,k in enumerate(names):
        P=c.proj(np.c_[RAD*np.sin(th),-RAD*np.cos(th),np.full_like(th,q[5+i])]); a=np.array(s[k])
        if len(a)<5: keep[k]=seams[k]; print('few points',k,len(a)); continue
        r=a[:,1]-np.interp(a[:,0],P[:,0],P[:,1]); g=np.ones(len(a),bool)
        for _ in range(6):
            pf=np.polyfit((a[g,0]-W/2)/1000,r[g],2); d=np.abs(r-np.polyval(pf,(a[:,0]-W/2)/1000)); g=d<max(2.0,2.5*np.median(d[g]))
        keep[k]=[tuple(x) for x in a[g]]
    q,sd,e,_=fit(keep,M.left*1,M.right*1,W,H,q)
    print(it,'n',[len(keep[k]) for k in names],'f,D',q[:2].round(1),'+-',sd[:2].round(1),'mean|e|',np.abs(e).mean().round(2))
z=q[5:];d=-np.diff(z);print('heights',dict(zip(names,z.round(3))));print('pitch',d.round(3));print('mean pitch s1..end',((z[1]-z[-1])/(len(z)-2)).round(4),'sd',d[1:].std(ddof=1).round(4))
print('outline residuals',e[-len(M.left)-len(M.right):].round(1)); np.save(sys.argv[4],q)
# scan the optical centre height (the published photo may be cropped); each shift refitted
best=[]
for dy in (range(-900,2101,300) if mode=='transport' else range(-600,601,300)):
    kk={k:[(x,y+dy) for x,y in p] for k,p in keep.items()}; l=[(x,y+dy) for x,y in M.left]; r=[(x,y+dy) for x,y in M.right]
    qq=q.copy(); qq[2]+=dy/q[0]; a,sd,ee,_=fit(kk,l,r,W,H,qq); zz=a[5:]; best.append((np.abs(ee).mean(),dy,a))
    print('centre shift',dy,'pitch',((zz[1]-zz[-1])/(len(z)-2)).round(4),'sd',np.diff(zz[1:]).std(ddof=1).round(4),'f',a[0].round(),'D',a[1].round(1),'pitch ang',a[2].round(3),'mean|e|',np.abs(ee).mean().round(2))
b=min(best,key=lambda x:x[0]); np.save(sys.argv[4].replace('.npy','_best.npy'),np.r_[b[1],b[2]])
