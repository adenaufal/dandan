"""velour zip hoodie"""
import sys; sys.path.insert(0,'./g')
from _outer import *
FINAL='final' in sys.argv
load()
HEM=.985; HB=HEM+.046; CB=.548
pkt=lambda p:max(abs(p.x)-(.108-.050*float(sst(1.085,1.150,p.z))),p.z-1.150,HB+.004-p.z)
j=jacket('velour',Z0=1.205,HEM=HEM,CUFF=.588,box=.10,t_off=.0150,s_off=.0155,open_w=.052,roll_w=.018,neck_w=.040,hemoff=.010,
  panels=[lambda p:p.z-HB,lambda p:abs(p.x)-CB if p.z>1.3 else -1,lambda p:pkt(p) if p.y<.02 else 1,lambda p:abs(p.x)-ARM if p.z>1.3 else -1],wr=.0050,wrs=.0060,seed=3,sgap=.85)
o=j.o; R=j.R; x,y,z=R.T; ax=np.abs(x); bv=topo(o)[2]
pin=np.where((z<HB)&(ax<ARM)|(ax>CB)|bv|(z>1.44)&(ax<.10),1,0)+.35*(j.zipd(R)<.012)
psim(o,pin,frames=20,shrink=-.045,bend=.5,stiff=22,mass=.25,gap=.003,bodygap=.007)
calm(o,5,.8); jfolds(o,.9); unclip(o,.006)
C={'pink':'#F58FB8','ungu':'#5B2A6E','tosca':'#7FD1D8'}
D={'pink':'#e0709f','ungu':'#46205a','tosca':'#5db6bf'}
M={k:(nap(velour(c,'v_'+k),deep=(.84,.75,.82)),cotton(D[k],'vi_'+k),ribknit(c,'vr_'+k),cotton(D[k],'vi2_'+k)) for k,c in C.items()}
slots(o,M['pink']); region(o,lambda p:(p.z<HB and abs(p.x)<ARM) or abs(p.x)>CB,2)
region(o,lambda p:p.y<.02 and pkt(p)<0,0,.0032)
ch=chrome(); g=gem('#ffffff'); gp=gem('#ffd9ec','gemp'); TM={k:cotton(D[k],'zt_'+k) for k in C}
# hood lying on the back and shoulders
NR=neckring(j,0,n=90,ang=2.42,off=.008)
def hood(u,v):
    i=u*(len(NR)-1); a=int(min(i,len(NR)-2)); f=i-a; p=NR[a][0].lerp(NR[a+1][0],f); d=NR[a][1].lerp(NR[a+1][1],f).normalized(); s=abs(2*u-1); b=1-s
    A=.040+.046*ss(0,.55,b)+.028*ss(.6,1,b); H=.020+.040*ss(.0,.35,b)+.022*ss(.6,1,b)
    if v<.42:                      # inner leaf: up out of the neckline
        t=v/.42; r=.002+A*.40*t**1.4; h=H*(1-(1-t)**2)
    else:                          # over the fold and down on the shoulder
        t=(v-.42)/.58; q=t*math.pi*.92; r=A*.40+.002+A*.60*(1-math.cos(q))/2+.012*math.sin(q); h=H*(math.cos(q)*.5+.5)**.8*1.0-(.012+.05*ss(.5,1,b))*t**2
    w=.0045*math.sin(u*31+v*9)+.004*math.sin(u*17-v*13+1); q=p+d*(r+w*min(1,v*3)); return (q.x,q.y,q.z+h+w*.7*min(1,v*3))
