"""Cuffed shorts, low waist, slash pockets, turn-ups, plaited metal belt through loops"""
import sys; sys.path.insert(0,'./g')
from _pants import *
FINAL='final' in sys.argv
load(); noarms()
HZ=.742; wl=lambda p:.990-.012*math.cos(p.x*9)
def edit(p):
    x,y,z=p; s=1 if x>0 else -1
    if z<.93:
        cx=s*ax(min(z,.86)); cy=ay(z); t=1-ss(HZ,.92,z); r=math.hypot(x-cx,y-cy); a=math.atan2(y-cy,(x-cx)*s); g=(.016+.004*math.cos(3*a+s))*t; inn=ss(-.2,-.9,math.cos(a)); k=1+g*(1-.45*inn)/max(r,1e-3); x,y=cx+s*.004*t+(x-cx)*k,cy+(y-cy)*k
    return (x,y,z)
o=cut('shorts',[lambda p:p.z-wl(p),lambda p:-(p.z-HZ-.012*ss(.05,.16,abs(p.x)))],off=.008,edit=edit,level=2); setpat(o,edit)
sim(o,lambda p:1 if p.z>wl(p)-.05 else 0,frames=16,shrink=-.035,bend=1.6,stiff=24,mass=.3,gap=.004); unclip(o,.005)
rn=random.Random(3); L=[]
for s in(1,-1):
    for i in range(5): L.append((s,.868-.017*i,-34+rn.uniform(-8,8),rn.uniform(38,60),-.024-.005*i,.0070,.0040*rn.uniform(.8,1.2)))
displace(o,wrinkles(L)); hem=lambda p:HZ+.012*ss(.05,.16,abs(p.x))
M={'krem':twill('#F6F0EA','krem'),'denim':jean(['#3f5f86','#6f95bd','#8fb2d3','#c3d8ea','#f2f7fb'],'wash_flare.png','denim')}; CU={'krem':twill('#fbf7f1','cu1'),'denim':jean(['#8ca9c6','#b9cde0','#d2e0ec','#e8f0f6','#ffffff'],None,'cu2')}
TH={'krem':cotton('#b79c74','t1'),'denim':cotton('#d98a2b','t2')}; PB={'krem':cotton('#dccfbe','pb1'),'denim':cotton('#f4efe4','pb2')}
D,U,T,Pk=[x['krem'] for x in(M,CU,TH,PB)]; o.data.materials.append(D); st=[]
wb=patch(o,[lambda p:p.z-wl(p)-.001,lambda p:-(p.z-wl(p)+.038)],'wb',D,lift=.0015,thick=.0036); st+=[stitch(wb,lambda p,q=q:p.z-(wl(p)-q),T,lift=.0050) for q in(.004,.0345)]
cuf=patch(o,[lambda p:-(p.z-hem(p)-.0004),lambda p:p.z-hem(p)-.042-.003*math.sin(p.x*30)],'cuff',U,lift=.0045,thick=.0050,bulge=.0035,bw=.020)
cut2=[isoline(cuf,lambda p,q=q:p.z-hem(p)-q,'st',.0010,T,dash=(.0062,.003),lift=.0062) for q in(.034,)]; st+=cut2
S=Surf(o); slant=lambda p:(abs(p.x)-.092)-(wl(p)-.038-p.z)*.60; sf=lambda p:p.y<.05 and .855<p.z<wl(p)-.038
pe=isoline(o,slant,'pe',.0022,D,lift=.0040,filt=sf); bagp=isoline(o,lambda p:slant(p)-.0045,'bag',.0022,Pk,lift=.0026,filt=sf); st+=[stitch(o,lambda p,g=g:slant(p)+g,T,filt=sf) for g in(.0065,.0130)]
cf=isoline(o,lambda p:p.x+.003,'cf',.0014,D,lift=.0036,filt=lambda p:p.y<.03 and .862<p.z<wl(p)-.038)
st.append(stitch(o,lambda p:p.x-.024 if p.z>.925 else math.hypot(p.x+.004,p.z-.925)-.028,T,filt=lambda p:p.y<.03 and p.x>-.003 and wl(p)-.038>p.z>.885))
side=lambda p:p.y-(ay(p.z)-.018); out=lambda p:abs(p.x)>.112 and hem(p)+.042<p.z<wl(p)-.04; sd=isoline(o,side,'outs',.0015,D,lift=.0034,filt=out); st.append(stitch(o,lambda p:side(p)+.007,T,filt=out))
nk=chrome('#d9b25a','gold2',.14); gold=[chrome('#C9A24A','gold',.16),chrome('#f0d288','goldl',.12),chrome('#a87a2c','goldd',.2)]
riv=[rivetat(*S.pt(s*x,z),nk,.0043) for s in(1,-1) for x,z in((.088,.945),(.137,.868))]
# plaited metal belt: three strands, over and under
def plait(L,closed,amp=.0082,dep=.0036,rad=.0046,per=.034,name='plait'):
    P=[p for p,_ in L]; N=[n for _,n in L]; n=len(P); d=[0]
    for i in range(1,n): d.append(d[-1]+(P[i]-P[i-1]).length)
    tot=d[-1]+((P[0]-P[-1]).length if closed else 0); cyc=round(tot/per); m=int(tot/.0022); O=[]
    dd=np.array(d+([tot] if closed else [])); PA=np.array([p[:] for p in P]+([P[0][:]] if closed else [])); NA=np.array([p[:] for p in N]+([N[0][:]] if closed else [])); t=np.linspace(0,tot,m)
    A=np.stack([np.interp(t,dd,PA[:,i]) for i in range(3)],1); B=np.stack([np.interp(t,dd,NA[:,i]) for i in range(3)],1); TT=np.gradient(A,axis=0); TT/=np.linalg.norm(TT,axis=1)[:,None]; Q=np.cross(TT,B); Q/=np.linalg.norm(Q,axis=1)[:,None]
    for k in range(3):
        ph=2*np.pi*(t/tot*cyc+k/3); X=A+Q*(amp*np.sin(ph))[:,None]+B*(dep*np.sin(2*ph))[:,None]; O.append(tubes([[Vector(x) for x in X]],name,rad,gold[k],smooth=1,res=5))
    return O
