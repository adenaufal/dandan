"""Skirt and dress helpers (rest-space hull profile, pleated grids, extension of a cut bodice, zip, rings, chain, studio reflections)."""
import sys; sys.path.insert(0,'./bl')
from cloth import *
from mathutils.kdtree import KDTree
YC=.03; NT=180; Z0,Z1,DZ=.40,1.36,.01
_c={}
def _hull(P):
    P=sorted(set(map(tuple,P)))
    def half(Q):
        h=[]
        for p in Q:
            while len(h)>1 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(p[0]-h[-2][0])<=0: h.pop()
            h.append(p)
        return h
    a=half(P); b=half(P[::-1]); return np.array(a[:-1]+b[:-1])
def hullpts(P,th,cy=YC):
    """polar radius of the convex hull of 2D points; th=0 is front (-Y), + is her left (+X)"""
    H=_hull(P)-np.array([0,cy]); d=np.stack([np.sin(th),-np.cos(th)],1); A=H; B=np.roll(H,-1,0); e=B-A; n=np.stack([e[:,1],-e[:,0]],1); k=(A*n).sum(1); q=d@n.T
    with np.errstate(divide='ignore',invalid='ignore'): t=np.where(q>1e-9,k/q,9)
    return t.min(1)
def table():
    if 'T' in _c: return _c['T']
    b=bpy.data.objects['Body']; r=rest(b); ed=np.zeros(len(b.data.edges)*2,int); b.data.edges.foreach_get('vertices',ed); ed=ed.reshape(-1,2); th=np.linspace(0,2*np.pi,NT,endpoint=False); T=[]
    A,B=r[ed[:,0]],r[ed[:,1]]
    for z in np.arange(Z0,Z1+1e-6,DZ):
        m=(A[:,2]-z)*(B[:,2]-z)<0; t=(z-A[m,2])/(B[m,2]-A[m,2]); P=A[m]+(B[m]-A[m])*t[:,None]; P=P[np.abs(P[:,0])<(.21 if z<1.2 else .150)]; T.append(hullpts(P[:,:2],th))
    T=np.array(T); _c['T']=T; return T
def R0(th,z):
    """hull radius of the body at angle th and height z"""
    T=table(); f=min(max((z-Z0)/DZ,0),T.shape[0]-1.001); i=int(f); f-=i; g=(th/(2*math.pi)%1)*NT; j=int(g)%NT; g-=int(g); k=(j+1)%NT
    return (T[i,j]*(1-g)+T[i,k]*g)*(1-f)+(T[i+1,j]*(1-g)+T[i+1,k]*g)*f
def pol(th,r,z): return Vector((r*math.sin(th),YC-r*math.cos(th),z))
def ang(p): return math.atan2(p[0],-(p[1]-YC))
# ---------- posing ----------
def _mats():
    if 'B' not in _c:
        rig=bpy.data.objects['Rig']; am=rig.matrix_world; _c['B']={b.name:am@rig.pose.bones[b.name].matrix@b.matrix_local.inverted()@am.inverted() for b in rig.data.bones}
        body=bpy.data.objects['Body']; gn={g.index:g.name for g in body.vertex_groups}; r=rest(body); k=KDTree(len(r)); W=[]
        for v in body.data.vertices: k.insert(Vector(r[v.index]),v.index); W.append([(gn[g.group],g.weight) for g in v.groups if g.weight>.001 and gn[g.group] in _c['B']])
        k.balance(); _c['K']=k; _c['W']=W
    return _c['B'],_c['K'],_c['W']
def near(p,q=None):
    """pose p with the weights found around q (default p)"""
    B,K,W=_mats(); acc=Vector(); tot=0
    for co,i,d in K.find_n(q or p,6):
        q=1/(d+.004)
        for n,w in W[i]: acc+=(B[n]@p)*(w*q); tot+=w*q
    return acc/tot