hd=sheet('hood',hood,150,40); T0=surf(o); RH=rest(hd); fx=poseline(RH,{'spine_03':.75,'neck_01':.25}) 
vv=np.repeat(np.linspace(0,1,40),150); uu=np.tile(np.linspace(0,1,150),40); kk=sst(.02,.40,vv)[:,None]; setp(hd,pts(hd)*(1-kk)+fx*kk)
setp(hd,relax(push(pts(hd),T0,.006),topo(hd),3)); slots(hd,[M['pink'][0],M['pink'][1]])
# hood opening edge: rib casing + drawcords
Ph=pts(hd).reshape(40,150,3); cas=tubes([Ph[17]+nrm(hd).reshape(40,150,3)[17]*.003],'casing',.0034,M['pink'][0],smooth=4)
cd=[]
for s,i in ((-1,5),(1,144)):
    a=Vector(Ph[20][i]); T1=surf(o); L=[a]; q=a.copy()
    for n in range(26):
        q=q+Vector((s*.0012*math.sin(n*.5+s),0,-.0048)); l,nn,_,_=T1.find_nearest(q); nn=-nn if nn.y>0 else nn; q=l+nn*.0065; L.append(q.copy())
    cd.append(L)
cord=tubes(cd,'cord',.0024,cotton('#ffffff','cordm'),smooth=4); tips=tubes([[L[-1],L[-1]+Vector((0,-.001,-.018))] for L in cd],'tips',.0030,ch)
Z,TP=zipper(j,ch,TM['pink'],thick=.0030)
th=cotton('#fff0f6','thv')
st=[isoline(o,lambda p:pkt(p)+.004,'pk',.0011,M['pink'][3],lift=.0035,filt=lambda p:p.y<.02),
    isoline(o,lambda p:p.z-HB-.003,'hs',.0011,M['pink'][3],lift=.003),isoline(o,lambda p:abs(p.x)-CB+.003,'cs',.0011,M['pink'][3],lift=.003,filt=lambda p:p.z>1.3),
    isoline(o,lambda p:abs(p.x)-ARM,'arm',.0014,M['pink'][3],lift=.0022,filt=lambda p:p.z>1.3)]
# rhinestones: pocket openings + crown and star on the chest
S=[]
def put(x,z,r=0): 
    l,n=at(o,x,z); S.append((l+n*.0030,n))
for s in(-1,1):
    L=[q for q in lines(o,lambda p:pkt(p)+.0105,filt=lambda p:p.y<.02 and p.z>1.083 and p.z<1.146 and p.x*s>0,lift=.0032)]
    if L:
        for q in resample(max(L,key=len),.0072): l,n,_,_=T0.find_nearest(Vector(q)); S.append((Vector(q)+n*.003 if n.y<0 else Vector(q)-n*.003,n if n.y<0 else -n))
cr=[(-.024,-.020),(-.033,.017),(-.014,-.002),(0,.029),(.014,-.002),(.033,.017),(.024,-.020),(-.024,-.020)]; Q2=[(-.033,.024),(0,.036),(.033,.024),(-.012,-.0125),(0,-.0125),(.012,-.0125)]
for (a,b),(c,d) in zip(cr,cr[1:]):
    n=max(2,round(math.hypot(c-a,d-b)/.0066))
    for i in range(n): Q2.append((a+(c-a)*i/n,b+(d-b)*i/n))
S+=motif(o,.088,1.315,Q2,.0030)
ey=[]
for L in cd: l,n,_,_=surf(hd).find_nearest(L[0]); ey.append((l+n*.0035,n if n.y<0 else -n))
eye=domes('eye',ey,.0065,ch,flat=.4)
stn=stones('rh',S,.0036,g)
lining(o,.0028,2); lining(hd,.0030,2)
O=[o,hd,cas,cord,tips,eye]+Z+st+[stn]
V=recol({k:[(o,i,M[k][i]) for i in range(4)]+[(hd,0,M[k][0]),(hd,1,M[k][1]),(cas,0,M[k][0])]+[(q,0,M[k][3]) for q in st]+[(q,0,TM[k]) for q in TP] for k in C})
save(O,'o_velour')
if FINAL: final(O,'o_velour',V)
save(O,'o_velour'); look(O,cloth.R+'bl/o/o_velour.png',w=1000,h=1050,scale=1.0,cz=1.28)