zb=lambda p:wl(p)-.019; WL=waistloop(S,zb,.0105); belt=plait(WL,True)
loops=[]
for x in(-.140,-.072,.074,.142):
    Q=[]
    for i in range(14):
        t=i/13; q,nn=S.pt(x,wl(Vector((x,0,0)))+.005-.050*t); Q.append((q+nn*(.0045+.0150*math.sin(math.pi*t)**.6),nn))
    loops.append(ribbon('loop',Q,.0135,.0026,D,lift=0,sm=1))
    for q in(-1,1): st.append(tubes([[a+nn.cross(Vector((0,0,1))).normalized()*(q*.0046)+nn*.0032 for a,nn in Q[1:-1]]],'ls',.0008,T,dash=(.005,.003)))
# buckle and hanging end
xb=.006; p,n=S.pt(xb,zb(Vector((xb,0,0)))); c=p+n*.0165; t=(S.pt(xb+.02,zb(Vector((xb+.02,0,0))))[0]-S.pt(xb-.02,zb(Vector((xb-.02,0,0))))[0]).normalized(); u=n.cross(t).normalized(); u=u if u.z>0 else -u
f=lambda v:math.copysign(abs(v)**.4,v); fr=[c+t*(.0215*f(math.cos(a)))+u*(.0195*f(math.sin(a))) for a in np.linspace(0,2*math.pi,61)]
buc=[tubes([fr],'frame',.0036,gold[1],smooth=0,res=6),tubes([[c-t*.0215,c-t*.010+n*.003,c+t*.012+n*.004,c+t*.024+n*.002]],'prong',.0024,gold[0],smooth=1,res=5)]
tail=overlay(S,[(.026,zb(Vector((.026,0,0)))-.004,.010),(.040,.925,.011),(.049,.880,.011),(.053,.838,.013),(.051,.800,.016)],.006,n=10,k=5); belt+=plait(tail,False,name='tail',per=.032); e,en=tail[-1]; d=(tail[-1][0]-tail[-4][0]).normalized()
buc.append(lathe('cap',e-d*.004,d,[(.010,0),(.0125,.002),(.0125,.007),(.0100,.010),(.0055,.013),(.0070,.017),(.0060,.022),(.0001,.025)],gold[1],24))
finish(o,.0034,1); O=[o,wb,cuf,pe,bagp,cf,sd]+st+riv+belt+loops+buc
V={k:colour([(q,0,X[k]) for X,l in((M,[o,wb,pe,cf,sd]+loops),(CU,[cuf]),(TH,st),(PB,[bagp])) for q in l]) for k in M}
shots(O,'b_shorts',FINAL,V,views=[(.55,0,.84)])
