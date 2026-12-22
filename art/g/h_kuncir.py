"""High pigtails: zigzag part, bobble ties, full tails with flipped ends, two face strands."""
import sys; sys.path.insert(0,"./g")
from _hair import *
import _hair; _hair.EARS=True
h=setup(); rng=np.random.default_rng(7)
zig=lambda y:.014*(2*np.abs(((y+.1)/.036)%1-.5)*2-1)*np.where(y<.09,1,0)
Pc,Nc,Rc=scalp(h,26000,61); m=(np.abs(Rc[:,0]-zig(Rc[:,1]))>.0042)|(Rc[:,1]>.03); Pc,Nc,Rc=Pc[m],Nc[m],Rc[m]; sc=np.where(Rc[:,0]>zig(Rc[:,1]),1.,-1.)
AL=anchor(h,(-.108,.030,1.905)); AR=anchor(h,(.110,.036,1.892)); As=(AL,AR)
C,k=pulled(h,Pc,Rc,sc,As,rng); y=Rc[:,1]; kc=np.zeros(k.max()+1)
for i in range(len(kc)):
    m=k==i
    if m.any(): yy=y[m].mean(); zz=Rc[m,2].mean(); xx=abs(Rc[m,0].mean()); kc[i]=(yy<-.05 and .018<xx<.034) or (yy<-.02 and .070<xx<.084)
objs=[(curves(h,'P0',C,kc[k],r1=.0005),'hair')]; back=[]
el=plastic('#ff4f9e','el',rough=.35); bb=plastic('#c6f03c','bob',rough=.06)
for (A,n),s,dz,q in ((AL,-1,.0,1),(AR,1,-.012,2)):
    path=bez([A-n*.004,A+n*.022,A+n*.046+np.array([s*.012,-.006,.010]),(s*.196,.006,1.880+dz),(s*.216,-.012,1.780+dz),(s*.208,-.024,1.660+dz),(s*.196,-.030,1.560+dz),(s*.214,-.034,1.492+dz),(s*.262,-.036,1.486+dz)],70)
    rad=lambda t:float(np.interp(t,[0,.05,.13,.30,.55,.80,1],[.013,.012,.030,.044,.046,.036,.022]))
    T,tk=bundle(path,9000,rng,rad,nl=40,shrink=.4,lvar=.26,var=.06); hl=np.isin(tk,rng.choice(40,11,replace=False))*1.; bk=T[:,30:50,1].mean(1)>path[30:50,1].mean()+.004
    objs.append((curves(h,'T%d'%q,T[~bk],hl[~bk]),'hair')); back.append((curves(h,'TB%d'%q,T[bk],hl[bk]),'hair'))
    c=path[4]; d=unit(path[6]-path[2])
    for j,o in enumerate((-.006,.0,.006)): objs.append((ring(h,'el%d%d'%(q,j),c+d*o,d,.0165,.0042,el,.002,j),None))
    f=unit(np.cross(d,[0,0,1.])); g=np.cross(d,f); fw=np.array([0,-1,0.])
    for e in(-1,1): objs.append((ball('bob%d%d'%(q,e),c+fw*.022+unit(np.cross(d,fw))*e*.0125+d*.002*e,.0125,bb,h=h),None))
    p=bez([(s*.054,-.080,1.880),(s*.066,-.094,1.853),(s*.092,-.106,1.812),(s*.121,-.094,1.735),(s*.121,-.090,1.650),(s*.120,-.094,1.590),(s*.140,-.100,1.560)],44)
    L,lk=bundle(p,900,rng,lambda t:float(np.interp(t,[0,.25,.7,1],[.003,.0085,.0075,.004])),nl=4,shrink=.2,lvar=.25,flat=.6); objs.append((curves(h,'S%d'%q,L,np.ones(len(L))),'hair'))
run('h_kuncir',[(capmesh(h,part=zig),'cap')]+objs,back)
