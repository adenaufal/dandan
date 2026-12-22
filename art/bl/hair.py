"""Rooted doll hair as Cycles curves. Guides march with gravity and collide with the body; children clump round guides."""
import bpy,numpy as np,math,random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def ev(body):
    dg=bpy.context.evaluated_depsgraph_get(); e=body.evaluated_get(dg); m=e.to_mesh(); mw=e.matrix_world
    V=np.array([mw@v.co for v in m.vertices]); N=np.array([(mw.to_3x3()@v.normal).normalized() for v in m.vertices])
    r=np.zeros(len(m.vertices)*3,'f'); m.attributes['rest'].data.foreach_get('vector',r); r=r.reshape(-1,3)
    F=[tuple(p.vertices) for p in m.polygons]; t=BVHTree.FromPolygons([Vector(v) for v in V],F); e.to_mesh_clear(); return V,N,r,F,t
K=1.62/1.27
def hairline(r,ez):
    x,y,z=r.T; x=x/K; y=.01+(y-.01)/K; z=ez+(z-ez)/K; f=np.interp(y,[-.10,-.07,-.045,-.01,.03,.07,.12],[.083,.080,.062,.012,-.035,-.085,-.10]); f=f-np.clip(np.abs(x)-.045,0,1)*.45*(y<-.03)
    return z-ez>f
def scalp(body,ez,n,seed=1):
    V,N,r,F,t=ev(body); rng=np.random.default_rng(seed); ok=hairline(r,ez)&(r[:,2]>1.55)&~((np.abs(r[:,0])>.098*K)&(r[:,2]<ez+.02))
    f=[p for p in F if all(ok[i] for i in p)]; A=[]; 
    for p in f:
        a=V[p[0]];A.append(np.linalg.norm(np.cross(V[p[1]]-a,V[p[2]]-a)))
    A=np.array(A); pick=rng.choice(len(f),n,p=A/A.sum()); w=rng.random((n,2)); P=np.empty((n,3)); M=np.empty((n,3)); R=np.empty((n,3))
    for i,k in enumerate(pick):
        q=f[k]; a,b=w[i]
        if len(q)==4: W=[(1-a)*(1-b),a*(1-b),a*b,(1-a)*b]
        else: 
            if a+b>1:a,b=1-a,1-b
            W=[1-a-b,a,b]
        P[i]=sum(c*V[j] for c,j in zip(W,q)); M[i]=sum(c*N[j] for c,j in zip(W,q)); R[i]=sum(c*r[j] for c,j in zip(W,q))
    return P,M/np.linalg.norm(M,axis=1,keepdims=True),R,t
def march(P,D,L,tree,steps=44,g=.35,stiff=.8,gap=.012,push=None,gapf=None):
    """P roots, D start directions, L lengths. returns (n,steps,3)"""
    n=len(P); out=np.empty((n,steps,3)); p=P.copy(); d=D/np.linalg.norm(D,axis=1,keepdims=True); out[:,0]=p; h=(L/(steps-1))[:,None]
    for s in range(1,steps):
        G=np.zeros_like(p); G[:,2]=-g
        if push is not None: G=G+push(p,s/(steps-1))
        d=d*stiff+G; d/=np.linalg.norm(d,axis=1,keepdims=True); q=p+d*h
        for i in range(n):
            gp=gap if gapf is None else gapf[i]; gp=gp*min(1,s/4)
            loc,nn,_,dist=tree.find_nearest(Vector(q[i]),.2)
            if loc is None: continue
            v=Vector(q[i])-loc; sd=v.dot(nn)
            if sd<0 or dist<gp:
                q[i]=np.array(loc+nn*gp); 
        d=q-p; d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-9); p=q; out[:,s]=p
    return out
def children(Gp,Pg,Pc,rng,clump=.75,fuzz=.0016,wave=None,spread=.004):
    """Pc child roots -> nearest guide; offsets shrink toward the tip"""
    n,S,_=Gp.shape; d=((Pc[:,None,:]-Pg[None])**2).sum(-1); k=d.argmin(1); t=np.linspace(0,1,S)
    off=(Pc-Pg[k])[:,None,:]*(1-clump*np.minimum(1,t*2.2)**.7)[None,:,None]
    jit=rng.normal(0,1,(len(Pc),1,3))*spread*(np.sin(np.pi*np.minimum(1,t*1.0))**.6)[None,:,None]*(1-.6*t)[None,:,None]
    ph=rng.random((len(Pc),1,3))*6.28; fr=rng.uniform(2,6,(len(Pc),1,1)); fz=np.sin(t[None,:,None]*fr*6.28+ph)*fuzz*t[None,:,None]
    C=Gp[k]+off+jit+fz
    cut=rng.uniform(.82,1.0,len(Pc)); idx=np.linspace(0,1,S)[None,:]*cut[:,None]*(S-1); i0=np.floor(idx).astype(int).clip(0,S-2); fr=(idx-i0)[...,None]
    a=np.take_along_axis(C,i0[...,None].repeat(3,2),1); b=np.take_along_axis(C,(i0+1)[...,None].repeat(3,2),1); return a*(1-fr)+b*fr,k
def curls(Gp,amp,turns,start=.45,phase=None,axis_jit=0,rng=None):
    """helix round the guide from `start` to the tip"""
    n,S,_=Gp.shape; t=np.linspace(0,1,S); T=np.gradient(Gp,axis=1); T/=np.maximum(np.linalg.norm(T,axis=2,keepdims=True),1e-9)
    ref=np.array([0,1,0.0]); U=np.cross(T,ref); U/=np.maximum(np.linalg.norm(U,axis=2,keepdims=True),1e-9); W=np.cross(T,U)
    ph=(rng.random(n)*6.28 if phase is None else phase)[:,None]; a=amp*np.clip((t-start)/(1-start),0,1)**.8; th=ph+turns*6.28*t[None]
    a=np.broadcast_to(a,(n,S)); return Gp+U*(np.cos(th)*a)[...,None]+W*(np.sin(th)*a)[...,None]
