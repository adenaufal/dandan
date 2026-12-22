"""Gyaru curls: teased crown, long barrel ringlets with wispy ends, side fringe."""
import sys; sys.path.insert(0,"./g")
from _hair import *
h=setup(ears=False); rng=np.random.default_rng(6); PART=.026
part=lambda y:PART-.10*np.clip(y+.02,0,.12)
Pg,Ng,Rg=scalp(h,420,51); Pc,Nc,Rc=scalp(h,34000,52); sd=lambda R:np.where(R[:,0]>part(R[:,1]),1.,-1.)
s=sd(Rg); fr=np.clip((-.02-Rg[:,1])/.07,0,1); top=np.clip((Rg[:,2]-EZ-.02)/.15,0,1); crown=np.exp(-((Rg[:,1]-.03)/.05)**2)*top
D=comb(Pg,Ng,Rg,s,.7,.02)
def push(p,t,arc):
    G=np.zeros_like(p); k=np.clip((p[:,2]-1.62)/.1,0,1)*fr; G[:,0]=s*(.07*k+.05*np.clip((1.62-p[:,2])/.1,0,1)); G[:,1]=.02*k; return G
L=.74*(1-.22*fr)*(1-.15*(1-top))
G=march(h,Pg,D,L,S=90,g=.30,stiff=.80,push=push,stick=.25,win='side',side=s,gap=.014+.016*top+.026*crown,rise=.05)
sc=sd(Rc); C=interp(G,Pg,Pc,gid(Rg,s),gid(Rc,sc)); C,k=locks(C,Pc,84,rng,clump=.86,start=.28,var=.007,lvar=.16,grp=gid(Rc,sc),spread=.0022,tip=-.6); C=smooth(keepface(C,sidewin(cside(C))),2)
n=k.max()+1; ph=rng.random(n)*6.28; tu=rng.uniform(1.8,2.6,n)*rng.choice([-1,1],n); am=rng.uniform(.018,.027,n)
C=helix(C,am[k]*rng.uniform(.85,1.15,len(k)),tu[k],.36,ph[k]+rng.normal(0,.22,len(k)))
C=smooth(keepface(C,sidewin(cside(C),cz=1.66,rz=.19)),1)
y=Rc[:,1]; kc=np.zeros(n)
for i in range(n):
    m=k==i
    if m.any(): yy=y[m].mean(); kc[i]=(yy<-.088) or (rng.random()<.16)
hl=kc[k]; front=(C[:,45:,1].mean(1)<.040)|(Rc[:,1]<-.035); ok=clean(C,1.995); C,hl,front=C[ok],hl[ok],front[ok]; A,T,B=split(C,hl,front,rng)
FC,fk=fringe(h,part,rng,low=.006,gap=.022,lift=.014,ends=((-.130,-.055,1.68),(-.146,-.060,1.635)))
ok=clean(FC); FC,fk=FC[ok],fk[ok]; fh=ribbon(FC,fk)
run('h_ikal',[(capmesh(h),'cap'),(curves(h,'F1',*A),'hair'),(curves(h,'F2',*T),'hair'),(curves(h,'F3',FC,fh),'hair')],[(curves(h,'B1',*B),'hair')])
