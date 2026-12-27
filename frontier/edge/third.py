"""A third method, written by the skeptic to try to break the result; it does not use shell.py. python third.py depth bar [depth bar ...] prints one line a case: strength of the row, of one dent alone, and the greatest stress in the steel as the row buckles (elastic).
 One-dimensional finite elements (cubic Hermite in u, v, w) along the hull, one wave number n round it.
Sanders-Koiter shell with live pressure (sanders=True) or the Donnell simplification (False). Dent is stress free. Half domain, symmetry at both ends.
Unknowns are displacements; the ring-shaped state before buckling is solved by Newton, then the second variation is tested for positive definiteness."""
import math, numpy as np
from scipy.linalg import solve_banded, cholesky_banded, LinAlgError
E,nu,R,t=200e9,.3,4.5,.00397
C=E*t/(1-nu**2); D=E*t**3/12/(1-nu**2); NCL=E*t*t/R/math.sqrt(3*(1-nu**2))
gx,gw=np.polynomial.legendre.leggauss(4); gx=(gx+1)/2; gw=gw/2
b0=math.pi/(2.44*math.sqrt(R*t))
class M:
    def __init__(S,d,H,seams,h0=.02,h1=.06,sanders=True):
        S.sanders=sanders; xs=[0.]; seams=np.asarray(seams,float)
        while xs[-1]<H-1e-9:
            dist=np.min(abs(seams-xs[-1])); xs.append(xs[-1]+min(h1,h0+.05*max(0,dist-.3)))
        x=np.array(xs)*H/xs[-1]; S.x=x; S.ne=len(x)-1; h=np.diff(x); S.h=h
        X=x[:-1,None]+h[:,None]*gx[None]; S.X=X; S.W=h[:,None]*gw[None]
        w0=np.zeros_like(X); wp=np.zeros_like(X)
        for s in seams:
            y=X-s; a=b0*abs(y); w0-=d*t*np.exp(-a)*(np.cos(a)+np.sin(a)); wp+=d*t*np.sign(y)*b0*2*np.exp(-a)*np.sin(a)
        S.w0,S.w0p=w0,wp; g=gx[None]; hh=h[:,None]
        one=np.ones((S.ne,1))
        S.N0=np.stack([one*(1-3*g**2+2*g**3),hh*(g-2*g**2+g**3),one*(3*g**2-2*g**3),hh*(g**3-g**2)],-1)
        S.N1=np.stack([(-6*g+6*g**2)/hh,one*(1-4*g+3*g**2),(6*g-6*g**2)/hh,one*(3*g**2-2*g)],-1)
        S.N2=np.stack([(-6+12*g)/hh**2,(-4+6*g)/hh,(6-12*g)/hh**2,(6*g-2)/hh],-1)
        S.nn=len(x)
    def band(S,Ke,nf):                       # Ke (ne, 4nf, 4nf) ordered field-major -> node-major banded lower
        nd=2*nf*S.nn; bw=4*nf-1; A=np.zeros((bw+1,nd)); idx=np.array([[2*nf*(k//2)+2*f+k%2 for k in range(4)] for f in range(nf)]).ravel()
        base=2*nf*np.arange(S.ne)
        for a,ia in enumerate(idx):
            for b,ib in enumerate(idx):
                if ia>=ib: np.add.at(A,(ia-ib,base+ib),Ke[:,a,b])
        return A
    def fix(S,A,dofs):
        for i in dofs:
            A[:,i]=0
            for k in range(1,A.shape[0]):
                if i-k>=0: A[k,i-k]=0
            A[0,i]=1
        return A
    def pre(S,s,p,q=None):
        nd=4*S.nn; q=np.zeros(nd) if q is None else q.copy(); N=-s*NCL; F=R*N-(p*R*R/2)
        iu=np.array([[4*e+0,4*e+1,4*e+4,4*e+5] for e in range(S.ne)]); iw=iu+2
        for it in range(40):
            qu,qw=q[iu],q[iw]; up=np.einsum('egk,ek->eg',S.N1,qu); w=np.einsum('egk,ek->eg',S.N0,qw); wp=np.einsum('egk,ek->eg',S.N1,qw); wpp=np.einsum('egk,ek->eg',S.N2,qw)
            ex=up+.5*wp**2+wp*S.w0p; et=w/R; Nx=C*(ex+nu*et); Nt=C*(et+nu*ex); a=wp+S.w0p; r=(R+S.w0+w) if S.sanders else None
            W=S.W
            if S.sanders: fu=R*Nx-p*r*r/2; fw=Nt-p*r*(1+up); kuw=-p*r; kww=-p*(1+up)
            else: fu=R*Nx-p*R*R/2; fw=Nt-p*R; kuw=0*w; kww=0*w
            ru=np.einsum('eg,eg,egk->ek',W,fu,S.N1); rw=np.einsum('eg,eg,egk->ek',W,R*Nx*a,S.N1)+np.einsum('eg,eg,egk->ek',W,fw,S.N0)+np.einsum('eg,eg,egk->ek',W,R*D*wpp,S.N2)
            res=np.zeros(nd); np.add.at(res,iu,ru); np.add.at(res,iw,rw); res[4*(S.nn-1)]-=F
            Bex=np.concatenate([S.N1,a[...,None]*S.N1],-1); Bet=np.concatenate([0*S.N0,S.N0/R],-1); Bu=np.concatenate([S.N1,0*S.N1],-1); Bw=np.concatenate([0*S.N0,S.N0],-1); Bwp=np.concatenate([0*S.N1,S.N1],-1); Bk=np.concatenate([0*S.N2,S.N2],-1)
            o=lambda c,A_,B_: np.einsum('eg,ega,egb->eab',W*c,A_,B_)
            one=np.ones_like(w); K=o(R*C*one,Bex,Bex)+o(R*C*one,Bet,Bet)+o(nu*R*C*one,Bex,Bet)+o(nu*R*C*one,Bet,Bex)+o(R*Nx,Bwp,Bwp)+o(R*D*one,Bk,Bk)+o(kuw*one,Bu,Bw)+o(kuw*one,Bw,Bu)+o(kww*one,Bw,Bw)
            A=S.band(K,2); fd=[0,3,4*(S.nn-1)+3]; S.fix(A,fd); res[fd]=0
            bw=A.shape[0]-1; AB=np.zeros((2*bw+1,nd)); AB[bw]=A[0]
            for k in range(1,bw+1): AB[bw+k,:nd-k]=A[k,:nd-k]; AB[bw-k,k:]=A[k,:nd-k]
            dq=solve_banded((bw,bw),AB,-res); q+=dq
            if np.max(abs(dq[2::4]))<1e-10*1 : break
        else: raise RuntimeError('newton')
        S.st=dict(up=up,w=w,wp=wp,wpp=wpp,Nx=Nx,Nt=Nt,a=a,r=r); return q
    def stable(S,n,p,bc):                    # bc = (seam end, far end), 'S' or 'A'
        z=S.st; a,Nx,Nt=z['a'],z['Nx'],z['Nt']; O=0*S.N0; f=lambda U,V,W: np.concatenate([U,V,W],-1); N0,N1,N2=S.N0,S.N1,S.N2; e=lambda y:y[...,None]
        ex=f(N1,O,e(a)*N1); et=f(O,n*N0/R,N0/R); W=S.W; o=lambda c,A_,B_: np.einsum('eg,ega,egb->eab',W*c,A_,B_); one=np.ones_like(a)
        sy=lambda c,A_,B_: o(c/2,A_,B_)+o(c/2,B_,A_)
        if S.sanders: ph=f(O,-N0/R,-n*N0/R); ps=f(n*N0/R/2,N1/2,O); kt=f(O,n*N0/R**2,n*n*N0/R**2); kxt=f(n*N0/4/R**2,.75*N1/R,n*N1/R)
        else: ph=f(O,O,-n*N0/R); ps=f(O,O,O); kt=f(O,O,n*n*N0/R**2); kxt=f(O,O,n*N1/R)
        g=f(-n*N0/R,N1,O)+e(a)*ph; kx=f(O,O,-N2); Wp=f(O,O,N1)
        K=R*(o(C*one,ex,ex)+o(C*one,et,et)+sy(2*nu*C*one,ex,et)+o(C*(1-nu)/2*one,g,g)+o(D*one,kx,kx)+o(D*one,kt,kt)+sy(2*nu*D*one,kx,kt)+o(2*(1-nu)*D*one,kxt,kxt)+o(Nx,Wp,Wp)+o(Nt,ph,ph)+o(Nx+Nt,ps,ps))
        if S.sanders and p:
            r=z['r']; up=z['up']; rp=a; u,v,w=f(N0,O,O),f(O,N0,O),f(O,O,N0); U1,V1=f(N1,O,O),f(O,N1,O)
            K-=p*(o(1+up,w,w)+o(1+up,v,v)+sy(2*n*(1+up),w,v)+sy(2*r,w,U1)+sy(n*r,v,U1)+sy(n*r,u,V1)-sy(n*rp,u,v))
        A=S.band(K,3); L=6*(S.nn-1); fd=[]
        for o_,c in ((0,bc[0]),(L,bc[1])): fd+= [o_+0,o_+5] if c=='S' else [o_+2,o_+4]
        sc=np.sqrt(np.maximum(A[0],1e-300)); 
        for k in range(1,A.shape[0]): A[k,:A.shape[1]-k]/=sc[k:]*sc[:A.shape[1]-k]
        A[0]=1; S.fix(A,fd)
        try: cholesky_banded(A,lower=True,check_finite=False); return True
        except LinAlgError: return False
    def strength(S,p,ns,bcs=('SS','SA','AS','AA'),s0=.1,ds=.03,tol=1e-4,verbose=0):
        """climb s in steps; at the first step where any (n, bc) is unstable, bisect"""
        q=S.pre(0.,p); lo=0.; s=s0; hit=None
        test=lambda: [(n,b) for n in ns for b in bcs if not S.stable(n,p,b)]
        while True:
            q2=S.pre(s,p,q); bad=test()
            if bad: hi=s; hit=bad; break
            lo,q=s,q2; s=min(s+ds*(1 if s<.85 else .5),1.02)
            if lo>=1.02: return 9.,None
        while hi-lo>tol:
            m=(lo+hi)/2; q2=S.pre(m,p,q); b=[(n,x) for n,x in hit if not S.stable(n,p,x)]
            if b: hi,hit=m,b
            else: lo,q=m,q2
        return hi,hit
    def mises(S,s,p):
        S.pre(s,p); z=S.st; mx=(0,)
        for sg in (1,-1):
            sx=z['Nx']/t+sg*6/t**2*D*(-z['wpp']); st=z['Nt']/t+sg*6/t**2*D*nu*(-z['wpp']); vm=np.sqrt(sx**2-sx*st+st**2); i=np.unravel_index(vm.argmax(),vm.shape); mx=max(mx,(vm[i]/1e6,S.X[i],sx[i]/1e6,st[i]/1e6))
        return mx

if __name__=="__main__":
    import sys,json
    L=1.834; a=list(map(float,sys.argv[1:]))
    for d,p in zip(a[::2],a[1::2]):
        mr=M(d,L/2,[0.,L,-L,2*L]); r=mr.strength(p*1e5,range(2,25),s0=.1 if p==0 else .5,ds=.03); lone=M(d,6.,[0.],h0=.025,h1=.07).strength(p*1e5,range(3,25),('SS','AS'),s0=.15 if p==0 else .6,ds=.03); vm=mr.mises(r[0]-2e-4,p*1e5)
        print(json.dumps(dict(dent_walls=d,bar=p,seams=round(r[0],4),waves=r[1][0][0],alone=round(lone[0],4),neighbours_pct=round(100*(r[0]/lone[0]-1),1),stress_beside_seam_MPa=round(vm[0]),hoop_pull_MPa=round(p*1e5*R/t/1e6))),flush=True)
