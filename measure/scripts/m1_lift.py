"""m1: B19 lift at Pad 2 photo (12125x6820). Hand-picked points on seams, lip, rim and outlines."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from m1_cylcam import *
W,H=12125,6820
seams={'rim top':[(7233,1346),(6620,1417),(6300,1541),(7767,1394),(8087,1554)],
'lip':[(6207,2277),(6300,2223),(6593,2130),(7100,2066),(7567,2066),(8087,2183)],
's1':[(6167,2710),(6620,2537),(7233,2497),(7767,2537),(8087,2610)],
's2':[(6160,3137),(6633,2983),(7233,2953),(7540,2953)],
's3':[(6140,3576),(6500,3444),(6900,3410),(7300,3400)],
's4':[(6140,3996),(6500,3900),(7300,3874),(7960,3914)],
's5':[(6130,4430),(6500,4366),(7300,4346),(7900,4376)],
's6':[(6120,4870),(6700,4836),(7700,4840),(8260,4870)],
's7':[(6120,5320),(7100,5320),(8280,5338)],
's8':[(6110,5788),(6980,5822),(7900,5826)],
's9':[(6106,6244),(6800,6316),(7300,6334),(8320,6300)],
's10':[(6106,6724),(6480,6794)]}
left=[(6136,2650),(6116,5000),(6100,6600)];right=[(8213,2743),(8280,5000),(8336,6600)]
if __name__=='__main__':
    n=len(seams); q0=np.r_[8000,36,0.05,0.1,0,np.linspace(17,-6,n),4.55]
    v,s,e,names=fit(seams,left,right,W,H,q0,('rim top',))
    print('f,D,pitch,yaw,roll',v[:5].round(4),'+-',s[:5].round(4)); print('rim radius',v[-1],s[-1],'rms px',e.std().round(2)); print('largest',np.abs(e).max())
    for k,z,ds in zip(names,v[5:5+n],s[5:]): print(k,round(z,3),'+-',round(ds,3))
    z=v[5:5+n]; print('spacings',np.round(-np.diff(z),3)); np.save(sys.argv[1],v) if len(sys.argv)>1 else None
    i=0
    for k in names:
        m=len(seams[k]); print(k,[(p[0],int(round(r))) for p,r in zip(seams[k],e[i:i+m])]); i+=m
    print('sil',e[i:].round(1))
