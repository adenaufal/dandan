"""Shoe/legwear helpers on top of bl/shoes.py (shaped outlines, layered soles, block heels, instep placement, leg tubes, fur)."""
import sys; sys.path.insert(0,'./bl')
import shoes
from shoes import *
_ORIG=shoes.outline; CFG=dict(toe=2.3,L=.055,ext=.008); _C={}; DROP={'l':.012,'r':0.}
def oln(side,grow=.007,n=72,**k):
    """outline with a designed toe: toe = superellipse power (2 round, 5 square), L = length of the toe cap, ext = extra length"""
    c_={**CFG,**k}; key=(side,round(grow,5),n,tuple(sorted(c_.items())))
    if key in _C: return _C[key]
    raw,z,lh=_ORIG(side,grow,72); c=raw.mean(0); _,_,vt=np.linalg.svd(raw-c,full_matrices=False); ax=vt[0]*(1 if vt[0][1]>0 else -1); nx=np.array([ax[1],-ax[0]]); a=(raw-c)@ax; b=(raw-c)@nx; a0,a1=a.min(),a.max()
    def w(s):
        X=[]
        for i in range(len(a)):
            j=(i+1)%len(a)
            if (a[i]-s)*(a[j]-s)<=0 and a[i]!=a[j]: X.append(b[i]+(b[j]-b[i])*(s-a[i])/(a[j]-a[i]))
        return min(X),max(X)
    S=np.linspace(a0+.012,a1-.012,60); W=np.array([w(s) for s in S]); mid=W.mean(1); hw=(W[:,1]-W[:,0])/2
    for _ in range(12): mid[1:-1]=(mid[:-2]+2*mid[1:-1]+mid[2:])/4; hw[1:-1]=(hw[:-2]+2*hw[1:-1]+hw[2:])/4
    A=a0+c_['L']; hA=np.interp(A,S,hw); mA=np.interp(A,S,mid); p=c_['toe']; B=a1-.032; hB=np.interp(B,S,hw); mB=np.interp(B,S,mid); e0=a0-c_['ext']; e1=a1+.002
    def sec(s):
        if s<A: return mA,hA*max(0,1-((A-s)/(A-e0))**p)**(1/p)
        if s>B: return mB,hB*max(0,1-((s-B)/(e1-B))**2.3)**(1/2.3)
        return np.interp(s,S,mid),np.interp(s,S,hw)
    ss_=e0+(e1-e0)*(.5-.5*np.cos(np.linspace(0,math.pi,140))); R_=[(s,sec(s)) for s in ss_]; P=[c+ax*s+nx*(m+h) for s,(m,h) in R_]+[c+ax*s+nx*(m-h) for s,(m,h) in R_[::-1][1:-1]]
    L=np.array(P+P[:1]); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]; t=np.linspace(0,d[-1],n,endpoint=False); O=np.stack([np.interp(t,d,L[:,i]) for i in (0,1)],1)
    for _ in range(2): O=(np.roll(O,1,0)+2*O+np.roll(O,-1,0))/4
    zz=lambda x,y,z=z: z(x,y)-DROP[side]; _C[key]=(O,zz,lh); return _C[key]
shoes.outline=lambda side,grow=.007,n=72: oln(side,grow,n)
def frame(side,grow=.007):
    """c (xy centre), ax (toe->heel unit), nx (sideways), a0,a1 (toe and heel along ax)"""
    O,z,_=oln(side,grow); c=O.mean(0); _,_,vt=np.linalg.svd(O-c,full_matrices=False); ax=vt[0]*(1 if vt[0][1]>0 else -1); nx=np.array([ax[1],-ax[0]]); a=(O-c)@ax; return c,ax,nx,a.min(),a.max()
def normals(O):
    T=np.roll(O,-1,0)-np.roll(O,1,0); N=np.stack([T[:,1],-T[:,0]],1); N/=np.linalg.norm(N,axis=1,keepdims=True); c=O.mean(0)
    return N if ((O-c)*N).sum()>0 else -N
