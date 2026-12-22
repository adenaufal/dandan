"""Jersey tunic: boat neck, kimono sleeves, giant circle print, 8 cm elastic belt with a chrome disc, gathered skirt part."""
import sys; sys.path.insert(0,'./g')
from _rok import *
FINAL='final' in sys.argv
load(); rng=random.Random(31); ZC=1.090; ZH=lambda th:.690+.006*math.sin(th*2+1); XS=.335
bn=lambda p:min(p.z-(lerp(1.436,1.462,ss(-.02,.05,p.y))+.10*abs(p.x)),(.108-abs(p.x))*1.2)
def ed(p):
    x,y,z=p; a=abs(x); s=1 if x>0 else -1; w=ss(.10,.155,a)
    if w>0 and z>1.19:
        lo=ss(1.432,1.375,z); dr=(.085*(1-ss(.16,XS,a))+.030)*w*lo; z-=dr; y=.055+(y-.055)*(1+.45*w*(1-.4*ss(.2,XS,a))); z+=.006*w*(1-lo)
    b=math.exp(-((p[2]-1.185)/.032)**2)*(1-w); an=ang(p); return (x+.017*b*math.sin(an),y-.017*b*math.cos(an),z-.010*b)
o=cut('tunic',[bn,lambda p:-(p.z-ZC),lambda p:abs(p.x)-XS],off=.009,level=2,edit=ed)
G=[(rng.uniform(.6,1.3),n,rng.uniform(0,6.28)) for n in(19,26,33)]; G2=[(rng.uniform(.6,1.2),n,rng.uniform(0,6.28)) for n in(7,10,13)]
g1=lambda th:sum(a*math.sin(n*th+p) for a,n,p in G)/1.8; g2=lambda th:sum(a*math.sin(n*th+p) for a,n,p in G2)/1.8
def rf(th,t,z,r0):
    s=max(0,1.04-z); r=max(R0(th,z)+.012,(R0(th,.90)+.012) if z<.90 else 0,R0(th,1.07)+.010+s*.30)+max(0,.92-z)*.11; return r+.0028*g1(th)*ss(.02,.16,t)*(1-ss(.25,.6,t))+.007*g2(th)*ss(.15,.8,t)
extend(o,ZC,ZH,rf,nv=100)
# the print stays round: rest coordinates of the skirt part without its ripples
ra=o.data.attributes['rest'].data
for q in ra:
    p=Vector(q.vector)
    if p.z<ZC-.003: th=ang(p); s_=1.04-p.z; q.vector=pol(th,max(R0(th,max(p.z,.90))+.012,R0(th,1.07)+.010+max(0,s_)*.30)+max(0,.92-p.z)*.11,p.z)
def pin(p): return 1 if (1.05<p.z<1.125 and abs(p.x)<.2) or (p.z>1.415 and abs(p.x)<.13) else 0
bodymask(lambda p:abs(p.x)>.42 and p.z>1.2); sim(o,pin,frames=24,shrink=-.004,bend=1.0,stiff=20,mass=.17,gap=.004,gravity=.7); body=bpy.data.objects['Body']; body.modifiers.remove(body.modifiers['hide']); relax(o,lambda p:ss(1.19,1.23,p.z)*(1-ss(1.35,1.38,p.z))*(1-ss(.125,.16,abs(p.x)))*(1-ss(.03,.06,p.y)),90); unclip(o,.0055)
def jer(k):
    m,p=base(k,.80,Sheen_Weight=.35,Sheen_Roughness=.45); decal(m,p,R+f'g/art/rok_circ_{k}.png',(-.42,.66,.42,1.50),frontonly=False); bump(m,p,waves(m,restco(m),420,'X'),.12,.0006); return m
