"""distro tee: slim, set-in sleeve to mid-biceps, woven hem tab, oversized one-colour screen print that runs over the side seam"""
import sys; sys.path.insert(0,'./g')
from _topsb import *
load()
nk=lambda p:math.hypot(p.x/.088,(p.z-1.505)/lerp(.062,.034,ss(.015,.075,p.y)))-1      # crew neck opening
SL=.262; HEM=1.005
def ed(p):
    x,y,z=p; ax=abs(x); s=1 if x>0 else -1
    if z<1.33 and ax<.2:
        t=ss(1.33,1.22,z); tgt=max(hw(z)+.006,.128+.012*ss(1.2,1.0,z)); k=lerp(1,tgt/hw(z),t*.95); x*=k; y=0+(y-0)*lerp(1,min(k,1.16),t)
    if ax>.15:      # sleeve: wider tube, opens to the hem, longer underneath
        t=ss(.15,.25,ax); r=Vector((y-.055,z-1.412)); k=1+.42*t; y=.055+r.x*k; z=1.412+r.y*k-.004*t
    return(x,y,z)
o=cut('tee',[lambda p:-nk(p),lambda p:abs(p.x)-SL,lambda p:-(p.z-HEM),lambda p:p.z-1.53],off=.008,level=2,edit=ed)
attr(o,'flat',lambda p:ed(p)); nohand()
sim(o,lambda p:1 if nk(p)<.28 else (.35 if p.z>1.43 and abs(p.x)<.13 else 0),frames=34,shrink=-.06,bend=.2,stiff=16,mass=.25,gap=.004,bodygap=.004)
unclip(o,.005); nohand(False); print('hand',underhand(o)); smooth(o,2,.5)
C={'gelap':('#2B2B2B','#F2E9D8'),'marun':('#7B1E28','#F7C948'),'hijau':('#3E5C50','#F4F0E6')}
BOX=(-.108,1.066,.148,1.374)
def jersey(k,pr=True):
    c,ink=C[k]; m,p=base('jer'+k,.84,Sheen_Weight=.10); N,K=nd(m); col=srgb(tone(c,.86)); r=restco(m); K(mixc(m,ramp(m,noise(m,14,4),[(.35,0.0),(.7,.35)]),col,tuple(min(1,x*1.35+.012) for x in col)),p.inputs['Base Color']); bump(m,p,noise(m,800,2),.12,.0007)
    if pr:
        s=N.new('ShaderNodeSeparateXYZ'); K(attrv(m,'flat'),s.inputs[0]); cv=N.new('ShaderNodeCombineXYZ')
        for i,(q,a,b) in enumerate(((0,BOX[0],BOX[2]),(2,BOX[1],BOX[3]))):
            w=N.new('ShaderNodeMapRange'); w.clamp=False; w.inputs[1].default_value=a; w.inputs[2].default_value=b; K(s.outputs[q],w.inputs[0]); K(w.outputs[0],cv.inputs[i])
        t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(ART+'robot.png',check_existing=True); t.extension='CLIP'; K(cv.outputs[0],t.inputs[0])
        l=N.new('ShaderNodeMath'); l.operation='LESS_THAN'; l.inputs[1].default_value=.035; K(s.outputs[1],l.inputs[0]); q=N.new('ShaderNodeMath'); q.operation='MULTIPLY'; K(l.outputs[0],q.inputs[0]); K(t.outputs['Alpha'],q.inputs[1])
        prev=p.inputs['Base Color'].links[0].from_socket; K(mixc(m,q.outputs[0],prev,srgb(tone(ink,.9))),p.inputs['Base Color'])
        g=N.new('ShaderNodeMapRange'); g.inputs[3].default_value=.84; g.inputs[4].default_value=.45; K(q.outputs[0],g.inputs[0]); K(g.outputs[0],p.inputs['Roughness'])
    shade(m,p,'#6b6670',.45,.55,.03); return m
