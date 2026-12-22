"""helpers for t_baby, t_bell, t_camis, t_halter and t_tube. import after cloth: from _tara import *"""
import sys; sys.path.insert(0,'./bl')
from cloth import *
import cloth
A=R+'g/art/'; FINAL='final' in sys.argv; TAU=2*math.pi
# ---------- torso profile in rest space: radius around the axis (0,CY) ----------
CY=.028
class Torso:
    """r(theta,z). theta 0 = front, +90deg = her left (screen right)."""
    def __init__(s,capx=.146,nt=144,z0=.90,z1=1.47,dz=.01):
        b=bpy.data.objects['Body']; mw=b.matrix_world; V=[mw@v.co for v in b.data.vertices]
        F=[tuple(p.vertices) for p in b.data.polygons if all(abs(V[i].x)<.21 and z0-.08<V[i].z<1.56 for i in p.vertices)]
        t=BVHTree.FromPolygons(V,F); s.z=np.arange(z0,z1+1e-6,dz); s.nt=nt; th=np.arange(nt)/nt*TAU; Q=np.zeros((len(s.z),nt)); s.dz=dz
        for i,z in enumerate(s.z):
            for j,a in enumerate(th):
                d=Vector((math.sin(a),-math.cos(a),0)); o=Vector((0,CY,z)); h=t.ray_cast(o,d,.4)[0]; q=(h-o).length if h else .15
                if abs(q*d.x)>capx: q=capx/abs(d.x)
                Q[i,j]=q
        s.raw=s._sm(Q,2,1); s.th=th
        # convex sections: cloth bridges hollows
        H=np.zeros_like(Q)
        for i in range(len(s.z)):
            q=s.raw[i]; x=q*np.sin(th); y=-q*np.cos(th); D=np.stack([np.sin(th),-np.cos(th)],1)
            K=np.linspace(0,TAU,240,endpoint=False); Kd=np.stack([np.sin(K),-np.cos(K)],1); sup=(np.outer(Kd[:,0],x)+np.outer(Kd[:,1],y)).max(1)   # support function -> radius
            c=D@Kd.T; H[i]=np.where(c>.05,sup/np.maximum(c,.05),9).min(1)
        s.hull=s._sm(H,1,1)
    @staticmethod
    def _sm(Q,a,b):
        for _ in range(a): Q=(np.roll(Q,1,1)+2*Q+np.roll(Q,-1,1))/4
        for _ in range(b): P=np.pad(Q,((1,1),(0,0)),'edge'); Q=(P[:-2]+2*P[1:-1]+P[2:])/4
        return Q
    def field(s,hull=.6,slope=None):
        """garment base radius. slope = how fast cloth may fall back in below a bulge (m per m); None = follow the body"""
        Q=s.raw*(1-hull)+s.hull*hull
        if slope is not None:
            Q=Q.copy()
            for i in range(len(s.z)-2,-1,-1): Q[i]=np.maximum(Q[i],Q[i+1]-slope*s.dz)
            Q=s._sm(Q,2,3)
        return Q
    def at(s,Q,a,z):
        i=min(max((z-s.z[0])/s.dz,0),len(s.z)-1.001); j=(a/TAU*s.nt)%s.nt; i0=int(i); j0=int(j)%s.nt; j1=(j0+1)%s.nt; f=i-i0; g=j-int(j)
        return (Q[i0,j0]*(1-g)+Q[i0,j1]*g)*(1-f)+(Q[i0+1,j0]*(1-g)+Q[i0+1,j1]*g)*f
    def p(s,Q,a,z,off=0): q=s.at(Q,a,z)+off; return (q*math.sin(a),CY-q*math.cos(a),z)
# ---------- dense sheets ----------
def cubic(A,n,closed):
    m=len(A); t=np.arange(n)/n*m if closed else np.arange(n)/(n-1)*(m-1); i=np.floor(t).astype(int)
    if not closed: i=np.minimum(i,m-2)
    f=(t-i).reshape((-1,)+(1,)*(A.ndim-1)); g=(lambda k:A[k%m]) if closed else (lambda k:A[np.clip(k,0,m-1)])
    a,b,c,d=g(i-1),g(i),g(i+1),g(i+2); return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3)
