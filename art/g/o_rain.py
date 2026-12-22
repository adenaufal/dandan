"""clear bubble raincoat: translucent PVC, bound seams, big snaps"""
import sys; sys.path.insert(0,'./g')
from _outer import *
FINAL='final' in sys.argv
load()
YZ=1.322; HZ=.690; CUFF=.560
j=jacket('rain',Z0=.9,HEM=YZ,CUFF=CUFF,t_off=.026,s_off=.026,open_w=.050,bot_w=.046,neck_w=.046,panels=[lambda p:abs(p.x)-ARM if p.z>1.3 else -1],wr=0,wrs=0,seed=31,post=8,k=120)
o=j.o; R=j.R; ax=np.abs(R[:,0]); N=nrm(o); setp(o,relax(pts(o)+N*(.016*sst(.30,.55,ax))[:,None],topo(o),14)); setp(o,relax(pts(o),topo(o),45,sst(.17,.24,ax)))
# skirt of the coat: an open cone hung from the yoke seam
NU,NV=230,110
def cone(u,v):
    z=YZ-(YZ-HZ)*v; q=v**.92; rx=lerp(.150,.262,q); ry=lerp(.140,.205,q); cy=lerp(-.012,.030,q); f0=lerp(.044/.150,.36,v)          # half gap as an angle
    a=f0+(2*math.pi-2*f0)*u; k=1+.045*v*math.sin(a*9+.6)+.028*v*math.sin(a*5+2.0); x=-rx*k*math.sin(a); y=cy-ry*k*math.cos(a)
    if x<0: x*=1-.27*math.exp(-((z-1.115)/.070)**2)*ss(0,.10,-x)      # her hand holds the coat to the hip
    else: x*=1-.27*math.exp(-((z-.845)/.115)**2)*ss(0,.10,x)          # keep clear of the hanging hand
    z+=.010*v*math.cos(a)
    return (x,y,z)
sk=sheet('coat',cone,NU,NV,weights='spine_03'); RS=rest(sk).astype(float); B={n:poseline(RS,n) for n in('spine_03','spine_02','spine_01','pelvis')}
zz=RS[:,2]; w3=sst(1.20,1.31,zz); w2=sst(1.06,1.18,zz)*(1-w3); w1=sst(.94,1.06,zz)*(1-w3-w2); wp=1-w3-w2-w1; P=B['spine_03']*w3[:,None]+B['spine_02']*w2[:,None]+B['spine_01']*w1[:,None]+B['pelvis']*wp[:,None]
# weld the top row to the yoke border
bl=border(o,lambda p:abs(p[2]-YZ)<.002 and abs(p[0])<ARM+.02)[0]; YB=resample(pts(o)[bl],.002); YB=YB if YB[0,0]<YB[-1,0] or YB[0,1]>0 else YB[::-1]
top=P[:NU]; d0=np.linalg.norm(YB[0]-top[0]); d1=np.linalg.norm(YB[-1]-top[0]); YB=YB if d0<d1 else YB[::-1]
s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(top,axis=0),axis=1))]; s_/=s_[-1]; yb=np.r_[0,np.cumsum(np.linalg.norm(np.diff(YB,axis=0),axis=1))]; yb/=yb[-1]; tgt=np.stack([np.interp(s_,yb,YB[:,i]) for i in range(3)],1)
D=np.tile(tgt-top,(NV,1)); vv=np.repeat(np.linspace(0,1,NV),NU); uu=np.tile(np.linspace(0,1,NU),NV); P=P+D*(1-sst(0,.30,vv))[:,None]
setp(sk,P)
psim(sk,np.where(vv<.012,1,.10*((uu<.02)|(uu>.98))),frames=18,shrink=-.01,bend=9,stiff=40,mass=.22,gap=.004,bodygap=.012)
qs=pts(sk); wb=(sst(.99,.84,P[:,2])*sst(.09,.16,P[:,0])*.92)[:,None]; setp(sk,qs*(1-wb)+P*wb)      # the panel by the hanging hand keeps its drafted A-line
setp(sk,relax(pts(sk),topo(sk),8)); PE=pts(sk).reshape(NV,NU,3)
for c_ in (0,NU-1):     # calm the free front edges
    e=PE[:,c_].copy(); f_=e.copy()
    for _ in range(60): f_[1:-1]=(f_[:-2]+2*f_[1:-1]+f_[2:])/4
    for q in range(14): c2=q if c_==0 else NU-1-q; PE[:,c2]+=(f_-e)*(1-q/14)**1.5
setp(sk,PE.reshape(-1,3))
# ---- PVC
def pvc(c,bc,name,a0=.26):
    m,p=base(name,.07,Coat_Weight=1.,Coat_Roughness=.03); N_,K=nd(m); r=restco(m); col=srgb(c)
    vo=N_.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=17; vo.inputs['Randomness'].default_value=.85; K(r,vo.inputs['Vector']); dist=vo.outputs['Distance']
    ring=ramp(m,dist,[(.27,0.0),(.29,1.0),(.33,1.0),(.35,0.0)]); fill=ramp(m,dist,[(.27,.16),(.29,0.0)])
    lw=N_.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.38; fr=ramp(m,lw.outputs['Facing'],[(.25,a0),(.80,.62),(1.,.9)])
    ad=N_.new('ShaderNodeMath'); ad.use_clamp=True; K(fr,ad.inputs[0]); K(ring,ad.inputs[1]); ml=N_.new('ShaderNodeMath'); ml.operation='MULTIPLY'; K(ring,ml.inputs[0]); ml.inputs[1].default_value=.42; K(ml.outputs[0],ad.inputs[1]); a2=N_.new('ShaderNodeMath'); a2.use_clamp=True; K(ad.outputs[0],a2.inputs[0]); K(fill,a2.inputs[1])
    K(a2.outputs[0],p.inputs['Alpha']); K(mixc(m,ring,col,srgb(bc)),p.inputs['Base Color']); bump(m,p,noise(m,13,2),.16,.010); return m
