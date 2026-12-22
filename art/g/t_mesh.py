"""printed mesh long-sleeve: second skin, sleeves to the hand with thumb hole, lettuce hems, flatlock seams, fluid print, opaque bandeau underneath"""
import sys; sys.path.insert(0,'./g')
from _topsb import *
load(); HEM=1.055; SL_=lambda p:.628 if p[0]>0 else .592
nk=lambda p:math.hypot(p.x/.078,(p.z-1.515)/lerp(.062,.034,ss(.015,.075,p.y)))-1
def ed(p):
    x,y,z=p; ax=abs(x)
    return p
def hemw(p): return HEM
o=cut('mesh',[lambda p:-nk(p),lambda p:abs(p.x)-SL_(p),lambda p:-(p.z-HEM),lambda p:p.z-1.53],off=.0055,level=3); unclip(o,.0045); smooth(o,3,.5)
r=rest(o); Nn=[v.normal.copy() for v in o.data.vertices]
for v,p,n in zip(o.data.vertices,r,Nn):       # lettuce edges: stretched rib that ripples
    d=p[2]-HEM if abs(p[0])<.2 else 9; k=ss(.022,0,d)
    if k>0: a=math.atan2(p[0],-(p[1]-.02)); v.co+=n*(k*(.006+.0065*math.sin(a*26+.8*math.sin(a*5))))-Vector((0,0,1))*0
    d=SL_(p)-abs(p[0]); k=ss(.018,0,d)
    if k>0: a=math.atan2(p[2]-1.41,p[1]-.04); v.co+=n*(k*(.003+.0038*math.sin(a*11)))
    d=nk(Vector(p)); k=ss(.17,0,d)
    if k>0: a=math.atan2(p[0],-(p[1]-.045)); v.co+=n*(k*(.002+.0034*math.sin(a*24)))
o.data.update()
C={'biru':('#1B2A6B','#38E1FF','#0f1740'),'ungu':('#3A0F3F','#FF6AD5','#210826')}
def meshm(k):
    a,b,_=C[k]; m,p=base('mesh'+k,.45,Sheen_Weight=.35); N,K=nd(m); r=restco(m); A,B=srgb({'ungu':'#4b0d5c'}.get(k,a)),srgb(b)
    # fluid print: a warped field cut into hard-edged bands
    def dist(v,sc,am):
        n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=0.0; K(v,n.inputs['Vector']); s=N.new('ShaderNodeVectorMath'); s.operation='SUBTRACT'; K(n.outputs[1],s.inputs[0]); s.inputs[1].default_value=(.5,.5,.5); q=N.new('ShaderNodeVectorMath'); q.operation='SCALE'; q.inputs[3].default_value=am; K(s.outputs[0],q.inputs[0]); w=N.new('ShaderNodeVectorMath'); K(v,w.inputs[0]); K(q.outputs[0],w.inputs[1]); return w.outputs[0]
    q0=dist(dist(r,5.5,.20),13,.05); dt=N.new('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; dt.inputs[1].default_value=(12.,3.5,9.5); K(q0,dt.inputs[0]); nn=N.new('ShaderNodeMath'); nn.operation='MULTIPLY_ADD'; K(noise(m,5.0,0,q0),nn.inputs[0]); nn.inputs[1].default_value=2.2; K(dt.outputs['Value'],nn.inputs[2]); mu=nn
    fr=N.new('ShaderNodeMath'); fr.operation='FRACT'; K(mu.outputs[0],fr.inputs[0])
    mid=tuple(lerp(x,y,.33) for x,y in zip(A,B)); c=ramp(m,fr.outputs[0],[(.0,A),(.17,A),(.185,mid),(.235,mid),(.25,A),(.40,A),(.425,mid),(.56,mid),(.585,B),(.80,B),(.825,tuple(min(1,x*.55+.45) for x in B)),(.86,A)]); K(c,p.inputs['Base Color'])
    # power mesh: holes on a fine diagonal net plus denser yarn where it turns away
    lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.38; q=N.new('ShaderNodeMapRange'); q.inputs[3].default_value={'ungu':.88}.get(k,.80); q.inputs[4].default_value=1.0; K(lw.outputs['Facing'],q.inputs[0]); 
    ink=ramp(m,fr.outputs[0],[(.40,0.0),(.425,.12),(.585,.20),(.86,0.0)]); ad=N.new('ShaderNodeMath'); ad.use_clamp=True; K(q.outputs[0],ad.inputs[0]); K(ink,ad.inputs[1])
    w1=waves(m,r,95,'DIAGONAL'); sc=scaled(m,r,(-1,1,1)); w2=waves(m,sc,95,'DIAGONAL'); mn=N.new('ShaderNodeMath'); mn.operation='MULTIPLY'; K(w1,mn.inputs[0]); K(w2,mn.inputs[1]); ho=ramp(m,mn.outputs[0],[(.45,1.0),(.75,.62)]); al=N.new('ShaderNodeMath'); al.operation='MULTIPLY'; K(ad.outputs[0],al.inputs[0]); K(ho,al.inputs[1]); K(al.outputs[0],p.inputs['Alpha']); return m
M={k:meshm(k) for k in C}; o.data.materials.append(M['biru'])
tr=satin('#38E1FF','trim'); bn=satin('#0f1740','band'); E=[]
E+=[isoline(o,lambda p:p.z-HEM-.0008,'hem',.0024,tr,lift=.0),isoline(o,lambda p:abs(p.x)-SL_(p)+.0008,'cuff',.0020,tr,lift=0),isoline(o,lambda p:nk(p)-.012,'neck',.0022,tr,lift=0)]
E+=[isoline(o,lambda p,d=d:abs(p.x)-(.132+.020*((p.z-1.40)/.05))-d,'flat',.0011,tr,lift=.0010,filt=lambda p:p.z>1.375) for d in(-.0028,.0028)]
E+=[isoline(o,lambda p:p.y-.030,'sidefl',.0011,tr,lift=.001,filt=lambda p:p.z<1.33 and abs(p.x)<.2)]
# bandeau
bt=lambda p:p.z-(1.362-.004*math.exp(-(p.x/.03)**2)); bb=lambda p:-(p.z-1.205)
b=cut('bandeau',[bt,bb,lambda p:abs(p.x)-.150],off=.0030,level=2); unclip(b,.0028); b.data.materials.append(bn); finish(b,.0010,1)
E+=[isoline(b,lambda p:bt(p)+.002,'bt',.0016,bn,lift=.0),isoline(b,lambda p:bb(p)+.002,'bb',.0016,bn,lift=0)]
finish(o,.0008,1); o.modifiers['so'].use_rim=False; O=[o,b]+E
o.modifiers.remove(o.modifiers['so'])
def col(k):
    def f(): o.data.materials[0]=M[k]; setcol(tr,C[k][1]); setcol(bn,C[k][2])
    return f
V={k:col(k) for k in C}
if FINAL: final(O,'t_mesh',V)
else: save(O,'t_mesh'); P2('t_mesh',o,O)