def skirtpose(p,legs=.75,zt=.95,zb=.62,zn=.93):
    """pelvis on top, a soft mix of both thighs at the hem, body weights above zn+.05"""
    B,_,_=_mats(); t=legs*ss(zt,zb,p.z) if zb>zt else legs*(1-ss(zb,zt,p.z)); l=ss(-.13,.13,p.x)
    q=(B['pelvis']@p)*(1-t)+(B['thigh_l']@p)*(t*l)+(B['thigh_r']@p)*(t*(1-l)); a=ss(zn,zn+.05,p.z)
    return q if a==0 else q.lerp(near(p,pol(ang(p),R0(ang(p),p.z),p.z) if p.z<1.30 else p),a)
# ---------- sheets ----------
def sheet(name,V,nu,nv,closed=True,uv=None,panels=(),posefn=skirtpose,restv=None):
    """V = nu*nv rest points (row-major, v down). uv = list of (u,v) per grid corner with nu+1 columns when closed"""
    F=[(j*nu+i,(j+1)*nu+i,(j+1)*nu+(i+1)%nu,j*nu+(i+1)%nu) for j in range(nv-1) for i in range(nu if closed else nu-1)]
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V],[],F); u=me.uv_layers.new(name='cloth'); nc=nu+1 if closed else nu
    if uv is None: uv=[(i/(nc-1),1-j/(nv-1)) for j in range(nv) for i in range(nc)]
    k=0
    for j in range(nv-1):
        for i in range(nu if closed else nu-1):
            for (a,b) in ((j,i),(j+1,i),(j+1,i+1),(j,i+1)): u.data[k].uv=uv[a*nc+b]; k+=1
    a=me.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.array([tuple(v) for v in (restv or V)],'f').ravel())
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if panels:
        bm=bmesh.new(); bm.from_mesh(me)
        for g in panels: snapcut(bm,g,Matrix(),near=.3,delete=False)
        L=bm.verts.layers.float_vector['rest']
        if restv is None:
            for v in bm.verts: v[L]=v.co
        bm.to_mesh(me); bm.free()
    if posefn:
        for v in me.vertices: v.co=posefn(v.co)
    for p in me.polygons: p.use_smooth=True
    me.update(); return o
def tube_skirt(name,zt,zh,rf,nu=240,nv=60,zmap=None,**k):
    """skirt sheet: rf(th,t,z)->radius ; zt/zh floats or fn(th). uv in metres (arc at hip, length)"""
    f=lambda q,th:q(th) if callable(q) else q; V=[]; uv=[]
    for j in range(nv):
        t=j/(nv-1)
        for i in range(nu+1):
            th=2*math.pi*(i/nu)-math.pi; a,b=f(zt,th),f(zh,th); z=a+(b-a)*t
            if i<nu: V.append(pol(th,rf(th,t,z),z))
            uv.append((i/nu*1.02,z))
    return sheet(name,V,nu,nv,uv=uv,**k)
def loop(o,zc,tol=.012):
    """ordered boundary loop near rest height zc"""
    r=rest(o); bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); adj={}
    for e in bm.edges:
        if e.is_boundary and all(abs(r[v.index][2]-(zc(ang(r[v.index])) if callable(zc) else zc))<tol for v in e.verts):
            a,b=e.verts[0].index,e.verts[1].index; adj.setdefault(a,[]).append(b); adj.setdefault(b,[]).append(a)
    bm.free(); full=[v for v in adj if abs(r[v][2]-(zc(ang(r[v])) if callable(zc) else zc))<.0015]; L=sorted(full,key=lambda v:ang(r[v]))
    print('LOOP',len(L),'pinch',sum(len(a)!=2 for a in adj.values()),'gap',max(ang(r[b])-ang(r[a]) for a,b in zip(L,L[1:]))); return L
def seal(o):
    """weld the split vertices the body mesh carries along its uv seams, so a cut panel is one cloth"""
    r=rest(o); bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); B=[v for v in bm.verts if v.is_boundary]; k=KDTree(len(B)); n0=len(bm.verts)
    for i,v in enumerate(B): k.insert(Vector(r[v.index]),i)
    k.balance(); tm={}; done=set()
    for i,v in enumerate(B):
        if i in done: continue
        for co,j,d in k.find_range(Vector(r[v.index]),.00025):
            if j!=i and j not in done: tm[B[j]]=v; done.add(j)
        done.add(i)
    bmesh.ops.weld_verts(bm,targetmap=tm); bm.normal_update(); bm.to_mesh(o.data); print('SEAL',o.name,n0,len(bm.verts)); bm.free()
