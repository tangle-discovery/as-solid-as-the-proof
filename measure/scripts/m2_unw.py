"""Unwrap a photo onto the 9 m cylinder with a (theta,z) grid. used as module: draw(img,cam,z0,z1,th0,th1,ppm,out)"""
import cv2,numpy as np
from m2_cam import unwrap
def draw(img,c,z0,z1,th0,th1,ppm,out,dz=1.,dth=10.,gamma=1,**k):
    u=unwrap(img,c,z0,z1,th0,th1,ppm,**k)
    if gamma!=1: u=(255*(u/255.)**(1/gamma)).astype(np.uint8)
    H,W=u.shape[:2]
    for z in np.arange(np.ceil(z0/dz)*dz,z1,dz):
        y=int((z1-z)*ppm); cv2.line(u,(0,y),(W,y),(60,60,255),1); cv2.putText(u,'%.4g'%z,(1,y-2),0,.4,(0,255,255),1)
    for t in np.arange(np.ceil(th0/dth)*dth,th1,dth):
        x=int((t-th0)/(th1-th0)*W); cv2.line(u,(x,0),(x,H),(60,60,255),1); cv2.putText(u,'%.4g'%t,(x+1,11),0,.4,(0,255,255),1)
    cv2.imwrite(out,u); return u.shape