def mesh(name,V,F,mats,S=None,flat=()):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in V],[],F); me.attributes.new('rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array(V,'f').ravel()); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    for m in (mats if isinstance(mats,(list,tuple)) else [mats]): me.materials.append(m)
    if S is not None: me.polygons.foreach_set('material_index',S)
    fixn(o)
    for p in me.polygons: p.use_smooth=True
    return o
def slab(name,side,mats,prof,grow=.012,rim=.004,bot=None,spring=.006,n=320,capslot=None,**cfg):
    """layered sole. prof = [(v,off,slot[,mod])] rings from top (v=0) to bottom (v=1); off in metres outwards; slot = band below that ring; mod(i,arc)->extra offset.
    bot(f) = height of the underside above ground as a function of the axis position f (0 toe..1 heel); None = solid to the ground."""
    O,z,_=oln(side,grow,n,**cfg); N=normals(O); c,ax,nx,a0,a1=frame(side,grow); f=((O-c)@ax-a0)/(a1-a0); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(O,axis=0),axis=1))]
    top=np.array([float(z(*p)) for p in O])+rim; B=G+spring*np.clip(1-f/.16,0,1)**2+(np.array([bot(x) for x in f]) if bot else 0); B=np.minimum(B,top-.012); V=[];F=[];S=[]
    for r in prof:
        v,off,sl=r[:3]; mod=r[3] if len(r)>3 else None; Q=O+N*(off+(np.array([mod(i,q) for i,q in enumerate(d)]) if mod else 0*d))[:,None]; Z=top*(1-v)+B*v; V+=list(np.c_[Q,Z])
    m=len(prof)
    for j in range(m-1):
        for i in range(n): F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)); S.append(prof[j][2])
    # caps follow the foot curve
    for end,sg in((0,1),(m-1,-1)):
        prev=end*n; base_=np.array(V[prev:prev+n]); cc=base_[:,:2].mean(0); fc=((cc-c)@ax-a0)/(a1-a0)
        for k in (.94,.8,.6,.4,.2,.05):
            Q=cc+(base_[:,:2]-cc)*k; ff=((Q-c)@ax-a0)/(a1-a0)
            if sg==1: Z=np.array([float(z(*p)) for p in Q])+rim+(base_[:,2]-top)*max(0,(k-.8)/.2)
            else: Z=np.minimum(G+(np.array([bot(x) for x in ff]) if bot else 0)+spring*np.clip(1-ff/.16,0,1)**2,np.array([float(z(*p)) for p in Q])+rim-.012)
            s0=len(V); V+=list(np.c_[Q,Z])
            for i in range(n): F.append((prev+i,prev+(i+1)%n,s0+(i+1)%n,s0+i)); S.append((capslot if capslot is not None else prof[0][2]) if sg==1 else prof[-1][2])
            prev=s0
        F.append(tuple(prev+i for i in range(n))); S.append((capslot if capslot is not None else prof[0][2]) if sg==1 else prof[-1][2])
    return mesh(name,V,F,mats,S)
def ridges(amp,pitch,sharp=1.0): return lambda i,d: amp*(max(0,math.cos(d/pitch*2*math.pi))**sharp)
def lugs(depth,pitch,duty=.5): return lambda i,d: -depth*(ss(duty-.08,duty+.08,abs(((d/pitch)%1)-.5)*2))
def block(name,side,mats,f0=.66,grow=.006,rim=.0,k1=.92,flare=0.,rows=((0,0,0),(.04,.0005,0),(.93,0,1),(.95,.0008,1),(.99,.0008,1),(1,-.0008,1)),lift=0,wst=0.):
    """block heel lofted from the back of the outline. k1 = scale at the ground, wst = waist pinch, rows=(v,off,slot)"""
    O,z,_=oln(side,grow,240); c,ax,nx,a0,a1=frame(side,grow); f=((O-c)@ax-a0)/(a1-a0); A0=a0+(a1-a0)*f0; a=(O-c)@ax; b=(O-c)@nx; q=a>=A0; Bk=np.c_[a[q],b[q]]; th=np.arctan2(Bk[:,1]-Bk[:,1].mean(),Bk[:,0]-A0); Bk=Bk[th.argsort()]
    b0,b1=Bk[0,1],Bk[-1,1]; fr=np.array([[A0-.003*math.sin(t*math.pi),b1+(b0-b1)*t] for t in np.linspace(0,1,26)[1:-1]]); P=np.vstack([Bk,fr])
    L=np.vstack([P,P[:1]]); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]; n=128; t=np.linspace(0,d[-1],n,endpoint=False); P=np.stack([np.interp(t,d,L[:,i]) for i in (0,1)],1)
    for _ in range(5): P=(np.roll(P,1,0)+2*P+np.roll(P,-1,0))/4
    m=P.mean(0); V=[];F=[];S=[]
    vs=[]
    for i,(v,o,s) in enumerate(rows):
        vs.append((v,o,s))
        if i+1<len(rows) and rows[i+1][0]-v>.2: vs+=[(v+(rows[i+1][0]-v)*k/8,o,s) for k in range(1,8)]
    for v,o,s in vs:
        k=lerp(1,k1,v)-wst*math.sin(math.pi*v); X=m+(P-m)*(k+o/.03); W=c+X[:,:1]*ax+X[:,1:]*nx; T=np.array([float(z(*p)) for p in W])+rim; V+=list(np.c_[W,T*(1-v)+(G+lift)*v])
    for j in range(len(vs)-1):
        for i in range(n): F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)); S.append(vs[j][2])
    F.append(tuple(range(n)));S.append(vs[0][2]);F.append(tuple((len(vs)-1)*n+i for i in range(n)));S.append(vs[-1][2]); return mesh(name,V,F,mats,S)
