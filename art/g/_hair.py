"""Hair kit for the h_* styles (hair/face artist). All shapes are built in HEAD REST space (part line x=0, eyes z=1.748, crown z~1.93) and moved to the pose at the end."""
import sys; np_=None; sys.path[:0]=['./bl','./g']
from cloth import *
import hair
EZ=1.748
# inputs of the hair shader, tuned so the RENDER reads as the brief colours (#17120F, #3a1c12/#d9a05a, #b07a3c/#f0d29a, #7a1522/#c8323c, #e3c98f/#ff7fb5, #14161f/#2fa8e0)
COL={'hitam':('#17120F','#17120F'),'cokelat':('#3f1c0f','#e8844a'),'madu':('#b46a34','#ffae62'),'merah':('#7a1522','#d42c3a'),'pirang':('#ffbe7c','#ff6a94'),'biru':('#14161f','#2a84f4')}
class Head: pass
def setup(ears=True):
    load(); h=Head(); h.ears=ears; b=bpy.data.objects['Body']; V,N,r,F,_=hair.ev(b); h.M=bonemat('Head'); Mi=h.M.inverted(); A=np.array(Mi); h.V=V@A[:3,:3].T+A[:3,3]; h.N=N@A[:3,:3].T; h.r=r; h.F=F
    T=h.V.copy()
    if not ears: lim=np.interp(r[:,2],[1.64,1.70,1.76,1.80],[.098,.104,.112,.1205]); m=(r[:,2]>1.64)&(r[:,2]<1.80)&(r[:,1]>-.055)&(r[:,1]<.10)&(np.abs(r[:,0])>lim); T[m,0]=np.sign(T[m,0])*lim[m]   # ears folded flat under the hair
    h.t=BVHTree.FromPolygons([Vector(v) for v in T],F); h.g=np.array(Mi.to_3x3()@Vector((0,0,-1))); return h
def world(h,C):
    A=np.array(h.M); return C@A[:3,:3].T+A[:3,3]
def hairf(r,inset=0):
    """>0 inside the hair area"""
    x,y,z=r.T; K=hair.K; ax=np.abs(x)/K; yy=.01+(y-.01)/K
    f=np.interp(yy,[-.10,-.07,-.045,-.01,.03,.07,.12],[.080,.077,.060,.012,-.035,-.085,-.10]); f=f-np.clip(ax-.045,0,1)*.45*(yy<-.03)
    v=(z-EZ)/K-f; ear=(np.abs(x)>.1185)&(z<EZ+.036)&(y<.10); return np.where(ear|(z<1.55),-1,v-inset)
def scalp(h,n,seed=1,inset=0,edge=.22):
    """n roots; a share of them sits in the first 7 mm so the hairline is dense and crisp"""
    if edge:
        P,N,R=scalp(h,int(n*(1-edge)),seed,inset,0); p,q,r=scalp(h,n*4,seed+900,inset,0); m=np.flatnonzero(hairf(r)<.007)[:n-len(P)]; P,N,R=np.r_[P,p[m]],np.r_[N,q[m]],np.r_[R,r[m]]; i=np.random.default_rng(seed).permutation(len(P)); return P[i],N[i],R[i]
    rng=np.random.default_rng(seed); ok=hairf(h.r,-.02)>0; f=[q for q in h.F if any(ok[i] for i in q)]; T=[]
    for q in f:
        T.append(q[:3]); 
        if len(q)==4: T.append((q[0],q[2],q[3]))
    T=np.array(T); a=np.linalg.norm(np.cross(h.V[T[:,1]]-h.V[T[:,0]],h.V[T[:,2]]-h.V[T[:,0]]),axis=1); m=int(n*2.2); pk=rng.choice(len(T),m,p=a/a.sum()); u=rng.random((m,2)); s=u.sum(1)>1; u[s]=1-u[s]; w=np.c_[1-u.sum(1),u][...,None]
    P,N,R=[(q[T[pk]]*w).sum(1) for q in (h.V,h.N,h.r)]; k=np.flatnonzero(hairf(R,inset)>0)[:n]; N=N/np.linalg.norm(N,axis=1,keepdims=True); P=P+N*.0024; return P[k],N[k],R[k]
