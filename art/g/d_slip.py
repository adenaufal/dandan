"""Bias satin party dress: soft V neck with lace band, spaghetti straps with sliders, spiral pull folds, slanted knee hem with lace inset."""
import sys; sys.path.insert(0,'./g')
from _rok import *
FINAL='final' in sys.argv
load(); rng=random.Random(9); ZC=1.06
ZH=lambda th:.500-.085*math.sin(th-.25)
def top(p): 
    f=1.372+.046*ss(.015,.085,abs(p.x))-.05*max(0,abs(p.x)-.10); return p.z-lerp(f,1.300,ss(-.005,.05,p.y))
o=cut('slip',[top,lambda p:-(p.z-ZC),lambda p:abs(p.x)-.152],off=.009,level=2,edit=lambda p:(p.x,p.y-.007*math.exp(-((p.z-1.285)/.05)**2)*(1 if p.y<.02 else 0),p.z))
def rf(th,t,z,r0):
    s=max(0,.90-z); hl=max(R0(th,z),R0(th,.86)*.985 if z<.86 else 0)+.010; r=hl+s*(.105+.02*math.cos(2*th))
    d=th*5+z*17; k=ss(.12,.75,t); r+=k*(.012*math.sin(d)+.007*math.sin(th*9+z*24+1.3))+.0035*ss(.02,.2,t)*(1-ss(.4,.7,t))*math.sin(th*6+z*55); return r
extend(o,ZC,ZH,rf,nv=120,posefn=lambda p:skirtpose(p,legs=.85,zb=.50))
noarms(lambda:sim(o,lambda p:1 if p.z>1.04 else 0,frames=24,shrink=-.02,bend=.25,stiff=16,mass=.24,gap=.004)); relax(o,bustmask,70); unclip(o,.0055)
# pull folds from bust and hip: long tapered diagonal ridges
r=rest(o); N=[v.normal.copy() for v in o.data.vertices]
PF=[(-.95,1.255,.9,-.34,.0040,.007),(-.75,1.215,1.0,-.30,.0036,.006),(-.55,1.17,1.1,-.33,.0036,.006),(-.8,1.12,1.3,-.30,.0040,.007),(-.7,1.065,1.4,-.28,.0040,.007),(-.6,1.01,1.4,-.27,.0044,.008),(-.7,.95,1.5,-.30,.0044,.009),(-.5,.90,1.5,-.32,.0040,.009),(-1.0,1.03,.8,-.35,.0030,.006),(-.9,.85,1.5,-.34,.0046,.010),(-.8,.79,1.6,-.36,.0046,.011),(-1.1,.74,1.4,-.36,.0040,.010),(-.2,1.19,.7,.25,.0028,.006),(.1,.98,.9,-.40,.0034,.007)]
for i,p in enumerate(r):
    a=ang(p); d=0
    if abs(a)>1.6 or p[2]>1.29: continue
    for a0,z0,L,sl,h,w in PF:
        u=(a-a0)/L
        if 0<u<1: d+=h*math.exp(-((p[2]-z0-sl*(a-a0)*.42)/(w*(.6+.8*u)))**2)*math.sin(math.pi*u)**.8
    o.data.vertices[i].co+=N[i]*d
o.data.update()
slope=lambda p:p.z-ZH(ang(p))
def mat_(c,lc,name):
    m,p=base(name,.43,Specular_IOR_Level=.55,Sheen_Weight=.45,Sheen_Roughness=.4,Anisotropic=.5); p.inputs['Metallic'].default_value=.18; N,K=nd(m); u=N.new('ShaderNodeUVMap'); u.uv_map='lace'; t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(R+'g/art/rok_lace.png',check_existing=True); K(u.outputs[0],t.inputs[0]); lm=attr(m,'lacem')
    base_=mixc(m,lm,srgb(c),tuple(x*.50 for x in srgb(c))); f=op(m,'MULTIPLY',t.outputs['Alpha'],op(m,'GREATER_THAN',lm,.5)); K(mixc(m,f,base_,srgb(lc)),p.inputs['Base Color']); K(op(m,'ADD',.43,op(m,'MULTIPLY',lm,.35)),p.inputs['Roughness']); K(op(m,'SUBTRACT',.18,op(m,'MULTIPLY',lm,.18)),p.inputs['Metallic'])
    h=op(m,'ADD',op(m,'MULTIPLY',f,1.),op(m,'MULTIPLY',noise(m,420,2),.05)); bump(m,p,h,.6,.0014); return m