def extend(o,zc,zh,rf,nv=50,posefn=skirtpose,ease=.10,mat=0,twist=None):
    """grow a skirt from the lower edge of a cut bodice as one seamless cloth. rf(th,t,z,r0)->radius, zh hem height or fn(th)"""
    seal(o); L=loop(o,zc); print('LOOP',len(L)); r=rest(o); n=len(L); top=[o.data.vertices[i].co.copy() for i in L]; T=[]; B=[]
    for i in L: p=Vector(r[i]); T.append((ang(p),p.z,math.hypot(p.x,p.y-YC)))
    bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); la=bm.verts.layers.float_vector['rest']; rows=[[bm.verts[i] for i in L]]
    dl=[top[k]-posefn(pol(T[k][0],rf(T[k][0],0.,T[k][1],T[k][2]),T[k][1])) for k in range(n)]
    for j in range(1,nv):
        t=j/(nv-1); row=[]
        for k in range(n):
            th,z0,r0=T[k]; h=zh(th) if callable(zh) else zh; z=z0+(h-z0)*t; p=pol(th+(twist(t) if twist else 0),rf(th,t,z,r0),z); v=bm.verts.new(posefn(p)+dl[k]*math.exp(-(z0-z)/ease)); v[la]=p; row.append(v)
        rows.append(row)
    for a,b in zip(rows,rows[1:]):
        for k in range(n):
            f=bm.faces.new((a[k],b[k],b[(k+1)%n],a[(k+1)%n])); f.smooth=True; f.material_index=mat
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
    # outward check
    p=o.data.polygons; s=sum((q.center-Vector((0,YC,q.center.z))).dot(q.normal) for q in p)
    if s<0: o.data.flip_normals()
    return o
def cyluv(o,rad=.155,name='cloth',planar=False):
    """uv in metres: arc around the body, height. planar = front projection x,z (for big prints)"""
    r=rest(o); me=o.data; u=me.uv_layers.get(name) or me.uv_layers.new(name=name); me.uv_layers.active=u
    for p in me.polygons:
        A=[ang(r[me.loops[k].vertex_index]) for k in p.loop_indices]; m=A[0]
        for k,a in zip(p.loop_indices,A):
            if a-m>math.pi: a-=2*math.pi
            if a-m<-math.pi: a+=2*math.pi
            v=r[me.loops[k].vertex_index]; u.data[k].uv=(v[0],v[2]) if planar else (a*rad,v[2])
def uvtex(m,p,img,scale=(1,1),rot=0,interp='Linear',ext='REPEAT'):
    """image over the 'cloth' uv in metres; scale = size of one tile in metres"""
    N,K=nd(m); u=N.new('ShaderNodeUVMap'); u.uv_map='cloth'; g=N.new('ShaderNodeMapping'); g.inputs['Scale'].default_value=(1/scale[0],1/scale[1],1); g.inputs['Rotation'].default_value=(0,0,rot); K(u.outputs[0],g.inputs[0])
    t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img,check_existing=True); t.extension=ext; t.interpolation=interp; K(g.outputs[0],t.inputs[0]); return t
def noarms(fn):
    """run a cloth sim without her arms: the hand rests in front of the skirt and must not dent it"""
    b=bpy.data.objects['Body']; bodymask(lambda p:abs(p.x)>.215 and p.z>1.2); r=fn(); b.modifiers.remove(b.modifiers['hide']); return r
def unclip(o,gap=.0025,xmax=.42):
    """push cloth out of the body, but ignore forearms and hands (they lie in front of the garment)"""
    body=bpy.data.objects['Body']; dg=bpy.context.evaluated_depsgraph_get(); e=body.evaluated_get(dg); m=e.to_mesh(); mw=e.matrix_world; ra=np.zeros(len(m.vertices)*3,'f'); m.attributes['rest'].data.foreach_get('vector',ra); ra=ra.reshape(-1,3)
    P=[tuple(p.vertices) for p in m.polygons if not(abs(ra[p.vertices[0]][0])>xmax and ra[p.vertices[0]][2]>1.2)]; t=BVHTree.FromPolygons([mw@v.co for v in m.vertices],P); e.to_mesh_clear()
    for v in o.data.vertices:
        l,n,_,d=t.find_nearest(v.co,.03)
        if l is not None and (v.co-l).dot(n)<gap: v.co=l+n*gap
