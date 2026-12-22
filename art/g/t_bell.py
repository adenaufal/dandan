"""Bell-sleeve peasant top. ./run.sh g/t_bell.py [-- all | -- final]"""
import sys; sys.path.insert(0,'./g')
from _tara import *
load(); T=Torso(); Q=T.field(.85,.16); HZ=lambda p:1.018+.006*math.sin(p.x*18+1); XE=.312
neck=neckfn(1.434,.46,.120,28)
rig=bpy.data.objects['Rig']; J={n:rig.matrix_world@rig.pose.bones[n].head for n in('upperarm_l','lowerarm_l','hand_l','upperarm_r','lowerarm_r','hand_r')}; print('JOINTS',{k:tuple(round(x,3) for x in v) for k,v in J.items()}, 'rest elbow',rig.matrix_world@rig.data.bones['lowerarm_l'].head_local)
def ed(p):
    x,y,z=p; ax=abs(x); t=ss(1.41,1.33,z)*ss(.156,.138,ax)
    if t>0:
        a=math.atan2(x,-(y-CY)); q=T.at(Q,a,z)+.011+.010*ss(1.30,1.05,z); r=math.hypot(x,y-CY); k=lerp(1,max(q/r,1),t); x*=k; y=CY+(y-CY)*k
    s=ss(.13,.20,ax)*ss(1.32,1.36,z)
    if s>0: k=1+s*(.52*math.exp(-((ax-.235)/.06)**2)+.16); y=.055+(y-.055)*k; z=1.418+(z-1.418)*k
    return x,y,z
PW=.026
o=cut('peasant',[neck,lambda p:abs(p.x)-XE,lambda p:HZ(p)-p.z],off=.009,edit=ed,level=2,panels=[lambda p:max(abs(p.x)-PW,1.262-p.z) if p.y<0 else 1])
sim(o,lambda p:max(ss(-.03,-.008,neck(p)),ss(XE-.012,XE-.002,abs(p.x))),frames=22,shrink=-.05,bend=.12,stiff=14,mass=.22,gap=.004); unclip(o,.006)
def folds(x,y,z):
    ph=np.arctan2(x,-(y-.03)); dn=-neck(x,y,z); g=np.exp(-np.maximum(dn,0)/.075)*npss(-.002,.010,dn); pl=1-npss(.012,-.0,np.abs(x)-PW)*(y<0)*npss(1.25,1.27,z); ax=np.abs(x)
    f=(.0040*np.sin(ph*38+2.2*np.sin(ph*5))+.0018*np.sin(ph*61))*g*(ax<.17)
    f=f+(.0045*np.sin(ph*13+1.2*np.sin(z*20)+.5)+.002*np.sin(ph*27))*npss(1.30,1.12,z)*(ax<.17)*npss(1.40,1.34,z)
    ar=np.arctan2(y-.055,z-1.418); sl=npss(.15,.19,ax); f=f+sl*(.0036*np.sin(ar*14+3*np.sin(ax*20))*npss(.20,XE,ax)+.0030*np.sin(ar*11+1)*npss(.24,.17,ax))
    return f*pl
dispr(o,folds); underhand(o)
def crinkle(c,n):
    m,p=base(n,.85,Sheen_Weight=.25); p.inputs['Base Color'].default_value=(*srgb(W(c)),1); r=restco(m); h=noise(m,120,4,scaled(m,r,(2.6,2.6,.42)),.6); bump(m,p,h,.42,.0032); return m
def bord(c,n,img):
    m=crinkle(c,n); decal_h(m,m.node_tree.nodes['Principled BSDF'],img,None,rough=.55,height=.7,dist=.0018,uv=True); return m
C={'krem':('#fff7e8','#c85a32','#8a4a24'),'hijau':('#6b8e5a','#f6e7b4','#c8642e')}; M={}
for k,(a,b,w) in C.items():
    pl=crinkle(a,k+'pl'); decal_h(pl,pl.node_tree.nodes['Principled BSDF'],A+f'ta_pl_{k}.png',(-.0255,1.262,.0255,1.262+.0255*2*1200/420),rough=.5,height=.7,dist=.0018)
    M[k]={'b':crinkle(a,k+'b'),'pl':pl,'bo':bord(a,k+'bo',A+f'ta_bo_{k}.png'),'t':cotton(b,k+'t'),'wood':plastic(w,k+'wood',rough=.3),'dk':cotton('#5a3a28' if k=='krem' else '#2c3d22',k+'dk')}
m=M['krem']; o.data.materials.append(m['b']); o.data.materials.append(m['pl']); region(o,lambda p:abs(p.x)<PW and p.z>1.262 and p.y<0,1,.0022); O=[o]; D=lps(o)
# smocked neck: rows of shirring, then a small frill
P,N=edge(o,D['neck']); ctr=P.mean(0)+np.array([0,.01,.06]); ROW=4
sm=trim(P,N,lambda P:ctr-P,.034,'smock',m['b'],rib=.0105,amp=.0044,th=.005,hugs=.0055,nv=26,over=.005,detail=lambda u,s:.0026*np.cos(s*ROW*TAU)); O.append(sm); n=len(sm.data.vertices)//(26*2-2); W=co(sm)
for r in range(1,ROW+0): 
    j=round((r-.5+.0)/ROW*25); O.append(tubes([np.vstack([W[j*n:j*n+n],W[j*n:j*n+1]])],'shir',.0013,m['t']))
