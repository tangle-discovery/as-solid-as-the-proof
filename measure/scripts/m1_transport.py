"""m1: B19 transport photo (11316x6365), hand-picked points. Prints seam heights and grid fin geometry."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from m1_cylcam import *
W,H=11316,6365
seams={'lip':[(4617,1892),(4950,1987),(5433,2030),(6067,2033),(6467,2017),(7033,1942)],
's1':[(4567,2430),(4817,2525),(5233,2600),(5733,2633),(6317,2608),(7033,2467)],
's2':[(4567,2950),(5100,3153),(5717,3203),(6233,3197),(7000,3033)],
's3':[(4617,3583),(4850,3667),(5067,3703),(6517,3730),(6617,3700)],
's4':[(4583,4017),(4733,4120),(6408,4287),(6667,4237),(7050,4050)],
's5':[(4817,4683),(5233,4822),(5817,4875),(6233,4847),(6650,4767),(7033,4550)],
's6':[(4700,5117),(5150,5333),(5733,5403),(6400,5350),(7000,5075)],
's7':[(4733,5647),(5150,5853),(5633,5922),(6400,5858),(7000,5517)],
's8':[(4733,6150),(5233,6358),(6550,6320),(6967,6050)]}
rim=[(4817,1000),(5283,1027),(6067,1033),(6733,1008)]
left=[(4533,2350),(4558,3517),(4600,6267)];right=[(7142,2517),(7100,3517),(7000,6100)]
if __name__=='__main__':
    n=len(seams);best=None
    for f0,D0 in ((9000,30),(6000,20),(14000,50)):
        q0=np.r_[f0,D0,-0.2,0,0,np.linspace(-1,-16,n)*D0/30]
        v,s,e,names=fit(seams,left,right,W,H,q0); c=(np.abs(e)).mean()
        if best is None or c<best[0]: best=(c,v,s,e)
    c,v,s,e=best; print('f,D,p,y,r',v[:5].round(4),s[:5].round(4),'mean abs px',round(c,2),'max',np.abs(e).max().round(1))
    z=v[5:]; print(dict(zip(names,z.round(3)))); print('pitch',(-np.diff(z)).round(3),'mean s1-s8',round((z[1]-z[-1])/7,4))
    i=0
    for k in names: m=len(seams[k]); print(k,[(p[0],int(round(r))) for p,r in zip(seams[k],e[i:i+m])]); i+=m
    print(e[i:].round(1)); cam=Cam(v[:5],W,H)
    for R in (4.3,4.4,4.5): print('rim above lip, R',R,[round(cam.on_cyl(x,y,R)[2]-z[0],3) for x,y in rim])
    np.save(sys.argv[1],v)
