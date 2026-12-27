"""m1: heights on the full stack read with the wet dress camera. usage: m1_wet_checks.py wet.npy"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from m1_cylcam import *
v=np.load(sys.argv[1]);c=Cam(v[:5],5272,3948);J=v[6];base=np.mean([c.on_cyl(x,y,4.5)[2] for x,y in [(2508,3897.8),(2611,3907.8),(2716.7,3904)]])
print('last ship ring (seam to skirt bottom) %.2f'%(v[5]-J))
def z(x,y): return c.on_cyl(x,y)[2]-J
print('ship raceway top %.2f foot %.2f, second top %.2f'%(z(2681,903),z(2672,1671),z(2744,929)))
print('door top %.2f bottom %.2f'%(z(2660,866),z(2660,886)))
def zy(x,y,Y): d=c.ray(x,y); return (c.C+d*((Y-c.C[1])/d[1]))[2]
for Y in (-2,0,2): print('left chine top above mount ring, chine at Y',Y,round(zy(2475,3106,Y)-base,2),' shoulder',round(zy(2437,3182,Y)-base,2))
az=lambda x,y:np.degrees(np.arctan2(*(c.on_cyl(x,y)[:2]*[1,-1])))
r1,r2=az(2681,960),az(2744,960); lee=(r1+r2)/2; print('raceways at %.1f %.1f deg, apart %.1f'%(r1,r2,r2-r1)); 
for y in (860,900,940): e=az(2568-(y-860)/40,y); print('tile edge from leeward line %.1f -> tiled angle %.1f'%(lee-e,360-2*(lee-e)))
e=az(2608,877); print('door half width %.1f deg'%(lee-e))