def relax(o,mask,it=20,k=.6):
    """bridge the cloth over the bust: average with neighbours where mask(rest)>0, never moving inwards much"""
    r=rest(o); w=np.array([mask(Vector(p)) for p in r]); ed=np.zeros(len(o.data.edges)*2,int); o.data.edges.foreach_get('vertices',ed); ed=ed.reshape(-1,2); C=np.zeros(len(r)*3,'f'); o.data.vertices.foreach_get('co',C); C=C.reshape(-1,3).astype(float); dg=np.bincount(ed.ravel(),minlength=len(r))[:,None]
    be=np.zeros(len(r),bool)
    for a in range(3): pass
    for _ in range(it):
        S=np.zeros_like(C); np.add.at(S,ed[:,0],C[ed[:,1]]); np.add.at(S,ed[:,1],C[ed[:,0]]); C+=(S/np.maximum(dg,1)-C)*(w*k)[:,None]
    o.data.vertices.foreach_set('co',C.astype('f').ravel()); o.data.update()
def bustmask(p): return ss(1.20,1.24,p.z)*(1-ss(1.345,1.375,p.z))*(1-ss(.105,.135,abs(p.x)))*(1-ss(.0,.03,p.y))
# ---------- lines on cloth ----------
def linepts(o,fn,filt=None,lift=.001,longest=True):
    """points and normals along fn(rest)=0"""
    r=rest(o); val=[fn(Vector(p)) for p in r]; V=o.data.vertices; seg={}
    for p in o.data.polygons:
        if filt and not filt(Vector(r[list(p.vertices)].mean(0))): continue
        vs=list(p.vertices); pts=[]
        for a,b in zip(vs,vs[1:]+vs[:1]):
            if (val[a]<0)!=(val[b]<0): t=val[a]/(val[a]-val[b]); n=V[a].normal.lerp(V[b].normal,t).normalized(); pts.append((tuple(sorted((a,b))),V[a].co.lerp(V[b].co,t)+n*lift,n))
        if len(pts)==2:
            for x,y in (pts,pts[::-1]): seg.setdefault(x[0],[x[1],x[2],[]])[2].append(y[0])
    out=[]; used=set()
    for st in sorted(seg,key=lambda k:len(seg[k][2])):
        if st in used: continue
        L=[seg[st][:2]]; used.add(st); cur=st
        while True:
            nx=[k for k in seg[cur][2] if k not in used]
            if not nx: break
            cur=nx[0]; used.add(cur); L.append(seg[cur][:2])
        if len(L)>3: out.append(L)
    out.sort(key=len,reverse=True); return out[0] if longest else out
def even(L,step,smooth=3):
    P=np.array([[*p,*n] for p,n in L],float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:3],axis=0),axis=1))]; n=max(3,int(round(d[-1]/step))+1); t=np.linspace(0,d[-1],n); Q=np.stack([np.interp(t,d,P[:,i]) for i in range(6)],1)
    for _ in range(smooth): Q[1:-1]=(Q[:-2]+2*Q[1:-1]+Q[2:])/4
    return [(Vector(q[:3]),Vector(q[3:]).normalized()) for q in Q]
