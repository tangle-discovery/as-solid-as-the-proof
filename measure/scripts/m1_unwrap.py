"""m1: develop the hull surface of a SpaceX turntable render into (angle, height in metres).
Camera: level, at image row 500, focal F px, distance D=F/k. k = px per metre at the hull axis (hull = 9.0 m).
usage: m1_unwrap.py <framedir> SHIP|BOOSTER <out.npy> [facing deg]   4 px/deg, 20 px/m, row 0 = Zmax"""
import sys, numpy as np, cv2
F=2730.; YH=500.
# frames/turn, axis x, px/m, reference row at axis (Z=0), Zmax
CFG={'SHIP':(500,351.3,15.46,892.9,53.),'BOOSTER':(400,351.65,11.38,899.9,73.)}
def unwrap(d,v,facing=0.0,half=2.0,r=4.5):
    n,xc,k,y0,zm=CFG[v]; D=F/k; H=int(zm*20)+20; W=1440
    Z=zm-np.arange(H)/20; zc=(y0-YH)/k
    acc=np.zeros((H,W));cnt=np.zeros(W); off=np.arange(-half,half+.01,.25); a=np.radians(facing+off)
    m=F/(D-r*np.cos(a))
    mx=np.repeat((xc+m*r*np.sin(a))[None],H,0).astype(np.float32); my=(YH-(Z[:,None]-zc)*m[None]).astype(np.float32)
    for i in range(1,n+1):
        s=cv2.remap(cv2.imread(f'{d}/{v}_{i:04d}.png',0).astype(np.float32),mx,my,cv2.INTER_CUBIC)
        c=np.round(((facing+off-360*(i-1)/n)%360)*4).astype(int)%W; w=1-np.abs(off)/(half+.25)
        for j,cc in enumerate(c): acc[:,cc]+=w[j]*s[:,j]; cnt[cc]+=w[j]
    return acc/np.maximum(cnt,1e-6)
if __name__=='__main__':
    u=unwrap(sys.argv[1],sys.argv[2],*(float(x) for x in sys.argv[4:5])); np.save(sys.argv[3],u)
    cv2.imwrite(sys.argv[3].replace('.npy','.png'),(255*(np.clip(u,0,255)/255)**.7).astype('uint8'))
