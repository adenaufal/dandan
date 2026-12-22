"""Bubble skirt: taffeta gathered into a wide band, volume turns under to a hidden lining, scalloped lower edge."""
import sys; sys.path.insert(0,'./g')
from _rok import *
FINAL='final' in sys.argv
load(); rng=random.Random(12)
WT=lambda th:.990-.010*math.cos(th); ZB=.930; ZL=.655
F1=[(rng.uniform(.6,1.3),n,rng.uniform(0,6.28)) for n in(23,31,37,44,52)]; F2=[(rng.uniform(.6,1.2),n,rng.uniform(0,6.28)) for n in(11,14,17,21)]
g1=lambda th:sum(a*math.sin(n*th+p) for a,n,p in F1)/2.2; g2=lambda th:sum(a*math.sin(n*th+p) for a,n,p in F2)/2.0
nu,nv=440,96; V_=[]; uv=[]
Cx=[(0,0),(.12,.040),(.30,.080),(.52,.098),(.72,.090),(.86,.058),(.94,.030),(1.0,.012)]  # out from the hull along the path
Cz=[(0,ZB+.006),(.12,.905),(.30,.850),(.52,.770),(.72,.698),(.86,.664),(.94,.665),(1.0,.700)]
ip=lambda C,t:float(np.interp(t,[c[0] for c in C],[c[1] for c in C]))
for j in range(nv):
    t=j/(nv-1); ox=sum(ip(Cx,min(1,max(0,t+d))) for d in(-.04,-.02,0,.02,.04))/5; z0=sum(ip(Cz,min(1,max(0,t+d))) for d in(-.04,-.02,0,.02,.04))/5
    for i in range(nu+1):
        th=2*math.pi*i/nu-math.pi; e=(math.exp(-(t/.16)**2)+.0); b=math.exp(-((t-1)/.24)**2); z=z0+(.010*g2(th+.2)*math.exp(-((t-.84)/.16)**2)); rr=max(R0(th,min(.95,max(z,.80))),R0(th,.90))+.011+ox+.0065*g1(th)*min(1,e*1.0+.10)*ss(0,.03,t)+(.010*g2(th)*ss(.05,.35,t)*(1-.5*b))+.006*g1(th+.1)*b
        if i<nu: V_.append(pol(th,rr,z))
        uv.append((i/nu*2.0,.93-t*.42))
o=sheet('bub',V_,nu,nv,uv=uv,restv=[Vector((v.x,v.y,.93-(k//nu)/(nv-1)*.40)) for k,v in enumerate(V_)],posefn=lambda p:skirtpose(p,legs=.6))
ZR=lambda t:.93-t*.40
noarms(lambda:sim(o,lambda p:1 if p.z>ZR(.02) or p.z<ZR(.985) else 0,frames=24,shrink=-.035,bend=1.1,stiff=30,mass=.12,gap=.004,pressure=1.3,damp=8,gravity=.3))
unclip(o,.005)
def taf(c,name):
    m,p=base(name,.43,Specular_IOR_Level=.62,Sheen_Weight=.45,Sheen_Roughness=.35); p.inputs['Base Color'].default_value=(*srgb(c),1); p.inputs['Metallic'].default_value=.12; uvn=nd(m)[0].new('ShaderNodeUVMap'); uvn.uv_map='cloth'; bump(m,p,noise(m,1,2,vec=scaled(m,uvn.outputs[0],(60,900,1))),.10,.0010); return m
m=taf('#F7B6CF','taf'); m2=taf('#F7B6CF','taf2'); th=satin('#ffffff','thr'); o.data.materials.append(m)
wb=tube_skirt('band',WT,ZB-.002,lambda th,t,z:max(R0(th,z),R0(th,.955)-.006)+.0145+.002*math.sin(math.pi*t),nu=420,nv=26); unclip(wb,.007); wb.data.materials.append(m2)
S=[isoline(wb,lambda p:p.z-WT(ang(p))+.003,'p1',.0026,m2,lift=.0008),isoline(wb,lambda p:p.z-ZB-.0010,'p2',.0028,m2,lift=.0008),isoline(wb,lambda p:p.z-WT(ang(p))+.011,'s1',.0010,th,dash=(.004,.0025),lift=.0024),isoline(wb,lambda p:p.z-ZB-.0085,'s2',.0010,th,dash=(.004,.0025),lift=.0024)]
S.append(isoline(wb,lambda p:p.x-.052,'ov',.0018,m2,lift=.0012,filt=lambda p:p.y<0))
B=[at(wb,.068,z) for z in(.970,.955,.940)]; S.append(discs('btn',[(p+n*.0016,n,.0072) for p,n in B],m2,dome=.0040)); S.append(rings('btr',[(p+n*.0018,n,.0076) for p,n in B],.0010,m2))
finish(o,.0014,1); finish(wb,.0024,2); O=[o,wb]+S
def col(c,c2,t):
    def f(): setcol(m,c); setcol(m2,c2); setcol(th,t)
    return f
V={'hitam':col('#26262f','#1d1d25','#6b6b7c'),'pink':col('#F7B6CF','#f3a6c4','#fff2f7'),'tosca':col('#4cc6e0','#3cb6d2','#dff8ff')}; pix(o,'b_bubble'); ENV=R+'g/art/rok_env_vinyl.png'
if FINAL: produce(O,'b_bubble',V,ENV,1.0)
else:
    save(O,'b_bubble'); studio(ENV,1.0)
    for k in V: V[k](); look(O,R+f'bl/o/b_bubble_{k}.png',w=700,h=620,slot='bottom',scale=.62,cx=0,cz=.84)