CC={'lilac':('#c1b1f0','#fbf8ff'),'mint':('#93cdc2','#f8fffb'),'gelap':('#2B1735','#b98ad0')}
M={k:mat_(a,b,k) for k,(a,b) in CC.items()}; tr={k:satin(a,k+'t') for k,(a,b) in CC.items()}; lt={k:cotton(b,k+'l') for k,(a,b) in CC.items()}
o.data.materials.append(M['lilac'])
# two lace zones: along the neckline and a slanted inset above the hem
me=o.data; uv=me.uv_layers.new(name='lace'); H0,H1=.070,.150
def zone(p):
    if p.z>1.2: q=-top(p); return (p.x/.105 if p.y<.05 else ang(p)*.12/.105,1-q/.050) if q<.050 else None
    q=slope(p); return (ang(p)*.23/.145,(q-H0)/(H1-H0)) if H0<q<H1 else None
def lm(p): 
    if p.z>1.2: return ss(.0515,.0485,-top(p))
    q=slope(p); return ss(H0-.002,H0+.002,q)*(1-ss(H1-.002,H1+.002,q))
vattr(o,'lacem',lm)
for f in me.polygons:
    for k in f.loop_indices:
        p=Vector(r[me.loops[k].vertex_index]); hi=p.z>1.2; a=ang(p); q=-top(p) if hi else slope(p)
        if not hi and f.center.y>.1 and a<0: a+=2*math.pi
        uv.data[k].uv=((p.x/.105) if hi else a*.23/.145,(1-q/.050) if hi else (q-H0)/(H1-H0))
t0=tr['lilac']; l0=lt['lilac']; S=[]
S.append(isoline(o,lambda p:top(p)+.002,'e1',.0024,t0,lift=.0006)); S.append(isoline(o,lambda p:abs(p.x)-.150,'e2',.0022,t0,lift=.0004,filt=lambda p:p.z>1.2))
S.append(isoline(o,lambda p:top(p)+.050,'l1',.0016,l0,lift=.0012,filt=lambda p:p.z>1.24 and p.y<.05)); S+=[isoline(o,lambda p,q=q:slope(p)-q,'l2',.0017,l0,lift=.0012) for q in(H0,H1)]
S.append(isoline(o,lambda p:slope(p)-.0025,'hm',.0020,t0,lift=.0002)); S.append(isoline(o,lambda p:slope(p)-.012,'hs',.0010,l0,dash=(.004,.0025),lift=.0018))
# bust seam under the cups
S.append(isoline(o,lambda p:p.z-(1.232+.012*math.cos(abs(p.x)*40)),'us',.0016,t0,lift=.0010,filt=lambda p:p.y<.05))
S.append(isoline(o,lambda p:p.x-.002,'cf',.0014,t0,lift=.0008,filt=lambda p:p.y<0 and 1.236<p.z<1.325))
b=cut('src',[lambda p:-(p.z-1.25),lambda p:p.z-1.52,lambda p:abs(p.x)-.16],off=.0045,level=2); SX=.086
for sg in(-1,1):
    L=linepts(b,lambda p,sg=sg:p.x-sg*SX,lambda p:p.z>(1.400 if p.y<.03 else 1.285),.001); S.append(ribbon('strap',L,.0085,t0,.0022))
    E=even(L,.004); E=E if E[0][0].y<E[-1][0].y else E[::-1]; gd=chrome('#e8edf3','sl',.12); S.append(plate('sld',E[9][0]+E[9][1]*.0042,E[9][1],.0135,.0075,.0030,gd,up=(E[10][0]-E[8][0]).normalized())); S.append(rings('slr',[(E[2][0]+E[2][1]*.002,E[2][1],.0062)],.0014,gd))
bpy.data.objects.remove(b)
finish(o,.0016,1); T=surf(o)
# little bow at the V
l,n=front(T,0,1.366); S+=bow('b',l+Vector((0,-.001,0)),Vector((0,-1,.1)).normalized(),t0,w=.024,h=.018,d=.007,tails=((-.005,.036,.012),(.006,.044,.012)),tilt=5,knot=.0065,surfT=T,rng=rng,tw=.009)
O=[o]+S; sw=[(q,i) for q in O for i,mm in enumerate(q.data.materials) if mm in(M['lilac'],t0,l0)]; wh=[('m' if q.data.materials[i]==M['lilac'] else 't' if q.data.materials[i]==t0 else 'l') for q,i in sw]
def col(k):
    def f():
        for (q,i),w in zip(sw,wh): q.data.materials[i]={'m':M,'t':tr,'l':lt}[w][k]
    return f
V={k:col(k) for k in CC}; pix(o,'d_slip'); ENV=R+'g/art/rok_env_vinyl.png'
if FINAL: produce(O,'d_slip',V,ENV,1.)
else:
    save(O,'d_slip'); studio(ENV,1.); look(O,R+'bl/o/d_slip.png',w=900,h=1250,slot='dress',scale=1.25,cx=.01,cz=.96); V['mint'](); look(O,R+'bl/o/d_slip2.png',w=560,h=900,slot='dress'); V['gelap'](); look(O,R+'bl/o/d_slip3.png',w=560,h=900,slot='dress')