ring=W[25*n:26*n]; NN=nrm(sm)[13*n:14*n]; O.append(ruffle(ring,NN,lambda P:ctr-P,.013,'frill',m['b'],waves=64,amp=.0038,lean=.25,hugs=.004)); 
O.append(tubes([np.vstack([ring,ring[:1]])],'frillst',.0015,m['t']))
# bells: circle cut, sewn at the elbow, falls with gravity
def bell(l,side,ax,L,R1,seed):
    P,N=edge(o,l); P=respl(P,112)[0]; P=smooth1(P[None],5,True,1)[0]; c=P.mean(0); P=c+(P-c)*1.05-np.array(ax,float)/np.linalg.norm(ax)*.010; c=P.mean(0); r0=np.linalg.norm(P-c,axis=1).mean(); ax=np.array(ax,float); ax/=np.linalg.norm(ax); nv=27; G=[]; th=np.arange(112)/112*TAU
    for j in range(nv):
        v=j/(nv-1); d=P-c; pr=d-(d@ax)[:,None]*ax*ss(0,.35,v); pr/=np.linalg.norm(pr,axis=1,keepdims=True); R_=lerp(np.linalg.norm(d,axis=1),r0+(R1-r0)*v**.9,ss(0,.3,v)); R_=R_*(1+.11*v*np.sin(th*7+seed)+.05*v*np.sin(th*12+2*seed)); G.append(c+ax*(L*v)+pr*np.asarray(R_)[:,None])
    G=np.array(G); re=np.stack(np.broadcast_arrays(3+th[None]/TAU*.55,np.full((nv,112),.5),1-np.linspace(0,1,nv)[:,None]*L),-1); b=qmesh('bell'+side,G,re,True)
    sim(b,lambda p:ss(1-.05*L,1-.01*L,p.z),frames=30,shrink=-.02,bend=.18,stiff=16,mass=.30,gap=.004,bodygap=.005)
    q=dense(b,112,nv,5,4,'Bell'+side,True,lambda u,v,P,N:.0028*np.sin(u*40*TAU+2*np.sin(u*9*TAU))*np.exp(-v/.16)*npss(0,.04,v),m=m['b'],uvs=(13 if R1>.11 else 11,1/.16)); q.data.materials.append(m['bo']); mi=np.zeros(len(q.data.polygons),int); mi[(int(q['nv']*.84))*q['nu']:]=1; q.data.polygons.foreach_set('material_index',mi)
    e=rows(q,-1); f=rows(q,1); O.append(tubes([np.vstack([e,e[:1]])],'bhem',.0022,m['t'])); O.append(tubes([np.vstack([f,f[:1]])],'elb',.0050,m['b'])); O.append(ruffle(f,nrm(q)[q['nu']:2*q['nu']],-ax,.012,'elbf',m['b'],waves=30,amp=.0034,lean=.75)); finish(q,.002,0); O.append(q); return q
arr=lambda v:np.array(v)
fl=(J['hand_l']-J['lowerarm_l']).normalized(); fr=(J['hand_r']-J['lowerarm_r']).normalized(); dn=Vector((0,0,-1))
bell(D['sr'],'L',fl*.85+dn*.15,.20,.118,.4); bell(D['sl'],'R',fr*.5+dn*.6,.20,.125,1.7)
# hem: rolled edge and two rows of coloured stitching
P,N=edge(o,D['hem']); O.append(tubes([np.vstack([P,P[:1]])],'hem',.0024,m['b'])); O+=[isoline(o,lambda p,q=q:p.z-HZ(p)-q,'hst',.0014,m['t'],dash=(.008,.004),lift=.003) for q in(.014,.024)]
# neck slit and beaded tie
O.append(isoline(o,lambda p:p.x-.0005,'slit',.0016,m['dk'],lift=.0032,filt=lambda p:p.y<0 and p.z>1.335))
finish(o,.0022,1); t=surf(o); a=at(o,0,1.395)[0]; x0,z0=a.x,a.z
c1=onfront(t,[(x0,z0),(x0-.012,z0-.030),(x0-.010,z0-.070),(x0-.022,z0-.112),(x0-.018,z0-.150)],.005); c2=onfront(t,[(x0,z0),(x0+.012,z0-.026),(x0+.018,z0-.060),(x0+.013,z0-.095),(x0+.022,z0-.122)],.005)
k=np.array(c1[0])+[0,-.004,0]; q=np.linspace(0,1,26); lp=lambda s,L,w,dz:k+np.stack([s*L*np.sin(q*math.pi),-.003-.005*np.sin(q*math.pi),w*np.sin(q*TAU)-dz*np.sin(q*math.pi)],1)
O.append(tubes([c1,c2,lp(-1,.034,.011,.006),lp(1,.030,.010,.012)],'cord',.0026,m['t'])); O.append(ball('knot',[(k+[0,-.003,0],.0062)],m['t'],.9))
O.append(ball('beads',[(c1[-1]+[0,-.004,-.003],.0092),(c1[-1]+[0,-.004,.013],.0066),(c2[-1]+[0,-.004,-.003],.0092),(c2[-1]+[0,-.004,.013],.0066)],m['wood'],.92)); O.append(ball('beads2',[(c1[-1]+[0,-.004,-.0145],.0050),(c2[-1]+[0,-.004,-.0145],.0050)],m['t'],1))
go(O,'t_bell',M,cz=1.22,scale=.84)
