"""Parachute cargos: crinkled nylon, low cord waist, bellows pockets, darted knee, bungee ankle, hanging webbing strap"""
import sys; sys.path.insert(0,'./g')
from _pants import *
FINAL='final' in sys.argv
load(); noarms()
ZK=[.045,.07,.12,.25,.45,.60,.75,.86]; RK=[.060,.070,.108,.126,.126,.114,.097,.082]; SK=[0,.004,.014,.022,.024,.022,.016,.0]
def bag(p):
    x,y,z=p; s=1 if x>0 else -1
    if z<.88:
        cx=s*ax(min(z,.86)); cy=ay(z); r=math.hypot(x-cx,y-cy); a=math.atan2(y-cy,(x-cx)*s); w=1-ss(.74,.88,z); R0=float(np.interp(z,ZK,RK)); rip=(.006*math.cos(4*a+s+z*9)+.004*math.cos(7*a+z*23+s*2))*ss(.05,.16,z); k=lerp(1,(R0+rip)/max(r,1e-4),w); sh=float(np.interp(z,ZK,SK))*s*w
        if z<.045: k=.060/max(r,1e-4)
        x,y=cx+sh+(x-cx)*k,cy-.004*w+(y-cy)*k; z=z-.055*(1-ss(.045,.75,z))
    return (x,y,z)
wl=lambda p:.978-.012*math.cos(p.x*9); HZ=.012
o=cut('cargo',[lambda p:p.z-wl(p),lambda p:-(p.z-HZ)],off=.009,edit=bag,level=2); setpat(o,bag)
blk,shoe=shoeblock()
sim(o,lambda p:1 if p.z>wl(p)-.04 or p.z<.050 else 0,frames=34,shrink=-.115,bend=.10,stiff=9,mass=.13,gap=.004); drop(blk); unclip(o,.005)
pkc=42; PH=36; PZ=(.440,.625)
def pkbox(p,z0=PZ[0],z1=PZ[1],hw=PH): s,th,_=legc(p); return max((abs(adiff(th,pkc))-hw)*.0021,z0-p.z,p.z-z1)
relax(o,lambda p:1-ss(.0,.035,pkbox(p,.43,.67)),26)
def pocket_in(p): return pkbox(p)
C={'hijau':('#9AA58A','#33372c'),'perak':('#C9CED6','#2374d8'),'oranye':('#FF7A3D','#26262d')}
M={k:crinkle(c,k,rough=.30 if k=='perak' else .38,metal=.45 if k=='perak' else 0) for k,(c,_) in C.items()}; WB={k:twill(c,'w'+k,.7) for k,(_,c) in C.items()}; TH={k:cotton(c,'t'+k) for k,c in(('hijau','#5b6450'),('perak','#7f8794'),('oranye','#ffd9b8'))}; TG={k:plastic(c,'g'+k,rough=.25) for k,c in(('hijau','#1d1f1a'),('perak','#e9f7ff'),('oranye','#1a1a20'))}
D,W,T,G=[x['hijau'] for x in(M,WB,TH,TG)]; o.data.materials.append(D); st=[]
wb=patch(o,[lambda p:p.z-wl(p)-.001,lambda p:-(p.z-wl(p)+.038)],'wb',D,lift=.002,thick=.0036); wb.modifiers.clear()
displace(wb,lambda p:(lambda b:b*.003+.0016*math.sin(p.x*430+3*math.sin(p.x*60))*(.4+.6*b))(math.sin(max(0,min(1,(wl(p)-p.z)/.038))*math.pi))); finish(wb,.0036,1)
st+=[isoline(wb,lambda p,q=q:p.z-(wl(p)-q),'st',.0009,T,dash=(.0062,.003),lift=.0046) for q in(.005,.034)]
# bellows pockets: walls, face, flap
gus=patch(o,[lambda p:pkbox(p,PZ[0],PZ[1]-.004)],'gus',D,lift=.001,thick=.004,bulge=.019,bw=.007)
flp=patch(o,[lambda p:pkbox(p,PZ[1]-.055+.010*(1-(adiff(legc(p)[1],pkc)/PH)**2)*-1,PZ[1]+.012,PH+2)],'flap',D,lift=.0225,thick=.0040,bulge=.002,bw=.02)
pi=lambda p,g:pkbox(p,PZ[0]+g,PZ[1]-.004,PH-g/.0021)
gus.data.materials[0]=D; st.append(isoline(gus,lambda p:pi(p,.012),'st',.0011,T,dash=(.0062,.003),lift=.0052,filt=lambda p:p.z<PZ[1]-.03))
ple=[isoline(gus,lambda p,q=q:adiff(legc(p)[1],pkc)-q,'ple',.0015,D,lift=.0045,filt=lambda p:PZ[0]+.012<p.z<PZ[1]-.03) for q in(-7,7)]
zlow=lambda p:PZ[1]-.055-.010*(1-(adiff(legc(p)[1],pkc)/PH)**2)
st.append(isoline(flp,lambda p:p.z-zlow(p)-.007,'st',.0011,T,dash=(.0062,.003),lift=.0052))
S=Surf(o); SF=Surf(flp); nk=chrome('#cfd5dd','nk',.16); hard=[]
for s in(1,-1):
    for d in(-22,22):
        z=PZ[1]-.036; p,n=SF.leg(s,pkc+d,z); hard.append(rivetat(p,n,nk,.0066,.004))