def obj(name,C,r0=.00055,r1=.00022,hl=None):
    n,S,_=C.shape; cu=bpy.data.hair_curves.new(name); cu.add_curves([S]*n); cu.attributes['position'].data.foreach_set('vector',C.astype('f').ravel()) if 'position' in cu.attributes else cu.points.foreach_set('position',C.astype('f').ravel())
    t=np.linspace(0,1,S); rad=(r0*(1-t)+r1*t)*np.ones((n,1)); a=cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT'); a.data.foreach_set('value',rad.astype('f').ravel())
    h=cu.attributes.new('hl','FLOAT','CURVE'); h.data.foreach_set('value',(np.zeros(n) if hl is None else hl).astype('f'))
    o=bpy.data.objects.new(name,cu); bpy.context.scene.collection.objects.link(o); return o
def material(name,c1,c2=None,rough=.22,rad=.28):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; K=m.node_tree.links.new; N.remove(N['Principled BSDF'])
    h=N.new('ShaderNodeBsdfHairPrincipled'); h.parametrization='COLOR'; h.inputs['Roughness'].default_value=rough; h.inputs['Radial Roughness'].default_value=rad; h.inputs['Coat'].default_value=.25 if 'Coat' in h.inputs else 0
    a=N.new('ShaderNodeAttribute'); a.attribute_name='hl'; x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[6].default_value=(*c1,1); x.inputs[7].default_value=(*(c2 or c1),1); K(a.outputs['Fac'],x.inputs[0])
    hi=N.new('ShaderNodeHairInfo'); mu=N.new('ShaderNodeHueSaturation'); r=N.new('ShaderNodeMapRange'); r.inputs[3].default_value=.72; r.inputs[4].default_value=1.25; K(hi.outputs['Random'],r.inputs[0]); K(r.outputs[0],mu.inputs['Value']); K(x.outputs[2],mu.inputs['Color'])
    K(mu.outputs[0],h.inputs['Color']); K(h.outputs[0],N['Material Output'].inputs[0]); return m
def lurus(body,ez,n=42000,ng=460,seed=2,L=.66,part=.030):
    """long, side parted, layered, flicked ends, chunky front highlights"""
    rng=np.random.default_rng(seed); P,N,R,t=scalp(body,ez,ng+n,seed); Pg,Ng,Rg=P[:ng],N[:ng],R[:ng]; Pc,Rc=P[ng:],R[ng:]
    side=np.where(Rg[:,0]>part,1.,-1.); front=np.clip((-.02-Rg[:,1])/.07,0,1)
    D=Ng*.55; D[:,0]+=side*(.75+.5*front); D[:,1]+=.55*front*0-.10*front+.25*(1-front); D[:,2]+=.18
    ln=L*(1-.28*front)*rng.uniform(.88,1.06,ng)
    out=np.where(Rg[:,1]<.015,1.,0.)
    def push(p,s):
        G=np.zeros_like(p); 
        # keep face clear: front strands go outwards until below the chin
        k=np.clip((p[:,2]-1.60)/.1,0,1)*front; G[:,0]+=side*.13*k; G[:,1]+=.03*k; G[:,2]-=.55*np.clip((1.66-p[:,2])/.10,0,1)
        G[:,0]+=side*.05*np.clip(s-.75,0,1)*8*(rng.random(len(p))*.3+.85); return G
    gp=march(Pg,D,ln,t,g=.30,stiff=.82,push=push,gapf=rng.uniform(.008,.026,ng))
    gp=curls(gp,.012,1.3,.5,rng=rng)
    c,k=children(gp,Pg,Pc,rng,clump=.55,spread=.0035)
    hl=((front[k]>.45)&(np.abs(Rg[k][:,0]-part)<.045)).astype(float); hl=np.maximum(hl,(rng.random(ng)<.10)[k]*1.0)
    # split into back/front by the depth of the guide below the neck
    yy=gp[:,24:,1].mean(1); fr=(yy<.045)|(Rg[:,1]<0.0)
    return c,k,hl,fr[k]
def fringe(body,ez,n=7500,ng=56,seed=5,part=.036,length=.150,sweep=(-1,-.10,-.38),lift=.16):
    """side-swept fringe that lies on the forehead: starts along the scalp, ends beside the outer brow"""
    rng=np.random.default_rng(seed); P,N,R,t=scalp(body,ez,(ng+n)*5,seed); m=(R[:,1]<-.050)&(R[:,2]>ez+.10)&(R[:,0]<part+.006)&(R[:,0]>-.06); P,N,R=P[m],N[m],R[m]
    Pg,Ng,Rg=P[:ng],N[:ng],R[:ng]; Pc=P[ng:ng+n]; S=np.array(sweep,float)[None]; S=S/np.linalg.norm(S); D=S-Ng*(Ng*S).sum(1,keepdims=True); D/=np.linalg.norm(D,axis=1,keepdims=True); D=D+Ng*lift
    ln=length*(1-.30*np.clip((part-Rg[:,0])/.10,0,1))*rng.uniform(.92,1.06,ng)
    gp=march(Pg,D,ln,t,g=.060,stiff=.92,gapf=rng.uniform(.006,.014,ng),steps=24); c,k=children(gp,Pg,Pc,rng,clump=.60,spread=.0022,fuzz=.0008); return c,k
