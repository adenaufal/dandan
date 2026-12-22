"""Chrome foil shift: mock neck, curved piped panels, chrome-ringed porthole with clear vinyl over a printed lining."""
import sys; sys.path.insert(0,'./g')
from _rok import *
FINAL='final' in sys.argv
load(); rng=random.Random(4); ZH=lambda th:.688+.004*math.sin(th+1); ZC=1.00
arm=lambda p:(abs(p.x)-(.128+.020*ss(1.40,1.30,p.z) if p.z<1.40 else .128)) if p.z>1.24 else -1
def ed(p):
    a=ang(p); k=.016*math.exp(-((p.z-1.125)/.065)**2); return (p.x+k*math.sin(a),p.y-k*math.cos(a),p.z)
o=cut('shift',[lambda p:p.z-1.522,lambda p:-(p.z-ZC),lambda p:abs(p.x)-(.150-.024*ss(1.34,1.42,p.z)) if p.z>1.2 else -.02],off=.010,level=2,edit=ed)
F=[(rng.uniform(.5,1.2),n,rng.uniform(0,6.28)) for n in(5,8,11)]
def rf(th,t,z,r0):
    s=max(0,.92-z); r=max(R0(th,z),R0(th,.90) if z<.90 else 0)+.013+s*(.23+.04*math.cos(2*th))+.007*ss(.25,1,t)*sum(a*math.sin(n*th+p) for a,n,p in F)/2; return r
extend(o,ZC,ZH,rf,nv=70)
CZ_,CXP,RP=1.128,.012,.040
# short crisp dents in the foil
def dents(o):
    r=rest(o); N=[v.normal.copy() for v in o.data.vertices]
    CR=[(rng.uniform(-1.3,1.3),rng.uniform(.72,1.34),rng.uniform(.12,.34),rng.uniform(.004,.009),rng.uniform(-.7,.7)) for _ in range(34)]+[(s*rng.uniform(.7,1.2),z,.55,.007,s*rng.uniform(-.3,.6)) for s in(-1,1) for z in(1.07,1.10,1.15)]
    for i,p in enumerate(r):
        if p[2]>1.40 or (abs(p[0]-CXP)<.062 and abs(p[2]-CZ_)<.060 and p[1]<.03): continue
        a=ang(p); d=0
        for ca,cz,L,w,sl in CR:
            u=(a-ca)/L
            if abs(u)<1: d-=.0022*math.exp(-((p[2]-cz-sl*(a-ca)*.12)/w)**2)*(1-u*u)**2
        o.data.vertices[i].co+=N[i]*d
    o.data.update()
noarms(lambda:sim(o,lambda p:1 if p.z>1.02 else 0,frames=14,shrink=0,bend=5,stiff=55,mass=.22,gap=.004)); relax(o,bustmask,30); relax(o,lambda p:ss(.98,.90,p.z) if p.z<.98 else 0,8,.7); unclip(o,.006); dents(o)
CZ_,CXP,RP=1.128,.012,.040
c1=lambda z:.052+.050*min(1,((z-CZ_)/.24)**2)+(.045*max(0,(.95-z)/.25))     # main curved seam
pan=lambda p:abs(p.x-CXP*.5)-c1(p.z)
hipc=lambda p:p.z-(.905+.9*max(0,abs(p.x)-.05)**1.0*.75-.0)
m,pp=base('foil',.20,Metallic=1.0); N,K=nd(m); X=xyz(m)
# side panels in a second foil tone, exact edge from rest coordinates
az=op(m,'SUBTRACT',op(m,'ABSOLUTE',op(m,'SUBTRACT',X[0],CXP*.5)),op(m,'ADD',op(m,'ADD',op(m,'MULTIPLY',op(m,'MINIMUM',op(m,'POWER',op(m,'ABSOLUTE',op(m,'DIVIDE',op(m,'SUBTRACT',X[2],CZ_),.24)),2.),1.),.05),op(m,'MULTIPLY',op(m,'MAXIMUM',op(m,'DIVIDE',op(m,'SUBTRACT',.95,X[2]),.25),0.),.045)),.052))
fr=op(m,'LESS_THAN',X[1],.05); sd=op(m,'MAXIMUM',step01(m,az),op(m,'SUBTRACT',1.,fr)); ca=N.new('ShaderNodeRGB'); cb=N.new('ShaderNodeRGB'); ca.name='CA'; cb.name='CB'
K(mixc(m,sd,ca.outputs[0],cb.outputs[0]),pp.inputs['Base Color']); K(op(m,'ADD',.17,op(m,'MULTIPLY',sd,.13)),pp.inputs['Roughness']); bump(m,pp,noise(m,48,4),.20,.0035)
o.data.materials.append(m); pip=chrome('#eef3f8','pip',.14); dark=foil('#5b6776','dk',.3); th=satin('#8a96a6','thr'); S=[]
fz=lambda p:p.y<.05 and p.z<1.355
S.append(isoline(o,pan,'pn',.0024,pip,lift=.0008,filt=fz)); S+=[isoline(o,lambda p,q=q:pan(p)-q,'ps',.0010,th,dash=(.005,.0025),lift=.0026,filt=fz) for q in(-.008,.008)]
S.append(isoline(o,lambda p:p.z-1.355+.55*max(0,abs(p.x)-.02),'yk',.0022,pip,lift=.0008,filt=lambda p:p.y<.05 and p.z>1.24 and abs(p.x)<.126)); 
S.append(isoline(o,lambda p:p.z-1.476-(.012 if p.y>.03 else 0),'nk',.0022,pip,lift=.0006,filt=lambda p:abs(p.x)<.10)); S.append(isoline(o,lambda p:p.z-1.5195,'nk2',.0030,m,lift=0))
S.append(isoline(o,lambda p:abs(p.x)-(.1475-.024*ss(1.34,1.42,p.z)),'arm',.0030,m,lift=.0002,filt=lambda p:p.z>1.22)); S.append(isoline(o,lambda p:abs(p.x)-(.1475-.024*ss(1.34,1.42,p.z))+.009,'arm2',.0010,th,dash=(.005,.0025),lift=.0026,filt=lambda p:p.z>1.22))
S.append(isoline(o,lambda p:p.z-ZH(ang(p))-.003,'he',.0028,m,lift=0)); S+=[isoline(o,lambda p,q=q:p.z-ZH(ang(p))-q,'hs',.0011,th,dash=(.005,.0025),lift=.0028) for q in(.026,.034)]
finish(o,.0022,1); T=surf(o)
# porthole
_l,_=at(o,CXP,CZ_); CXP,CZ_=_l.x,_l.z
lin=base('lining',.55)[0]; q=lin.node_tree.nodes['Principled BSDF']; N,K=nd(lin); g=N.new('ShaderNodeTexCoord'); sX=xyz(lin)
def ringfac(): 
    dx=op(lin,'SUBTRACT',sX[0],0.); return dx
