"""Mesh-back trucker cap in rest head space: foam front panels, net sides, curved stitched brim, woven patch."""
import sys; sys.path.insert(0,'./g')
from _acc import *
load(); AF=math.radians(63); HT=.146
C={'pink':('#ff5fa2','#ffffff','#ff3d8c','#e5226f'),'biru':('#2d4a7a','#f2e9d8','#2d4a7a','#c7352b')}
def foam(c,n): 
    m,p=base(n,.80,Sheen_Weight=.55,Sheen_Roughness=.4); col=srgb(c); p.inputs['Base Color'].default_value=(*col,1); bump(m,p,noise(m,420,3,rough=.7),.30,.0016); return m
def net(c,n):
    m,p=base(n,.45,Sheen_Weight=.3); p.inputs['Base Color'].default_value=(*srgb(c),1); N,K=nd(m); t=image(m,A+'a_net.png',uvmap(m,(1/.0125,1/.0125,1)),ext='REPEAT'); K(t.outputs['Alpha'],p.inputs['Alpha']); bump(m,p,t.outputs['Alpha'],.6,.002); return m
S={k:[foam(a,'f'+k),net(b,'n'+k),cotton(c,'b'+k),printm('p'+k,A+f'a_patch_{k}.png',rough=.55),cotton(d,'r'+k),cotton('#fff6ea' if k=='pink' else '#f2e9d8','t'+k),cotton(b,'s'+k)] for k,(a,b,c,d) in C.items()}; s=S['pink']
rimz=lambda a:1.836-.028*math.sin(a)**2-(.012*ss(pi/2,pi,abs(a)) if abs(a)>pi/2 else 0)
def cs(a,t,off=0):
    f=ss(math.radians(95),math.radians(35),abs(a)); n=lerp(2.35,3.5,f); r=(max(0,1-t**n))**(1/n); ry=lerp(.186,.176,ss(pi*.6,pi*.35,abs(a))); r=r*(1+.012*math.sin(t*pi)); z0=rimz(a); z=z0+(1.836+HT-z0)*t
    p=Vector((.157*r*math.sin(a),.012-ry*r*math.cos(a)-.010*t*f*r*0,z))
    if off:
        e=1e-3; d1=cs(a+e,t)-cs(a-e,t); d2=cs(a,min(.9999,t+e))-cs(a,max(0,t-e)); p=p+d1.cross(d2).normalized()*off
    return p
def panel(name,a0,a1,mat,off,nu,ends=.997):
    nv=44; ts=[ends*math.sin(pi/2*j/(nv-1))**.92 for j in range(nv)]; V=[];UV=[]
    L=0
    for j,t in enumerate(ts):
        if j: L+=(cs(0,t)-cs(0,ts[j-1])).length
        for i in range(nu): a=lerp(a0,a1,i/(nu-1)); V.append(cs(a,t,off)); UV.append((a*.165*max(.35,(1-t**3)**.33),L))
    F=[(j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i) for j in range(nv-1) for i in range(nu-1)]; return mesh(name,V,F,mat,uv=UV)
O=[panel('foam',-AF,AF,s[0],.003,90),panel('netL',AF,pi,s[1],.0,70),panel('netR',-pi,-AF,s[1],.0,70)]
so=O[0].modifiers.new('so','SOLIDIFY'); so.thickness=.005; so.offset=-1
line=lambda a,off,t0=0,t1=.985,n=60:[cs(a,t0+(t1-t0)*math.sin(pi/2*i/n)**.95,off) for i in range(n+1)]
# seams: centre welt with twin stitching, taped joins between foam and net, back tapes
O.append(tubes([line(0,.0030)],'welt',.0011,s[4])); O.append(tubes([line(q,.0034) for q in(-.026,.026)],'twin',.0008,s[5],dash=(.0048,.0026)))
def tape(a,m,w=.011):
    P=line(a,.0042); N=[(cs(a,.02+.95*math.sin(pi/2*i/60)**.95,.01)-cs(a,.02+.95*math.sin(pi/2*i/60)**.95)).normalized() for i in range(61)]; return sweep('tape',P,N,w,.0018,m,widthf=lambda f:1-.6*f)
