"""m1: develops the lift photo hull to a flat picture. usage: m1_develop_lift.py <photo>, in the folder holding lift_cam.npy"""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from m1_cylcam import *
from PIL import Image;Image.MAX_IMAGE_PIXELS=None
import cv2,glob
im=np.array(Image.open(sys.argv[1]).convert('L')).astype(np.float32)
v=np.load('lift_cam.npy');c=Cam(v[:5],12125,6820)
# developed photo: 200 px/m, theta -70..60 deg
th=np.radians(np.arange(-75,62,.1));Z=np.arange(17,-5.6,-.005)
T,ZZ=np.meshgrid(th,Z);P=c.proj(np.c_[4.5*np.sin(T).ravel(),-4.5*np.cos(T).ravel(),ZZ.ravel()]).astype(np.float32)
u=cv2.remap(im,P[:,0].reshape(T.shape),P[:,1].reshape(T.shape),cv2.INTER_LINEAR);np.save('lift_dev.npy',u);cv2.imwrite('lift_dev.png',u[::3,::1])
