"""Rebonding: centre part, ruler-straight, waist length, blunt hem, one glassy band. Solid colour."""
import sys; sys.path.insert(0,"./g")
from _hair import *
h=setup(ears=False); rng=np.random.default_rng(4)
Pg,Ng,Rg=scalp(h,420,31); Pc,Nc,Rc=scalp(h,38000,32); sd=lambda R:np.where(R[:,0]>.0,1.,-1.)
s=sd(Rg); fr=np.clip((-.02-Rg[:,1])/.07,0,1); top=np.clip((Rg[:,2]-EZ-.02)/.15,0,1)
D=comb(Pg,Ng,Rg,s,.35,0,(.02,.06))
def push(p,t,arc):
    G=np.zeros_like(p); k=np.clip((p[:,2]-1.62)/.1,0,1)*fr; G[:,0]=s*.02*k; return G
G=march(h,Pg,D,np.full(len(Pg),1.02),S=70,g=.42,stiff=.72,push=push,win='side',side=s,gap=.008+.010*top,rise=.03,stick=.25)
sc=sd(Rc); C=interp(G,Pg,Pc,s,sc); C,k=locks(C,Pc,420,rng,clump=.18,start=.25,var=.0010,lvar=.0,grp=sc,spread=.0014); C=smooth(keepface(C,sidewin(cside(C))),2)
zc=1.075+rng.normal(0,.0025,len(C))+.012*np.abs(C[:,-10,0]); C=trimz(C,zc); hl=np.zeros(len(C))
front=(C[:,34:,1].mean(1)<.030)|(Rc[:,1]<-.035)
ok=clean(C,brow=False)&(world(h,C)[:,:,0].min(1)>-.195)&(world(h,C)[:,:,0].max(1)<.190); C,hl,front=C[ok],hl[ok],front[ok]; A,T,B=split(C,hl,front,rng)
run('h_rebond',[(capmesh(h),'cap'),(curves(h,'F1',*A,r1=.0005),'hair'),(curves(h,'F2',*T),'hair')],[(curves(h,'B1',*B,r1=.0005),'hair')],solidstyle=True,band=.75)