def rib(k):
    c=tone(C[k][0],1.12); m,p=base('rib'+k,.9,Sheen_Weight=.3); N,K=nd(m); col=srgb(c); q=N.new('ShaderNodeSeparateXYZ'); K(restco(m),q.inputs[0])
    a=N.new('ShaderNodeMath'); a.operation='ARCTAN2'; K(q.outputs[0],a.inputs[0]); b=N.new('ShaderNodeMath'); b.operation='SUBTRACT'; b.inputs[1].default_value=.05; K(q.outputs[1],b.inputs[0]); K(b.outputs[0],a.inputs[1]); s=N.new('ShaderNodeMath'); s.operation='SINE'; f=N.new('ShaderNodeMath'); f.operation='MULTIPLY'; f.inputs[1].default_value=95; K(a.outputs[0],f.inputs[0]); K(f.outputs[0],s.inputs[0])
    K(mixc(m,ramp(m,s.outputs[0],[(.0,0.0),(.6,1.0)]),tuple(x*.55 for x in col),col),p.inputs['Base Color']); bump(m,p,s.outputs[0],.5,.002); return m
M={k:(jersey(k),rib(k),jersey(k,False)) for k in C}
for m in M['gelap']: o.data.materials.append(m)
region(o,lambda p:abs(p.x)>.142+.02*ss(1.42,1.36,p.z)*0 and p.z>1.33,2,0)
th=cotton('#4a4a4a','thread'); E=[]; st=dict(dash=(.0045,.002),lift=.0032)
E+=[isoline(o,lambda p,d=d:p.z-HEM-d,'hem',.0010,th,**st) for d in(.013,.018)]
E+=[isoline(o,lambda p,d=d:abs(p.x)-SL+d,'slv',.0010,th,**st) for d in(.012,.017)]
E+=[isoline(o,lambda p:abs(p.x)-(.142+.012*((p.z-1.40)/.05)),'armseam',.0014,th,lift=.0022,filt=lambda p:p.z>1.345)]
E+=[isoline(o,lambda p:nk(p)-.30,'nst',.0010,th,**st)]
# rib neck band: a rolled strip of its own
nb=cut('nb',[lambda p:-(nk(p)+.02),lambda p:nk(p)-.24,lambda p:p.z-1.53],off=.0125,level=3); smooth(nb,4); finish(nb,.0030,1); [nb.data.materials.append(m) for m in M['gelap'][1:2]]
# woven tab folded over the hem at her left side front
q,n=at(o,.098,HEM+.004); n.z=0; n.normalize(); X=Vector((0,0,1)).cross(n).normalized(); tabm=satin('#F2E9D8','tab'); ink=cotton('#2B2B2B','tabink')
fr=lambda u,v,d:q+X*u+Vector((0,0,1))*v+n*(d+.0050)
V=[fr(u,v,d) for v,d in((.022,0),(.010,.001),(-.004,.0014),(-.010,.0002),(-.0075,-.007)) for u in(-.010,0,.010)]; F=[(i*3+j,i*3+j+1,i*3+j+4,i*3+j+3) for i in range(4) for j in range(2)]
me=bpy.data.meshes.new('tab'); me.from_pydata(V,[],F); tab=bpy.data.objects.new('tab',me); bpy.context.scene.collection.objects.link(tab); me.materials.append(tabm); me.attributes.new('rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array(V,'f').ravel()); finish(tab,.0012,1)
E+=[tab,boxes('tabmark',[frame(fr(-.004+i*.004,.005,.0028),X,Vector((0,0,1)),n) for i in range(3)],(.0022,.013,.0008),ink,0),boxes('tabmark2',[frame(fr(0,.0125,.0026),X,Vector((0,0,1)),n)],(.0135,.002,.0008),ink,0)]
finish(o,.0022,1); O=[o,nb]+E
def col(k):
    def f():
        for i in range(3): o.data.materials[i]=M[k][i]
        nb.data.materials[0]=M[k][1]; setcol(th,{'gelap':'#6a6864','marun':'#b8434c','hijau':'#7d9c8d'}[k]); setcol(tabm,C[k][1]); setcol(ink,C[k][0])
    return f
V={k:col(k) for k in C}; V['gelap']()
if FINAL: final(O,'t_distro',V)
else: save(O,'t_distro'); P2('t_distro',o,O)
