"""A second reader's own version of steer.py, written without seeing it: other code, other knots, starting from the reading at 158 s. python steer_check.py
Can one steady-throttle flight with freer steering meet all the ship's readings? Own integrator. Pitch above the horizon is straight lines between knots."""
import math, numpy as np, sys
from scipy.optimize import least_squares
MU=3.986004418e14; RE=6.371e6; W=7.2921e-5*math.cos(math.radians(30)); g0=9.80665
FSL=250e3/327*350*g0; FV=275e3*g0; mSL=250e3/327; mV=275e3/380
KN=np.array([158.5,180,210,250,300,350,400,460,530,600.])
TOUT=194.5; RD=[(158.5,5909),(160.5,5949),(165.5,6043),(167.5,6083),(170.5,6140),(370.5,11073),(390.5,12044)]
def fly(x,log=None):
    # x: gamma0 deg, height0 km, mass per unit throttle at 158.5 (t, i.e. M/thr), tseco, pitch knots deg
    gam,h,M,ts=x[0],x[1],x[2]*1e3,x[3]; pk=x[4:]
    v=5909/3.6; r=RE+h*1e3; s=np.array([r,v*math.sin(math.radians(gam)),v*math.cos(math.radians(gam))+W*r,M]); t=158.5; out={}
    def f(s,t,nv,on):
        r,vr,vt,m=s; F=on*(3*FSL+nv*FV); p=math.radians(np.interp(t,KN,pk)); return np.array([vr,vt*vt/r-MU/r**2+F/m*math.sin(p),-vr*vt/r+F/m*math.cos(p),-on*(3*mSL+nv*mV)])
    T=sorted(set([a for a,_ in RD]+[TOUT,ts,588.5]+list(np.arange(160,588,2.5))))
    out[158.5]=v*3.6; L=[]
    for t1 in T:
        if t1<=t: continue
        on=1 if t<ts-1e-9 else 0; nv=3 if t<TOUT-1e-9 else 2; h_=t1-t
        k1=f(s,t,nv,on);k2=f(s+h_/2*k1,t+h_/2,nv,on);k3=f(s+h_/2*k2,t+h_/2,nv,on);k4=f(s+h_*k3,t1,nv,on); s=s+h_/6*(k1+2*k2+2*k3+k4); t=t1
        u=s[2]-W*s[0]; out[t]=math.hypot(s[1],u)*3.6; L.append((t,out[t]/3.6,(s[0]-RE)/1e3,math.degrees(math.atan2(s[1],u)),s[3]/1e3))
    if log is not None: log+=L
    r,vr,vt,m=s; e=.5*(vr*vr+vt*vt)-MU/r; hh=r*vt; a=-MU/2/e; ec=math.sqrt(max(0,1-hh*hh/MU/a)); return out,(r-RE)/1e3,a*(1+ec)/1e3-RE/1e3,L
def res(x,clock,wt,gp,fixM=None):
    try: o,h,ap,L=fly(x)
    except Exception: return np.full(30,1e3)
    R=[(o[t]-v)/s for (t,v),s in zip(RD,(1e9,8,8,8,8,25,25))]; R+=[(o[588.5]-26495)/5,(h-149)/.7,(ap-190)/25]
    pk=x[4:]; sl=np.diff(pk)/np.diff(KN); R+=list(np.diff(sl)*wt); R+=[(x[0]-gp)/4,(x[1]-63)/4]
    if fixM: R+=[(x[2]-fixM)/1.]
    R+=[0]*(30-len(R)); return np.array(R)
def show(x,name):
    o,h,ap,L=fly(x); g=lambda t:min(L,key=lambda l:abs(l[0]-t)); q=lambda t:float(np.interp(t,KN,x[4:]))
    F5=.97*(3*FSL+2*FV); F6=.97*(3*FSL+3*FV); r=[]
    for t,F,a,pr in((380.5,F5,(12044-11073)/3.6/20,704),(164.5,F6,5.347,1520)):
        l=g(t); rr=RE+l[2]*1e3; gg=MU/rr**2-W*W*rr; k=math.radians(q(t)-l[3]); r.append((round(l[3],1),round(math.degrees(k),1),round(F*math.cos(k)/(a+gg*math.sin(math.radians(l[3])))/1e3-pr)))
    whole=.97*(x[2]+ (3*mSL+3*mV)*0/1e3); print(name,'speeds',[round(o[t]-v) for t,v in RD],'588: %.0f h %.1f ap %.0f'%(o[588.5]-26495,h,ap),'| gam0 %.1f h0 %.1f seco %.0f'%(x[0],x[1],x[3]),'pitch',np.round(x[4:]).astype(int),'| pair (climb,angle,ship+cargo)',r[0],'early',r[1],'| whole burn %d'%(whole-.96*1600),'M/thr %.0f'%x[2],flush=True)
if __name__=='__main__':
    import json,os; H=os.path.dirname(os.path.abspath(__file__)); R=[]
    lo=[15,55,1000,500]+[-15]*10; hi=[40,72,2400,588]+[75]*10
    x0=np.array([24,63,1750,556]+list(np.interp(KN,[158,210,250,300,350,400,600],[40,50,54,45,28,15,11])))
    for sc in (130,163,200,240):
        M=(sc+.96*1600)/.97; x0[2]=M; r=least_squares(res,x0,args=(0,5,24,M),bounds=(lo,hi),x_scale=[2,2,50,5]+[5]*10,max_nfev=25); show(r.x,f'whole-burn held at {sc}: cost {r.cost:.1f}')
        o,h,ap,L=fly(r.x); R.append(dict(ship_and_cargo_t=sc,off_kmh={str(t):round(o[t]-v) for t,v in RD},off_at_588_kmh=round(o[588.5]-26495),height_588_km=round(h,1),cutoff_s=round(r.x[3],1),climb_angle_at_158=round(r.x[0],1),pitch_deg=[round(p,1) for p in r.x[4:]]))
    json.dump(dict(what="a second reader's free-steering flights",label="computed",knots_s=[float(k) for k in KN],cases=R),open(f"{H}/steer_check.json","w"),indent=1)