O+=[tape(a,s[2]) for a in(-AF,AF)]+[tape(a,s[6],.008) for a in(-math.radians(120),math.radians(120))]
O.append(tubes([line(a+d,.0056) for a in(-AF,AF) for d in(-.020,.020)],'tst',.0007,s[5],dash=(.004,.0024)))
# bottom band
aa=np.linspace(-pi,pi,181)[:-1]; P=[cs(a,.045,.0030) for a in aa]; N=[(cs(a,.045,.01)-cs(a,.045)).normalized() for a in aa]; O.append(sweep('band',P,N,.017,.0022,s[2],closed=True))
O.append(tubes([[cs(a,.045,.0046)+Vector((0,0,.0052)) for a in np.linspace(-AF*1.05,AF*1.05,90)]],'bst',.0008,s[5],dash=(.0048,.0026)))
# brim
BA=math.radians(67); L0=.094
def brim(u,w):
    a=u*BA; r=cs(a,.0,.001); d=w*L0*max(.0,math.cos(u*pi/2))**.62; x=r.x*(1+.10*w*math.cos(u*pi/2)); y=r.y-d; z=1.836-1.42*x*x-.30*d-.6*d*d; return Vector((x,y,z-.001))
nu,nv=101,22; V=[brim(math.sin((i/(nu-1)*2-1)*pi/2),j/(nv-1)) for j in range(nv) for i in range(nu)]; F=[(j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i) for j in range(nv-1) for i in range(nu-1)]
b=mesh('brim',V,F,s[2]); fixn(b); q=b.modifiers.new('so','SOLIDIFY'); q.thickness=.0052; q.offset=0; O.append(b)
O.append(tubes([[brim(math.sin((i/120*2-1)*pi/2*.985),1) for i in range(121)]],'bedge',.0034,s[2]))
O.append(tubes([[brim(math.sin((i/120*2-1)*pi/2*.93),w)+Vector((0,-.0006,.0033)) for i in range(121)] for w in(.18,.34,.50,.66,.82,.93)],'brow',.0008,s[5],dash=(.005,.0026)))
# patch: follows the crown, thick merrowed edge
PW,PH=.152,.0857; zc=1.9035; pn,pm=41,25
def pt(x,z,off): t=(z-1.836)/HT; a=x/.172; r=cs(a,t); a=a*(abs(x)/max(1e-6,abs(r.x)) if abs(x)>1e-4 else 1); return cs(a,t,off)
V=[pt((i/(pn-1)-.5)*PW,zc+(.5-j/(pm-1))*PH,.0066) for j in range(pm) for i in range(pn)]; pa=mesh('patch',V,[(j*pn+i,j*pn+i+1,(j+1)*pn+i+1,(j+1)*pn+i) for j in range(pm-1) for i in range(pn-1)],s[3],uv=[(i/(pn-1),1-j/(pm-1)) for j in range(pm) for i in range(pn)]); fixn(pa)
pp=pa.data.materials[0]
for k in S: 
    N_,K_=nd(S[k][3]); t=[n for n in N_ if n.type=='TEX_IMAGE'][0]; K_(t.outputs['Alpha'],N_['Principled BSDF'].inputs['Alpha']); K_(waves(S[k][3],uvmap(S[k][3]),34,'DIAGONAL'),bump(S[k][3],N_['Principled BSDF'],t.outputs['Alpha'],.18,.001).inputs['Height'])
O.append(pa); Rr=rrect(PW-.002,PH-.002,.0100,8); Rr=resample(np.c_[np.vstack([Rr,Rr[:1]]),np.zeros(len(Rr)+1)],.004); O.append(tubes([[pt(x,zc+z,.0066) for x,z,_ in Rr]],'merrow',.0023,s[4],smooth=1))
bt=puff('btn',ell(.022,.022,30),.007,s[2],back=.2); xf(bt,frame(cs(0,.997)+Vector((0,.010,.001)),(0,-.05,1),up=Vector((0,-1,0)))); O.append(bt)
xf(O,Matrix.Translation((0,.012,1.83))@Matrix.Rotation(math.radians(5),4,'Z')@Matrix.Rotation(math.radians(2.0),4,'Y')@Matrix.Translation((0,-.012,-1.83))); xf(O,HEAD())
run(O,'a_cap',{k:swapper(S,k,O) for k in S},[dict(w=760,h=640,scale=.50,cx=.03,cz=1.86),dict(w=500,h=800)],wearing=() if FINAL else ('t_hair',))