pr=patch('lin',T,CXP,CZ_,RP,lin,lift=.0055); 
ra=pr.data.attributes.new('rad','FLOAT','POINT'); n_=48; ra.data.foreach_set('value',[0.]+[ (1+(i//n_))/9 for i in range(len(pr.data.vertices)-1)])
rr=attr(lin,'rad'); wv=op(lin,'GREATER_THAN',op(lin,'SINE',op(lin,'MULTIPLY',rr,19.)),-.15); la=N.new('ShaderNodeRGB'); lb=N.new('ShaderNodeRGB'); la.name='LA'; lb.name='LB'; K(mixc(lin,wv,la.outputs[0],lb.outputs[0]),q.inputs['Base Color'])
clr=base('pvc',.05,Coat_Weight=1.,Transmission_Weight=0.,Alpha=.16)[0]; clr.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.85,.95,1,1)
N,K=nd(clr); cp=clr.node_tree.nodes['Principled BSDF']; gl=N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.04; tr=N.new('ShaderNodeBsdfTransparent'); mx=N.new('ShaderNodeMixShader'); fn=N.new('ShaderNodeFresnel'); fn.inputs[0].default_value=1.9; K(fn.outputs[0],mx.inputs[0]); K(tr.outputs[0],mx.inputs[1]); K(gl.outputs[0],mx.inputs[2]); K(mx.outputs[0],[n for n in N if n.type=='OUTPUT_MATERIAL'][0].inputs[0])
S+=[pr,patch('win',T,CXP,CZ_,RP,clr,lift=.0075,dome=.011),ringon('rg',T,CXP,CZ_,RP+.003,.0050,pip,lift=.0055),ringon('rg2',T,CXP,CZ_,RP+.0115,.0022,pip,lift=.0024)]
S.append(discs('scr',[(l+n*.0016,n,.0032) for l,n in (front(T,CXP+(RP+.0195)*math.cos(a),CZ_+(RP+.0195)*math.sin(a)) for a in [math.pi*k/4+.2 for k in range(8)])],pip,dome=.0014))
# zip pull tab at the neck
O=[o]+S
def col(a,b,l1,l2):
    def f():
        m.node_tree.nodes['CA'].outputs[0].default_value=(*srgb(a),1); m.node_tree.nodes['CB'].outputs[0].default_value=(*srgb(b),1); lin.node_tree.nodes['LA'].outputs[0].default_value=(*srgb(l1),1); lin.node_tree.nodes['LB'].outputs[0].default_value=(*srgb(l2),1)
    return f
V={'perak':col('#e3e9ef','#aab6c3','#ff5a1f','#fff3df'),'es':col('#93d8f3','#55aed2','#1456c8','#c8f4ff')}; V['perak'](); pix(o,'d_chrome'); ENV=R+'g/art/rok_env_foil.png'
if FINAL: produce(O,'d_chrome',V,ENV,1.)
else:
    save(O,'d_chrome'); studio(ENV,1.); look(O,R+'bl/o/d_chrome.png',w=900,h=1150,slot='dress',scale=1.05,cx=.01,cz=1.10); V['es'](); look(O,R+'bl/o/d_chrome2.png',w=560,h=900,slot='dress')
