"""Wide headband over the hair: gathered jersey / satin / polka cotton with an off-centre wrap knot."""
import sys; sys.path.insert(0,'./g')
from _acc import *
load(); C0=Vector((0,.02,1.785)); tau=math.radians(47); U=Vector((0,-math.sin(tau),math.cos(tau))); X=Vector((1,0,0)); NP=X.cross(U); FK=103
def jersey(c,n):
    m,p=base(n,.80,Sheen_Weight=.35); N,K=nd(m); u=uvmap(m); w=waves(m,u,95,'Y'); K(mixc(m,ramp(m,w,[(.1,0.0),(.6,1.0)]),tuple(x*.80 for x in srgb(c)),srgb(c)),p.inputs['Base Color']); bump(m,p,w,.35,.0014); return m
def polka(n): m=printm(n,A+'a_polka.png',rough=.62,scale=(1/.030,1/.030,1),ext='REPEAT'); return m
S={'putih':[jersey('#dcdcdf','j'),cotton('#a9adb6','tj')],'tosca':[satin('#2aa7bd','sa'),cotton('#1b7f92','ts')],'polka':[polka('po'),cotton('#ffffff','tp')]}; s=S['putih']; O=[]
wid=lambda f:lerp(.010,.090,(ss(-7,58,f)*ss(187,122,f))**.8)*(1-.46*math.exp(-((f-FK)/11)**2))
rad={}
def R_(f,w):
    e=math.radians(f); d=X*math.cos(e)+U*math.sin(e); c=C0+NP*w; k=(round(f,2),round(w,4))
    if k not in rad:
        try: rad[k]=headray(d,c)[0]
        except TypeError: rad[k]=None
    return c,d,rad[k]
nu,nv=240,33; F0,F1=-5,185; Rg=np.zeros((nv,nu)); W_=np.zeros((nv,nu)); Fs=np.linspace(F0,F1,nu); Ds=[]
for i,f in enumerate(Fs):
    for j in range(nv): w=((j/(nv-1))-.5)*wid(f); W_[j,i]=w; c,d,r=R_(f,w); Rg[j,i]=r if r else np.nan
for j in range(nv): q=~np.isnan(Rg[j]); Rg[j]=np.interp(Fs,Fs[q],Rg[j][q])
for _ in range(14): Rg[:,1:-1]=(Rg[:,:-2]+2*Rg[:,1:-1]+Rg[:,2:])/4; Rg[1:-1]=(Rg[:-2]+2*Rg[1:-1]+Rg[2:])/4
hs=np.array([hairsurf(X*math.cos(math.radians(f))+U*math.sin(math.radians(f)),C0) if 5<f<175 else 0 for f in Fs]); hs=np.maximum(Rg[16]+.033,np.minimum(hs-.004,Rg[16]+.056))
for _ in range(40): hs[1:-1]=(hs[:-2]+2*hs[1:-1]+hs[2:])/4
HS=hs-Rg[16]; HS=np.array([lerp(.004,h,ss(-5,30,f)*ss(185,150,f)) for h,f in zip(HS,Fs)])
V=[];UVs=[]
for j in range(nv):
    for i,f in enumerate(Fs):
        v=j/(nv-1)*2-1; g=math.exp(-((f-FK)/20)**2); e=math.radians(f); d=X*math.cos(e)+U*math.sin(e); amp=.0026+.0056*g
        off=HS[i]+.010*(1-abs(v)**3)+amp*math.sin(v*(8.5+2.5*math.sin(f*.021))+.8*math.sin(f*.05)+1.1)+.0032*math.sin(v*4+f*.09)*(1-g)+.007*g*(1-v*v)
        V.append(C0+NP*(W_[j,i]+.0035*math.sin(f*.045))+d*(Rg[j,i]+off)); UVs.append((math.radians(f)*.17,(j/(nv-1))*.082))
b=mesh('band',V,[(j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i) for j in range(nv-1) for i in range(nu-1)],s[0],uv=UVs); fixn(b); so=b.modifiers.new('so','SOLIDIFY'); so.thickness=.0040; so.offset=0; su=b.modifiers.new('su','SUBSURF'); su.levels=1; su.render_levels=1; O.append(b)
NN=[v.normal.copy() for v in b.data.vertices]; sg=1 if NN[nu*16+120].dot(U)>0 else -1
for row in(2,nv-3): O.append(tubes([[Vector(V[row*nu+i])+NN[row*nu+i]*sg*.0028 for i in range(nu)]],'hem',.0008,s[1],dash=(.0045,.0025)))
# wrap knot: a gathered loop over the band
e=math.radians(FK); d=X*math.cos(e)+U*math.sin(e); tt=(-X*math.sin(e)+U*math.cos(e)); K0=C0+d*(Rg[16,int((FK-F0)/(F1-F0)*(nu-1))]+HS[int((FK-F0)/(F1-F0)*(nu-1))]); KV=[];KU=[]; ku,kv=41,29
for j in range(kv):
    for i in range(ku):
        a=lerp(-1.75,1.75,i/(ku-1)); t=(j/(kv-1))*2-1; tw=.020*(1+.30*abs(math.sin(a))**2)*(1-.10*math.cos(a*2)); fold=.0026*math.sin(t*7.5+a*1.6)+.0013*math.sin(t*14-a)
        r1,r2=.033,.0290; edge=(1-abs(t)**3.2); h=(r2*(.62+.38*edge)+fold)*math.cos(a); z=(r1*(.86+.14*edge)+fold)*math.sin(a)
        KV.append(K0+NP*z+d*h+tt*(t*tw+.007*math.sin(a))); KU.append((t*.02+.3,a*.034+.2))
k=mesh('knot',KV,[(j*ku+i,j*ku+i+1,(j+1)*ku+i+1,(j+1)*ku+i) for j in range(kv-1) for i in range(ku-1)],s[0],uv=KU); fixn(k); so=k.modifiers.new('so','SOLIDIFY'); so.thickness=.004; so.offset=0; su=k.modifiers.new('su','SUBSURF'); su.levels=1; su.render_levels=1; O.append(k)
# two short ends that stand up from the knot
for q,(dx,dz,ln,wd) in enumerate(((-.62,-.78,.066,.040),(.45,-.89,.054,.034))):
    ax=(tt*dx+NP*dz).normalized(); sd=d.cross(ax); LV=[];LU=[]; n1,n2=22,15
    for j in range(n1):
        f=j/(n1-1); w=wd*(.30+.70*math.sin(min(1,f*1.25)*pi/2))*math.sqrt(max(.0,1-max(0,(f-.72)/.28)**2.2)); w=max(w,.004)
        for i in range(n2): t=i/(n2-1)*2-1; LV.append(K0+d*(.012+.018*math.sin(f*2.2)+.0042*math.sin(t*4.2+q)*(1-.4*f)-.007*t*t)+ax*(.012+ln*f)+sd*(t*w/2)); LU.append((t*wd/2+q*.05,ln*f))
    o=mesh('end',LV,[(j*n2+i,j*n2+i+1,(j+1)*n2+i+1,(j+1)*n2+i) for j in range(n1-1) for i in range(n2-1)],s[0],uv=LU); fixn(o); so=o.modifiers.new('so','SOLIDIFY'); so.thickness=.0036; so.offset=0; su=o.modifiers.new('su','SUBSURF'); su.levels=1; su.render_levels=1; O.append(o)
xf(O,HEAD())
run(O,'a_band',{k:swapper(S,k,O) for k in S},[dict(w=760,h=700,scale=.52,cx=.03,cz=1.80),dict(w=500,h=800)],wearing=() if FINAL else ('t_hair',))
