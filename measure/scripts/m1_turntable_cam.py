"""m1: scale and camera elevation of the turntable renders. Hull edges by coverage: on each side the
edge pixel's share of (hull - backdrop). Elevation from sagitta of the ship skirt and the booster rim.
usage: m1_turntable_cam.py <framedir>"""
import sys, numpy as np, cv2
d=sys.argv[1]; raw=lambda v,i:cv2.imread(f'{d}/{v}_{i:04d}.png',0).astype(float)
def edges(v,ys,l,r,n):
    L=[];R=[]
    for i in range(1,n,5):
        im=raw(v,i)
        for y in ys:
            p=im[y-3:y+4].mean(0)
            bl=np.median(p[l-14:l-6]); br=np.median(p[r+8:r+16])
            # right side: bright hull, coverage of the last pixel
            k=[j for j in range(r-6,r+7) if abs(p[j]-br)>4]
            if k:
                j=max(k); h=p[j-2]; f=np.clip((p[j]-br)/(h-br),0,1) if abs(h-br)>40 else np.nan; R.append(j-.5+f)
            k=[j for j in range(l-6,l+7) if abs(p[j]-bl)>2]
            if k: L.append(min(k)+0.0)   # first pixel that departs from backdrop, +-0.5
    return np.array(L),np.array(R)
for v,ys,l,r,n in (('SHIP',(420,480,540,600),282,421,500),('BOOSTER',(200,260,320,400),300,403,400),('FS',(500,560,620),320,382,400)):
    L,R=edges(v,ys,l,r,n); lo=np.median(L);hi=np.nanmedian(R)
    print(v,'left',np.percentile(L,[10,50,90]),'right',np.nanpercentile(R,[10,50,90]).round(2),'width',round(hi-lo,2),'px/m',round((hi-lo)/9,3))
def sag(im,xs,lo,hi,sgn,xc,R,s):
    P=[]
    for x in xs:
        p=im[lo:hi,x-1:x+2].mean(1); g=np.gradient(p)*sgn; j=int(np.argmax(g)); 
        a,b,c=(g[j-1],g[j],g[j+1]) if 0<j<len(g)-1 else (0,1,0); P.append((x,lo+j+.5*(a-c)/(a-2*b+c)))
    P=np.array(P);A=np.c_[np.ones(len(P)),s*np.sqrt(1-((P[:,0]-xc)/R)**2),P[:,0]-xc]
    k=np.ones(len(P),bool)
    for _ in range(3):
        c,*_=np.linalg.lstsq(A[k],P[k,1],rcond=None); e=P[:,1]-A@c; k=np.abs(e)<max(.4,2*np.median(np.abs(e)))
    return c,e[k].std(),np.degrees(np.arcsin(c[1]/R))
Sh=np.stack([raw('SHIP',i) for i in (1,5,10,15,480,485,490,495)]).mean(0)
B=np.median(np.stack([raw('BOOSTER',i) for i in range(1,401,8)]),0)
print('skirt',sag(Sh,range(286,417,2),885,908,-1,351.3,69.6,1))
print('rim back',sag(B,range(306,400,2),78,92,1,351.65,52,-1))
