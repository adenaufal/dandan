"""white ribbed tank and a separate loose striped tie, blade off axis to the left"""
import sys; sys.path.insert(0,'./g')
from _topsb import *
load(); HEM=1.02
def nl(p):   # scoop neck between wide straps
    a=abs(p.x); f=1.383 if p.y<.045 else 1.42; return p.z-(f+.10*(a/.070)**2.7)
arm=lambda p:abs(p.x)-lerp(.142,.112,ss(1.345,1.42,p.z))
def ed(p):
    x,y,z=p
    if z<1.30: t=ss(1.30,1.20,z); k=lerp(1,max(hw(z)+.004,.112)/hw(z),t*.9); x*=k; y*=lerp(1,min(k,1.1),t)
    return(x,y,z)
o=cut('tank',[nl,arm,lambda p:-(p.z-HEM)],off=.006,level=2,edit=ed); nohand()
sim(o,lambda p:1 if p.z>1.40 else 0,frames=24,shrink=-.015,bend=.4,stiff=20,mass=.2,gap=.004,bodygap=.003); unclip(o,.0045); nohand(False); underhand(o); smooth(o,3,.5); attr(o,'wrap',wrap); smoothattr(o,'wrap',45)
def ribm(c,n=150,name='rib'):
    m,p=base(name,.88,Sheen_Weight=.3); N,K=nd(m); col=srgb(c); s=N.new('ShaderNodeSeparateXYZ'); K(attrv(m,'wrap'),s.inputs[0]); f=N.new('ShaderNodeMath'); f.operation='MULTIPLY'; f.inputs[1].default_value=2*math.pi/.0068; K(s.outputs[0],f.inputs[0]); q=N.new('ShaderNodeMath'); q.operation='SINE'; K(f.outputs[0],q.inputs[0])
    K(mixc(m,ramp(m,q.outputs[0],[(.0,0.0),(.75,1.0)]),tuple(x*.74 for x in col),col),p.inputs['Base Color']); bump(m,p,q.outputs[0],.6,.0025); return m
wm=ribm('#e3e3e0'); bd=cotton('#d6d6d2','bind'); th=cotton('#a9aaa8','th'); o.data.materials.append(wm)
E=[isoline(o,lambda p:nl(p)+.003,'nb',.0046,bd,lift=.0005,filt=lambda p:p.y<.035),isoline(o,lambda p:arm(p)+.003,'ab',.0046,bd,lift=.0005,filt=lambda p:p.z>1.30)]
E+=[isoline(o,lambda p:nl(p)+.011,'ns',.0009,th,dash=(.004,.002),lift=.003),isoline(o,lambda p:arm(p)+.0105,'as',.0009,th,dash=(.004,.002),lift=.003)]
E+=[isoline(o,lambda p,d=d:p.z-HEM-d,'hs',.0010,th,dash=(.0045,.002),lift=.003) for d in(.012,.017)]
finish(o,.0022,1)
# ---- tie. built on the posed torso: surface = skin + tank
C={'merah':('#C8102E','#111111'),'ungu':('#5B2C83','#B9E769')}
def stripe(k):
    a,b=C[k]; m,p=base('tie'+k,.38,Sheen_Weight=.12,Specular_IOR_Level=.6); N,K=nd(m); s=N.new('ShaderNodeSeparateXYZ'); K(attrv(m,'st'),s.inputs[0]); d=N.new('ShaderNodeMath'); d.operation='ADD'; K(s.outputs[0],d.inputs[0]); K(s.outputs[1],d.inputs[1]); f=N.new('ShaderNodeMath'); f.operation='MULTIPLY'; f.inputs[1].default_value=1/.031; K(d.outputs[0],f.inputs[0]); r=N.new('ShaderNodeMath'); r.operation='FRACT'; K(f.outputs[0],r.inputs[0])
    A,B=srgb(tone(a,.82)),srgb(tone(b,.8 if k=='merah' else .95)); mid=srgb({'merah':'#e9dcd2','ungu':'#e4d9f0'}[k]); rr=ramp(m,r.outputs[0],[(0,A),(.52,mid),(.565,B),(.955,mid)]); m.node_tree.nodes[rr.node.name].color_ramp.interpolation='CONSTANT'; K(rr,p.inputs['Base Color'])
    v=N.new('ShaderNodeVectorMath'); v.operation='SCALE'; v.inputs[3].default_value=1; K(attrv(m,'st'),v.inputs[0]); w=waves(m,v.outputs[0],330,'DIAGONAL'); bump(m,p,w,.25,.0009); return m
M={k:stripe(k) for k in C}; T=[]
dg=bpy.context.evaluated_depsgraph_get(); body=bpy.data.objects['Body']; tb,tt=surf(body),surf(o)
def fy(x,z):
    ys=[l.y for l,_ in(front(tb,x,z),front(tt,x,z)) if l is not None]; return min(ys) if ys else -.05
