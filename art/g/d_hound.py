"""Houndstooth babydoll dress: puff sleeves with cuffs, V-neck with white placket, empire sash with tied bow, gathered A-line, white hem band."""
import sys; sys.path.insert(0,'./g')
from _rok import *
FINAL='final' in sys.argv
load(); rng=random.Random(21); ZE=1.190; ZH=lambda th:.690+.005*math.sin(2*th+.5)
def neck(p):
    zb=lerp(1.368,1.462,ss(-.01,.05,p.y)); k=lerp(1.22,.25,ss(-.01,.05,p.y)); return min(p.z-(zb+k*abs(p.x)),(.086-abs(p.x))*1.2)
bod=cut('bod',[neck,lambda p:-(p.z-(ZE-.012)),lambda p:abs(p.x)-.158],off=.010,level=2,edit=lambda p:(p.x,p.y-.006*math.exp(-((p.z-1.29)/.05)**2) if p.y<.02 else p.y,p.z))
seal(bod); relax(bod,bustmask,30); unclip(bod,.007); cyluv(bod,.150)
T=(.036,.036)
def cl(c,img,name):
    m,p=base(name,.84,Sheen_Weight=.22); t=uvtex(m,p,R+f'g/art/rok_{img}.png',(.084,.084)); nd(m)[1](t.outputs[0],p.inputs['Base Color']); bump(m,p,noise(m,850,2),.12,.0007); return m
M={'hijau':cl('','hound_hijau','h1'),'koral':cl('','hound_koral','h2'),'biru':cl('','hound_biru','h3')}
W={'hijau':'#dfe9e6','koral':'#f3e4cf','biru':'#e2e8f1'}
wt=cotton('#eef4f2','wt'); wt2=satin('#eef4f2','sash'); H=M['hijau']; bod.data.materials.append(H)
# gathered skirt hung from the empire seam
G=[(rng.uniform(.6,1.3),n,rng.uniform(0,6.28)) for n in(29,37,43,53)]; G2=[(rng.uniform(.6,1.2),n,rng.uniform(0,6.28)) for n in(9,13,17,20)]
g1=lambda th:sum(a*math.sin(n*th+p) for a,n,p in G)/2; g2=lambda th:sum(a*math.sin(n*th+p) for a,n,p in G2)/2
def rf(th,t,z):
    s=ZE-z; r=max(R0(th,ZE)+.010+s*(.33+.05*math.cos(2*th)),R0(th,z)+.014); return r+.0050*g1(th)*(1-ss(.0,.45,t))+.015*g2(th)*ss(.02,.8,t)
hb=lambda p:p.z-ZH(ang(p))-.078
sk=tube_skirt('sk',ZE+.004,ZH,rf,nu=420,nv=110,panels=[hb]); 
noarms(lambda:sim(sk,lambda p:1 if p.z>ZE-.008 else 0,frames=22,shrink=-.01,bend=2.2,stiff=34,mass=.14,gap=.004,gravity=.3)); unclip(sk,.006)
# fabric length around is longer than the hip: scale uv so the check stays square
u=sk.data.uv_layers['cloth']
for l in u.data: l.uv=(l.uv[0]*1.32,l.uv[1])
sk.data.materials.append(H); sk.data.materials.append(wt); region(sk,lambda p:hb(p)<0,1,.0012)
# puff sleeves around the arm axis (rest T-pose)
SL=[]; S=[]; body=bpy.data.objects['Body']; rb=rest(body)
def armr(x):
    P=rb[(np.abs(rb[:,0]-x)<.008)&(rb[:,2]>1.33)&(rb[:,2]<1.50)]; c=(P.min(0)+P.max(0))/2; return c,(P.max(0)-P.min(0))/2
for sg in(1,-1):
    X0,X1=.128,.232; nu,nv=170,44; V_=[]; uv=[]; ph=rng.uniform(0,6)
    sgth=lambda a:sum(math.sin(n*a+ph*n) for n in(13,19,25))/2.2
    c0,r0=armr(sg*.150); c1,r1=armr(sg*X1)
    for j in range(nv):
        t=j/(nv-1); x=X0+(X1-X0)*t; cy=lerp(c0[1],c1[1],t); cz=lerp(c0[2],c1[2],t); ry=lerp(max(r0[1],.042),r1[1],ss(0,.6,t)); rz=lerp(max(r0[2],.050),r1[2],ss(0,.6,t)); pf=.036*math.sin(math.pi*min(1,t*1.0))**.55
        for i in range(nu+1):
            a=2*math.pi*i/nu; up=max(0,math.cos(a)); q=.0035*sgth(a)*(1-.55*math.sin(math.pi*t)); xx=x+.012*up*(1-t)*0-.018*(1-up)*0
            if i<nu: V_.append((sg*xx,cy+(ry+.007+pf*(.85+.15*up)+q)*math.sin(a)*sg,cz+(rz+.007+pf*(.75+.45*up)+q)*math.cos(a)))
            uv.append((i/nu*.40,t*.15))
    s=sheet('slv',[Vector(v) for v in V_],nu,nv,uv=uv,posefn=near)
    sim(s,lambda p:1 if abs(p.x)<X0+.012 or abs(p.x)>X1-.005 else 0,frames=16,shrink=-.06,bend=.6,stiff=22,mass=.12,gap=.003,pressure=.8,gravity=.6); unclip(s,.005); s.data.materials.append(H); SL.append(s)
    cf=cut('cuff',[lambda p:abs(p.x)-.254,lambda p:-(abs(p.x)-.226),lambda p:-(p.x*sg)],off=.0085,level=2); seal(cf); cf.data.materials.append(wt); SL.append(cf); unclip(cf,.006)
    S.append(isoline(cf,lambda p:abs(p.x)-.2285,'cp',.0024,wt,lift=.001)); S.append(isoline(cf,lambda p:abs(p.x)-.2515,'cp',.0024,wt,lift=.001))
    f=at(cf,sg*.240,1.418); S.append(discs('cb',[(f[0]+f[1]*.003,f[1],.0058)],wt,dome=.002))