def unit(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
WIN=(0,1.700,.114,.152)
def ear(r): return (np.abs(r[:,0])>.1165)&(r[:,2]>1.645)&(r[:,2]<1.790)&(r[:,1]>-.055)&(r[:,1]<.09)
def sidewin(s,shift=.05,cz=1.700,rx=.164,rz=.150):
    """one face window per strand; the centre sits on the far side, so every strand slides to its own side"""
    s=np.asarray(s,float); return (-s*shift,np.full(s.shape,cz),np.full(s.shape,rx),np.full(s.shape,rz))
def keepface(p,win=WIN,ymax=.0):
    """face window: strands in front of the ears slide round an oval (x, z, half width, half height)"""
    cx,cz,rx,rz=[np.asarray(v,float) for v in win]
    if p.ndim==3: cx,cz,rx,rz=[v[...,None] for v in (cx,cz,rx,rz)]
    q=p.copy(); dx=(p[...,0]-cx)/rx; dz=(p[...,2]-cz)/rz; d=np.maximum(np.hypot(dx,dz),.02); w=np.clip((ymax-p[...,1])/.02,0,1)*(d<1); k=1+(1/d-1)*w; q[...,0]=cx+dx*k*rx; q[...,2]=cz+dz*k*rz; return q
def march(h,P,D,L,S=56,g=.3,stiff=.82,push=None,gap=.012,rise=.03,stick=0,win=WIN,side=None):
    n=len(P); out=np.empty((n,S,3)); p=P.copy(); d=unit(D); out[:,0]=p; st=(np.ones(n)*L/(S-1))[:,None]; arc=0*st[:,0]; gap=np.ones(n)*gap
    for s in range(1,S):
        d=d*stiff+g*h.g
        if push is not None: d=d+push(p,s/(S-1),arc)
        d=unit(d); q=p+d*st; arc=arc+st[:,0]; gg=np.maximum(.0024,gap*np.minimum(1,arc/rise))
        if win=='side': q=keepface(q,sidewin(np.where(q[:,2]>1.83,side,np.sign(q[:,0]+1e-6))))
        elif win: q=keepface(q,win)
        for i in range(n):
            l,nn,_,ds=h.t.find_nearest(Vector(q[i]),.25)
            if l is None: continue
            sd=(Vector(q[i])-l).dot(nn)
            if sd<0 or ds<gg[i]: q[i]=np.array(l+nn*gg[i])
            elif stick and l.z>EZ+.01 and ds>gg[i]: q[i]+=(np.array(l+nn*gg[i])-q[i])*stick
        d=unit(q-p); p=q; out[:,s]=p
    return smooth(out,3)
def smooth(C,it=2):
    C=C.copy()
    for _ in range(it): C[:,1:-1]=(C[:,:-2]+2*C[:,1:-1]+C[:,2:])/4
    return C
def interp(G,Pg,Pc,gg=None,gc=None,k=4):
    n,S,_=G.shape; out=np.empty((len(Pc),S,3)); gg=np.zeros(n) if gg is None else gg; gc=np.zeros(len(Pc)) if gc is None else gc
    for a in np.unique(gc):
        i=np.flatnonzero(gg==a); j=np.flatnonzero(gc==a); d=((Pc[j,None]-Pg[None,i])**2).sum(-1); o=np.argpartition(d,k,1)[:,:k]; dd=np.take_along_axis(d,o,1); w=1/(dd+4e-6); w/=w.sum(1,keepdims=True)
        out[j]=np.einsum('nk,nksc->nsc',w,G[i[o]])
    t=np.linspace(0,1,S)[None,:,None]; return out+(Pc-out[:,0])[:,None]*(1-.75*np.minimum(1,t*2))
def locks(C,Pc,nl,rng,clump=.7,start=.15,var=.004,lvar=.08,grp=None,spread=.0015,tip=.0):
    """gather strands into nl tapering locks. returns curves, lock id"""
    n,S,_=C.shape; c=rng.choice(n,nl,replace=False); d=((Pc[:,None]-Pc[None,c])**2).sum(-1)
    if grp is not None: d=d+(grp[:,None]!=grp[None,c])*9
    k=d.argmin(1); t=np.linspace(0,1,S)[None,:,None]; w=clump*np.clip((t-start)/(1-start),0,1)**.8; off=rng.normal(0,var,(nl,1,3))*np.array([1,1,.3]); ph=rng.random((n,1,3))*6.28; f=rng.uniform(1,3,(n,1,1))
    lk=C[c]+off*np.clip(t*1.6-.3,0,1); o=C*(1-w)+lk[k]*w+rng.normal(0,spread,(n,1,3))*np.clip(t*3,0,1)*(1-tip*t)+np.sin(t*f*6.28+ph)*.0009*t
    return trim(o,(1-lvar*rng.random(nl))[k]*(1-.09*rng.random(n)**2)),k
def trim(C,cut):
    n,S,_=C.shape; x=np.linspace(0,1,S)[None]*np.asarray(cut)[:,None]*(S-1); i=np.floor(x).astype(int).clip(0,S-2); f=(x-i)[...,None]; ii=i[...,None].repeat(3,2); return np.take_along_axis(C,ii,1)*(1-f)+np.take_along_axis(C,ii+1,1)*f
def trimz(C,zf):
    """cut every strand where it first passes below z (blunt hem)"""
    S=C.shape[1]; b=C[:,:,2]<zf[:,None]; k=np.where(b.any(1),b.argmax(1),S-1); return trim(C,k/(S-1))
def sweep(h,P,A,gap=.012,S=30,rise=.25,arch=0,end=.012):
    """sleek pulled hair: from root P along the skull to anchor A"""
    t=np.linspace(0,1,S); C=P[:,None]*(1-t[None,:,None])+A[:,None]*t[None,:,None]; gap=np.ones(len(P))*gap
    for i in range(len(P)):
        for s in range(1,S):
            q=Vector(C[i,s]); l,nn,_,_=h.t.find_nearest(q); r=(gap[i]*(1-t[s])+end*t[s]+arch*math.sin(math.pi*t[s]))*min(1,t[s]/rise); r=max(r,.0024); C[i,s]=np.array(l+nn*r)
    return smooth(C,3)
def frame(path):
    T=unit(np.gradient(path,axis=0)); U=np.empty_like(T); u=np.cross(T[0],[0,1,0.]); u/=np.linalg.norm(u)
    for i,t in enumerate(T): u=u-t*u.dot(t); u/=np.linalg.norm(u); U[i]=u
    return T,U,np.cross(T,U)
def bez(pts,S=60):
    """smooth curve through points (Catmull-Rom)"""
    p=np.array(pts,float); p=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); n=len(p)-3; o=[]
    for x in np.linspace(0,n-1e-6,S*4):
        i=int(x); t=x-i; a,b,c,d=p[i:i+4]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return resample_n(np.array(o),S)