def ribbon(name,L,w,m,thick=.0016,step=.004,point=0,cross=5,dome=0,smooth=3,bev=True):
    """flat strap along a line [(pos,normal)]; w = width (or fn(t)); point = length of a tapered tip at the end"""
    Q=even(L,step,smooth); n=len(Q); bm=bmesh.new(); rows=[]; tot=n*step; uvl=bm.loops.layers.uv.new('cloth')
    for i,(p,nn) in enumerate(Q):
        d=(Q[min(n-1,i+1)][0]-Q[max(0,i-1)][0]).normalized(); s=d.cross(nn).normalized(); t=i/(n-1); ww=w(t) if callable(w) else w
        if point: 
            e=(1-t)*(n-1)*step; ww*=min(1,.12+.88*math.sqrt(max(0,min(1,e/point))))
        rows.append([bm.verts.new(p+s*(ww*(c/(cross-1)-.5))+nn*dome*(1-(2*c/(cross-1)-1)**2)) for c in range(cross)])
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        for c in range(cross-1):
            f=bm.faces.new((a[c],a[c+1],b[c+1],b[c])); f.smooth=True
            for l,(uu,vv) in zip(f.loops,((c,i),(c+1,i),(c+1,i+1),(c,i+1))): l[uvl].uv=(uu/(cross-1),vv*step)
    bm.normal_update(); av=sum(f.normal.dot(Q[min(n-1,k//(cross-1))][1]) for k,f in enumerate(bm.faces))
    if av<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    s=o.modifiers.new('so','SOLIDIFY'); s.thickness=thick; s.offset=1
    if bev: b=o.modifiers.new('bv','BEVEL'); b.width=min(thick*.45,.001); b.segments=2; b.limit_method='ANGLE'
    return o
def rings(name,L,rad,m,arc=2*math.pi,start=0,n=36,oval=1):
    """L = [(pos,normal,R)] or [(pos,normal,R,updir)]"""
    out=[]
    for q in L:
        p,nn,R=q[:3]; up=q[3] if len(q)>3 else Vector((0,0,1)); a=(up-nn*up.dot(nn)).normalized(); b=nn.cross(a); out.append([p+a*(R*oval*math.cos(start+arc*i/n))+b*(R*math.sin(start+arc*i/n)) for i in range(n+1)])
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=rad; cu.bevel_resolution=4; cu.use_fill_caps=True; full=abs(arc-2*math.pi)<1e-6
    for P in out:
        P=P[:-1] if full else P; sp=cu.splines.new('POLY'); sp.points.add(len(P)-1); sp.points.foreach_set('co',np.array([(*p,1) for p in P]).ravel()); sp.use_cyclic_u=full; sp.use_smooth=True
    o=bpy.data.objects.new(name,cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(m); return o
def discs(name,L,m,dome=.0,n=40,thick=.0012):
    """L = [(pos,normal,R)] filled round plates, slightly domed"""
    bm=bmesh.new()
    for p,nn,R in L:
        up=Vector((0,0,1)); a=(up-nn*up.dot(nn)).normalized(); b=nn.cross(a); prev=None; c=bm.verts.new(p+nn*(thick+dome))
        for k in range(1,7):
            q=k/6; row=[bm.verts.new(p+a*(R*q*math.cos(2*math.pi*i/n))+b*(R*q*math.sin(2*math.pi*i/n))+nn*(thick+dome*(1-q*q))) for i in range(n)]
            for i in range(n):
                f=bm.faces.new((c,row[i],row[(i+1)%n])) if prev is None else bm.faces.new((prev[i],row[i],row[(i+1)%n],prev[(i+1)%n])); f.smooth=True
            prev=row
        low=[bm.verts.new(v.co-nn*(thick+.001)) for v in prev]
        for i in range(n): bm.faces.new((prev[i],low[i],low[(i+1)%n],prev[(i+1)%n])).smooth=True
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); return o
def chain(name,P,m,R=.0062,rad=.0012,oval=1.45):
    """real links along a polyline"""
    Q=resample(P,R*oval*1.38); L=[]
    for i,(a,b) in enumerate(zip(Q,Q[1:])):
        d=Vector(b-a).normalized(); s=d.cross(Vector((0,-1,0))).normalized(); f=s.cross(d).normalized(); n=(f if i%2 else s); n=(n*.92+(s if i%2 else f)*.38).normalized(); L.append((Vector((a+b)/2),n,R,d))
    return rings(name,L,rad,m,n=20,oval=oval)
def teeth(name,L,m,step=.0042,w=.0042,h=.0024,d=.0024):
    """zip teeth, alternating left and right of the line"""
    Q=even(L,step/2); bm=bmesh.new()
    for i,(p,n) in enumerate(Q):
        dr=(Q[min(len(Q)-1,i+1)][0]-Q[max(0,i-1)][0]).normalized(); s=dr.cross(n).normalized(); M=Matrix((s,dr,n)).transposed().to_4x4(); c=p+s*(w*.42*(1 if i%2 else -1))+n*d*.3
        bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation(c)@M@Matrix.Diagonal((w,h,d,1)))
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); b=o.modifiers.new('b','BEVEL'); b.width=.0005; b.segments=2; return o
def plate(name,p,n,w,h,t,m,r=.002,up=Vector((0,0,1))):
    """small rounded metal plate"""
    a=(up-n*up.dot(n)).normalized(); s=a.cross(n).normalized(); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation(p)@Matrix((s,a,n)).transposed().to_4x4()@Matrix.Diagonal((w,h,t,1)))
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); b=o.modifiers.new('b','BEVEL'); b.width=min(r,t*.45); b.segments=3
    for q in me.polygons: q.use_smooth=True
    return o