def gnormals(P,closed):
    du=(np.roll(P,-1,1)-np.roll(P,1,1)) if closed else np.gradient(P,axis=1); dv=np.gradient(P,axis=0); n=np.cross(dv,du); return n/np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-9)
def smooth1(P,k,closed,axis=1):
    for _ in range(k):
        if closed and axis==1: P=(np.roll(P,1,1)+2*P+np.roll(P,-1,1))/4
        else:
            q=np.moveaxis(P,axis,0).copy(); q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4; P=np.moveaxis(q,0,axis)
    return P
def qmesh(name,P,rest_,closed,m=None,uvs=(1,1),closedv=False):
    """P (nv,nu,3) -> mesh object with rest + uv 'cloth'"""
    nv,nu=P.shape[:2]; jj,ii=np.meshgrid(np.arange(nv if closedv else nv-1),np.arange(nu if closed else nu-1),indexing='ij'); i1=(ii+1)%nu; j1=(jj+1)%nv
    F=np.stack([jj*nu+ii,jj*nu+i1,j1*nu+i1,j1*nu+ii],-1).reshape(-1,4); me=bpy.data.meshes.new(name); me.from_pydata(P.reshape(-1,3).tolist(),[],F.tolist())
    a=me.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.asarray(rest_,'f').ravel())
    du=nu if closed else nu-1; U=np.stack([np.stack([ii,ii+1,ii+1,ii],-1)/du*uvs[0],(1-np.stack([jj,jj,jj+1,jj+1],-1)/(nv-1 if not closedv else nv))*uvs[1]],-1); u=me.uv_layers.new(name='cloth'); u.data.foreach_set('uv',U.astype('f').ravel())
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    if m: me.materials.append(m)
    return o
def co(o): a=np.zeros(len(o.data.vertices)*3,'f'); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3).astype(float)
def dense(o,nu,nv,ku,kv,name,closed=True,disp=None,sm=(2,2),m=None,uvs=(1,1),kill=True):
    """upsample a grid() sheet (nu x nv) by ku,kv with cubic splines, then disp(u,v,P,N)-> offset along N (or 3-vector)"""
    P=co(o).reshape(nv,nu,3); r=rest(o).reshape(nv,nu,3).astype(float); P=smooth1(smooth1(P,sm[0],closed,1),sm[1],closed,0); NU=nu*ku if closed else (nu-1)*ku+1; NV=(nv-1)*kv+1
    f=lambda A:np.moveaxis(cubic(np.moveaxis(cubic(A,NV,False),1,0),NU,closed),0,1); P,r=f(P),f(r); N=gnormals(P,closed)
    c=np.array([P[...,0].mean(),P[...,1].mean(),0]); 
    if ((P-c)[...,:2]*N[...,:2]).sum()<0: N=-N
    if disp:
        u,v=np.meshgrid(np.arange(NU)/(NU if closed else NU-1),np.arange(NV)/(NV-1)); d=disp(u,v,P,N); P=P+(N*d[...,None] if d.ndim==2 else d)
    if kill: bpy.data.objects.remove(o)
    q=qmesh(name,P,r,closed,m,uvs); q['nu']=NU; q['nv']=NV; orient(q,N); return q
def orient(q,N):
    """face winding outwards, so solidify, isoline and stitches go to the outside"""
    if (nrm(q)*N.reshape(-1,3)).sum()<0: q.data.flip_normals(); q.data.update()
def rows(o,j):
    """points of row j of a dense sheet"""
    n=o['nu']; return co(o)[(j%o['nv'])*n:(j%o['nv'])*n+n]
