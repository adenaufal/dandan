import sys; sys.path.insert(0,'./g')
from _shoes import *
import _shoes
FINAL='final' in sys.argv; load(); TOP=.612
bend=lambda p:p.z-.30*(p.y-.07)            # stripes dip at the front, so they wrap the leg
tz=lambda p:p.z-(TOP+.006*math.cos(theta(p)))
CFG.update(toe=2.3,ext=.006); _shoes.DROP.update(l=0.); CUT=.004
u=cut('sock',[tz,lambda p:-(p.z-CUT)],off=.0032,parts=2)
ft=cutlast('ft',[lambda p:p.z-CUT-.004],off=.0006,toe_h=.036,grow=.0045,leg=.0028,calf=.12,voxel=.0035); u=join([u,ft],'sock',0)
for nm,fn in(('cs',math.cos),('sn',math.sin)):
    at=u.data.attributes.new(nm,'FLOAT','POINT'); at.data.foreach_set('value',np.array([fn(theta(Vector(p))) for p in rest(u)],'f'))
def sockmat(name,cols,w=.0215,toe=None,z0=TOP-.040):
    """stripes: list of colours repeated downwards from the band; ribs come from the leg angle"""
    m,p=base(name,.88,Sheen_Weight=.18,Sheen_Roughness=.45); N,K=nd(m); r=restco(m); s=N.new('ShaderNodeSeparateXYZ'); K(r,s.inputs[0])
    def M(op,a,b=None):
        n=N.new('ShaderNodeMath'); n.operation=op
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: K(v,n.inputs[i])
        return n.outputs[0]
    zz=M('SUBTRACT',s.outputs[2],M('MULTIPLY',M('SUBTRACT',s.outputs[1],.07),.30)); t=M('FRACT',M('DIVIDE',M('SUBTRACT',z0,zz),w*len(cols))) if len(cols)>1 else None
    if t:
        rr=N.new('ShaderNodeValToRGB'); rr.color_ramp.interpolation='CONSTANT'; e=rr.color_ramp.elements
        while len(e)<len(cols): e.new(.5)
        for i,(x,c) in enumerate(zip(e,cols)): x.position=i/len(cols); x.color=(*srgb(c),1)
        K(t,rr.inputs[0]); col=rr.outputs[0]
    else: col=srgb(cols[0])
    if toe:     # plain foot
        col=mixc(m,M('LESS_THAN',zz,.0185),col,srgb(toe))
    ac=N.new('ShaderNodeAttribute'); ac.attribute_name='cs'; an=N.new('ShaderNodeAttribute'); an.attribute_name='sn'; rb_=M('ADD',M('MULTIPLY',M('COSINE',M('MULTIPLY',M('ARCTAN2',an.outputs['Fac'],ac.outputs['Fac']),44.)),.5),.5); lit=ramp(m,rb_,[(.05,.0),(.55,1.)]); K(mixc(m,lit,mixc(m,.36 if len(cols)>1 else .55,col,(0,0,0)),col),p.inputs['Base Color']); bump(m,p,rb_,.7,.0022); return m
bl=sockmat('bl',['#26262e']); wb=ribknit('#1d1d24','wb',.35); rg=ribknit('#ff4fa0','rg',.5)
u.data.materials.append(bl); finish(u,.0016,1); O=[u]
# thick double-knit band: rolls over the thigh
for s in 'lr':
    def f(th,v,s=s):
        ph=v; z=TOP+.004+.006*math.cos(th)-.036*v; off=.0034+.0052*math.sin(math.pi*min(1,max(0,.06+.88*v)))**.45+.0011*math.cos(44*th); return z,off
    b=sleeve('band'+s,s,f,44*8,26); b.data.materials.append(wb); finish(b,.0016,0); O.append(b)
    def g(th,v,s=s): z=TOP-.0335+.006*math.cos(th)-.0065*v; return z,.0036+.0022*math.sin(math.pi*v)
    k=sleeve('ring'+s,s,g,44*8,8); k.data.materials.append(rg); O.append(k)
# soft wrinkles at the knee back and ankle
n1=snoise(3,(1,2,3))
disp(u,lambda p:sum(a*math.exp(-((p.z-z0-.012*n1(theta(p)+z0*20))/w)**2) for a,z0,w in((.0022,.004,.007),(.0020,.026,.007),(.0014,.050,.009),(.0014,.470,.012),(.0012,.505,.012)))*ss(-.03,-.005,p.z))
rb=['#ff4b5c','#ff9d2e','#ffe14a','#5fd35a','#3aa7ff','#b36bff']
VS=swap(O,{'hitam':{},'pink':{'bl':sockmat('pk',['#ff4fa0','#ffffff'],.0225,toe='#ff4fa0'),'wb':ribknit('#ff4fa0','pkb',.55),'rg':ribknit('#ffffff','pkr',.6)},'pelangi':{'bl':sockmat('rb',rb,.0205,toe='#ff4fa0'),'wb':ribknit('#ff4fa0','rbb',.55),'rg':ribknit('#ffffff','rbr',.6)}})
bodymask(lambda p:p.z<-.03)
run('l_knee',O,VS,FINAL,h=1000,w=560,scale=1.0,cz=.18)
