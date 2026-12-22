"""Flipped lob: crown volume, side fringe, shoulder-length layers that kick outwards."""
import sys; sys.path.insert(0,"./g")
from _hair import *
h=setup(ears=False); rng=np.random.default_rng(5); PART=.032
part=lambda y:PART-.10*np.clip(y+.02,0,.12)
Pg,Ng,Rg=scalp(h,420,41); Pc,Nc,Rc=scalp(h,32000,42); sd=lambda R:np.where(R[:,0]>part(R[:,1]),1.,-1.)
s=sd(Rg); fr=np.clip((-.02-Rg[:,1])/.07,0,1); top=np.clip((Rg[:,2]-EZ-.02)/.15,0,1)
D=comb(Pg,Ng,Rg,s,.5,.02)
zf=1.500+.005*rng.normal(0,1,len(Pg))+.030*fr     # height where each strand turns out
o=unit(np.c_[s*np.maximum(np.abs(Rg[:,0]),.05)*1.2,Rg[:,1]*.9+.02,0*s])
def push(p,t,arc):
    G=np.zeros_like(p); k=np.clip((zf+.06-p[:,2])/.07,0,1)[:,None]; G+=o*.30*k; G+=-h.g*.46*k; q=np.clip((1.73-p[:,2])/.05,0,1)[:,None]*(1-np.minimum(1,k*2)); G-=o*.11*q; return G
L=.25+.25*np.clip((Rg[:,2]-EZ+.1)/.28,0,1)
G=march(h,Pg,D,L,S=60,g=.30,stiff=.82,push=push,stick=.25,win='side',side=s,gap=.010+.022*top,rise=.045)
sc=sd(Rc); C=interp(G,Pg,Pc,gid(Rg,s),gid(Rc,sc)); C,k=locks(C,Pc,150,rng,clump=.74,start=.45,var=.0036,lvar=.10,grp=gid(Rc,sc),spread=.0018,tip=.4); C=smooth(keepface(C,sidewin(cside(C))),2)
y=Rc[:,1]; kc=np.zeros(k.max()+1)
for i in range(len(kc)):
    m=k==i
    if m.any(): yy=y[m].mean(); kc[i]=(yy<-.088) or (-.046<yy<-.032)
hl=kc[k]; front=(C[:,30:,1].mean(1)<.045)|(np.abs(C[:,-6,0])>.105)|(Rc[:,1]<-.02); ok=clean(C); C,hl,front=C[ok],hl[ok],front[ok]; A,T,B=split(C,hl,front,rng)
FC,fk=fringe(h,part,rng,low=.004,gap=.019,lift=.012,ends=((-.125,-.056,1.655),))
ok=clean(FC); FC,fk=FC[ok],fk[ok]; fh=ribbon(FC,fk)
run('h_bob',[(capmesh(h),'cap'),(curves(h,'F1',*A),'hair'),(curves(h,'F2',*T),'hair'),(curves(h,'F3',FC,fh),'hair')],[(curves(h,'B1',*B),'hair')])