def cols(o,i): return co(o)[i::o['nu']]
def nrm(o): a=np.zeros(len(o.data.vertices)*3,'f'); o.data.vertices.foreach_get('normal',a); return a.reshape(-1,3).astype(float)
# ---------- posed body ----------
_B=[None]
def bodybvh():
    if _B[0] is None:
        body=bpy.data.objects['Body']; dg=bpy.context.evaluated_depsgraph_get(); e=body.evaluated_get(dg); m=e.to_mesh(); mw=e.matrix_world; _B[0]=BVHTree.FromPolygons([mw@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]); e.to_mesh_clear()
    return _B[0]
def hug(P,off,both=False,maxd=.05):
    """keep points at least off away from the posed skin (both: exactly off). returns points, skin normals"""
    t=bodybvh(); Q=[];N=[]
    for p in P:
        l,n,_,d=t.find_nearest(Vector(p),maxd)
        if l is None: Q.append(Vector(p)); N.append(Vector((0,-1,0))); continue
        s=(Vector(p)-l).dot(n); Q.append(l+n*off if both or s<off else Vector(p)); N.append(n)
    return np.array(Q,float),np.array(N,float)
def posep(P,weights=None):
    """pose rest points"""
    me=bpy.data.meshes.new('t'); me.from_pydata([tuple(p) for p in P],[],[]); o=bpy.data.objects.new('t',me); skin(o,weights); q=co(o); bpy.data.objects.remove(o); return q
def cr(P,n): return cubic(np.array(P,float),n,False)
def skinline(pts,n,off):
    """smooth curve through REST points, laid on the skin, posed. returns world points and skin normals"""
    P=posep(cr(pts,n)); P=smooth1(P[None],3,False,1)[0]; Q,N=hug(P,off,True); Q=smooth1(Q[None],4,False,1)[0]; Q,_=hug(Q,off*.8); N=smooth1(N[None],6,False,1)[0]; return Q,N/np.linalg.norm(N,axis=1,keepdims=True)
def frame(P,N,closed):
    T=(np.roll(P,-1,0)-np.roll(P,1,0)) if closed else np.gradient(P,axis=0); T/=np.maximum(np.linalg.norm(T,axis=1,keepdims=True),1e-9); N=N-T*(N*T).sum(1,keepdims=True); N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); return T,N,np.cross(N,T)
def ribbon(P,N,w,th,name,m,closed=False,shift=None,wf=None,ns=14):
    """flat strap or tape: rounded section w x th along P, face normal N"""
    T,N,B=frame(P,N,closed); a=np.arange(ns)/ns*TAU; c,s=np.cos(a),np.sin(a); c=np.sign(c)*abs(c)**.45; s=np.sign(s)*abs(s)**.7; W=np.full(len(P),w) if wf is None else np.array([w*wf(t) for t in np.linspace(0,1,len(P))])
    Q=P[None]+B[None]*(c[:,None,None]*W[None,:,None]/2)+N[None]*(s[:,None,None]*th/2); return qmesh(name,Q,np.repeat(P[None],ns,0),closed,m,closedv=True)
def loops(o):
    """ordered boundary loops (vertex index lists), longest first"""
    bm=bmesh.new(); bm.from_mesh(o.data); nb={}
    for e in bm.edges:
        if e.is_boundary: a,b=e.verts[0].index,e.verts[1].index; nb.setdefault(a,[]).append(b); nb.setdefault(b,[]).append(a)
    bm.free(); seen=set(); L=[]
    for s in nb:
        if s in seen: continue
        l=[s]; seen.add(s); c=s
        while True:
            n=[k for k in nb[c] if k not in seen]
            if not n: break
            c=n[0]; seen.add(c); l.append(c)
        L.append(l)
    return sorted(L,key=len,reverse=True)
def respl(P,n,closed=True):
    P=np.array(P,float); Q=np.vstack([P,P[:1]]) if closed else P; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; t=np.linspace(0,d[-1],n,endpoint=not closed); return np.stack([np.interp(t,d,Q[:,i]) for i in range(3)],1),d[-1]