def resample_n(P,S):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; t=np.linspace(0,d[-1],S); return np.stack([np.interp(t,d,P[:,i]) for i in range(3)],1)
def helix(C,amp,turns,start,phase,tight=0):
    """barrel curl: every strand of a lock turns with the same phase, so the lock reads as one ribbon"""
    n,S,_=C.shape; t=np.linspace(0,1,S); T=unit(np.gradient(C,axis=1)); U=unit(np.cross(T,np.array([0,1,0.]))); W=np.cross(T,U); e=np.clip((t-start)/(1-start),0,1); a=np.asarray(amp).reshape(-1,1)*np.minimum(1,e*3.2)*(1-.25*e); th=np.asarray(phase).reshape(-1,1)+np.asarray(turns).reshape(-1,1)*6.28*e**(1-tight)
    return C+U*((np.cos(th)-np.cos(np.asarray(phase).reshape(-1,1))*(1-np.minimum(1,e*3)))*a)[...,None]+W*(np.sin(th)*a)[...,None]
def capmesh(h,name='cap',inset=.004,part=None,gap=.0036):
    """matt under-cap in the hair colour, so no skin can shine through. part(y): leave a clean skin line there"""
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in h.r],[],h.F); bm=bmesh.new(); bm.from_mesh(me)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<1.55],context='VERTS')
    f=lambda p:-float(hairf(np.array([p]),inset)[0]); g=lambda p:gap-abs(p.x-float(part(np.array([p.y]))[0])) if p.y<.03 and p.z>1.8 else -1.
    if part is not None: bmesh.ops.triangulate(bm,faces=bm.faces[:]); bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if all(abs(v.co.x)<.035 and v.co.z>1.80 and v.co.y<.05 for v in e.verts)],cuts=3,use_grid_fill=True); snapcut(bm,g,Matrix())
    snapcut(bm,f,Matrix()); bm.normal_update()
    for v in bm.verts: v.co=h.M@(v.co+v.normal*.0006)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    for p in me.polygons: p.use_smooth=True
    return o
