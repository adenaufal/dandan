"""Tartan box-pleat skirt: folded pleats (three real layers), two buckled straps with D-rings, swagged chain."""
import sys; sys.path.insert(0,'./g')
from _rok import *
FINAL='final' in sys.argv
load(); rng=random.Random(8); NP=15; ZT,ZS,ZH=.960,.893,.662
PH=.5  # a face sits at centre front
fj=[dict(l=rng.uniform(-.004,.007),t=rng.uniform(-.010,.010),k=rng.uniform(-.5,.5),h=rng.uniform(-.004,.004)) for _ in range(NP)]
P=2*math.pi/NP
def base_r(th,z): return max(R0(th,z),R0(th,.90) if z<.93 else 0)+.0135+max(0,.93-z)*.36
# path of the cloth inside one period: (position, layer) ; position in fractions of the period
W=.33
def path(g):
    """list of (x, depth, s) from left fold to next left fold. x in -.5..+.5 around the face centre"""
    A=[]; e=.5-g
    for i in range(13): A.append((-e+2*e*i/12,0))
    for i in range(1,5): A.append((e-(e-(.5-W))*i/4,.5+.5*i/8))
    for i in range(1,9): A.append((.5-W+2*W*i/8,1.0+.12*math.sin(math.pi*i/8)))
    for i in range(1,4): A.append((.5+W-(W-g)*i/4,.95-.45*i/4))
    return A
nper=len(path(.01)); nu=nper*NP; nv=64
Lf=.074   # width of a pleat face in metres
V_=[]; uv=[]; RS=[]
for j in range(nv):
    t=j/(nv-1); 
    for i in range(nu+1):
        k,c=divmod(i,nper); fk=fj[k%NP]; z=ZT+(ZH+fk['h']-ZT)*t; rm=base_r((k+PH)*P-math.pi,z); op=ss(ZS+.004,ZH,z)
        # opening of the pleat: the face keeps its width while the skirt gets wider
        arc=rm*P; g=max(.006,.5-.5*Lf/arc)*ss(ZS+.02,ZS-.02,z)*.8+.006 if z<ZS+.02 else .006
        x,d=path(g)[c]; th=(k+PH+x)*P-math.pi+fk['t']*op*(1-d); dep=(.0045+.017*op)*d
        r=base_r(th,z)-dep+(1-d)*(op*(fk['l']+fk['k']*.016*x*2)+.0035*(1-(2*x)**2)*(.35+op) if d<.4 else 0)
        # soft cloth roll toward the hem
        r+=op*.003*math.sin(th*7+t*3)*(1-d)
        if i<nu: V_.append(pol(th,r,z)); RS.append(Vector((th,d,z)))
        s=(k*1.0+[0]*0+0) if 0 else 0
        uv.append((k*(Lf+4*W*.07)+ (c/12*Lf if c<=12 else Lf+(c-12)*.0105),z*1.0))
o=sheet('tart',V_,nu,nv,uv=uv)
# RS keeps (angle, layer, height) for region work
M={}
for k,f in (('merah','tar_merah'),('pink','tar_pink'),('hijau','tar_hijau')):
    m,p=base(k,.88,Sheen_Weight=.35,Sheen_Roughness=.5); t=uvtex(m,p,R+f'g/art/rok_{f}.png',(.118,.118)); K=nd(m)[1]; at_=mixc(m,ramp(m,noise(m,30,3),[(.3,0.0),(.8,.16)]),t.outputs[0],(.9,.9,.9),'MULTIPLY'); K(t.outputs[0],p.inputs['Base Color']); bump(m,p,noise(m,900,2),.22,.0009); M[k]=m
o.data.materials.append(M['merah'])
# waistband: own piece, plaid cut on the straight
WB=lambda th:.986-.008*math.cos(th)
wb=tube_skirt('band',WB,.948,lambda th,t,z:max(R0(th,z),R0(th,.955))+.0170+.0015*math.sin(math.pi*t),nu=260,nv=12); wb.data.materials.append(M['merah']); unclip(wb,.006)
blk=vinyl('#141416','strapv',rough=.28); ch=chrome('#e6eaf0','met',.12); th=cotton('#e9e2d2','thr')
S=[isoline(wb,lambda p:p.z-(WB(ang(p))-.0045),'w1',.0010,th,dash=(.0045,.0025),lift=.0022),isoline(wb,lambda p:p.z-.9535,'w2',.0010,th,dash=(.0045,.0025),lift=.0022)]
# stitched-down pleat edges
sel=lambda p:p.y<.05
bv=None
finish(o,.0014,1); finish(wb,.0020,2); T=surf(o); TW=surf(wb)
def f3(x,z):
    l,n=front(T,x,z); l2,n2=front(TW,x,z)
    if l is None or (l2 is not None and l2.y<l.y): return l2,n2
    return l,n