def trim(P,N,up,width,name,m,rib=.0065,amp=.0011,th=.0036,over=.003,hugs=None,nv=12,detail=None,flare=0,smooth=8):
    """ribbed knit band around a closed edge line. up = rough direction (Vector or fn(points)) from the garment edge outwards. detail(u,s)->extra height on the outer face"""
    _,L=respl(P,50); k=max(8,round(L/rib)); n=k*8; P,_=respl(P,n); N,_=(np.stack([np.interp(np.linspace(0,1,n),np.linspace(0,1,len(N)),N[:,i]) for i in range(3)],1),0) if len(N)!=n else (N,0)
    P=smooth1(P[None],smooth*8,True,1)[0]; N=smooth1(N[None],60,True,1)[0]; T,N,B=frame(P,N,True); U=up(P) if callable(up) else np.array(up,float)[None]
    if (B*U).sum()<0: B=-B
    s=np.linspace(0,1,nv); C=[]
    for q in s:
        X=P+B*(q*(width+over)-over)+N*(flare*q)
        if hugs: X,_=hug(X,hugs)
        C.append(X)
    C=np.array(C); C=smooth1(C,3,True,1); Nn=gnormals(C,True)
    if (Nn.mean(0)*N).sum()<0: Nn=-Nn
    u=np.arange(n)/n; w=(.5+.5*np.cos(u*k*TAU))**.8; prof=np.sqrt(np.maximum(0,1-(2*s-1)**2))**.5
    O=C+Nn*(prof[:,None]*(th*.55+amp*w[None]*(np.abs(2*s-1)<.93)[:,None]))[...,None]
    if detail: O=O+Nn*(detail(u[None],s[:,None])*prof[:,None])[...,None]
    I=C-Nn*(prof[:,None]*th*.45)[...,None]*np.ones((1,n,1)); Q=np.concatenate([O,I[::-1][1:-1]]); return qmesh(name,Q,np.repeat(P[None],len(Q),0),True,m,closedv=True)
def edge(o,l): return co(o)[l],nrm(o)[l]
def rope(P,rad,name,m): return tubes([np.array(P)],name,rad,m,smooth=1,res=4)
def ball(name,pts,m,squash=1,seg=20):
    bm=bmesh.new()
    for p,r in pts: bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=12,radius=r,matrix=Matrix.Translation(Vector(p))@Matrix.Scale(squash,4,(0,0,1)))
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); return o
def tex(m,img,uv=True,ext='REPEAT'):
    N,K=nd(m); t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img,check_existing=True); t.extension=ext; u=N.new('ShaderNodeUVMap'); u.uv_map='cloth'; K(u.outputs[0],t.inputs[0]); return t
def lace(c,name='lace'):
    m,p=base(name,.75,Sheen_Weight=.3); p.inputs['Base Color'].default_value=(*srgb(c),1); t=tex(m,A+'ta_lace.png'); N,K=nd(m); K(ramp(m,t.outputs['Alpha'],[(.12,0.),(.45,1.)]),p.inputs['Alpha']); bump(m,p,t.outputs['Alpha'],.6,.0015); return m
def decal_h(m,p,img,box,rough=.3,height=.5,dist=.0012,uv=False):
    """print or embroidery with its own gloss and thickness (rest-space front projection, or uv)"""
    N,K=nd(m)
    if uv: t=tex(m,img); a=t.outputs['Alpha']; L=p.inputs['Base Color'].links; prev=L[0].from_socket if L else tuple(p.inputs['Base Color'].default_value); K(mixc(m,a,prev,t.outputs['Color']),p.inputs['Base Color'])
    else:
        n0=set(N); decal(m,p,img,box); t=[x for x in N if x not in n0 and x.bl_idname=='ShaderNodeTexImage'][0]; a=[x for x in N if x not in n0 and x.bl_idname=='ShaderNodeMath' and x.operation=='MULTIPLY'][0].outputs[0]
    q=N.new('ShaderNodeMapRange'); q.inputs[3].default_value=p.inputs['Roughness'].default_value; q.inputs[4].default_value=rough; K(a,q.inputs[0]); K(q.outputs[0],p.inputs['Roughness'])
    b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=height; b.inputs['Distance'].default_value=dist; K(a,b.inputs['Height']); L=p.inputs['Normal'].links
    if L: K(L[0].from_socket,b.inputs['Normal'])
    K(b.outputs[0],p.inputs['Normal'])
