"""Vinyl A-line mini: yoke seam, exposed centre zip with ring puller, two grommet tabs, wide stitched hem."""
import sys; sys.path.insert(0,'./g')
from _rok import *
FINAL='final' in sys.argv
load(); rng=random.Random(3)
WT=lambda th:.984-.010*math.cos(th); ZH=lambda th:.662+.006*math.sin(th+.8)
yoke=lambda p:p.z-(.893-.022*math.cos(ang(p)*2))
# standing folds of stiff PVC: a few broad ones, born at the yoke
FO=[(a+rng.uniform(-.09,.09),rng.uniform(.11,.17),rng.uniform(.6,1.3)) for a in np.linspace(-2.9,2.9,13)]
def rf(th,t,z):
    s=max(0,.94-z); r=max(R0(th,z),R0(th,.90)*ss(1.0,.90,z) if z<1.0 else 0)+.012+.006*abs(math.sin(th))
    r+=s*(.44+.05*math.cos(th*2)); k=ss(.90,.72,z)
    for a,w,h in FO:
        d=(th-a+math.pi)%(2*math.pi)-math.pi; r+=k*.012*h*math.exp(-(d/w)**2)
    if abs(th)<.25: r-=k*.006*math.exp(-(th/.10)**2)
    return r
o=tube_skirt('vin',WT,ZH,rf,nu=300,nv=84,panels=[yoke])
noarms(lambda:sim(o,lambda p:1 if p.z>.955 else 0,frames=11,shrink=0,bend=14,stiff=60,mass=.2,gap=.004,gravity=.12))
unclip(o,.004)
# crinkles: short sharp dents across the hip and at the fold roots
r=rest(o); N=[v.normal.copy() for v in o.data.vertices]
CR=[(rng.uniform(-1.4,1.4),rng.uniform(.74,.94),rng.uniform(.08,.20),rng.uniform(.0035,.007),rng.uniform(-.5,.5)) for _ in range(26)]
for i,p in enumerate(r):
    a=ang(p)
    if abs(a)>1.7: continue
    d=0
    for ca,cz,L,w,sl in CR:
        u=(a-ca)/L
        if abs(u)<1: q=(p[2]-cz-sl*(a-ca)*.10)/w; d-=.0019*math.exp(-q*q)*(1-u*u)**2
    o.data.vertices[i].co+=N[i]*d
o.data.update(); V=o.data.vertices
m=vinyl('#101216','pvc',rough=.10); o.data.materials.append(m); region(o,lambda p:yoke(p)>0,0,.0012)
ch=chrome('#eef2f6','zip',.10); blk=plastic('#14161a','tape',rough=.4); th=plastic('#101216','thr',rough=.3)
S=[]
S.append(isoline(o,yoke,'yk',.0017,m,lift=.0010))
S.append(isoline(o,lambda p:yoke(p)-.007,'yk1',.0010,th,dash=(.0055,.0025),lift=.0030)); S.append(isoline(o,lambda p:yoke(p)+.007,'yk2',.0010,th,dash=(.0055,.0025),lift=.0026))
hem=lambda p:p.z-ZH(ang(p))
S.append(isoline(o,lambda p:hem(p)-.030,'hm1',.0011,th,dash=(.0055,.0025),lift=.0026)); S.append(isoline(o,lambda p:hem(p)-.0385,'hm2',.0011,th,dash=(.0055,.0025),lift=.0026))
S.append(isoline(o,lambda p:hem(p)-.003,'he',.0024,m,lift=.0002)); S.append(isoline(o,lambda p:p.z-WT(ang(p))+.004,'wt',.0026,m,lift=.0010)); S.append(isoline(o,lambda p:p.z-WT(ang(p))+.026,'wt2',.0010,th,dash=(.0055,.0025),lift=.0030))
for a in(-.62,.62): S.append(isoline(o,lambda p,a=a:ang(p)-a-(.0),'pr',.0012,m,lift=.0014,filt=lambda p,a=a:p.y<.03 and yoke(p)<0))
# zip
f=lambda p:p.y<0
zl=linepts(o,lambda p:p.x-.0006,f,.0042)
if zl[0][0].z<zl[-1][0].z: zl=zl[::-1]
S.append(ribbon('tape',zl,.022,blk,.0010)); zz=[(p+n*.0014,n) for p,n in zl]; S.append(teeth('teeth',zz,ch,step=.0056,w=.0062,h=.0034,d=.0032))
for s in(-1,1): S.append(isoline(o,lambda p,s=s:p.x-s*.0125,'zs',.0020,m,lift=.0022,filt=f)); 
for s in(-1,1): S.append(isoline(o,lambda p,s=s:p.x-s*.0195,'zt',.0010,th,dash=(.0055,.0025),lift=.0028,filt=f))
E=even(zl,.004); p,n=E[7]; S.append(plate('slider',p+n*.0055,n,.0125,.017,0.0050,chrome('#8f99a6','sl',.18))); q=p+n*.0095-Vector((0,0,.012)); S.append(rings('pullr',[(q-Vector((0,0,.0155)),(n+Vector((.10,0,.1))).normalized(),.0135)],.0022,chrome('#aab3bf','slr',.15))); S.append(plate('pull',q+Vector((0,0,.0045)),n,.0055,.013,.0022,ch))
# grommet tabs
for s in(-1,1):
    L=linepts(o,lambda p,s=s:p.x-s*(.083+(.985-p.z)*.10),lambda p:p.y<.01 and .855<p.z<WT(ang(p))-.006,.0030)
    if L[0][0].z<L[-1][0].z: L=L[::-1]
    L=[(p+n*.0012,n) for p,n in L]; S.append(ribbon('tab',L,.031,m,.0032,point=.010,dome=.0012)); E=even(L,.004); k=len(E); G=[E[int(k*c)] for c in(.40,.74)]
    S.append(rings('grom',[(p+n*.0046,n,.0076) for p,n in G],.0024,ch)); S.append(discs('hole',[(p+n*.0032,n,.0062) for p,n in G],cotton('#050608','hol')))
    p,n=E[int(k*.12)]; S.append(discs('snap',[(p+n*.0036,n,.0042)],ch,dome=.002))
    e=[(p+(n.cross(Vector((0,0,1)))).normalized()*c*.0128+n*.0044,n) for c in(1,) for p,n in E[1:-3]]; e2=[(p-(n.cross(Vector((0,0,1)))).normalized()*.0128+n*.0044,n) for p,n in E[1:-3]]
    S.append(tubes([[p for p,_ in e],[p for p,_ in e2]],'tst',.0009,th,dash=(.005,.0025)))
finish(o,.0022,2); O=[o]+S
def col(c,t,tp,rg):
    def f():
        setcol(m,c); setcol(th,t); setcol(blk,tp); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=rg
    return f
V={'hitam':col('#101216','#5a6270','#0a0b0d',.10),'putih':col('#d2dae4','#77849a','#20242c',.12),'pink':col('#FF3B7F','#ffb3cd','#17181d',.11)}
ENV=A=R+'g/art/rok_env_vinyl.png'; pix(o,'b_vinyl')
if FINAL: produce(O,'b_vinyl',V,ENV,1.15)
else:
    save(O,'b_vinyl'); studio(ENV,1.15)
    for k in V: V[k](); look(O,R+f'bl/o/b_vinyl_{k}.png',w=700,h=620,slot='bottom',scale=.62,cx=0,cz=.84)