def arch(f0=.42,f1=.62,h=.10): return lambda f: h*ss(f0,f1,f)
def welt(name,sides,mat,rad,grow,off,h,arc=None,n=260,dash=None,**cfg):
    """cord round the sole. h(side,x,y,z,f)->world z, or a number added to the sole height"""
    L=[]
    for s in sides:
        O,z,_=oln(s,grow,n,**cfg); N=normals(O); c,ax,nx,a0,a1=frame(s,grow); Q=O+N*off; P=[Vector((*q,(float(z(*p))+h) if not callable(h) else h(s,*p,float(z(*p)),((p-c)@ax-a0)/(a1-a0)))) for p,q in zip(O,Q)]; L.append(P+P[:2])
    return tubes(L,name,rad,mat,dash,smooth=1)
def ins(t,side,q,u,lift=0,grow=.007):
    """point and normal on the instep of BVH t. q climbs from the toe up to the ankle, u sideways (+u = nx)"""
    c,ax,nx,a0,a1=frame(side,grow); k=.7071; d=Vector((ax[0]*k,ax[1]*k,-k)); up=Vector((ax[0]*k,ax[1]*k,k)); o=Vector((c[0]+nx[0]*u,c[1]+nx[1]*u,-.10))+up*q-d*.25; l,n,_,_=t.ray_cast(o,d,.6)
    if l is None: return None,None
    if n.dot(d)>0: n=-n
    return l+n*lift,n
def lastaxis(side):
    c,ax,nx,a0,a1=frame(side); return Vector((ax[0],ax[1],0)),Vector((nx[0],nx[1],0))
def ring(name,items,R_,r,m,sx=1):
    """torus rings: items=[(pos,normal)]"""
    L=[]
    for l,n in items:
        x=n.orthogonal().normalized(); y=n.cross(x); L.append([l+(x*math.cos(a)+y*math.sin(a)*sx)*R_ for a in np.linspace(0,2*math.pi,25)]+[l+(x*math.cos(.26)+y*math.sin(.26)*sx)*R_])
    return tubes(L,name,r,m,smooth=0)
def frameplate(name,loc,X,Y,w,h,r,m,rnd=.3):
    """rounded rectangular buckle frame as a tube; X,Y unit axes"""
    P=[]
    for a in np.linspace(0,2*math.pi,49):
        cs,sn=math.cos(a),math.sin(a); e=rnd; P.append(loc+X*(w/2*math.copysign(abs(cs)**e,cs))+Y*(h/2*math.copysign(abs(sn)**e,sn)))
    return tubes([P+P[1:2]],name,r,m,smooth=0)
