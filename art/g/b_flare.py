"""Low flare jeans. cut in rest space -> cloth sim over a shoe block -> waistband, pockets, seams, fray -> denim washes
run:  ./run.sh g/b_flare.py        ./run.sh g/b_flare.py -- final"""
import sys; sys.path.insert(0,'./g')
from _pants import *
FINAL='final' in sys.argv
load(); noarms()
def flare(p):
    x,y,z=p; s=1 if x>0 else -1; cx=s*.104
    if z<.80:                                   # a little ease on the thigh
        e=ss(.80,.66,z)*(1-ss(.50,.36,z))*.007; r=math.hypot(x-cx,y-.045); k=1+e/max(r,1e-3); x=cx+(x-cx)*k; y=.045+(y-.045)*k
    if z<.52:
        t=(.52-z)/.49; cx2=cx+s*.012*t; r=math.hypot(x-cx,y-.075); a=math.atan2(y-.075,x-cx); R0=lerp(r,.121+.007*math.cos(3*a+s*.9)+.004*math.cos(5*a+1+s),t**1.25); k=R0/max(r,1e-4)
        x,y=cx2+(x-cx)*k,.075-.012*t+(y-.075)*k; z=.52-(.52-z)*(1.462+(.045 if s>0 else 0)); z-=(x-cx2)*(.075 if s>0 else -.01)*t
        z+=.016*math.exp(-((x-cx2)/.05)**2)*t**3
    return (x,y,z)
wl=lambda p:.985-.012*math.cos(p.x*9)
o=cut('flare',[lambda p:p.z-wl(p),lambda p:-(p.z-.03)],off=.007,edit=flare,level=2); setpat(o,flare)
blk,shoe=shoeblock()
sim(o,lambda p:1 if p.z>wl(p)-.05 else 0,frames=26,shrink=-.03,bend=1.2,stiff=22,mass=.32,gap=.004,extra=blk); drop(blk)
unclip(o,.004)
# washes: slot 0 body
M={'biru':jean(['#16294a','#2c5590','#4b7fc0','#9dc0e4','#e6f1fa'],'wash_flare.png','biru'),
   'gelap':jean(['#0b1122','#19294a','#2a4270','#5c7daa','#b9cde0'],'wash_dark.png','gelap'),
   'putih':jean(['#b3b9c4','#dcdfe4','#eeeff0','#f9f9f8','#ffffff'],'wash_flare.png','putih',slub=.06)}
TH={'biru':cotton('#e08a1e','th1'),'gelap':cotton('#d98324','th2'),'putih':cotton('#c79a62','th3')}
FR={'biru':cotton('#dfeaf5','fr1'),'gelap':cotton('#a9bcd4','fr2'),'putih':cotton('#ffffff','fr3')}
D,T=M['biru'],TH['biru']; o.data.materials.append(D)
thigh=lambda p:p.z<.90
wb=patch(o,[lambda p:p.z-wl(p)-.001,lambda p:-(p.z-wl(p)+.036)],'wb',D,lift=.0015,thick=.0034)
S=Surf(o); O=[o,wb]
band=lambda q:(lambda p:p.z-(wl(p)-q)); st=[]
st+=[stitch(wb,band(q),T,lift=.0048) for q in(.0045,.0315)]
# fly: stitched J plus centre seam
st.append(stitch(o,lambda p:p.x-.024 if p.z>.925 else math.hypot(p.x+.004,p.z-.925)-.028,T,filt=lambda p:p.y<.03 and p.x>-.003 and wl(p)-.036>p.z>.885))
st.append(isoline(o,lambda p:p.x+.003,'cf',.0013,D,lift=.0036,filt=lambda p:p.y<.03 and p.z<wl(p)-.034 and p.z>.862))
# scoop pockets with a visible pocket bag edge, double stitched, and a coin pocket
def scoop(p,g=0): return ((abs(p.x)-.142)/(.060+g))**2+((p.z-wl(p)+.034)/(.060+g))**2-1
pk=lambda p:p.y<.035 and p.z<wl(p)-.036
st.append(isoline(o,lambda p:scoop(p),'pkedge',.0017,D,lift=.0036,filt=pk)); st+=[stitch(o,lambda p,g=g:scoop(p,g),T,filt=pk) for g in(.0055,.0125)]
# outseam, felled and stitched; hem
side=lambda p:p.y-(ay(p.z)-.018)
out=lambda p:abs(p.x)>.112 and p.z<wl(p)-.04 and abs(p.x)<.3
st.append(isoline(o,side,'outs',.0015,D,lift=.0034,filt=out)); st.append(stitch(o,lambda p:side(p)+.007,T,filt=out))
st.append(stitch(o,lambda p:p.z-.044,T,rad=.0011,lift=.0042,filt=fronthem))
br=chrome('#c98f4a','brass',.22); dk=chrome('#5d3a1c','brassd',.35)
riv=[rivetat(*S.pt(s*x,z),br,.0045) for s in(1,-1) for x,z in((.085,.944),(.148,.889))]
p,n=S.pt(.004,wl(Vector((0,0,0)))-.018); btn=button(p,n,br,.0115)
# belt loops
loops=[]
for x in(-.138,-.066,.068,.140):
    L=[]
    for i in range(12):
        t=i/11; q,nn=S.pt(x,wl(Vector((x,0,0)))+.004-.046*t); L.append((q+nn*(.0045+.0035*math.sin(math.pi*t)),nn))
    loops.append(ribbon('loop',L,.0125,.0026,D,lift=0,sm=2)); 
    for q in(-1,1):
        e=[(a+nn.cross(Vector((0,0,1))).normalized()*(q*.0042)+nn*.0032) for a,nn in L[1:-1]]; st.append(tubes([e],'ls',.0008,T,dash=(.005,.003)))
fr=fray(o,lambda p:p.z<.06 and p.y<ay(.03)+.012,FR['biru'],n=420,ln=(.004,.014),rad=.0007)
openback(o); finish(o,.0030,1)
O+=riv+btn+[fr]+loops+st
body=[(q,i) for q in O if q.type in('MESH','CURVE') for i,m in enumerate(q.data.materials) if m==D]; thr=[q for q in st if q.data.materials[0]==T]
V={k:colour([(q,i,M[k]) for q,i in body]+[(q,0,TH[k]) for q in thr]+[(fr,0,FR[k])]) for k in M}
shots(O,'b_flare',FINAL,V,extra=shoe,views=[(.55,0,.80),(.55,.03,-.05)])