def sheet(name,V,S,nu,nv,thick=.0026,sub=2):
    F=[(j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i) for j in range(nv-1) for i in range(nu-1)]
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V],[],F); ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob)
    for nm,D in(('rest',V),('st',S)): me.attributes.new(nm,'FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array([tuple(q) for q in D],'f').ravel())
    for p in me.polygons: p.use_smooth=True
    me.materials.append(M['merah']); finish(ob,thick,sub); T.append(ob); return ob
q=min((v for v in o.data.vertices),key=lambda v:(v.co.x**2 if v.co.y<0 else 9)+(v.co.z-1.385)**2).co
KX,KZ=q.x-.004,q.z+.018; KY=fy(KX,KZ)-.016     # knot centre
def blade(name,L,w0,w1,ang,off,curl,wob,tip=.03,s0=0.0):
    """hangs from the knot along direction ang (rad, + = screen left)"""
    nu,nv=9,34; V=[];S=[]; ds=[]; ys=[]
    for j in range(nv):
        t=j/(nv-1); l=t*L; a=ang*(1-.35*t)+.05*math.sin(t*5+wob); 
        cx=KX-math.sin(ang)*l+.004*math.sin(t*4.2+wob); cz=KZ-.012-math.cos(ang)*l; ds.append((cx,cz,l,t))
        ys.append(min(fy(cx+d,cz) for d in(-.02,0,.02)))
    ys=np.array(ys)
    for j in range(nv): ys[j]=min(ys[max(0,j-3):j+4])      # drape from the bust: never fall back in sharply
    for j in range(1,nv): ys[j]=min(ys[j],ys[j-1]+.0025)
    for _ in range(6): ys[1:-1]=(ys[:-2]+2*ys[1:-1]+ys[2:])/4
    for j,(cx,cz,l,t) in enumerate(ds):
        w=lerp(w0,w1,min(1,t*1.05)**.8)
        for i in range(nu):
            u=i/(nu-1)*2-1; dz=0
            if j>nv-6: dz=-(1-abs(u))*tip*((j-(nv-6))/5)
            tw=curl*math.sin(t*3.6+wob); x=cx+u*w*math.cos(ang)*math.cos(tw); z=cz-u*w*math.sin(ang)*1+dz
            y=ys[j]-off-.0035*(1-u*u)+u*w*math.sin(tw)-.003*math.sin(t*9+wob)*(1-abs(u))*0; V.append((x,y,z)); S.append((u*w,l-dz+s0,0))
    return sheet(name,V,S,nu,nv)
blade('tail',.185,.010,.017,-.16,.005,.10,1.0,.018,.01)
blade('blade',.300,.013,.034,.20,.0125,-.16,.4,.036)
# knot: tapered four-in-hand, wider on top, slightly turned
nu,nv=25,9; V=[];S=[]
for j in range(nv):
    t=j/(nv-1); zz=.021-t*.044; r=lerp(.0235,.0135,t**.9)*(1-.35*(abs(t-.5)*2)**6); 
    for i in range(nu):
        a=i/(nu-1)*2*math.pi; x=math.cos(a)*r*(1+.05*math.sin(3*a)); y=math.sin(a)*r*.62; ca,sa=math.cos(.12),math.sin(.12); X_=x*ca+zz*sa; Z_=-x*sa+zz*ca; V.append((KX+X_,KY-.004+y,KZ+Z_)); S.append((x*1.0+.004,-zz*1.0+a*.002,0))
sheet('knot',V,S,nu,nv,.003,2)
# neck loop: loose V of folded silk from the knot over the collar bones and round the neck
bm_=bonemat('neck_01')
def loop(s):
    nu,nv=7,30; C_=[]
    for j in range(nv):
        t=j/(nv-1); a=lerp(0,math.pi*.98,t); C_.append(a)
    N0=bm_@Vector((0,.045,1.475)); V=[];S=[]; pts=[]
    for a in C_:
        k=a/math.pi; rx=.074+.014*math.sin(k*math.pi); ry=.062
        x=N0.x+s*rx*math.sin(a)**.9 if a<math.pi/2 else N0.x+s*rx*math.sin(a); y=N0.y-ry*math.cos(a); z=lerp(KZ+.012,N0.z+.030,ss(0,.62,k)**.8)
        x=lerp(KX+s*.006,x,ss(0,.14,k)); y=lerp(KY+.004,y,ss(0,.1,k))
        if a<math.pi*.30: y=min(y,fy(x,z)-.009)
        pts.append(Vector((x,y,z)))
    for _ in range(2):
        for j,p in enumerate(pts):
            l,n,_,_=tb.find_nearest(p); g=.012 if j>3 else .009
            if j>1 and (p-l).dot(n)<g: pts[j]=l+n*g
        for _k in range(5): pts[2:-1]=[(pts[j-1]+pts[j]*2+pts[j+1])/4 for j in range(2,nv-1)]
    L=0
    for j,p in enumerate(pts):
        T_=(pts[min(j+1,nv-1)]-pts[max(0,j-1)]).normalized(); l,n,_,_=tb.find_nearest(p); out=n if n.dot(Vector((p.x-N0.x,p.y-N0.y,.02)))>0 else (p-N0).normalized()
        if p.y<-.02 and j<9: p=Vector((p.x,min(p.y,fy(p.x,p.z)-.007),p.z))
        A=out.cross(T_).normalized(); B=T_.cross(A).normalized(); L+=(pts[j]-pts[j-1]).length if j else 0; w=lerp(.010,.0165,ss(0,.35,j/nv))
        for i in range(nu): u=i/(nu-1)*2-1; V.append(p+A*u*w+out*(.0045*(1-u*u))); S.append((u*w*s,L*s*1.0+.013,0))
    ob=sheet('loop',V,S,nu,nv,.0030,2)
    return ob
loop(-1); loop(1); O=[o]+E+T
def col(k):
    def f():
        for t in T: t.data.materials[0]=M[k]
    return f
V={'merah':col('merah'),'ungu':col('ungu')}
if FINAL: final(O,'t_tie',V)
else: save(O,'t_tie'); P2('t_tie',o,O)