def buckle(name,p,n,w,h,m,rad=.0016,up=Vector((0,0,1))):
    """rectangular frame with a prong"""
    a=(up-n*up.dot(n)).normalized(); s=a.cross(n).normalized(); c=.0035; q=p+n*.003
    P=[]
    for sx,sy in((1,1),(1,-1),(-1,-1),(-1,1)):
        k=q+s*sx*(w/2-c)+a*sy*(h/2-c); st={(1,1):90,(1,-1):0,(-1,-1):-90,(-1,1):180}[(sx,sy)]
        for i in range(5): t=math.radians(st-90*i/4); P.append(k+s*c*math.cos(t)+a*c*math.sin(t))
    P.append(P[0]); fr=tubes([P,[q+a*(h/2),q+n*.0022,q-a*(h/2)+n*.001]],name,rad,m,smooth=0); return fr
def pts_on(o,xz,back=False): return [at(o,x,z,back) for x,z in xz]
# ---------- soft goods ----------
def smoothsheet(name,rows,m,uvs=(1,1)):
    nv=len(rows); nu=len(rows[0]); me=bpy.data.meshes.new(name); me.from_pydata([tuple(p) for r in rows for p in r],[],[(j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i) for j in range(nv-1) for i in range(nu-1)]); u=me.uv_layers.new(name='cloth')
    for l in me.loops: i,j=l.vertex_index%nu,l.vertex_index//nu; u.data[l.index].uv=(i/(nu-1)*uvs[0],j/(nv-1)*uvs[1])
    a=me.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.array([tuple(p) for r in rows for p in r],'f').ravel())
    for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); return o
