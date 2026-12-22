"""Butterfly baby tee. ./run.sh g/t_baby.py [-- all | -- final]"""
import sys; sys.path.insert(0,'./g')
from _tara import *
load(); T=Torso(); Q=T.field(.8,.42); HZ=lambda p:1.106+.006*math.cos(p.x*16+.4)
neck=neckfn(1.458,.50,.088); arm=lambda p:abs(p.x)-(.206+.24*(p.z-1.418))
def ed(p):
    x,y,z=p; ax=abs(x); t=ss(1.405,1.335,z)*ss(.152,.138,ax)
    if t>0:
        a=math.atan2(x,-(y-CY)); q=T.at(Q,a,z)+.0085+.003*ss(1.22,1.11,z); r=math.hypot(x,y-CY); k=lerp(1,max(q/r,1),t); x*=k; y=CY+(y-CY)*k
    s=ss(.140,.205,ax)*ss(1.33,1.37,z)
    if s>0: k=1+.20*s; y=.055+(y-.055)*k; z=1.418+(z-1.418)*k+.003*s
    return x,y,z
o=cut('tee',[neck,arm,lambda p:HZ(p)-p.z],off=.0065,edit=ed,level=2)
sim(o,lambda p:max(ss(-.05,-.015,neck(p)),.0) if p.z>1.30 else 0,frames=20,shrink=-.035,bend=.25,stiff=16,mass=.22,gap=.004); unclip(o,.005)
def folds(x,y,z):
    fr=npss(.03,-.01,y); ax=np.abs(x); f=0
    for sg,am in((-1,.0034),(1,.0028)):     # drag lines from the armpit to the bust, and under the bust
        dx=sg*x-.150; dz=z-1.355; r=np.hypot(dx,dz); an=np.arctan2(dz,-dx); f=f+am*np.sin(an*10+sg)*np.exp(-((r-.055)/.035)**2)*(sg*x>0)
        c=1.222-.32*(sg*x-.02)+.010*sg; f=f+.0030*np.sin((z-c)/.021*TAU*.8)*np.exp(-((z-c)/.022)**2)*np.exp(-((sg*x-.085)/.05)**2)*(sg*x>0)
    return f*fr+.0016*np.sin(ax*60+z*30)*npss(1.20,1.12,z)
dispr(o,folds); underhand(o)
C={'pink':('#ffc1da','#e83e8c'),'biru':('#bfe8ff','#2f7fd1'),'putih':('#ffffff','#7ac943')}; M={}
for k,(a,b) in C.items():
    m=jersey(a,k+'j'); p=m.node_tree.nodes['Principled BSDF']; decal_h(m,p,A+f'ta_bf_{k}.png',(-.119,1.180,.137,1.393),rough=.26,height=.8,dist=.0016); M[k]={'j':m,'r':jersey(b,k+'r',.2),'t':jersey(b,k+'t')}
m=M['pink']; o.data.materials.append(m['j']); D=lps(o); O=[o]; ctr=co(o)[D['neck']].mean(0)
P,N=edge(o,D['neck']); O.append(trim(P,N,lambda P:ctr+[0,.01,.05]-P,.0175,'neckrib',m['r'],rib=.0068,th=.0046,amp=.0013,hugs=.0035))
for s in('sl','sr'): P,N=edge(o,D[s]); O.append(trim(P,N,P.mean(0)-np.array([0,.03,1.40]),.0155,'cuff'+s,m['r'],rib=.0068,th=.0046,amp=.0013))
P,N=edge(o,D['hem']); O.append(tubes([np.vstack([P,P[:1]])],'hemroll',.0024,m['j']))
hz=lambda p:p.z-HZ(p); th=m['t']
O+=[isoline(o,lambda p,q=q:hz(p)-q,'st',.0009,th,dash=(.005,.0028),lift=.0032,filt=lambda p:p.y>.045 or p.x>-.092) for q in(.011,.018)]
O.append(isoline(o,lambda p:neck(p)+.007,'nst',.0008,th,dash=(.005,.0028),lift=.0030))
O.append(isoline(o,lambda p:abs(p.x)-(.146+.05*max(0,p.z-1.40)),'armseam',.0014,m['j'],lift=.0022,filt=lambda p:p.z>1.34))
O.append(isoline(o,lambda p:p.y-.030,'side',.0013,m['j'],lift=.0022,filt=lambda p:p.z<1.34 and abs(p.x)>.05))
finish(o,.0024,1); go(O,'t_baby',M)
