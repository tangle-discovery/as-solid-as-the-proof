"""Hex tile pitch on S39 from the static-fire photo: autocorrelation of small patches near the hull centre line, scale = local hull width."""
import cv2,sys,numpy as np
g=cv2.imread(sys.argv[1],0).astype(np.float32); g=g-cv2.GaussianBlur(g,(0,0),6)
for yc in range(500,1300,80):
    for xc in (1800,1830,1860):
        n=64; a=g[yc-n:yc+n,xc-n:xc+n]; w=np.outer(np.hanning(2*n),np.hanning(2*n)); F=np.abs(np.fft.fft2(a*w,(1024,1024)))**2; ac=np.fft.ifft2(F).real; ac/=ac[0,0]
        c=np.fft.fftshift(ac)[512-30:512+31,512-30:512+31]
        pk=[]
        for i in range(1,60):
            for j in range(1,60):
                v=c[i,j]
                if v>=c[i-1:i+2,j-1:j+2].max() and 5<np.hypot(i-30,j-30)<14 and v>.05 and (i<30 or (i==30 and j>30)):
                    dx=(c[i,j+1]-c[i,j-1])/2/(2*v-c[i,j+1]-c[i,j-1]); dy=(c[i+1,j]-c[i-1,j])/2/(2*v-c[i+1,j]-c[i-1,j]); pk.append((round(j-30+float(dx),2),round(i-30+float(dy),2),round(float(v),2)))
        print(yc,xc,sorted(pk,key=lambda t:-t[2])[:4])
