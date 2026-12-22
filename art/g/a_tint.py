"""Tinted rimless glasses: 2 rounded rectangles, drilled screws, wire bridge and arms, rhinestone corners."""
import sys; sys.path.insert(0,'./g')
from _acc import *
load(); W_,H_=.093,.062; cx,cz=.0600,1.7450; tilt=17
def mk(k,c,c2,e,g,mt): return [lens('l'+k,c,c2,.36,.22,-H_/2,H_/2,streaks=((-.026,.0042,.30),(-.0155,.0014,.24)),slope=.6),plastic(e,'e'+k,alpha=.9,rough=.08),y2k(mt,'m'+k,.11),gem(g,'g'+k),gem('#ffffff','w'+k)]
S={'pink':mk('p','#f2749f','#ffc9dc','#ff7fae','#ff8fbf','#f3c777'),'biru':mk('b','#4db4f5','#c4ebff','#4fb6f2','#7fd0ff','#dfe6ee')}; s=S['pink']; O=[]
def plate(sd):
    P=rrect(W_,H_,.0145,10); P[:,1]+=np.where(P[:,1]<0,.0030*(P[:,0]*-sd/W_*2),0); return P
hd=[]
for sd in(-1,1):
    Fm=pose((sd*cx,-.1465,cz),(0,sd*2.0,sd*tilt)); P=plate(sd)
    o=shape('glass',[P],.0034,.0010,s[0]); xf(o,Fm); O.append(o)
    O.append(tubes([[Fm@Vector((x,-.0012,z)) for x,z in np.vstack([P,P[:1]])]],'edge',.0013,s[1],smooth=0))
    scr=lambda x,z:Fm@Vector((x,-.0024,z)); a=scr(-sd*(W_/2-.0085),.0105); b=scr(sd*(W_/2-.0075),.0150)
    for q in(a,b):
        d=shape('screw',[ell(.0068,.0068,22),rrect(.0050,.0011,.0003,2)],.0026,.0006,s[2]); xf(d,frame(q,Fm.to_3x3()@Vector((0,-1,0)),25*sd)); O.append(d)
    hd.append((a,b,Fm))
    # nose pad on a wire
    O.append(tubes([[a+Vector((0,.003,0)),a+Vector((-sd*.004,.010,-.004)),a+Vector((-sd*.0035,.013,-.014))]],'pw',.0009,s[2])); pd=puff('pad',ell(.007,.014,20),.002,s[1],rings=5); xf(pd,frame(a+Vector((-sd*.0040,.012,-.017)),(-sd*.6,-1,0),sd*14)); O.append(pd)
    # end piece and arm
    E=[b+Vector((0,-.0012,0)),b+Vector((sd*.0105,.0005,.0005)),b+Vector((sd*.0165,.0085,.0005)),b+Vector((sd*.0225,.030,0)),Vector((sd*.146,-.02,cz+.014)),Vector((sd*.151,.04,cz+.012)),Vector((sd*.146,.075,cz-.010))]
    O.append(tubes([catmull(E,10,False)],'arm',.0017,s[2],smooth=3)); hb=box('hg',.0075,.006,.0075,.0016,s[2]); xf(hb,frame(b+Vector((sd*.0135,.0035,.0005)),(sd*.8,-1,0))); O.append(hb)
    # rhinestones that climb the outer top corner
    n=Fm.to_3x3()@Vector((0,-1,0)); L=[(.0375,.0195,.0042,4),(.0300,.0232,.0033,3),(.0232,.0240,.0026,4),(.0175,.0243,.0021,3),(.0405,.0085,.0024,3),(.0405,.0020,.0019,4)]
    if sd<0: L=L[:4]
    for x,z,r,mi in L: O.append(gems('st',[(Fm@Vector((sd*x,-.0019,z)),n)],r,s[mi],h=.8))
a,b=hd[0][0],hd[1][0]; mid=(a+b)/2+Vector((0,-.010,.0075)); O.append(tubes([catmull([a,a.lerp(mid,.35)+Vector((0,-.003,.0035)),mid,b.lerp(mid,.35)+Vector((0,-.003,.0035)),b],10,False)],'bridge',.0021,s[2])); O.append(tubes([catmull([a+Vector((0,0,.001)),a.lerp(mid,.5)+Vector((0,.001,-.0075)),b.lerp(mid,.5)+Vector((0,.001,-.0075)),b+Vector((0,0,.001))],10,False)],'bridge2',.0012,s[2]))
xf(O,HEAD())
hair_=('t_hair',) if not FINAL and 'bald' not in sys.argv else ()
run(O,'a_tint',{k:swapper(S,k,O) for k in S},[dict(w=760,h=560,scale=.40,cx=.04,cz=1.74),dict(w=500,h=800)],wearing=hair_)