# ---------- legs ----------
_L={}
def leg(side):
    """rest-space leg section: fn(th,z)->(cx,cy,R). th 0 = front, + towards +x. z -.04...80"""
    if side in _L: return _L[side]
    V,r=feet(); s=1 if side=='l' else -1; q=(r[:,0]*s>.012)&(np.abs(r[:,0])<.26); r=r[q]; Z=np.arange(-.03,.841,.015); C=[]
    for z in Z:
        P=r[(np.abs(r[:,2]-z)<.016)]; cx=(P[:,0].min()+P[:,0].max())/2; cy=(P[:,1].min()+P[:,1].max())/2; th=np.arctan2(P[:,0]-cx,-(P[:,1]-cy)); R_=np.hypot(P[:,0]-cx,P[:,1]-cy); M=np.stack([np.ones(len(th))]+[g(k*th) for k in (1,2,3) for g in (np.cos,np.sin)],1); f=np.linalg.lstsq(M.T@M+np.eye(7)*.02*np.diag([0,1,1,1,1,1,1]),M.T@R_,rcond=None)[0]; C.append([cx,cy,*f])
    C=np.array(C)
    for _ in range(3): C[1:-1]=(C[:-2]+2*C[1:-1]+C[2:])/4
    def fn(th,z):
        k=[np.interp(z,Z,C[:,i]) for i in range(9)]; return k[0],k[1],k[2]+sum(k[3+2*(j-1)]*math.cos(j*th)+k[4+2*(j-1)]*math.sin(j*th) for j in (1,2,3))
    _L[side]=fn; return fn
