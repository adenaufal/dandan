"""Space buns: two uneven coils, side fringe, two long tendrils, bare nape with a few wisps."""
import sys; sys.path.insert(0,"./g")
from _hair import *
import _hair; _hair.EARS=True
h=setup(); rng=np.random.default_rng(8); part=lambda y:.026-.10*np.clip(y+.02,0,.12)
Pc,Nc,Rc=scalp(h,26000,71); sc=np.where(Rc[:,0]>part(Rc[:,1]),1.,-1.)
AL=anchor(h,(-.084,.012,1.925)); AR=anchor(h,(.092,.022,1.905)); As=(AL,AR)
C,k=pulled(h,Pc,Rc,sc,As,rng); y=Rc[:,1]; kc=np.zeros(k.max()+1)
for i in range(len(kc)):
    m=k==i
    if m.any(): yy=y[m].mean(); xx=Rc[m,0].mean(); kc[i]=(yy<-.03 and .044<xx<.060) or (yy<-.0 and -.100<xx<-.084)
objs=[(curves(h,'P0',C,kc[k],r1=.0005),'hair')]; back=[]
def coil(A,n,R,turns,phase,q):
    f=unit(np.cross(n,[0,1,0.])); g=np.cross(n,f); t=np.linspace(0,1,150); a=phase+t*turns*6.2832; r=R*np.interp(t,[0,.45,.8,1],[.80,.74,.40,.10]); z=R*np.interp(t,[0,.40,.75,1],[.18,.42,.86,1.02])
    path=A+f*(np.cos(a)*r)[:,None]+g*(np.sin(a)*r)[:,None]+n*z[:,None]; o,kk=bundle(path,5200,rng,lambda x:R*float(np.interp(x,[0,.06,.8,1],[.20,.36,.33,.20])),nl=16,shrink=.1,lvar=.05,var=.05,twist=turns*1.1)
    hl=np.isin(kk,rng.choice(16,4,replace=False))*1.; O=[(curves(h,'C%d'%q,o,hl),'hair')]; b=ball('fill%d'%q,A+n*R*.42,R*.80,None,h=h); b.data.materials.clear(); O.append((b,'cap'))
    return O
objs+=coil(AL[0]-AL[1]*.004,unit(AL[1]+np.array([-.10,-.25,.15])),.056,2.7,.4,1)+coil(AR[0]-AR[1]*.004,unit(AR[1]+np.array([.15,-.25,.05])),.049,2.4,2.2,2)
FC,fk=fringe(h,part,rng,low=.002,ends=((-.128,-.060,1.68),),lvar=.4); objs.append((curves(h,'F3',FC,np.isin(fk,rng.choice(18,4,replace=False))*1.),'hair'))
for s,x,q in((-1,.128,1),(1,.119,2)):
    p=bez([(s*.058,-.078,1.882),(s*.072,-.092,1.850),(s*.098,-.104,1.805),(s*x,-.092,1.730),(s*(x-.004),-.090,1.650),(s*(x+.010),-.098,1.575),(s*(x-.002),-.104,1.510),(s*(x+.014),-.108,1.462)],56)
    L,lk=bundle(p,900,rng,lambda t:float(np.interp(t,[0,.25,.7,1],[.003,.0085,.0075,.004])),nl=4,shrink=.2,lvar=.28,flat=.6); objs.append((curves(h,'S%d'%q,L,(lk<2)*1.),'hair'))
for j in range(9):
    x=rng.uniform(.030,.066)*(1 if j%2 else -1); p=bez([(x*.9,.075,1.665),(x*1.05,.082,1.63),(x*1.1,.078,1.585),(x*1.35,.074,1.55-.02*rng.random())],26); w,_=bundle(p,160,rng,lambda t:.005*(1-.75*t),nl=3,shrink=.6,lvar=.3); back.append((curves(h,'N%d'%j,w),'hair'))
run('h_cepol',[(capmesh(h),'cap')]+objs,back)
