"""m1: list edges (metres above base, degrees) along chosen columns/rows of the developed renders.
usage: m1_features.py <SHIP.npy> <BOOSTER.npy>"""
import sys,numpy as np
from scipy.ndimage import gaussian_filter1d as G
S=np.load(sys.argv[1]);B=np.load(sys.argv[2])
def pk(p,th,f):
    g=np.gradient(G(p,1.2)); o=[]
    for k in range(3,len(g)-3):
        if abs(g[k])>th and abs(g[k])>=abs(g[k-1]) and abs(g[k])>abs(g[k+1]):
            a,b,c=abs(g[k-1]),abs(g[k]),abs(g[k+1]); o.append((round(float(f(k+.5*(a-c)/(a-2*b+c))),2),round(float(g[k]),1)))
    return o
def col(U,zm,a,w=.75,th=4,lo=-2,hi=99): return [e for e in pk(U[:,int((a-w)*4):int((a+w)*4)+1].mean(1),th,lambda k:zm-k/20) if lo<e[0]<hi]
def row(U,zm,z,h=.2,th=4): j=int((zm-z)*20);q=int(h*20); return pk(U[j-q:j+q+1].mean(0),th,lambda k:k/4)
s=lambda a,**k:col(S,53.,a,**k); b=lambda a,**k:col(B,73.,a,**k)
print('SHIP (Z above skirt bottom)')
print('skirt',s(40,hi=1)); print('tile hem',s(25,lo=40)); 
for a in (17,340): print('raceway',a,s(a,hi=38,th=3))
for a in (30,350): print('door',a,s(a,th=.5,lo=34,hi=37))
print('door row',[e for z in (35.9,) for e in row(S,53.,z,.15,.8) if e[0]<62 or e[0]>290])
for z in (15,22,30): print('tile boundary z',z,row(S,53.,z,.3,5))
print('aft flap hinge',s(82,hi=16),'flap body 88.5',s(88.5,hi=16,th=3),' 270',s(269,hi=16,th=3))
print('row 6',row(S,53.,6,.2,5)); print('fwd flap 67.5',s(67.5,lo=40,th=3),'287',s(287,lo=40,th=3)); print('row 46',row(S,53.,46,.2,5))
print('BOOSTER (Z above nozzle exit plane)')
for a in (21,28,114,121,232,239,328,335): print('chine',a,b(a,hi=45))
for z in (15,25,33): print('row',z,row(B,73.,z,.3,4))
for a in (60,150,215,300): print('hull',a,b(a,w=2,lo=64),b(a,w=2,hi=8,th=3))
for a in (178,343,347,358): print('raceway',a,b(a,th=5))