def bow(name,c,n,m,w=.085,h=.052,d=.022,tails=((-.018,.20,.030),(.022,.24,.034)),tilt=8,knot=.017,surfT=None,rng=random,tw=.024):
    """tied sash bow: two loops with pinch folds, a wrapped knot, tails that hang on surfT. tails=(dx,length,sway)"""
    up=Vector((0,0,1)); up=(up-n*up.dot(n)).normalized(); s=up.cross(n).normalized(); s=s if s.x>0 else -s; R_=Matrix.Rotation(math.radians(tilt),3,n); s=R_@s; u2=R_@up; O=[]
    for sg in(-1,1):
        rows=[]; ww=w*(1 if sg<0 else .93); hh=h*(1 if sg<0 else 1.06); dr=-.10 if sg<0 else -.18; ph=rng.uniform(0,3)
        for j in range(25):
            t=j/24; ot=math.sin(math.pi*t)**.62; x=ww*math.sin(math.pi*t)**.8; y=d*math.cos(math.pi*t)*math.sin(math.pi*t)**.5*1.1+d*.75; hw=(knot*.42+(hh-knot*.42)*ot)/2; row=[]
            for i in range(15):
                v=i/7-1; cr=.0042*math.cos(v*7.5+ph)*(1-ot*.75)+.0025*math.sin(v*5+t*4+ph)*ot; row.append(c+s*(sg*x)+u2*(v*hw+dr*x)+n*(y+cr-.004*v*v*ot))
            rows.append(row)
        o=smoothsheet(name+'l',rows,m,(tw,.2)); finish(o,.0016,2); O.append(o)
    for k,(dx,L,sw) in enumerate(tails):
        rows=[]; N=int(L/.007)
        for j in range(N+1):
            t=j/N; z=-L*t; x=dx*ss(0,.25,t)+sw*(t**1.3)*(1 if dx>0 else -1)*.6+.006*math.sin(t*7+k*2)*t; hw=(knot*.40+(tw-knot*.40)*ss(0,.16,t))/1; row=[]
            for i in range(11):
                v=i/5-1; zz=z-(v*(.012 if dx>0 else -.012)*t); q=c+Vector((x+v*hw/2,0,zz)); yy=c.y
                if surfT:
                    l,_=front(surfT,q.x,q.z); 
                    if l is not None: yy=min(l.y,c.y+.05)-.0065-.003*k
                q.y=yy-.004*math.sin(t*9+k)*t-.0045*math.cos(v*2.6+t*3)*(1-.4*t); row.append(q)
            rows.append(row)
        A=np.array([[tuple(p) for p in r] for r in rows])
        for _ in range(6): A[1:-1,:,1]=np.minimum(A[1:-1,:,1],(A[:-2,:,1]+2*A[1:-1,:,1]+A[2:,:,1])/4); A[:,1:-1,1]=(A[:,:-2,1]+2*A[:,1:-1,1]+A[:,2:,1])/4
        o=smoothsheet(name+'t',[[Vector(p) for p in r] for r in A],m,(tw,L)); finish(o,.0016,2); O.append(o)
    rows=[]
    for j in range(15):
        a=math.pi*2*j/14; row=[]
        for i in range(9): v=i/4-1; rr=knot*.52*(1+.10*v*v)+.0012*math.cos(v*6+1); row.append(c+n*(d*.85+math.cos(a)*knot*.50)+u2*(math.sin(a)*rr*1.25)+s*(v*knot*.52))
        rows.append(row)
    o=smoothsheet(name+'k',rows,m,(tw,.06)); finish(o,.0014,2); O.append(o); return O
def patch(name,T,cx,cz,R,m,lift=.001,dome=0,n=48,k=9):
    """round disc that follows a garment surface (ray from the front)"""
    bm=bmesh.new(); P=lambda q,a:(cx+R*q*math.cos(a),cz+R*q*math.sin(a)); 
    def h(q,a): x,z=P(q,a); l,nn=front(T,x,z); return l+nn*(lift+dome*(1-q*q))
    c=bm.verts.new(h(0,0)); prev=None
    for j in range(1,k+1):
        row=[bm.verts.new(h(j/k,2*math.pi*i/n)) for i in range(n)]
        for i in range(n): (bm.faces.new((c,row[i],row[(i+1)%n])) if prev is None else bm.faces.new((prev[i],row[i],row[(i+1)%n],prev[(i+1)%n]))).smooth=True
        prev=row
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    if sum(p.normal.y for p in me.polygons)>0: me.flip_normals()
    return o
