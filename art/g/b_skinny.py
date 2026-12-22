"""Skinny jeans: low-mid rise, five pockets, contrast topstitch, whiskers, stacked wrinkles at the ankle"""
import sys; sys.path.insert(0,'./g')
from _pants import *
FINAL='final' in sys.argv
load(); noarms()
def ease(p):
    x,y,z=p; s=1 if x>0 else -1; cx=s*ax(z); cy=ay(z); e=.0035*(1-ss(.78,.86,z))+.004*(1-ss(.10,.34,z)); r=math.hypot(x-cx,y-cy); k=1+e/max(r,1e-3)
    return (cx+(x-cx)*k,cy+(y-cy)*k,z) if z<.86 else (x,y,z)
wl=lambda p:.998-.012*math.cos(p.x*9); HZ=-.012
o=cut('skinny',[lambda p:p.z-wl(p),lambda p:-(p.z-HZ)],off=.0062,edit=ease,level=2); setpat(o); unclip(o,.004)
rn=random.Random(12); L=[]
for s in(1,-1):
    z=.012
    while z<.235:      # stacks: tight at the ankle, loosening up the calf
        t=z/.235; L.append((s,z,rn.uniform(-55,55),rn.uniform(60,125),rn.uniform(-.014,.014),lerp(.0085,.012,t),lerp(.0185,.0070,t)*rn.uniform(.8,1.15))); z+=lerp(.020,.033,t)*rn.uniform(.8,1.2)
    for i in range(6): L.append((s,.455+.020*i+rn.uniform(-.004,.004),rn.choice([-68,72])+rn.uniform(-14,14),rn.uniform(45,75),rn.uniform(-.016,.016),.0070,.0052*rn.uniform(.7,1.2)))   # knee, from the sides
    for i in range(4): L.append((s,.862-.021*i+rn.uniform(-.003,.003),-38+rn.uniform(-8,8),rn.uniform(38,58),-.020-.006*i,.0068,.0036*rn.uniform(.8,1.2)))      # drag lines out of the crotch
    L.append((s,.66,60,60,.03,.010,.003)); L.append((s,.60,-60,55,-.03,.010,.003))
WR=wrinkles(L); foldattr(o,WR,110); displace(o,WR); unclip(o,.0035); relax(o,lambda p:.35,1)
def whisk(p):   # low relief for the painted whiskers
    s=1 if p.x>0 else -1; X=abs(p.x)
    if p.y>.02 or not .85<p.z<.955 or X<.02 or X>.15: return 0
    q=(p.z-.872-(X-.02)*.22)/.0185; return .0014*math.sin(q*2*math.pi)*ss(.02,.05,X)*(1-ss(.12,.15,X))*ss(.85,.865,p.z)*(1-ss(.94,.955,p.z))
displace(o,whisk)
M={'hitam':jean(['#08090c','#1d1f26','#3a3e4a','#747b8b','#b4bac6'],'wash_skinny.png','hitam',slub=.09),'merah':jean(['#4a0412','#8f0c24','#c4183a','#e65a70','#f7b1b6'],'wash_skinny.png','merah',slub=.08,gain=1.05)}
TH={'hitam':cotton('#FF3E9A','th1'),'merah':cotton('#ffd9a8','th2')}
D,T=M['hitam'],TH['hitam']; o.data.materials.append(D)
wb=patch(o,[lambda p:p.z-wl(p)-.001,lambda p:-(p.z-wl(p)+.038)],'wb',D,lift=.0015,thick=.0034); S=Surf(o); st=[]; O=[o,wb]
st+=[stitch(wb,lambda p,q=q:p.z-(wl(p)-q),T,lift=.0048,rad=.0012) for q in(.0048,.0332)]
st.append(stitch(o,lambda p:p.x-.024 if p.z>.930 else math.hypot(p.x+.004,p.z-.930)-.028,T,rad=.0012,filt=lambda p:p.y<.03 and p.x>-.003 and wl(p)-.038>p.z>.885))
cf=isoline(o,lambda p:p.x+.003,'cf',.0013,D,lift=.0036,filt=lambda p:p.y<.03 and p.z<wl(p)-.036 and p.z>.862)
def scoop(p,g=0): return ((abs(p.x)-.145)/(.066+g))**2+((p.z-wl(p)+.036)/(.052+g))**2-1
pk=lambda p:p.y<.035 and p.z<wl(p)-.038
pe=isoline(o,scoop,'pe',.0017,D,lift=.0036,filt=pk); st+=[stitch(o,lambda p,g=g:scoop(p,g),T,filt=pk,rad=.0012) for g in(.0058,.0130)]
side=lambda p:p.y-sidey(p.z); out=lambda p:abs(p.x)>ax(p.z)+.008 and p.z<wl(p)-.04 and abs(p.x)<.3
sd=isoline(o,side,'outs',.0016,D,lift=.0034,filt=out); st.append(stitch(o,lambda p:side(p)+.0075,T,filt=out,rad=.0012))
st.append(stitch(o,lambda p:p.z-(HZ+.013),T,rad=.0012,lift=.0042))
nk=chrome('#c9ced8','nickel',.16); riv=[rivetat(*S.pt(s*x,z),nk,.0045) for s in(1,-1) for x,z in((.080,.956),(.152,.910))]
btn=button(*S.pt(.004,wl(Vector((0,0,0)))-.019),nk,.0112)
loops=[]
for x in(-.136,-.062,.064,.138):
    Q=[]
    for i in range(12):
        t=i/11; q,nn=S.pt(x,wl(Vector((x,0,0)))+.004-.048*t); Q.append((q+nn*(.0045+.0035*math.sin(math.pi*t)),nn))
    loops.append(ribbon('loop',Q,.0125,.0026,D,lift=0,sm=2))
    for q in(-1,1): st.append(tubes([[a+nn.cross(Vector((0,0,1))).normalized()*(q*.0042)+nn*.0032 for a,nn in Q[1:-1]]],'ls',.0009,T,dash=(.005,.003)))
finish(o,.0026,1); O+=riv+btn+loops+[cf,pe,sd]+st
bd=[(q,0) for q in O if q.data.materials[0]==D]; th=[(q,0) for q in st]
V={k:colour([(q,i,M[k]) for q,i in bd]+[(q,i,TH[k]) for q,i in th]) for k in M}
shots(O,'b_skinny',FINAL,V,views=[(.55,0,.80),(.62,.03,.12)])
