"""m1: full stack in the wet dress photo (5272x3948, 24 mm-equivalent drone frame, so f = 3660 px +-3% assumed).
Horizon row fixes pitch and roll, hull width fixes distance. No official length used."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from m1_cylcam import *
W,H=5272,3948
seams={'ship seam':[(2576,1718),(2610,1713.6),(2640,1712.8)],
'joint':[(2570,1770),(2606,1765),(2640,1764),(2680,1767.6),(2710,1771.6)],
'ring under':[(2510,1807),(2550,1784),(2610,1773.6),(2640,1772.4),(2680,1773.6),(2714,1779),(2758,1800)],
'frost line':[(2494,2577),(2625,2572),(2760,2579)]}
left=[(2531,888),(2508,1807),(2491,2563)];right=[(2766.7,888),(2762,1809),(2761,2563)]
base=[(2508,3897.8),(2566.7,3906),(2611,3907.8),(2669,3907),(2716.7,3904)]
hz=[(0,3010),(700,3026),(4475,3084)]   # visible horizon minus 16 px dip (camera about 60 m up)
def run(f0,sf,hzshift=0,wl=1):
    n=len(seams);names=list(seams);th=np.linspace(-1.4,1.4,113)
    def res(v):
        c=Cam(v[:5],W,H);o=[]
        for i,k in enumerate(names):
            P=c.proj(np.c_[RAD*np.sin(th),-RAD*np.cos(th),np.full_like(th,v[5+i])]); o+=[np.interp(x,P[:,0],P[:,1])-y for x,y in seams[k]]
        for pts,sd in((left,-1),(right,1)):
            for x,y in pts:
                Zs=np.linspace(-60,90,76);P=c.proj(np.array([c.tangent(z,sd) for z in Zs]));s=np.argsort(P[:,1]);o.append(np.interp(y,P[s,1],P[s,0])-x)
        a=np.radians(np.linspace(-38,38,50)); P=c.proj(c.C+1e7*np.c_[np.sin(a+v[3]*0),np.cos(a),0*a]); s=np.argsort(P[:,0])
        o+=[(np.interp(x,P[s,0],P[s,1])-y-hzshift)/4 for x,y in hz]; o.append((v[0]-f0)/sf); return np.array(o)
    r=least_squares(res,np.r_[f0,125,.29,0,.0,[40,38,37,12]],x_scale=np.r_[1000,20,.05,.05,.02,np.ones(n)*5]); return r.x,res(r.x),names
def height_axis(c,x,y):
    """height where the ray passes closest to the axis plane facing the camera"""
    d=c.ray(x,y); t=c.D/d[1]; return (c.C+d*t)[2]
if __name__=='__main__':
    out=[]
    for f0,dh in ((3660,0),(3550,0),(3770,0),(3660,15),(3660,-15)):
        v,e,names=run(f0,5,dh);c=Cam(v[:5],W,H); z=dict(zip(names,v[5:])); tip=height_axis(c,2652.5,558.5)
        b=[np.mean([c.on_cyl(x,y,R)[2] for x,y in base]) for R in (4.5,4.8)]
        out.append((tip-z['joint'],z['joint']-b[0]))
        print('f',f0,'hz',dh,'D %.1f pitch %.3f roll %.4f'%(v[1],v[2],v[4]),'max px',np.abs(e[:-4]).max().round(1),'| ship %.2f'%(tip-z['joint']),'ring band %.2f'%(z['joint']-z['ring under']),'joint to mount ring %.2f (%.2f if r 4.8)'%(z['joint']-b[0],z['joint']-b[1]),'joint to frost line %.2f'%(z['joint']-z['frost line']))
        if f0==3660 and dh==0: print(e.round(1)); np.save(sys.argv[1],v)