# darted knee and outseam, hip slash pocket with a zip
kn=lambda p:-75<legc(p)[1]<0
dart=[isoline(o,lambda p,q=q,sl=sl:p.z-(q+sl*(legc(p)[1]+75)/75),'dart',.0016,D,lift=.0036,filt=kn) for q,sl in((.565,-.030),(.530,-.006),(.495,.020))]
st+=[isoline(o,lambda p,q=q,sl=sl:p.z-(q-.0065+sl*(legc(p)[1]+75)/75),'st',.0010,T,dash=(.0062,.003),lift=.0036,filt=kn) for q,sl in((.565,-.030),(.530,-.006),(.495,.020))]
slant=lambda p:(abs(p.x)-.098)-(wl(p)-.038-p.z)*.55; sf=lambda p:p.y<.05 and .838<p.z<wl(p)-.038
zip_=isoline(o,slant,'zip',.0026,nk,dash=(.0036,.0024),lift=.0036,filt=sf); weld=[isoline(o,lambda p,g=g:slant(p)+g,'welt',.0022,W,lift=.0040,filt=sf) for g in(-.0055,.0055)]
cf=isoline(o,lambda p:p.x,'cf',.0013,D,lift=.0036,filt=lambda p:p.y<.03 and .862<p.z<wl(p)-.038)
# bungee ankle: cord channel, loop and toggle on the outside
bun=[isoline(o,lambda p,q=q:p.z-q,'bung',.0030,W,lift=.0030) for q in(.034,)]
def toggle(p,d,r=.0062,h=.017): return lathe('tog',p-d*h/2,d,[(r*.55,0),(r*.95,.0012),(r,.004),(r*.80,h*.42),(r*.80,h*.58),(r,h-.004),(r*.95,h-.0012),(r*.55,h),(.0001,h)],G,20)
cor=[];tog=[]
for s in(1,-1):
    p,n=S.leg(s,38,.036); a=p+n*.008; d=Vector((s*.35,-.25,-1)).normalized(); e=a+d*.030; sd=d.cross(n).normalized()
    cor.append([a+sd*.002,a+d*.016+sd*.003,e,e+d*.014+sd*.007,e+d*.030+sd*.006,e+d*.036,e+d*.030-sd*.006,e+d*.014-sd*.007,e,a+d*.016-sd*.003,a-sd*.002]); tog.append(toggle(e,d))
zz=wl(Vector((0,0,0)))-.020; SW=Surf(wb); 
for x,(dx,ln) in((-.018,(-.010,.105)),(.018,(.012,.080))):
    p,n=SW.pt(x,zz); hard.append(lathe('eye',p+n*.0036,n,[(.0062,0),(.0062,.0012),(.0052,.0024),(.0036,.0020),(.0032,.0004),(.0001,.0003)],nk,24))
    L=[q for q,_ in overlay(S,[(x,zz,.002),(x*1.1,zz-.03,.007),(x+dx*.5,zz-ln*.6,.004),(x+dx,zz-ln,.006)],.006)]; cor.append(L); d=(L[-1]-L[-4]).normalized(); tog.append(toggle(L[-6],d)); tog.append(lathe('end',L[-1]-d*.004,d,[(.0030,0),(.0036,.002),(.0036,.010),(.0024,.0125),(.0001,.013)],G,16))
cords=tubes(cor,'cord',.0024,W,smooth=1,res=5)
# hanging webbing: a slack loop on her left thigh, one straight tail on the right
z0=wl(Vector((.06,0,0)))-.030
lp=overlay(S,[(.052,z0,.004),(.053,.86,.007),(.060,.785,.010),(.080,.738,.013),(.108,.728,.013),(.134,.762,.011),(.152,.85,.007),(.156,z0-.004,.004)],.006,n=9,k=6); web=[ribbon('web',lp,.0165,.0024,W,lift=0,sm=4)]
tl=overlay(S,[(-.070,z0,.004),(-.072,.87,.007),(-.076,.79,.010),(-.074,.715,.013),(-.080,.665,.017)],.006,n=9,k=5); web.append(ribbon('web',tl,.0165,.0024,W,lift=0,sm=4))
def slider(p,n,t,w=.025,h=.017):
    t=t.normalized(); q=t.cross(n).normalized(); c=p+n*.0035; k=[]
    for i in range(41): a=2*math.pi*i/40; f=lambda v:math.copysign(abs(v)**.45,v); k.append(c+q*(w/2*f(math.cos(a)))+t*(h/2*f(math.sin(a))))
    return [tubes([k,[c-q*w/2,c+q*w/2]],'sli',.0021,nk,smooth=0,res=5)]
for L,i in((lp,12),(lp,50),(tl,16)): hard+=slider(L[i][0],L[i][1],L[i+1][0]-L[i-1][0])
for (x,sg) in((.052,1),(.156,1),(-.070,-1)):   # anchors at the waist
    p,n=S.pt(x,z0+.004); q=ribbon('anc',overlay(S,[(x,z0+.018,.004),(x,z0+.004,.007),(x,z0-.014,.0075)],.006,n=5,k=1),.021,.003,W,lift=0,sm=1); web.append(q)
finish(o,.0028,1); O=[o,wb,gus,flp,zip_,cf,cords]+ple+weld+dart+bun+st+hard+tog+web
V={k:colour([(q,0,X[k]) for X,L in((M,[o,wb,gus,flp,cf]+ple+dart),(WB,weld+bun+[cords]+web),(TH,st),(TG,tog)) for q in L]) for k in C}
shots(O,'b_cargo',FINAL,V,extra=shoe,views=[(.60,.02,.74),(.66,.03,.15)])