def cside(C): i=np.abs(C[...,2]-1.75).argmin(1); return np.sign(C[np.arange(len(C)),i,0]+1e-6)
def clean(C,zmax=1.985,brow=True):
    """False for strands that cross the face or jump"""
    x,y,z=C[...,0],C[...,1],C[...,2]; bad=((np.abs(x)<.080)&(y<-.03)&(z>1.55)&(z<1.782)).any(1); bad|=((np.abs(x)<.058)&(y<-.03)&(z>1.44)&(z<1.60)).any(1)|(brow&(np.abs(x-.012)<.036)&(y<-.05)&(z>1.775)&(z<1.815)).any(1)|(z.max(1)>zmax); st=np.linalg.norm(np.diff(C,axis=1),axis=2); return ~(bad|(st.max(1)>.040))
def ribbon(C,k,q=.35):
    """highlight = the lowest locks of the fringe, one clean ribbon along the forehead"""
    z=np.array([C[k==i,14:24,2].mean() if (k==i).any() else 9 for i in range(k.max()+1)]); return (z<=np.quantile(z[z<9],q))[k]*1.
def solid(name,c,rough=.75):
    m,p=base(name,rough); p.inputs['Base Color'].default_value=(*[x*.55 for x in srgb(c)],1); p.inputs['Specular IOR Level'].default_value=.15; return m
def mats(solidstyle=False,band=0):
    M={}
    for k,(a,b) in COL.items():
        if solidstyle: a={'biru':'#16618f'}.get(k,a); b=a
        M[k]=(hairmat('hair_'+k,srgb(a),srgb(b),band),solid('cap_'+k,a)); glow(M[k][0],{'pirang':.028,'madu':.008}.get(k,0))
    return M
HX=.028; BZ=1.868; IOR=1.32; EARS=False
def glow(m,e):
    """lift for the light colours: hair shaders lose about a third of a blonde's brightness under this light"""
    if not e: return
    N=m.node_tree.nodes; K=m.node_tree.links.new; b=[n for n in N if n.type=='BSDF_HAIR_PRINCIPLED'][0]; o=[n for n in N if n.type=='OUTPUT_MATERIAL'][0]; x=N.new('ShaderNodeEmission'); x.inputs[1].default_value=e; K(b.inputs['Color'].links[0].from_socket,x.inputs[0]); a=N.new('ShaderNodeAddShader'); K(b.outputs[0],a.inputs[0]); K(x.outputs[0],a.inputs[1]); K(a.outputs[0],o.inputs[0])
def hairmat(name,c1,c2,band=0):
    m=hair.material(name,c1,c2,rough=.24,rad=.38); N=m.node_tree.nodes; b=[n for n in N if n.type=='BSDF_HAIR_PRINCIPLED'][0]; b.inputs['Coat'].default_value=0; b.inputs['IOR'].default_value=IOR
    if 'Random Roughness' in b.inputs: b.inputs['Random Roughness'].default_value=.1
    r=[n for n in N if n.type=='MAP_RANGE'][0]; r.inputs[3].default_value=.80; r.inputs[4].default_value=1.15
    if band:   # glassy halo: one bright band round the head, with a combed edge
        K=m.node_tree.links.new; ge=N.new('ShaderNodeNewGeometry'); s=N.new('ShaderNodeSeparateXYZ'); K(ge.outputs['Position'],s.inputs[0]); hi=[n for n in N if n.type=='HAIR_INFO'][0]
        def M(op,a,b):
            q=N.new('ShaderNodeMath'); q.operation=op
            for i,v in enumerate((a,b)):
                if isinstance(v,(int,float)): q.inputs[i].default_value=v
                else: K(v,q.inputs[i])
            return q.outputs[0]
        x=M('SUBTRACT',s.outputs[0],HX); z0=M('SUBTRACT',BZ,M('MULTIPLY',M('MULTIPLY',x,x),3.2)); d=M('SUBTRACT',s.outputs[2],M('ADD',z0,M('MULTIPLY',M('SUBTRACT',hi.outputs['Random'],.5),.022))); e=M('EXPONENT',M('MULTIPLY',M('MULTIPLY',d,d),-1/(.011**2)),0)
        old=b.inputs['Color'].links[0].from_socket; K(mixc(m,M('MULTIPLY',e,band),old,tuple(min(.9,c*2.6+.10) for c in c1)),b.inputs['Color']); b.inputs['Roughness'].default_value=.17
    return m