th=cotton('#b9c9c0','thr'); st=lambda o,fn,**k:isoline(o,fn,'st',.0010,th,dash=(.0045,.0025),lift=k.pop('lift',.0024),**k)
for s in SL[1::2]: S+= [st(s,lambda p,q=q:abs(p.x)-q) for q in(.2335,.2465)]
S+= [st(sk,lambda p:hb(p)+.006,lift=.0036),st(sk,lambda p:p.z-ZH(ang(p))-.010,lift=.0036),isoline(sk,hb,'pip',.0018,wt,lift=.0016)]
NL={sg:linepts(bod,lambda p:neck(p)+.0095,lambda p,sg=sg:p.x*sg>-.001,.0030) for sg in(-1,1)}
finish(bod,.0022,1); finish(sk,.0018,1); [finish(s,.0016,1) for s in SL]; 
TB=surf(bod)
def strip(xz,w,m,lift=.0022,**k):
    L=[]
    for x,z in xz:
        l,n=front(TB,x,z)
        if l is not None: L.append((l+n*lift,n))
    return ribbon('plk',L,w,m,.0030,**k),L
# white placket: two collar bands along the V and a buttoned front
for sg in(-1,1):
    L=[(p,n) for p,n in NL[sg]]; b=ribbon('col',L,.021,wt,.0032,smooth=5,dome=.0008); S.append(b); L=even(L,.004,5)
    for q in(-1,1): S.append(tubes([[p+n*.0042+((L[min(i+1,len(L)-1)][0]-L[max(i-1,0)][0]).normalized().cross(n))*q*.0074 for i,(p,n) in enumerate(L)]],'ps',.0009,th,dash=(.004,.0025)))
b,L=strip([(0,z) for z in np.linspace(1.366,ZE,30)],.027,wt,lift=.0034); S.append(b)
for q in(-1,1): S.append(tubes([[p+n*.0044+Vector((q*.0102,0,0)) for p,n in L[2:]]],'ps',.0009,th,dash=(.004,.0025)))
btn=plastic('#4f8a5e','btn',rough=.2); BP=[L[int(len(L)*c)] for c in(.14,.38,.62,.86)]; S.append(discs('bt',[(p+n*.0042,n,.0062) for p,n in BP],btn,dome=.0010)); S.append(rings('btr',[(p+n*.0056,n,.0052) for p,n in BP],.0010,btn))
# armhole piping
S+= [isoline(bod,lambda p:abs(p.x)-.140,'ah',.0020,H,lift=.002,filt=lambda p:p.z>1.40)]
# sash
sf=lambda th,t,z:R0(th,z)+.0215+.0035*math.sin(math.pi*t)+.0016*math.sin(t*15+th*2)
sa=tube_skirt('sash',lambda th:ZE+.030,lambda th:ZE-.022,sf,nu=220,nv=26); unclip(sa,.016); sa.data.materials.append(wt2); finish(sa,.0022,1); S.append(sa)
TT=surf(sa); TK=surf(sk); l,n=front(TT,-.040,ZE+.002)
B=bow('bow',l+Vector((0,-.007,0)),Vector((n.x*.5,-1,0)).normalized(),wt2,w=.092,h=.064,d=.026,tails=((-.020,.300,.035),(.022,.345,.040)),tilt=7,knot=.021,surfT=TK,rng=rng,tw=.040); S+=B
O=[bod,sk]+SL+S; HO=[(q,i) for q in O for i,mm in enumerate(q.data.materials) if mm==H]
def col(k,c,t):
    def f():
        for q,i in HO: q.data.materials[i]=M[k]
        setcol(wt,W[k]); setcol(wt2,W[k]); setcol(btn,c); setcol(th,t)
    return f
V={'hijau':col('hijau','#4f8a5e','#a9c4b2'),'koral':col('koral','#D65A4A','#e0b8a4'),'biru':col('biru','#3F78C4','#aebfdc')}; pix(sk,'d_hound'); ENV=R+'g/art/rok_env_vinyl.png'
if FINAL: produce(O,'d_hound',V,ENV,.8)
else:
    save(O,'d_hound'); studio(ENV,.8); look(O,R+'bl/o/d_hound.png',w=900,h=1150,slot='dress',scale=1.05,cx=.01,cz=1.10); V['koral'](); look(O,R+'bl/o/d_hound2.png',w=560,h=900,slot='dress')
