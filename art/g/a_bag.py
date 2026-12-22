"""Baguette bag hooked in the fingers of her left hand: soft body, patent/satin/foil flap, abstract butterfly buckle, short strap with D-rings."""
import sys; sys.path.insert(0,'./g')
from _acc import *
import hair
load(); h=handpos('l'); rng=np.random.default_rng(4)
W_,H_,D_=.232,.122,.058
def crinkle(o,a,f,seed=0):
    N=[v.normal.copy() for v in o.data.vertices]; from mathutils import noise as mn
    for v,n in zip(o.data.vertices,N): v.co+=n*a*(mn.noise(Vector((v.co.x*f,v.co.y*f+seed,v.co.z*f*.55)))+.4*mn.noise(v.co*f*2.7))
def gather(o,a):   # soft pleats that fan down from the flap
    N=[v.normal.copy() for v in o.data.vertices]
    for v,n in zip(o.data.vertices,N): t=ss(.05,-.03,v.co.z); v.co+=n*a*t*ss(-.062,-.048,v.co.z)*math.sin(v.co.x*(330-900*(v.co.z+.03))+.8*math.sin(v.co.z*60))*(1 if abs(v.co.x)<W_*.46 else .3)
fine=lambda o:(active(o),o.modifiers.new('s','SUBSURF'),setattr(o.modifiers['s'],'levels',2),bpy.ops.object.modifier_apply(modifier='s'))
S={}; sil=y2k('#e4e9f0','silver',.09); 
mats={'marun':(velour('#5c0c20','furbase'),vinyl('#7d1029','patent',rough=.1),vinyl('#5a0a1c','strapm',rough=.16),y2k('#f3c777','gold',.10)),
      'pink':(satin('#ee8db6','satinp'),satin('#f19cc0','satinp2'),vinyl('#d9558f','strapp',rough=.2),sil),
      'perak':(y2k('#c9d3de','foil',.20,.12,.15),y2k('#d5dee8','foil2',.15,.10,.12),y2k('#aeb9c6','straps',.2,.16),y2k('#f3c777','gold2',.10))}
body={}
for k in mats:
    b=box('body',W_,H_,D_,.024,mats[k][0],bulge=.017,taper=.95); fine(b)
    if k=='pink': gather(b,.0021)
    if k=='perak': crinkle(b,.0046,36)
    if k=='marun': crinkle(b,.003,28)
    setrest(b); body[k]=b
m0=mats['marun']
# flap: sheet from the back edge over the top, down the front, with a slightly dipped curved edge
def flap(u,v):
    x=(u-.5)*W_*1.03; e=1-abs(2*u-1)**6; L=.040+.013*math.cos((u-.5)*pi)**2; r=.024; yb=D_/2+.008; q=v*(.045+r*pi/2+L)
    dep=(.017*max(0,1-(2*u-1)**2))
    if q<.045: y=yb-.012-q*(2*yb-.028)/.045*1.0; z=H_/2+.0045+.003*math.sin(pi*q/.045)
    elif q<.045+r*pi/2: a=(q-.045)/r; y=-(yb-.016)-r*math.sin(a)*.62; z=H_/2+.0045-r*(1-math.cos(a))
    else: t=(q-.045-r*pi/2)/L; y=-(yb-.001)-dep*t**.8*.95-.003; z=H_/2+.0045-r-t*L
    return (x*(1-.03*(1-e)),y,z)
