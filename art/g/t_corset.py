"""rose brocade corset top: boned panels, striped ground with small roses, picot trim, dipped front hem, straps"""
import sys; sys.path.insert(0,'./g')
from _topsb import *
load()
nl=lambda p:(1.362+.012*math.exp(-((abs(p.x)-.066)/.034)**2)-.004*math.exp(-(p.x/.02)**2) if p.y<.03 else lerp(1.362,1.30,ss(.03,.07,p.y)))
top=lambda p:p.z-nl(p)
hemz=lambda p:1.062-.050*math.exp(-(p.x/.045)**2)*(1 if p.y<.02 else 0)-.006*ss(.05,.12,abs(p.x))
side=lambda p:abs(p.x)-.140
s_=lambda p:p.x/hw(p.z)
BN=(.20,.53,.86); BW=.0021
def of(p):
    d=min(abs(abs(s_(p))-b) for b in BN)*hw(p.z) if p.y<.02 else .1; return .008+.0035*ss(.0036,.0020,d)
def ed(p):
    x,y,z=p
    if y<.03 and 1.20<z: y-=.004*math.exp(-((z-1.30)/.05)**2)*math.exp(-(x/.03)**2)     # bridge between the cups
    return(x,y,z)
o=cut('corset',[top,lambda p:-(p.z-hemz(p)),side],off=.008,offf=of,level=3,edit=ed,panels=[lambda p,b=b,d=d,q=q:q*s_(p)-b-d/hw(p.z) for b in BN for d in(-BW,BW) for q in(-1,1)])
unclip(o,.005); smooth(o,3,.4); underhand(o); smooth(o,1,.4); attr(o,'wrap',wrap); smoothattr(o,'wrap',30)
C={'krem':('#EBDCD8','#A64B73','#c9849b'),'hitam':('#1A1A1F','#C0244F','#8f1f40')}
def broc(k):
    m,p=base('broc'+k,.42,Sheen_Weight=.4,Specular_IOR_Level=.6); N,K=nd(m); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/.080,1/.080,1); mp.inputs['Location'].default_value=(.256,.12,0); K(attrv(m,'wrap'),mp.inputs[0])
    t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(ART+f'rose_{k}.png',check_existing=True); K(mp.outputs[0],t.inputs[0]); K(t.outputs[0],p.inputs['Base Color'])
    h=N.new('ShaderNodeTexImage'); h.image=bpy.data.images.load(ART+'rose_h.png',check_existing=True); h.image.colorspace_settings.name='Non-Color'; K(mp.outputs[0],h.inputs[0]); bump(m,p,h.outputs[0],.55,.0014); return m
M={k:broc(k) for k in C}; tr=satin('#A64B73','trim'); o.data.materials.append(M['krem']); bo=satin('#c07a92','bone'); o.data.materials.append(bo)
region(o,lambda p:p.y<.05 and min(abs(abs(s_(p))-b) for b in BN)*hw(p.z)<BW,1,.0006)
E=[]
for b in BN:
    E+=[isoline(o,lambda p,b=b,d=d:abs(s_(p))-b-d/hw(p.z),'bone',.0011,tr,lift=.0034,filt=lambda p:p.y<.05) for d in (-BW,BW)]
def edge(fn,nm):
    t=isoline(o,fn,nm,.0040,tr,lift=.0014); E.append(t); P=[]
    for L in curvepts(t): P+=[Vector(q) for q in resample(L,.0078)]
    return P
A=edge(lambda p:top(p)+.002,'topband'); B_=edge(lambda p:p.z-hemz(p)-.002,'hemband')
P=[q+Vector((0,-.001,.0048)) for q in A]+[q+Vector((0,-.001,-.0048)) for q in B_]; E.append(beads('picot',P,.0033,tr))
b=cut('strapsrc',[lambda p:-(p.z-1.27),lambda p:p.z-1.52,lambda p:abs(p.x)-.16],off=.004,level=2); unclip(b,.004); smooth(b,3)
sx=lambda p:abs(p.x)-(.094 if p.y>.05 else lerp(.082,.094,ss(1.36,1.45,p.z)))
sf=lambda p:p.z>(1.362 if p.y<.03 else 1.29)
b2=[isoline(b,lambda p,d=d:sx(p)-d,'strap',.0026,tr,lift=.0,filt=sf) for d in(-.0035,0,.0035)]; bpy.data.objects.remove(b); E+=b2
# small satin bow at the centre of the neckline
q,n=at(o,0,1.356); n=Vector((n.x,n.y,0)).normalized(); c=q+n*.0125; X=Vector((0,0,1)).cross(n).normalized()*-1; Zv=Vector((0,0,1)); 
def bowloop(s):
    V=[];F=[];nu,nv=20,5
    for i in range(nu):
        a=i/(nu-1)*2*math.pi; l=.027*(1-math.cos(a))/2; u=math.sin(a)*.0055*(.4+l*40)
        for j in range(nv):
            w=(j/(nv-1)-.5)*(.008+.015*(l/.027)**.8); V.append(c+X*s*(l+.002)+n*(u*.7+.001)+Zv*(w+s*.003*l/.027+.004*l/.027))
    for i in range(nu-1):
        for j in range(nv-1): F.append((i*nv+j,i*nv+j+1,i*nv+nv+j+1,i*nv+nv+j))
    return V,F
def mesh(V,F,nm):
    me=bpy.data.meshes.new(nm); me.from_pydata(V,[],F); ob=bpy.data.objects.new(nm,me); bpy.context.scene.collection.objects.link(ob); me.materials.append(tr); me.attributes.new('rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array(V,'f').ravel())
    for p in me.polygons: p.use_smooth=True
    finish(ob,.0012,2); return ob
for s in(-1,1): E.append(mesh(*bowloop(s),'bow'))
for s,l in((-1,.036),(1,.030)):
    V=[c+X*(s*(.002+.011*t)+w)+n*(.002+.003*math.sin(t*4)-.002*t)-Zv*(t*l+(.004 if w==0 and t==1 else 0)*-1) for t in np.linspace(0,1,9) for w in(-.0042,0,.0042)]; F=[(i*3+j,i*3+j+1,i*3+j+4,i*3+j+3) for i in range(8) for j in range(2)]; E.append(mesh(V,F,'tail'))
E.append(beads('bowk',[c+n*.004],.0055,tr))
finish(o,.0026,1); O=[o]+E
def col(k):
    def f(): o.data.materials[0]=M[k]; setcol(tr,C[k][1]); setcol(bo,{'krem':'#b9738c','hitam':'#6d1631'}[k])
    return f
V={k:col(k) for k in C}
V['krem']()
if FINAL: final(O,'t_corset',V)
else: save(O,'t_corset'); P2('t_corset',o,O)
