"""Woven wave-lattice scarf: triangle fold at the front, loose cowl round the neck, tasselled edge. Cloth-simulated."""
import sys; sys.path.insert(0,'./g')
from _acc import *
load(); INK={'hitam':'#111111','merah':'#8e1530'}
def weave(k):
    m,p=base('sc'+k,.88,Sheen_Weight=.10); N,K=nd(m); t=image(m,A+f'a_scarf_{k}.png',uvmap(m,(1/.140,1/.140,1)),ext='REPEAT'); r=restco(m); q=N.new('ShaderNodeSeparateXYZ'); K(r,q.inputs[0]); g=N.new('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=.955; K(q.outputs[1],g.inputs[0]); w1=waves(m,uvmap(m),260,'X'); w2=waves(m,uvmap(m),260,'Y'); wv=mixc(m,.5,w1,w2)
    K(mixc(m,ramp(m,wv,[(.2,.22),(.7,0.0)]),mixc(m,g.outputs[0],t.outputs['Color'],srgb(INK[k])),(.25,.22,.24)),p.inputs['Base Color']); bump(m,p,wv,.45,.0016); return m
S={k:[weave(k),cotton('#f0efec','tw'+k),cotton(INK[k],'ti'+k)] for k in INK}; s=S['hitam']
cx,cy=.016,.048; nu,nv=170,54
def ln(a): t=max(0,1-abs(a-.05)/1.35); return .125+.215*t**1.15
bodymesh(); _Y={}
def fy(x,z):
    k=(round(x,3),round(z,3))
    if k not in _Y: _Y[k]=fronty(x,z,.10)
    return _Y[k]
def fn(u,v):
    a=u*2*pi; a=a if a<=pi else a-2*pi; L=ln(a); s_=v*(L+.075)
    if s_<.075: q=s_/.075; r=.064+.036*math.sin(q*pi/2)**2+.004*math.sin(a*7+q*3); return (cx+r*math.sin(a)*1.02,cy-r*math.cos(a)-.006*math.cos(a),1.500+.056*math.sin(q*pi*.62))
    t=s_-.075; q=min(1,t/.05); r=.100+t*.80+.007*math.sin(a*9+2)*q; z=1.500+.056*math.sin(pi*.62)-t*lerp(.45,.62,q); X_=cx+r*math.sin(a)*1.02; Y_=cy-r*math.cos(a)
    f=ss(1.35,.75,abs(a))              # front: hang it straight on the chest instead of dropping a cone
    if f>0:
        x2=cx-.010*min(1,t/.2)+(.100+t*.62)*math.sin(a); z2=1.500+.056*math.sin(pi*.62)-t*(.60+.36*math.cos(a)); y2=min(fy(x2,z2),cy-.02)-.020-.007*math.sin(a*12+t*14)*min(1,t/.1); y2=lerp(cy-.106*math.cos(a),y2,ss(0,.075,t)); X_,Y_,z=lerp(X_,x2,f),lerp(Y_,y2,f),lerp(z,z2,f)
    return (X_,Y_,z)
V=[fn(i/nu,j/(nv-1)) for j in range(nv) for i in range(nu)]; F=[(j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i) for j in range(nv-1) for i in range(nu)]
def uvf(i,j): a=i/nu*2*pi; a=a if a<=pi else a-2*pi; s_=j/(nv-1)*(ln(a)+.075)+.05; x,y=s_*math.sin(a*.9),-s_*math.cos(a*.9); return ((x+y)*.7071,(x-y)*.7071)
o=mesh('scarf',V,F,s[0],uv=[uvf(i,j) for j in range(nv) for i in range(nu)],restp=[(i/nu,j/(nv-1),0) for j in range(nv) for i in range(nu)]); fixn(o)
u=o.data.uv_layers['cloth']
for p in o.data.polygons:   # back seam
    if max(o.data.vertices[k].index%nu for k in p.vertices)-min(o.data.vertices[k].index%nu for k in p.vertices)>nu/2: pass
sim(o,lambda p:1 if p.y<.05 else (.35 if p.y<.13 else 0),frames=34,shrink=-.035,bend=.35,stiff=18,mass=.28,gap=.006,selfc=True,bodygap=.010,damp=6)
unclip(o,.011); bm=bmesh.new(); bm.from_mesh(o.data)
for _ in range(2): bmesh.ops.smooth_vert(bm,verts=bm.verts,factor=.4,use_axis_x=True,use_axis_y=True,use_axis_z=True)
bm.to_mesh(o.data); bm.free(); unclip(o,.010)
E_=[o.data.vertices[(nv-1)*nu+i].co.copy() for i in range(nu)]; E_=E_[nu//2:]+E_[:nu//2]; finish(o,.0030,1); O=[o]
# rolled hem and tassels round the front edge
Q=np.array([p for p in E_ if p.y<.06]); Q=resample(Q,.0032); O.append(tubes([Q],'hem',.0026,s[2],smooth=1)); T=surf(o); rng=random.Random(2); A1=[];A2=[];K_=[]
n=0; i=3
while i<len(Q)-3:
    p=Vector(Q[i]); L=.034*rng.uniform(.80,1.18); sx=rng.uniform(-.009,.009)
    for q in range(5):
        dx=(q-2)*.0011; pts=[]
        for f in np.linspace(0,1,8): x,z=p.x+dx*(1+f*1.3)+sx*f,p.z-L*f; y=min(p.y,fronty(x,z)-.007)-.003-.002*f if fronty(x,z)<.1 else p.y-.003; pts.append((x,lerp(p.y-.002,y,min(1,f*2.5)),z))
        (A2 if n%4==3 else A1).append(pts)
    K_.append((p+Vector((sx*.2,-.0030,-.0055)),.0036,1 if n%4==3 else 0)); n+=1; i+=4
O+=[tubes(A1,'t1',.0010,s[1],smooth=1,res=1),tubes(A2,'t2',.0010,s[2],smooth=1,res=1),balls('kn',K_,[s[1],s[2]],10,7)]
run(O,'a_scarf',{k:swapper(S,k,O) for k in S},[dict(w=700,h=700,scale=.60,cx=.01,cz=1.40),dict(w=500,h=800)])