def sleeve(name,side,fn,nu,nv,weights=None):
    """leg tube. fn(th,v)->(z,off[,dx,dy]) : rest height and offset from the skin"""
    lf=leg(side)
    def g(u,v):
        th=2*math.pi*(u+.5); a=fn(th,v); z,off=a[0],a[1]; cx,cy,R_=lf(th,max(-.02,z)); R_+=off; dx,dy=(a[2],a[3]) if len(a)>2 else (0,0); return (cx+R_*math.sin(th)+dx,cy-R_*math.cos(th)+dy,z)
    o=grid(name,g,nu,nv,True,weights); f=o.data.polygons[len(o.data.polygons)//2]; c=sum((o.data.vertices[i].co for i in range((nv//2)*nu,(nv//2)*nu+nu)),Vector())/nu
    if f.normal.dot(f.center-c)<0: o.data.flip_normals()
    return o
def snoise(seed,ks=(1,2,3,4),amp=1.0):
    """smooth periodic noise fn(th) in about -1..1"""
    r=np.random.default_rng(seed); A=r.normal(0,1,len(ks))/np.array(ks)**.7; P=r.uniform(0,6.28,len(ks)); s=np.abs(A).sum(); return lambda th: amp*sum(a*math.cos(k*th+p) for a,k,p in zip(A,ks,P))/s*1.6
# ---------- fur ----------
def furmat(name,c,tip,rough=.45):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; K=m.node_tree.links.new; p=N['Principled BSDF']; hi=N.new('ShaderNodeHairInfo'); x=mixc(m,ramp(m,hi.outputs['Intercept'],[(0,0.),(.75,1.)]),srgb(c),srgb(tip)); h=N.new('ShaderNodeHueSaturation'); r=N.new('ShaderNodeMapRange'); r.inputs[3].default_value=.86; r.inputs[4].default_value=1.12; K(hi.outputs['Random'],r.inputs[0]); K(r.outputs[0],h.inputs['Value']); K(x,h.inputs['Color']); K(h.outputs[0],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.8; p.inputs['Sheen Weight'].default_value=.6; p.inputs['Subsurface Weight'].default_value=0; return m
def fur(name,o,filt,n,length,m,seed=1,clumps=260,r0=.0007,droop=.5,curl=.25,up=0.):
    """short clumped fur on faces of o where filt(world centre) is true"""
    from hair import obj
    rng=np.random.default_rng(seed); P=[p for p in o.data.polygons if filt(p.center)]; A=np.array([p.area for p in P]); k=rng.choice(len(P),n+clumps,p=A/A.sum()); R_=[];N_=[]
    for i in k:
        vs=[o.data.vertices[j] for j in P[i].vertices]; w=rng.dirichlet(np.ones(len(vs))); R_.append(sum((v.co*q for v,q in zip(vs,w)),Vector())); N_.append(sum((v.normal*q for v,q in zip(vs,w)),Vector()).normalized())
    R_=np.array(R_); N_=np.array(N_); T=8; t=np.linspace(0,1,T)[None,:,None]; g=np.array([0,0,-1.]); L=length*rng.choice([.65,.85,1.1],n+clumps,p=[.3,.4,.3])*rng.uniform(.85,1.15,n+clumps); D=N_+rng.normal(0,curl,(n+clumps,3))+np.array([0,0,up]); D/=np.linalg.norm(D,axis=1,keepdims=True); E=R_[:,None]+D[:,None]*t*L[:,None,None]+g*droop*(t**2)*L[:,None,None]
    Gd,Ch=E[:clumps],E[clumps:]; rg,rc=R_[:clumps],R_[clumps:]; j=((rc[:,None]-rg[None])**2).sum(-1).argmin(1); w=.72*t**1.2; C=Ch*(1-w)+(Gd[j]+rng.normal(0,.0012,(n,1,3)))*w; h=obj(name,C,r0,r0*.25); h.data.materials.append(m); return h
# ---------- materials ----------
def leather(c,name,rough=.34,grain=.12):
    m,p=base(name,rough,Coat_Weight=.35,Coat_Roughness=.18); p.inputs['Base Color'].default_value=(*srgb(c),1); bump(m,p,noise(m,380,3,rough=.6),grain,.0012); return m
def suede(c,name):
    m,p=base(name,.92,Sheen_Weight=.8,Sheen_Roughness=.45); col=srgb(c); p.inputs['Sheen Tint'].default_value=(*[min(1,x*1.3+.12) for x in col],1); N,K=nd(m); a=mixc(m,ramp(m,noise(m,26,5,rough=.6),[(.36,0.),(.66,.55)]),tuple(x*.80 for x in col),tuple(min(1,x*1.28+.02) for x in col)); K(mixc(m,ramp(m,noise(m,520,2),[(.4,0.),(.7,.25)]),a,tuple(x*.6 for x in col)),p.inputs['Base Color']); bump(m,p,noise(m,480,3),.22,.0012); return m
def ribknit(c,name,dark=.62,amp=0):
    """yarn look: fine v-stitches in uv space, valleys darkened through ambient occlusion"""
    m,p=base(name,.92,Sheen_Weight=.16,Sheen_Roughness=.5); N,K=nd(m); col=srgb(c); p.inputs['Sheen Tint'].default_value=(*[min(1,x*1.2+.05) for x in col],1); ao=N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.006; ao.samples=6; K(mixc(m,ramp(m,ao.outputs['AO'],[(.25,0.),(.85,1.)]),tuple(x*dark for x in col),col),p.inputs['Base Color']); bump(m,p,noise(m,900,2),.25,.0008); return m
def glitter(c,name):
    m,p=base(name,.25,Metallic=.7); N,K=nd(m); v=N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=420; K(restco(m),v.inputs[0]); col=srgb(c); K(mixc(m,.6,col,v.outputs['Color'],'SOFT_LIGHT'),p.inputs['Base Color']); nm=N.new('ShaderNodeNormalMap'); K(mixc(m,.35,(.5,.5,1),v.outputs['Color']),nm.inputs['Color']); g=N.new('ShaderNodeBump'); K(v.outputs['Color'],g.inputs['Height']); g.inputs['Strength'].default_value=.8; g.inputs['Distance'].default_value=.004; K(g.outputs[0],p.inputs['Normal']); return m
def clearpvc(c,name,a0=.22,a1=.9):
    m,p=base(name,.05,Coat_Weight=1.,Coat_Roughness=.02); p.inputs['Base Color'].default_value=(*srgb(c),1); N,K=nd(m); lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.45; q=N.new('ShaderNodeMapRange'); q.inputs[3].default_value=a0; q.inputs[4].default_value=a1; K(lw.outputs['Facing'],q.inputs[0]); K(q.outputs[0],p.inputs['Alpha']); return m
def swap(objs,sets):
    """sets={'pink':{oldmat:newmat}} -> variants for final(). objects keep slot order"""
    base_=[(o,[s for s in o.data.materials]) for o in objs]
    def mk(d):
        def f():
            for o,L in base_:
                for i,m in enumerate(L): o.data.materials[i]=d.get(m.name,m)
        return f
    return {k:mk(d) for k,d in sets.items()}
def close(objs,name,w=760,h=560,scale=.42,cx=.055,cz=-.12,s=24,**k): look(objs,R+f'bl/o/{name}.png',w=w,h=h,scale=scale,cx=cx,cz=cz,samples=s,**k)
# ---------- part 2: boots ----------
def band(o,fs,mat,lift,name,mask=None):
    """strap: a clean strip copied from the finished surface where every f(rest)<0, lifted by `lift`"""
    b=o.copy(); b.data=o.data.copy(); b.name=name; b.modifiers.clear(); bpy.context.scene.collection.objects.link(b); bm=bmesh.new(); bm.from_mesh(b.data); ly=bm.verts.layers.float_vector['rest']
    for f in fs: snaplast(bm,f,ly,True)
    bm.normal_update()
    for v in bm.verts: v.co+=v.normal*lift
    bm.to_mesh(b.data); bm.free(); b.data.materials.clear(); b.data.materials.append(mat)
    for p in b.data.polygons: p.material_index=0; p.use_smooth=True
    return b
def disp(o,fn):
    """push vertices along the normal by fn(rest p)"""
    r=rest(o); N=[v.normal.copy() for v in o.data.vertices]
    for v,n,p in zip(o.data.vertices,N,r): v.co+=n*fn(Vector(p))
    o.data.update()
def theta(p):
    s='l' if p.x>0 else 'r'; cx,cy,_=leg(s)(0,max(-.02,p.z)); return math.atan2(p.x-cx,-(p.y-cy))
def sp(t,side,th,z,lift=0,out=.2):
    """point on a shaft at rest angle th and rest height z (BVH t)"""
    cx,cy,_=leg(side)(0,z); M=bonemat('calf_'+side); c=M@Vector((cx,cy,z)); d=(M.to_3x3()@Vector((math.sin(th),-math.cos(th),0))).normalized(); l,n,_,_=t.ray_cast(c+d*out*.5,-d,out)
    if l is None: return c,d
    if n.dot(d)<0: n=-n
    return l+n*lift,n
def facing(side,wx):
    """rest angle whose world direction is (wx,-1): 0 looks at the camera"""
    M=bonemat('calf_'+side).to_3x3(); w=Vector((wx,-1,0)).normalized(); return max(np.linspace(-math.pi,math.pi,361),key=lambda a:(M@Vector((math.sin(a),-math.cos(a),0))).dot(w))
def buckle(l,n,up,w,h,met,name='bk',r=.0021,keeper=None,tail=.0):
    """frame + prong (+ metal keeper loop at the side). up = strap's cross direction. returns [objects]"""
    Y=(up-n*up.dot(n)).normalized(); X=Y.cross(n).normalized(); O=[frameplate(name,l+n*.002,X,Y,w,h,r,met)]
    O.append(tubes([[l+X*(-w*.5)+n*.003,l+n*.0045,l+X*(w*.56)+n*.0032]],name+'p',r*.72,met,smooth=0))
    if keeper: O.append(frameplate(name+'k',l+X*keeper+n*.0012,X,Y,h*.24,h*.86,r*.9,met,rnd=.35))
    return O
def zipper(t,side,pts,met,tape,name='zip'):
    """pts=[(th,z)] top to bottom: tape edges + metal teeth + slider"""
    P=[sp(t,side,a,z,.0012) for a,z in pts]; C_=[p for p,_ in P]; O=[]; X=[]
    for i,(p,n) in enumerate(P): T=(C_[min(i+1,len(C_)-1)]-C_[max(i-1,0)]).normalized(); X.append(T.cross(n).normalized())
    O.append(tubes([[p+x*s*.0050 for (p,_),x in zip(P,X)] for s in(-1,1)],name+'t',.0016,tape,smooth=1)); O.append(tubes([C_],name+'m',.0022,met,dash=(.0024,.0018),smooth=1)); return O,P,X
def run(name,O,VS,final_=False,slot=None,extra=(),**cl):
    """proof / production switch shared by all items"""
    a=sys.argv
    if final_: final(O,name,VS)
    else:
        save(O,name); close(O,name,**cl)
        if 'all' in a:
            for k in list(VS)[1:]: VS[k](); close(O,f'{name}_{k}',**cl)
def qmax(t,side,q0=-.09,u=0,grow=.007):
    """highest q on the instep before the ray falls into the collar opening"""
    pr=None; best=q0
    for q in np.arange(q0,.09,.001):
        l,n=ins(t,side,q,u,0,grow)
        if l is None: continue
        if pr is not None and (l-pr).length>.012: break
        pr=l; best=q
    return best