C={'tosca':('#35B5C9','#F2F7E1','#123f4e'),'oranye':('#F58A3C','#5A3524','#3c2116'),'hijau':('#8DC63F','#FFFFFF','#23292b')}
M={k:jer(k) for k in C}; o.data.materials.append(M['tosca']); pc=cotton('#35B5C9','pc'); th=cotton('#F2F7E1','th'); S=[]
D=dict(dash=(.0045,.0025),lift=.0022)
S.append(isoline(o,lambda p:bn(p)+.0025,'nk',.0030,pc,lift=.0004)); S+=[isoline(o,lambda p,q=q:bn(p)+q,'ns',.0010,th,**D) for q in(.011,.0155)]
S.append(isoline(o,lambda p:abs(p.x)-XS+.0025,'cf',.0028,pc,lift=.0002,filt=lambda p:p.z>1.3)); S+=[isoline(o,lambda p,q=q:abs(p.x)-XS+q,'cs',.0010,th,filt=lambda p:p.z>1.3,**D) for q in(.013,.0175)]
S.append(isoline(o,lambda p:p.z-ZH(ang(p))-.0025,'hm',.0026,pc,lift=.0002)); S+=[isoline(o,lambda p,q=q:p.z-ZH(ang(p))-q,'hs',.0010,th,**D) for q in(.016,.0205)]
S.append(isoline(o,lambda p:p.y-.056,'sh',.0013,pc,lift=.0008,filt=lambda p:p.z>1.42 and .11<abs(p.x)<XS-.01))
# keep everything under the belt flat
for v,p in zip(o.data.vertices,rest(o)):
    k=ss(1.030,1.05,p[2])*(1-ss(1.122,1.140,p[2]))
    if k>0 and abs(p[0])<.2: q=pol(ang(p),R0(ang(p),p[2])+.0125,p[2]); v.co=v.co.lerp(near(q,pol(ang(p),R0(ang(p),p[2]),p[2])),k)
o.data.update(); finish(o,.0018,1)
# belt
BT,BB=1.128,1.046
bel=tube_skirt('belt',BT,BB,lambda th,t,z:R0(th,z)+.0245+.0025*math.sin(math.pi*t),nu=300,nv=22); unclip(bel,.0165)
eb,p=base('elastic',.72,Sheen_Weight=.3); u=nd(eb)[0].new('ShaderNodeUVMap'); u.uv_map='cloth'; w=waves(eb,u.outputs[0],62,'Y'); eb['c']=0; N,K=nd(eb); rc=N.new('ShaderNodeRGB'); rc.name='RC'; dk=mixc(eb,1.,rc.outputs[0],(.55,.55,.55),'MULTIPLY'); K(mixc(eb,ramp(eb,w,[(.1,0.0),(.6,1.0)]),dk,rc.outputs[0]),p.inputs['Base Color']); bump(eb,p,w,.6,.0022)
bel.data.materials.append(eb); S+=[isoline(bel,lambda p,q=q:p.z-q,'be',.0026,eb,lift=.0006) for q in(BT-.002,BB+.002)]
finish(bel,.0026,1); TB=surf(bel); CX_,CZ_=.012,1.086; ch=chrome('#eef2f6','ch',.07); ch2=chrome('#c6d0da','ch2',.24); en=plastic('#35B5C9','enam',rough=.1)
l,n=front(TB,CX_,CZ_); n=Vector((n.x*.6,-1,.03)).normalized(); c=l+n*.004
S+=[discs('disc',[(c,n,.0470)],ch,dome=.0085,n=72,thick=.004),rings('dr',[(c+n*.0035,n,.0465)],.0036,ch,n=80),rings('dr2',[(c+n*.0100,n,.0290)],.0022,ch,n=64),discs('dc',[(c+n*.0095,n,.0175)],en,dome=.0055,n=56,thick=.002),rings('dr3',[(c+n*.0125,n,.0180)],.0020,ch,n=56)]
for sg in(-1,1):   # metal loops that hold the elastic
    x=CX_+sg*.056; L=[(q[0]+q[1]*.0030,q[1]) for q in (front(TB,x,z) for z in np.linspace(BT-.003,BB+.003,14))]; S.append(ribbon('lp',L,.0125,ch2,.0036,dome=.002))
O=[o,bel]+S
def col(k):
    a,b,c_=C[k]
    def f(): o.data.materials[0]=M[k]; setcol(pc,a); setcol(th,b); setcol(en,{'tosca':'#0f6f86','oranye':'#fff0cf','hijau':'#2f7a3a'}[k]); eb.node_tree.nodes['RC'].outputs[0].default_value=(*srgb(c_),1)
    return f
V={k:col(k) for k in C}; V['tosca'](); pix(o,'d_tunic'); ENV=R+'g/art/rok_env_foil.png'
if FINAL: produce(O,'d_tunic',V,ENV,.9)
else:
    save(O,'d_tunic'); studio(ENV,.9); look(O,R+'bl/o/d_tunic.png',w=1000,h=1150,slot='dress',scale=1.05,cx=.0,cz=1.10); V['oranye'](); look(O,R+'bl/o/d_tunic2.png',w=560,h=900,slot='dress')