nu,nv=49,30; V=[flap(i/(nu-1),j/(nv-1)) for j in range(nv) for i in range(nu)]; F=[(j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i) for j in range(nv-1) for i in range(nu-1)]
fl=mesh('flap',V,F,m0[1]); fixn(fl); FL={}
for k in mats:
    q=fl.copy(); q.data=fl.data.copy(); link(q); q.data.materials[0]=mats[k][1]; NN=[v.normal.copy() for v in q.data.vertices]
    from mathutils import noise as mn
    for i,v in enumerate(q.data.vertices):
        g_=ss(1,.75,(i//nu)/(nv-1)); c_=v.co
        if k=='pink': v.co+=NN[i]*g_*.0034*math.sin(c_.x*62+c_.z*85+1.5*math.sin(c_.x*21))
        if k=='perak': v.co+=NN[i]*g_*.0062*(mn.noise(Vector((c_.x*34,c_.y*34,c_.z*24)))+.5*mn.noise(c_*78))
    FL[k]=q
bpy.data.objects.remove(fl)
for fl in FL.values():
  so=fl.modifiers.new('so','SOLIDIFY'); so.thickness=.0045; so.offset=0
  bv=fl.modifiers.new('b','BEVEL'); bv.width=.0016; bv.segments=2; bv.limit_method='ANGLE'; su=fl.modifiers.new('su','SUBSURF'); su.levels=1; su.render_levels=1
edge=[Vector(flap(i/80,1)) for i in range(81)]; side=lambda s:[Vector(flap(0 if s<0 else 1,j/60)) for j in range(25,61)]
pip=tubes([side(-1)[:-1]+edge+side(1)[::-1][1:]],'piping',.0021,m0[2])
def inset(u0,d): return [Vector(flap(u0,j/60)) for j in range(27,57)]
stl=[Vector(flap(.045+.91*i/80,.945))+Vector((0,-.0031,0)) for i in range(81)]; sl=[Vector(flap(.045,j/80))+Vector((0,-.0031,0)) for j in range(48,76)]; sr=[Vector(flap(.955,j/80))+Vector((0,-.0031,0)) for j in range(48,76)]
th=cotton('#e9b7a8','thr'); st=tubes([sl+stl+sr[::-1]],'stitch',.0008,th,dash=(.0042,.0022))
# buckle: abstract butterfly plate, wings cut out, raised rim and stones
bz=.010; by=-(D_/2+.017+.0135); w=.082
P=[wing(WU,w,1),wing(WL,w,1),wing(WU,w,-1),wing(WL,w,-1)]
def shr(Q,c,k): c=np.array(c); return c+(Q-c)*k
bu=[shape('bk',[P[i],shr(P[i],c,.52)],.007,.0016,m0[3]) for i,c in enumerate(((.0225,.019),(.0190,-.0130),(-.0225,.019),(-.0190,-.0130)))]
bu.append(puff('bkb',ell(.0095,.050,24),.0062,m0[3],(0,0),back=1)); xf(bu[-1],Matrix.Translation((0,-.003,.003)))
bu.append(tubes([[(s*.0015,-.004,.026),(s*.007,-.005,.036),(s*.015,-.005,.040)] for s in(1,-1)],'ant',.0014,m0[3])); bu.append(balls('antb',[((s*.0155,-.005,.0402),.0024,0) for s in(1,-1)],[m0[3]]))
gm=gem('#fff0f6','bgem'); bu.append(gems('bg',[((s*.0225,-.0005,.019),(0,-1,0),.0068) for s in(1,-1)]+[((s*.0190,-.0005,-.0130),(0,-1,0),.0048) for s in(1,-1)],.005,gm))
tab=shape('tab',[rrect(.026,.044,.010)],.005,.0014,m0[2]); xf(tab,Matrix.Translation((0,.006,-.012))); bu.append(tab)
xf(bu,Matrix.Translation((0,by,bz)))
# D-rings and strap
O=list(body.values())+list(FL.values())+[pip,st]+bu; rx=.098; rings=[]
for s in(-1,1):
    t=np.linspace(0,2*pi,40); lp=[(s*rx+.0105*math.cos(a),0,H_/2+.014+(.0115*math.sin(a) if math.sin(a)>0 else .006*math.sin(a))) for a in t]; rings.append(tubes([lp],'ring',.0021,m0[3],smooth=0)); lo=box('loop',.018,.020,.010,.003,m0[2]); xf(lo,Matrix.Translation((s*rx,0,H_/2+.004))); rings.append(lo)
O+=rings; top=.118
path=[Vector((-rx*math.cos(t)**1 if True else 0,0,H_/2+.024+(top)*math.sin(t)**.72)) for t in np.linspace(.0,pi,91)]
N=[Vector((p.x*1.2,0,p.z-H_/2+.01)).normalized() for p in path]
strap=sweep('strap',path,N,.0165,.0048,m0[2]); O.append(strap); 
rv=[(path[i]+N[i]*.0026,N[i]) for i in(4,8,82,86)]; O.append(tubes([[p+Vector((0,q*.0062,0))+n*.0027 for p,n in zip(path[3:-3],N[3:-3])] for q in(-1,1)],'sst',.0006,th,dash=(.004,.002)))
O.append(balls('riv',[(p+Vector((0,-.0085,0)),.0034,0) for p,_ in rv],[m0[3]]))
# fur: clumped fibres on the maroon body only
b=body['marun']; me=b.data; A_=np.array([p.area for p in me.polygons]); pick=rng.choice(len(A_),26000,p=A_/A_.sum()); co=np.array([v.co for v in me.vertices]); no=np.array([v.normal for v in me.vertices]); Pc=[];Nc=[]
for i in pick:
    if me.polygons[i].center.z>(.012 if abs(me.polygons[i].normal.x)<.6 else .040): continue
    q=list(me.polygons[i].vertices); w_=rng.dirichlet(np.ones(len(q))); Pc.append(w_@co[q]); Nc.append(w_@no[q])
Pc=np.array(Pc); Nc=np.array(Nc); Nc/=np.linalg.norm(Nc,axis=1,keepdims=True); ng=700; Pg=Pc[:ng]; kk=((Pc[:,None,:]-Pg[None])**2).sum(-1).argmin(1); sw=rng.normal(0,1,(ng,3))*.35
t=np.linspace(0,1,8)[None,:,None]; L=(.0135*rng.uniform(.6,1.15,len(Pc)))[:,None,None]; D=Nc+sw[kk]*.8+np.array([0,0,-.55]); D-=Nc*np.minimum(0,(D*Nc).sum(1,keepdims=True))*1.2; D/=np.linalg.norm(D,axis=1,keepdims=True)
C=Pc[:,None,:]+D[:,None,:]*t*L+(Pg[kk]+Nc[:]*0-Pc)[:,None,:]*t*.55+np.array([0,0,-.004])*t**2*1.2+rng.normal(0,.0008,(len(Pc),1,3))*t
fur=hair.obj('fur',C,.00042,.00012,hl=(rng.random(len(Pc))<.35)*1.0); fur.data.materials.append(hair.material('furm',srgb('#7a1029'),srgb('#c23a5c'),rough=.35,rad=.5)); O.append(fur)
g=(h['index_01']+h['middle_01'])/2; xf(O,pose((g.x+.034,g.y+.012,g.z-.045-H_/2-.024-top+.012),(0,4,20)))
def col(k):
    def f():
        for q,o in body.items(): o.hide_render=q!=k; FL[q].hide_render=q!=k
        fur.hide_render=k!='marun'; a=mats[k]
        for o in O:
            if o.type=='CURVES' or o in body.values() or o in FL.values(): continue
            for i,m in enumerate(o.data.materials):
                for M_ in mats.values():
                    if m in M_[1:]: o.data.materials[i]=a[M_.index(m)]; break
        setcol(th,{'marun':'#e9b7a8','pink':'#ffffff','perak':'#5f6b7a'}[k]); setcol(gm,{'marun':'#ffd9e6','pink':'#ffffff','perak':'#8fd3ff'}[k])
    return f
run(O,'a_bag',{k:col(k) for k in mats},[dict(w=640,h=640,scale=.44,cx=.29,cz=.755),dict(w=500,h=800)])
