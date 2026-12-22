"""Rib tube top. ./run.sh g/t_tube.py [-- all | -- final]"""
import sys; sys.path.insert(0,'./g')
from _tara import *
load(); T=Torso(); Q=T.field(.55,.55)
SL=math.radians(52); NR=104; ZT=1.383; ZB=1.035        # slit angle, ribs around, top and hem (rest)
top=lambda a:ZT-.026*ss(.75,1.5,abs(math.remainder(a,TAU)))-.004*math.cos(a+.4)
hem=lambda a:ZB+.004*math.sin(2*a+.5)
def f(u,v):
    a=SL+u*TAU; z=lerp(top(a),hem(a),v); s=min(1,max(0,(1.088-z)/.05))       # open below 1.088
    a+= (.085*ss(.10,0,u)-.075*ss(.90,1,u))*s
    return T.p(Q,a,z,.0065+.004*s*(ss(.12,0,u)+ss(.88,1,u)))
nu,nv=131,61; o=grid('tube',f,nu,nv,closed=False)
def dig(u,v,P,N):
    ph=u*NR*TAU; r=(.5+.5*np.cos(ph))**.7*.0021
    puck=np.exp(-((v-.135)/.035)**2)*.0016*np.sin(u*46*TAU+2*np.sin(u*9*TAU))
    # drag folds: under the bust and at the waist
    a=SL+u*TAU; dr=0
    for z0,w,am,k,ph0 in((.40,.022,.0030,.9,.3),(.50,.018,.0026,-.7,1.9),(.62,.020,.0034,.6,.9),(.73,.020,.0030,-.5,2.6),(.86,.020,.0024,.4,.2)):
        c=z0+.020*np.sin(a*1.0+ph0)+.010*k*np.sin(3*a+ph0); dr=dr+1.5*am*np.exp(-((v-c)/w)**2)*(.35+.65*np.clip(np.sin(a*1.5+ph0*2),0,1))
    return r+puck+dr
c=dense(o,nu,nv,8,3,'TubeBody',False,dig,m=None)
# folded band: a second layer that stands off, its lower edge curls
def fb(u,v):
    a=SL+.6+u*TAU; z=top(a)+.0025-v*.043; return T.p(Q,a,z,.0095+(.0030*ss(0,.25,v)+.0015*math.sin(5*a+1)*v)*(1-1.*ss(1.0,1.45,abs(math.remainder(a,TAU)))))
b=grid('band',fb,132,9)
def db(u,v,P,N):
    r=(.5+.5*np.cos(u*NR*TAU))**.7*.0023; e=np.sqrt(np.clip(1-((v-.5)/.5)**8,0,1)); return (r+.0025)*e+.0014*v*np.sin(u*17*TAU+np.sin(u*5*TAU))-.004*(1-e)
bd=dense(b,132,9,8,5,'TubeBand',True,db)
C={'pink':'#ff4f9e','putih':'#ffffff','lime':'#a6e22e'}; D={'pink':'#c91f6b','putih':'#c4cad6','lime':'#6fa312'}
def ribm(c,dk,n):
    m,p=base(n,.82,Sheen_Weight=.35,Sheen_Roughness=.45); u=(N:=nd(m)[0]).new('ShaderNodeUVMap'); u.uv_map='cloth'; K=nd(m)[1]
    s=N.new('ShaderNodeSeparateXYZ'); K(u.outputs[0],s.inputs[0]); q=N.new('ShaderNodeMath'); q.operation='MULTIPLY'; q.inputs[1].default_value=NR*TAU; K(s.outputs[0],q.inputs[0]); w=N.new('ShaderNodeMath'); w.operation='COSINE'; K(q.outputs[0],w.inputs[0]); r=N.new('ShaderNodeMapRange'); r.inputs[1].default_value=-1; r.inputs[2].default_value=.1; K(w.outputs[0],r.inputs[0])
    K(mixc(m,r.outputs[0],srgb(dk),srgb(W(c))),p.inputs['Base Color']); bump(m,p,noise(m,800,2),.15,.0008); return m
M={k:{'rib':ribm(C[k],D[k],k+'rib'),'bind':jersey(C[k],k+'bind'),'st':cotton({'pink':'#ffd0e4','putih':'#8f9bb0','lime':'#f4ffd0'}[k],k+'st')} for k in C}; k0='pink'
for x in(c,bd): x.data.materials.append(M[k0]['rib'])
# hem roll, slit binding, bar tack
underhand(c); N=nrm(c); nn=c['nu']; P=co(c); J=c['nv']-1; h=[P[J*nn:]+N[J*nn:]*.0005]
i0=int(c['nv']*.85); e1=P[i0*nn::nn]; e2=P[i0*nn+nn-1::nn]
t=[tubes([h[0]],'hem',.0026,M[k0]['bind']),tubes([e1,e2],'slit',.0024,M[k0]['bind']),tubes([np.array([e1[0]+[-.006,-.002,.002],e2[0]+[.006,-.002,.002]])],'tack',.0022,M[k0]['bind'])]
t+=[tubes([np.vstack([q,q[:1]])],'cov',.0011,M[k0]['st'],dash=(.006,.0032)) for j in(27,32) for q in[rows(bd,j)+nrm(bd)[j*bd['nu']:(j+1)*bd['nu']]*.0022]]
finish(c,.002,0); finish(bd,.0015,0); go([c,bd]+t,'t_tube',M)