C={'biru':('#DFF6FF','#1EA7FF'),'pink':('#FFE3F2','#FF4FA0')}
M={k:(pvc(a,b,'p_'+k),vinyl(b,'b_'+k,rough=.2),pvc(a,b,'pk_'+k,.42)) for k,(a,b) in C.items()}
slots(o,[M['biru'][0]]); slots(sk,[M['biru'][0],M['biru'][2]]); bi=M['biru'][1]
# pockets
def pkt(p): dx=abs(abs(p.x)-.135)-.052; dz=max(p.z-.965,.845-p.z); q=max(dx,dz); c=math.hypot(max(dx+.018,0),max(.863-p.z,0))-.018 if p.z<.90 else q; return max(q,c)
region(sk,lambda p:p.y<.0 and pkt(p)<0,1)
def bind(L,name,r=.0034): return tubes(L,name,r,bi,smooth=4)
PS=pts(sk).reshape(NV,NU,3); E=[PS[:,0],PS[:,-1],PS[-1]]; bd=[bind(E,'bh',.0040),bind([PS[0]],'by',.0038)]
ed=[np.array([pts(o)[i] for i in L]) for L in border(o,lambda p:abs(abs(p[0])-CUFF)<.002)[:2]]+[e for e,_ in edges(j)]
bd.append(bind(ed,'bc',.0038)); bd.append(isoline(o,lambda p:abs(p.x)-ARM,'ba',.0036,bi,lift=.001,filt=lambda p:p.z>1.3))
bd.append(isoline(sk,lambda p:pkt(p),'bp',.0032,bi,lift=.002,filt=lambda p:p.y<.0))
bd.append(isoline(sk,lambda p:p.x,'bk',.003,bi,lift=.001,filt=lambda p:p.y>.05)); 
# small round collar
NR=neckring(j,0,n=70,ang=2.30,off=.022)
def collar(u,v):
    i=u*(len(NR)-1); a=int(min(i,len(NR)-2)); f=i-a; p=NR[a][0].lerp(NR[a+1][0],f); d=NR[a][1].lerp(NR[a+1][1],f).normalized(); s=abs(2*u-1); H=.026-.010*ss(.5,1,s); F=.058*(1-.9*ss(.80,1.0,s)**2.2)
    if v<.3: t=v/.3; q=p+d*(.007*ss(.4,1,t)); z=q.z+H*t
    else: t=(v-.3)/.7; q=p+d*(.012+F*t); z=q.z+H-F*.62*t**1.1+.004*math.sin(t*3.1)
    return (q.x,q.y,z)
T0=surf(o); cl=sheet('collar',collar,120,30); setp(cl,relax(push(pts(cl),T0,.007),topo(cl),5)); slots(cl,[M['biru'][2]])
PC=pts(cl).reshape(30,120,3); bd.append(bind([np.vstack([PC[9:,0],PC[-1,1:-1],PC[9:,-1][::-1]])],'bcl',.0036))
for q in (o,sk,cl): q_=q.modifiers.new('su','SUBSURF'); q_.levels=0; q_.render_levels=2
# snaps
ts=surf(sk); to=surf(o); SN=[[],[]]
for si,col_ in ((0,3),(1,NU-4)):
    for vz in (.10,.30,.50,.70,.90):
        p=Vector(PS[int(vz*(NV-1)),col_]); l,n,_,_=ts.find_nearest(p); n=-n if n.y>0 else n; SN[si].append((l+n*.003+Vector((-.009 if si==0 else .009,0,0))*(1 if PS[0,0,0]<PS[0,-1,0] else -1)*1.,n))
sn=domes('snapL',SN[0],.0135,bi,flat=.40); sn2=domes('snapR',SN[1],.0135,bi,flat=.40)
bd+= [sn,sn2]
O=[o,sk,cl]+bd
V=recol({k:[(o,0,M[k][0]),(sk,0,M[k][0]),(sk,1,M[k][2]),(cl,0,M[k][2])]+[(q,0,M[k][1]) for q in bd] for k in C})
save(O,'o_rain')
if FINAL:
    final(O,'o_rain',V)
    import shutil
    for k in C: shutil.copy(cloth.R+f'out/o_rain_{k}.png',cloth.R+f'bl/o/o_rain_raw_{k}.png')
    # specular pass: the same coat in black gloss, used by g/_outerpost.py to lift alpha where the PVC shines
    bk=vinyl('#000000','blk',rough=.07); sc=bpy.context.scene; own={q.name for q in O}
    for q in bpy.data.objects:
        if q.type in('MESH','CURVE','CURVES') and q.name not in own and q.name!='Body': q.hide_render=True
    for q in (o,sk,cl):
        for i in range(len(q.data.materials)): q.data.materials[i]=bk
    for q in bd: q.is_holdout=True
    bb=json.load(open(cloth.R+'out/o_rain.json'))['box']; camera(samples=48); cloth._border(sc,bb); bpy.data.objects['Body'].is_holdout=True; shot(cloth.R+'bl/o/o_rain_spec.png'); sc.render.use_border=False
    for q in bd: q.is_holdout=False
    V['biru']()
look(O,cloth.R+'bl/o/o_rain.png',w=1000,h=1200,scale=1.22,cz=1.14)
