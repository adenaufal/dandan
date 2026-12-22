"""Shield sunglasses: one wrap lens ear to ear, notch nose, rim bars, vented hinges, thin arms."""
import sys; sys.path.insert(0,'./g')
from _acc import *
load(); XM=.139; yl=lambda x:-.170+.128*(abs(x)/XM)**2.5
top=lambda u:1.7985+.0035*math.cos(u*pi)-.013*abs(u)**3; bot=lambda u:1.700+.025*math.exp(-(u/.13)**2)+.041*abs(u)**4.5-.004*math.exp(-((abs(u)-.42)/.22)**2)
sg=lambda x:math.sin(x*pi/2)
nu,nv=97,17; V=[];
for j in range(nv):
    for i in range(nu): u=sg(i/(nu-1)*2-1); v=j/(nv-1); z=lerp(top(u),bot(u),v); V.append((XM*u,yl(XM*u)-.004*math.sin(v*pi)+.010*v*0-.006*(1-v)*(1-abs(u)),z))
SK=((-.052,.0085,.42),(-.034,.0025,.32),(.070,.004,.28))
S={'biru':[lens('lb','#0e86d8','#9adcf8',.80,.58,1.70,1.80,streaks=SK),plastic('#f4f8fb','fb',rough=.14),y2k('#dfe8f2','ab',.12),plastic('#1c6fb8','tb',rough=.2)],
   'oranye':[lens('lo','#f4480c','#ffc873',.80,.58,1.70,1.80,streaks=SK),plastic('#fff6ec','fo',rough=.14),y2k('#ffe2c0','ao',.12),plastic('#d8451a','to',rough=.2)],
   'cermin':[lens('lc','#4a5564','#e4ebf2',.90,.74,1.70,1.80,metal=.55,rough=.06,streaks=((-.050,.012,.70),(-.028,.0035,.5),(.068,.007,.4))),plastic('#17191d','fc',rough=.16),y2k('#d4dbe4','ac',.10),plastic('#0b0c0e','tc',rough=.3)]}
s=S['biru']; F=[(j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i) for j in range(nv-1) for i in range(nu-1)]
O=[mesh('lens',V,F,s[0])]; fixn(O[0])
# frame: heavier brow bar, fine lower rim, second accent line under the brow
row=lambda j,d=0:[Vector(V[j*nu+i])+Vector((0,-d,0)) for i in range(nu)]
O.append(tubes([row(0,.0008)],'brow',.0036,s[1],smooth=1)); O.append(tubes([[p+Vector((0,-.0024,-.0046)) for p in row(0)]],'brow2',.0011,s[3],smooth=1)); O.append(tubes([row(nv-1,.0004)],'low',.0017,s[1],smooth=1))
for sd in(-1,1):
    P=[];N=[]
    for t in np.linspace(0,1,40): P.append((sd*lerp(XM-.006,.150,t**.7),lerp(-.053,.075,t),lerp(1.770,1.764,t)-.018*ss(.75,1,t))); N.append((sd,-.75*(1-t)**2,0))
    arm=sweep('arm',P,N,.0095,.0034,s[1],widthf=lambda f:1.0-.25*f); O.append(arm)
    # hinge block with 3 vent slots and 2 screws, sits on the temple end of the lens
    n=Vector((sd*.93,-.62,0)).normalized(); c=Vector((sd*(XM-.0055),yl(XM-.0055)-.0035,1.7655)); Fm=frame(c,n)
    hb=shape('hinge',[rrect(.027,.031,.0055)]+[rrect(.0040,.015,.0018)+np.array([x,0]) for x in(-.0055,.0012,.0079)],.0052,.0015,s[2]); xf(hb,Fm); O.append(hb); bk=shape('hbk',[rrect(.024,.028,.005)],.002,.0005,s[3]); xf(bk,Fm@Matrix.Translation((0,.001,0))); O.append(bk)
    O.append(balls('scr',[(Fm@Vector((-.0100,-.0024,z)),.0015,0) for z in(-.010,.010)],[s[2]]))
    pad=puff('pad',ell(.006,.014,20),.002,s[1],rings=5); xf(pad,frame((sd*.0145,-.166,1.716),(sd*-.5,-1,0),sd*18)); O.append(pad)
# small raised badge: four-point spark on her left brow
sp=shape('spark',[star(.016,4,.34,64)],.0026,.0007,s[2]); xf(sp,frame((.098,yl(.098)-.0070,1.7785),(.55,-1,0),10)); O.append(sp)
xf(O,HEAD())
hair_=('t_hair',) if not FINAL and 'bald' not in sys.argv else ()
run(O,'a_shield',{k:swapper(S,k,O) for k in S},[dict(w=760,h=560,scale=.46,cx=.04,cz=1.75),dict(w=500,h=800)],wearing=hair_)
