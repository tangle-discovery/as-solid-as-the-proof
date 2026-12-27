"""m1: hex tile pitch by autocorrelation. (a) S39 static fire photo, facing strip, (b) developed ship render.
usage: m1_tiles.py <S39 photo> <v_SHIP.npy>"""
import sys,numpy as np,cv2
im=cv2.imread(sys.argv[1],0).astype(float)
def ac(p):
    p=p-cv2.GaussianBlur(p,(0,0),8); p=(p-p.mean())/(p.std()+1e-6); w=np.outer(np.hanning(p.shape[0]),np.hanning(p.shape[1])); F=np.fft.fft2(p*w,(512,512)); return np.fft.fftshift(np.fft.ifft2(np.abs(F)**2).real)
def peaks(A,rmin,rmax,n=6):
    c=256;o=[];B=A.copy(); yy,xx=np.mgrid[-256:256,-256:256]; r=np.hypot(xx,yy); B[(r<rmin)|(r>rmax)]=-1e9
    for _ in range(n):
        j=np.unravel_index(np.argmax(B),B.shape); q=A[j[0]-1:j[0]+2,j[1]-1:j[1]+2]
        dy=.5*(q[0,1]-q[2,1])/(q[0,1]-2*q[1,1]+q[2,1]); dx=.5*(q[1,0]-q[1,2])/(q[1,0]-2*q[1,1]+q[1,2])
        o.append((round(j[1]-c+dx,2),round(j[0]-c+dy,2),round(A[j]/A.max(),2))); B[max(0,j[0]-3):j[0]+4,max(0,j[1]-3):j[1]+4]=-1e9
    return o
for y in (420,640,760,980,1040,1180,1280):
    for x in (1810,1850):
        print('photo',y,x,peaks(ac(im[y-40:y+40,x-40:x+40]),6.5,13))
u=np.load(sys.argv[2]); 
for z in (20,26,32): j=int((53-z)*20); print('render z',z,'(x in 0.25 deg, y in 5 cm)',peaks(ac(u[j-60:j+60,600:840]),3,14))
