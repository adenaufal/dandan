"""Chunky highlight straight: side part, long layers, clean ribbons of highlight."""
import sys; sys.path.insert(0,"./g")
from _hair import *
h=setup(ears=False); rng=np.random.default_rng(3); PART=.030
part=lambda y:PART-.10*np.clip(y+.02,0,.12)
Pg,Ng,Rg=scalp(h,420,11); Pc,Nc,Rc=scalp(h,34000,12)
sd=lambda R:np.where(R[:,0]>part(R[:,1]),1.,-1.)
s=sd(Rg); fr=np.clip((-.02-Rg[:,1])/.07,0,1); top=np.clip((Rg[:,2]-EZ-.02)/.15,0,1)
D=comb(Pg,Ng,Rg,s,.45,.02)
L=.70*(1-.20*fr)*(1-.18*(1-top))
def push(p,t,arc):
    G=np.zeros_like(p); k=np.clip((p[:,2]-1.62)/.1,0,1)*fr; G[:,0]=s*(.06*k); G[:,1]=.02*k
    G[:,0]+=s*.30*np.clip((t-.84)/.16,0,1); return G
G=march(h,Pg,D,L,g=.30,stiff=.80,push=push,stick=.25,win='side',side=s,gap=.014+.018*top,rise=.035)
sc=sd(Rc); C=interp(G,Pg,Pc,gid(Rg,s),gid(Rc,sc)); C,k=locks(C,Pc,240,rng,clump=.80,start=.30,var=.0030,lvar=.16,grp=gid(Rc,sc),spread=.0016,tip=.7); C=smooth(keepface(C,sidewin(cside(C))),2)
# ribbons of highlight: by root position, so they stay clean from the part to the tip
y=Rc[:,1]; kc=np.zeros(k.max()+1)
for i in range(len(kc)):
    m=k==i
    if m.any(): yy=y[m].mean(); kc[i]=(yy<-.085) or (-.052<yy<-.036)
hl=kc[k]
front=(C[:,30:,1].mean(1)<.035)|(Rc[:,1]<-.035)
ok=clean(C); C,hl,front=C[ok],hl[ok],front[ok]; A,T,B=split(C,hl,front,rng)
# side fringe: lies over the forehead, then runs down beside the cheek
FC,fk=fringe(h,part,rng,gap=.019,lift=.010)
ok=clean(FC); FC,fk=FC[ok],fk[ok]; fh=ribbon(FC,fk,.55)
F=[(capmesh(h),'cap'),(curves(h,'F1',*A),'hair'),(curves(h,'F2',*T),'hair'),(curves(h,'F3',FC,fh),'hair')]; BB=[(curves(h,'B1',*B),'hair')]
run('h_lurus',F,BB)
