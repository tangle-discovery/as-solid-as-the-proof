"""m1: sub-pixel edge finding on the SpaceX V3 turntable renders (V3_*_MOBILE.mp4, 700x1000).
usage: m1_edges.py <dir with SHIP_0001.png / BOOSTER_0001.png ...>"""
import sys, numpy as np, cv2
def load(d,v,i):
    return cv2.GaussianBlur(cv2.imread(f'{d}/{v}_{i:04d}.png',0),(3,3),0).astype(float)
def edge1d(p, lo, hi, sign=0):
    """sub-pixel position of the strongest gradient in p[lo:hi]; sign +1 rising, -1 falling"""
    g=np.gradient(p); s=np.abs(g) if sign==0 else sign*g
    k=lo+int(np.argmax(s[lo:hi]))
    if 0<k<len(p)-1:
        a,b,c=s[k-1],s[k],s[k+1]; d=a-2*b+c
        if d!=0: k=k+0.5*(a-c)/d
    return k
if __name__=='__main__':
    d=sys.argv[1]
    for v,ys,xc in (('SHIP',range(300,880,40),353),('BOOSTER',range(180,820,40),349)):
        im=np.stack([load(d,v,i) for i in range(1,6)]).mean(0)
        for y in ys:
            r=im[y-1:y+2].mean(0)
            # outermost strong gradient each side
            g=np.abs(np.gradient(r)); idx=np.where(g>6)[0]
            print(v,y,'outer',idx.min() if len(idx) else None,idx.max() if len(idx) else None)
