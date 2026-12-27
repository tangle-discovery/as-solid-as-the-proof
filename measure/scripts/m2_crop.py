"""Crop viewer with pixel grid: m2_crop.py IMG x0 y0 x1 y1 OUT [maxside] [gamma] [grid]"""
import sys
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=None
f,x0,y0,x1,y1,out=sys.argv[1:7]; x0,y0,x1,y1=map(int,(x0,y0,x1,y1))
m=int(sys.argv[7]) if len(sys.argv)>7 else 1500
g=float(sys.argv[8]) if len(sys.argv)>8 else 1
im=Image.open(f).convert('RGB').crop((x0,y0,x1,y1))
s=m/max(im.size); im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
if g!=1: im=im.point(lambda v:int(255*(v/255)**(1/g)))
d=ImageDraw.Draw(im)
st=int(sys.argv[9]) if len(sys.argv)>9 else next(k for k in (5,10,20,50,100,200,500,1000) if k*s>=70)
for x in range((x0//st+1)*st,x1,st):
    X=(x-x0)*s; d.line([(X,0),(X,im.height)],fill=(255,60,60),width=1); d.text((X+2,1),str(x),fill=(255,255,0))
for y in range((y0//st+1)*st,y1,st):
    Y=(y-y0)*s; d.line([(0,Y),(im.width,Y)],fill=(255,60,60),width=1); d.text((1,Y+1),str(y),fill=(255,255,0))
im.save(out)