EN=[]
for s,x0,x1,zz in((-1,-.092,-.108,.845),(1,.088,.120,.822)):
    top=.981 if s>0 else .966; L=[]
    for i in range(34):
        t=i/33; x=x0-.012+(x1-x0)*t; z=top+(zz-top)*t; l,n=f3(x,z)
        if l is None: continue
        L.append((l,n))
    # smooth the drape: the strap bridges the pleats
    P_=np.array([p for p,_ in L]); 
    for _ in range(40): P_[1:-1]=(P_[:-2]+2*P_[1:-1]+P_[2:])/4
    dy=max(P_[i][1]-L[i][0].y for i in range(len(L))); L=[(Vector(P_[i])-Vector((0,max(0,dy)+.0025,0)),Vector((L[i][1].x*.5,-1,.05)).normalized()) for i in range(len(L))]
    S.append(ribbon('strap',L,.021,blk,.0032,dome=.001,smooth=6)); E=even(L,.004,6); n_=len(E)
    for sd in(-1,1): S.append(tubes([[p+Vector((sd*.0078,0,0))+n*.0044 for p,n in E[1:-2]]],'sst',.0009,th,dash=(.0045,.0025)))
    p,n=E[int(n_*.52)]; S.append(buckle('bk',p+n*.0045,n,.034,.027,ch,.0024)); 
    p2,n2=E[int(n_*.52)+5]; S.append(ribbon('keep',[(p2+Vector((c*.013,0,0))+n2*(.0048 if abs(c)<.9 else .001),n2) for c in np.linspace(-1,1,9)],.0075,blk,.0022,smooth=0))
    S.append(stones('eye',[(E[k][0]+E[k][1]*.0036,E[k][1]) for k in(int(n_*.52)-5,int(n_*.52)-9,int(n_*.52)+11,int(n_*.52)+15) if k<n_-3],.0030,ch))
    e,n=E[-1]; ry=min([q.y for q in (f3(e.x+a*.017,e.z-.010+b*.017)[0] for a in(-1,0,1) for b in(-1,0,1)) if q is not None]); e=Vector((e.x,min(e.y,ry-.003),e.z)); S.append(rings('dr',[(e+n*.004-Vector((0,0,.010)),n,.0155)],.0024,ch)); S.append(ribbon('lp',[(e+n*.0062+Vector((0,0,.012)),n),(e+n*.009,n),(e+n*.0085-Vector((0,0,.004)),n),(e+n*.002-Vector((0,0,.002)),n)],.0125,blk,.0022,smooth=1)); EN.append(e+n*.006-Vector((0,0,.0245)))
def swag(a,b,sag,n=40):
    L=[]
    for i in range(n+1):
        t=i/n; q=a.lerp(b,t); q.z-=sag*(1-(2*t-1)**2); l,_=f3(q.x,q.z)
        q.y=min(q.y,(l.y if l is not None else 9)-.0065); L.append(q)
    P_=np.array(L); base_=P_[:,1].copy()
    for _ in range(12): P_[1:-1,1]=(P_[:-2,1]+2*P_[1:-1,1]+P_[2:,1])/4
    P_[:,1]=np.minimum(P_[:,1],base_); return [tuple(p) for p in P_]
S.append(chain('ch1',swag(EN[0],EN[1],.062),ch,R=.0062,rad=.0017)); S.append(chain('ch2',swag(EN[0]+Vector((.002,-.004,0)),EN[1]+Vector((-.002,-.004,0)),.024),ch,R=.0048,rad=.0013))
# safety pin on the third pleat
def pin(x,z,L=.052):
    l,n=f3(x,z); d=Vector((.86,0,-.5)).normalized(); u=Vector((.5,0,.86)); yy=min(h_.y for h_ in (f3(x+d.x*L*k+u.x*e_*.010,z+d.z*L*k+u.z*e_*.010)[0] for k in np.linspace(-.62,.62,11) for e_ in(-1,0,1)) if h_ is not None); q=Vector((x,yy-.0055,z)); a=q-d*L/2; b=q+d*L/2; h=.0065
    coil=[a+u*h*math.cos(t)-d*(h*math.sin(t)) for t in np.linspace(0,math.pi,12)]; S.append(tubes([[b+u*h]+coil+[b-u*h*.8]],'pin',.0017,ch,smooth=0)); S.append(rings('pinc',[(a-d*h*.6,Vector((0,-1,0)),.0036)],.0014,ch)); S.append(plate('pinh',b+u*h*.1,Vector((0,-1,0)),.0125,.018,.0048,ch,r=.002,up=u))
pin(.146,.772)
O=[o,wb]+S
def col(k):
    def f(): o.data.materials[0]=M[k]; wb.data.materials[0]=M[k]
    return f
V={k:col(k) for k in M}; ENV=R+'g/art/rok_env_foil.png'; pix(o,'b_tartan')
if FINAL: produce(O,'b_tartan',V,ENV,.8)
else:
    save(O,'b_tartan'); studio(ENV,.8); look(O,R+'bl/o/b_tartan.png',w=900,h=800,slot='bottom',scale=.62,cx=0,cz=.84)
    V['pink'](); look(O,R+'bl/o/b_tartan2.png',w=450,h=720,slot='bottom')