def ringon(name,T,cx,cz,R,rad,m,lift=.001,n=90):
    P=[]
    for i in range(n): a=2*math.pi*i/n; l,nn=front(T,cx+R*math.cos(a),cz+R*math.sin(a)); P.append(l+nn*lift)
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=rad; cu.bevel_resolution=5; sp=cu.splines.new('POLY'); sp.points.add(n-1); sp.points.foreach_set('co',np.array([(*p,1) for p in P]).ravel()); sp.use_cyclic_u=True; sp.use_smooth=True
    o=bpy.data.objects.new(name,cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(m); return o
def threads(name,L,m,dens=5,lo=.014,hi=.030,rad=.00042,down=1.,out=.12,rng=random,side=0,step=.001,curl=.004):
    """raw edge fray. L = [(pos,normal)] along the edge"""
    Q=even(L,step,1); cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=rad; cu.bevel_resolution=1
    clump=[rng.uniform(.75,1.2) for _ in range(len(Q)//9+2)]; lean=[rng.uniform(-.35,.35) for _ in range(len(Q)//14+2)]
    for i,(p,n) in enumerate(Q):
        d=(Q[min(len(Q)-1,i+1)][0]-Q[max(0,i-1)][0]).normalized()
        for _ in range(dens):
            ln=rng.uniform(lo,hi)*clump[i//9]*(rng.choice((.45,1,1,1,1.25))); a=lean[i//14]+rng.gauss(0,.22); c1,c2=rng.uniform(0,6),rng.uniform(-1,1); base_=p+n*rng.uniform(-.0012,.0012)-Vector((0,0,-.002)); g=Vector((0,0,-1))*down+n*rng.uniform(-.02,out)+d*a+(d.cross(n)*side if side else Vector()); g.normalize(); pts=[]
            for k in range(6): t=k/5; q=base_+g*(ln*t)+d*(curl*c2*math.sin(c1+t*4)*t)+n*(curl*.5*math.sin(c1*2+t*5)*t); pts.append((*q,1))
            sp=cu.splines.new('POLY'); sp.points.add(5); sp.points.foreach_set('co',np.array(pts).ravel()); sp.points.foreach_set('radius',[1,1,1,.95,.85,.5])
    o=bpy.data.objects.new(name,cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(m); return o
def vattr(o,name,fn):
    """float attribute from fn(rest) for shader masks"""
    a=o.data.attributes.get(name) or o.data.attributes.new(name,'FLOAT','POINT'); r=rest(o); a.data.foreach_set('value',np.array([fn(Vector(p)) for p in r],'f'))
def attr(m,name):
    N,K=nd(m); a=N.new('ShaderNodeAttribute'); a.attribute_name=name; return a.outputs['Fac']
def op(m,kind,a,b=None,c=None):
    N,K=nd(m); n=N.new('ShaderNodeMath'); n.operation=kind
    for i,v in enumerate((a,b,c)):
        if v is None: continue
        if isinstance(v,(int,float)): n.inputs[i].default_value=v
        else: K(v,n.inputs[i])
    return n.outputs[0]
def xyz(m):
    N,K=nd(m); s=N.new('ShaderNodeSeparateXYZ'); K(restco(m),s.inputs[0]); return s.outputs
def step01(m,v,w=.0006): return op(m,'MULTIPLY_ADD',op(m,'MAXIMUM',op(m,'MINIMUM',op(m,'DIVIDE',v,w),1.),-1.),.5,.5)
# ---------- studio reflections: only glossy rays see them ----------
def studio(img,strength=1.):
    w=bpy.context.scene.world; N=w.node_tree.nodes; K=w.node_tree.links.new; bg=N['Background']; out=[n for n in N if n.type=='OUTPUT_WORLD'][0]
    e=N.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(img,check_existing=True); b=N.new('ShaderNodeBackground'); b.name='StudioBG'; b.inputs[1].default_value=strength; K(e.outputs[0],b.inputs[0]); lp=N.new('ShaderNodeLightPath'); x=N.new('ShaderNodeMixShader'); K(lp.outputs['Is Glossy Ray'],x.inputs[0]); K(bg.outputs[0],x.inputs[1]); K(b.outputs[0],x.inputs[2]); K(x.outputs[0],out.inputs[0]); bpy.data.objects['Body'].visible_glossy=False
def studio_off():
    bpy.data.objects['Body'].visible_glossy=True
    w=bpy.context.scene.world; N=w.node_tree.nodes; out=[n for n in N if n.type=='OUTPUT_WORLD'][0]; w.node_tree.links.new(N['Background'].outputs[0],out.inputs[0])
import cloth as _cl
_bb0=_cl._bbox
_cl._bbox=lambda objs,pad:_bb0(objs,260 if pad==70 else pad)   # skirts shade the legs far below the hem: no visible edge in the shadow layer
def produce(O,name,V,env=None,strength=1.,**k):
    """final layers; the shadow pass always uses the plain stage light"""
    if env: studio(env,strength)
    final(O,name,V,shadow=False,**k)
    if env: studio_off()
    final(O,name,V,only='sh')
def pix(o,key):
    """where a garment ends, in canvas px"""
    b=_bbox([o],0); print('PX',key,b)
from cloth import _bbox