def comb(P,N,R,s,lift=.45,part=0,back=(-.065,.030)):
    """start directions: to the sides at the front, straight back behind it, so the crown closes over the part"""
    b=np.array([ss(back[0],back[1],y) for y in R[:,1]]); fr=np.clip((-.02-R[:,1])/.07,0,1); D=N*(lift*(1-.6*b))[:,None]; lat=np.clip((R[:,0]-part)/.06,-1,1); D[:,0]+=(1-b)*s*(.9+.3*fr)+b*lat*1.0; D[:,1]+=-.10*fr+.95*b*(1-.5*np.abs(lat)); D[:,2]+=.10; return D
def gid(R,s): return np.where(R[:,1]>-.005,2.,s)
def fringe(h,part,rng,n=7000,seed=21,xl=-.050,low=0.,ends=((-.126,-.052,1.64),),gap=.009,lift=.010,nl=18,lvar=.35):
    """side-swept fringe: explicit path root -> over the brow -> temple -> cheek. low>0 lifts the lower edge"""
    P,N,R=scalp(h,30000,seed); m=(R[:,1]<-.040)&(R[:,0]<part(R[:,1])-.002)&(R[:,0]>xl); P,N,R=P[m],N[m],R[m]; ng=min(150,len(P)//3); Pg,Rg=P[:ng],R[:ng]; Pc,Rc=P[ng:ng+n],R[ng:ng+n]; S=44; G=np.empty((ng,S,3)); r2=np.random.default_rng(1)
    v=np.clip((Rg[:,2]-1.850)/.055,0,1); u=np.clip((.03-Rg[:,0])/.08,0,1)
    for i in range(ng):
        pts=[Pg[i],Pg[i]+np.array([-.020,-.010,.004+.004*v[i]]),(-.066-.012*u[i],-.118,1.808+low+.024*v[i]+.006*u[i]),(-.1165-.007*v[i],-.066,1.764+.012*v[i])]+[np.array(e)+np.array([-.012*v[i],0,0]) for e in ends]
        c=bez(pts,S); t=np.linspace(0,1,S); gg=gap+lift*v[i]
        for s in range(1,S):
            l,nn,_,ds=h.t.find_nearest(Vector(c[s])); g=max(.0024,gg*min(1,t[s]/.15)); q=np.array(l+nn*g); w=min(1,max(0,(c[s,2]-1.745)/.03)); inside=(Vector(c[s])-l).dot(nn)<g; c[s]=q if inside else c[s]*(1-w)+q*w
        G[i]=c
    G=smooth(G,4); C=interp(G,Pg,Pc,k=5); C,k=locks(C,Pc,nl,rng,clump=.80,start=.25,var=.0022,lvar=lvar,spread=.0011,tip=.6); return C,k
def bundle(path,n,rng,rad,nl=14,shrink=.45,lvar=.3,flat=1.,var=.15,twist=0,S=None):
    """tail or lock along a path. rad(t) = half thickness. strands sit in nl sub-locks"""
    S=S or len(path); T,U,W=frame(path); t=np.linspace(0,1,S); a=rng.random(n)*6.28; r=np.sqrt(rng.random(n)); D=np.c_[r*np.cos(a),r*np.sin(a)]; c=rng.choice(n,nl,replace=False); k=((D[:,None]-D[None,c])**2).sum(-1).argmin(1); L=D[c]*np.clip(1+rng.normal(0,var,(nl,1)),.8,1.12)
    sh=1-shrink*t-(.93-shrink)*np.clip((t-.78)/.22,0,1)**1.6; X=(L[k][:,None]*(1+.10*np.sin(t*6.28*rng.uniform(.5,1.4,(nl,1))+rng.random((nl,1))*6.28))[k][...,None])+(D-D[c][k])[:,None]*sh[None,:,None]+rng.normal(0,.03,(n,1,2))
    if twist: th=twist*6.28*t; co,si=np.cos(th)[None],np.sin(th)[None]; X=np.stack([X[...,0]*co-X[...,1]*si,X[...,0]*si+X[...,1]*co],-1)
    R=np.array([rad(x) for x in t])[None,:,None]; C=path[None]+U[None]*X[...,:1]*R+W[None]*X[...,1:]*R*flat; return trim(C,(1-lvar*rng.random(nl))[k]*(1-.16*rng.random(n)**2)),k
def anchor(h,p):
    l,n,_,_=h.t.find_nearest(Vector(p)); return np.array(l),np.array(n)
def pulled(h,Pc,Rc,side,As,rng,ng=360,gap=.007,nl=170,clump=.35):
    """sleek hair pulled to the anchor of its side. returns curves and the angle of each root round its anchor (for clean stripes)"""
    A=np.array([As[0][0] if s<0 else As[1][0] for s in side]); i=rng.choice(len(Pc),ng,replace=False); d=np.linalg.norm(Pc[i]-A[i],axis=1); G=sweep(h,Pc[i],A[i],gap=gap*(.7+.6*np.clip(d/.15,0,1)),end=.010); C=interp(G,Pc[i],Pc,side[i],side,k=4); C,k=locks(C,Pc,nl,rng,clump=clump,start=.22,var=.0010,lvar=0,grp=side,spread=.0008); C[:,-1]=C[:,-2]; return C,k
def ball(name,c,r,m,sc=(1,1,1),h=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,radius=r,location=tuple(world(h,np.array(c)[None])[0]) if h else c); o=bpy.context.object; o.name=name; o.scale=sc; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth=True
    return o
def ring(h,name,c,n,R,r,m,wob=.0,seed=0):
    q=Vector(n).to_track_quat('Z','Y').to_matrix(); L=[]; rr=random.Random(seed); f=rr.random()*6
    for i in range(49): a=i/48*6.2832; L.append(np.array(c)+np.array(q@Vector((math.cos(a)*R,math.sin(a)*R,wob*math.sin(a*2+f)))))
    return tubes([[Vector(v) for v in world(h,np.array(L))]],name,r,m,smooth=0,res=5)
def curves(h,name,C,hl=None,r0=.00055,r1=.00025): return hair.obj(name,world(h,C),r0,r1,hl)
def split(C,hl,front,rng,zc=1.725,jit=.02,neck=None):
    """front: strands that stay in the front layer. The others appear whole in the back layer and down to the jaw in the front layer, so the join never shows"""
    b=C[~front]; hb=hl[~front]; z=zc+rng.uniform(-jit,jit,len(b)); start=b[:,0,2]>z; top=trimz(b[start],z[start]); return (C[front],hl[front]),(top,hb[start]),(b,hb)
def redo(objs,n,V):
    """Cycles sometimes returns a black hair render after a material swap: find those images and render them again"""
    for t in range(5):
        bad=[]
        for v in V:
            im=bpy.data.images.load(R+f'out/{n}_{v}.png'); a=np.empty(len(im.pixels),'f'); im.pixels.foreach_get(a); bpy.data.images.remove(im); a=a.reshape(-1,4); m=a[:,3]>.9; q=a[m][:,:3]
            if m.any() and (q.max(1)<.012).mean()>.3: bad.append(v)
        print(n,'black:',bad)
        if not bad: return
        for v in bad: bpy.context.view_layer.update(); final(objs,n,V,shadow=False,only=v,samples=48+t+1)
def run(name,F,B,solidstyle=False,band=0):
    """F,B: lists of (object, kind) with kind 'hair' | 'cap' | None (own material)."""
    M=mats(solidstyle,band)
    if not sys.modules["_hair"].EARS: bodymask(lambda p:bool(ear(np.array([p]))[0]))
    def col(k):
        def f():
            for o,kd in F+B:
                if kd:
                    m=M[k][0 if kd=='hair' else 1]
                    if o.data.materials: o.data.materials[0]=m
                    else: o.data.materials.append(m)
        return f
    f=[o for o,_ in F]; b=[o for o,_ in B]; A=sys.argv
    if 'final' in A:
        V={k:col(k) for k in COL}; V['hitam'](); final(f,name+'_f',V,shadow=True); redo(f,name+'_f',V)
        for o in f: o.hide_render=True
        final(b,name+'_b',V,shadow=False,holdout=True); redo(b,name+'_b',V); return
    save(f+b,name); v=next((a[2:] for a in A if a.startswith('v=')),'cokelat'); col(v)()
    if 'nob' in A:
        for o in b: o.hide_render=True
    look(f+b,R+f'bl/o/{name}.png',w=800,h=920,scale=.72,cx=.02,cz=1.66,samples=32)
    if 'full' in A: look(f+b,R+f'bl/o/{name}_full.png',w=532,h=850,samples=32)