def W(c):
    """white cloth reflects about 75 %: keeps folds readable under the studio lights"""
    l=srgb(c); y=.2126*l[0]+.7152*l[1]+.0722*l[2]; k=min(1,.76/y) if min(l)>.55 else 1; e=lambda v:v*12.92 if v<=.0031308 else 1.055*v**(1/2.4)-.055; return '#'+''.join('%02x'%round(255*e(v*k)) for v in l)
def jersey(c,name='jersey',grain=.12):
    m,p=base(name,.8,Sheen_Weight=.25,Sheen_Roughness=.5); col=srgb(W(c)); p.inputs['Base Color'].default_value=(*col,1); bump(m,p,noise(m,900,2),grain,.0008); return m
def variants(M,objs):
    """M[variant][role] = material. objects were built with the first variant's materials"""
    role={m.name:r for v in M.values() for r,m in v.items()}
    def f(k):
        def g():
            for o in objs:
                for i,s in enumerate(o.data.materials):
                    if s and s.name in role: o.data.materials[i]=M[k][role[s.name]]
        return g
    return {k:f(k) for k in M}
def go(O,id,M,**k):
    """final: production; otherwise proofs: full, close-up and (with 'all') every variant"""
    V=variants(M,O)
    if FINAL: final(O,id,V); return
    save(O,id); look(O,R+f'bl/o/{id}.png',slot='top',w=700,h=1120); look(O,R+f'bl/o/{id}_c.png',slot='top',w=1000,h=1000,scale=k.get('scale',.74),cz=k.get('cz',1.26),cx=k.get('cx',.01),samples=28)
    if 'all' in sys.argv:
        for v in list(V)[1:]: V[v](); look(O,R+f'bl/o/{id}_{v}.png',slot='top',w=700,h=700,scale=.8,cz=1.26,cx=.01)
_H=[None]
def armbvh(lim=.30):
    """posed forearms and hands only"""
    if _H[0] is None:
        body=bpy.data.objects['Body']; dg=bpy.context.evaluated_depsgraph_get(); e=body.evaluated_get(dg); m=e.to_mesh(); mw=e.matrix_world; r=np.zeros(len(m.vertices)*3,'f'); m.attributes['rest'].data.foreach_get('vector',r); r=r.reshape(-1,3); ok=np.abs(r[:,0])>lim
        V=[mw@v.co for v in m.vertices]; F=[tuple(p.vertices) for p in m.polygons]; _H[0]=(BVHTree.FromPolygons(V,[f for f in F if all(ok[i] for i in f)]),BVHTree.FromPolygons(V,[f for f in F if not all(ok[i] for i in f)])); e.to_mesh_clear()
    return _H[0]
def underhand(o,grow=.0035,back=.007,it=14):
    """the hand rests ON the cloth: fabric in front of a hand is pressed behind the hand's front surface, with a soft dent around it"""
    t,tb=armbvh(); D=Vector((0,1,0)); R_=[(0,0)]+[(grow*math.cos(a),grow*math.sin(a)) for a in np.arange(6)*TAU/6]; P=co(o); d=np.zeros(len(P)); lim=np.full(len(P),.0)
    near=np.where(((P[:,0]<-.05)|(P[:,0]>.12))&(P[:,2]<1.25))[0]
    for i in near:
        x,y,z=P[i]; ys=[]
        for dx,dz in R_:
            h=t.ray_cast(Vector((x+dx,-3,z+dz)),D)[0]
            if h:
                b=tb.ray_cast(Vector((x+dx,-3,z+dz)),D)[0]
                if b is None or h.y<b.y-.005: ys.append(h.y)
        if ys and y<min(ys)+back and y>min(ys)-.05:
            g=min(ys)+back
            if t.ray_cast(Vector((x,-3,z)),D)[0] is None:      # just outside the hand outline: never deeper than the skin
                b=tb.ray_cast(Vector((x,-3,z)),D)[0]; g=min(g,b.y-.0035) if b else g
            d[i]=max(g-y,1e-6)
        elif y<.03:
            b=tb.ray_cast(Vector((x,-3,z)),D)[0]; lim[i]=max(0,b.y-.0045-y) if b else 0
    hit=d>0
    if not hit.any(): return 0
    E=np.zeros(len(o.data.edges)*2,'i'); o.data.edges.foreach_get('vertices',E); E=E.reshape(-1,2); ln=np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1).mean(); n=int(.022/ln)+1; dg=np.bincount(E.ravel(),minlength=len(P)).clip(1); q=d.copy()
    for _ in range(n*3):
        s=np.bincount(E[:,0],q[E[:,1]],len(P))+np.bincount(E[:,1],q[E[:,0]],len(P)); q=np.where(hit,d,np.minimum(.985*s/dg,lim))
    P[:,1]+=q; o.data.vertices.foreach_set('co',P.astype('f').ravel()); o.data.update(); return int(hit.sum())
def dispr(o,fn):
    """displace along normals by a vectorised function of the rest position"""
    P=co(o); N=nrm(o); r=rest(o).astype(float); P+=N*fn(r[:,0],r[:,1],r[:,2])[:,None]; o.data.vertices.foreach_set('co',P.astype('f').ravel()); o.data.update()
def npss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def ruffle(P,N,up,width,name,m,waves=60,amp=.004,nv=9,th=.0012,lean=.3,seed=0,hugs=None):
    """gathered frill standing on a closed line"""
    n=waves*10; P,_=respl(P,n); N=np.stack([np.interp(np.linspace(0,1,n),np.linspace(0,1,len(N)),N[:,i]) for i in range(3)],1); N=smooth1(N[None],30,True,1)[0]; T,N,B=frame(P,N,True); U=up(P) if callable(up) else np.array(up,float)[None]
    if (B*U).sum()<0: B=-B
    u=np.arange(n)/n; ph=u*waves*TAU+1.4*np.sin(u*TAU*7+seed)+.8*np.sin(u*TAU*13+2*seed); C=[]
    for q in np.linspace(0,1,nv):
        X=P+B*(q*width*(1+.10*np.sin(ph*.5+1)))[:,None]+N*(lean*width*q+amp*q**.8*np.sin(ph))[:,None]+T*(amp*.8*q*np.sin(2*ph))[:,None]; C.append(hug(X,hugs)[0] if hugs else X)
    o=qmesh(name,np.array(C),np.repeat(P[None],nv,0),True,m); orient(o,np.repeat(N[None],nv,0)); finish(o,th,0); return o
def onfront(t,pts,off,n=40):
    """curve through (x,z) world points lying on the front of a surface"""
    Q=[]
    for x,z in cr(pts,n):
        l,nn=front(t,x,z); Q.append(np.array(l)+np.array(nn)*off if l else Q[-1])
    return smooth1(np.array(Q)[None],3,False,1)[0]
def lps(o):
    """boundary loops keyed neck / hem / sl (screen left) / sr"""
    L=[l for l in loops(o) if len(l)>20]; P=co(o); r=rest(o); D={}
    D['hem']=min(L,key=lambda l:r[l][:,2].mean()); D['neck']=max((l for l in L if abs(r[l][:,0].mean())<.08),key=lambda l:r[l][:,2].mean()); D['sl']=min(L,key=lambda l:r[l][:,0].mean()); D['sr']=max(L,key=lambda l:r[l][:,0].mean()); return D

def neckfn(z0,k,xn,sharp=70):
    """neck opening: a tilted plane, limited to |x|<xn. negative = cloth. works on Vector or arrays"""
    def f(p,y=None,z=None):
        x,y,z=(p.x,p.y,p.z) if y is None else (p,y,z); a=z-(z0+k*(y-.03)); b=xn-np.abs(x); m=np.minimum(a,b); r=m-np.log(np.exp(-sharp*(a-m))+np.exp(-sharp*(b-m)))/sharp; return float(r) if np.ndim(r)==0 else r
    return f
