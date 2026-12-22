"""Shoe and hard-goods kit (world space unless noted). Ground is G; feet stand tiptoe like a fashion doll, so every shoe has a platform or heel."""
from cloth import *
G=-.275
def feet():
    body=bpy.data.objects['Body']; body.modifiers['sub'].levels=1; dg=bpy.context.evaluated_depsgraph_get(); dg.update(); e=body.evaluated_get(dg); m=e.to_mesh(); mw=e.matrix_world
    V=np.array([mw@v.co for v in m.vertices]); r=np.zeros(len(V)*3,'f'); m.attributes['rest'].data.foreach_get('vector',r); e.to_mesh_clear(); return V,r.reshape(-1,3)
def hull(P):
    P=sorted(set(map(tuple,P.round(4)))); 
    def half(P):
        h=[]
        for p in P:
            while len(h)>1 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(p[0]-h[-2][0])<=0: h.pop()
            h.append(p)
        return h[:-1]
    return np.array(half(P)+half(P[::-1]))
def outline(side,grow=.007,n=72):
    """smooth foot outline (x,y) and the foot axis; plus a function sole height z(x,y)"""
    V,r=feet(); s=1 if side=='l' else -1; q=(r[:,2]<-.035)&(r[:,0]*s>0); P=V[q]; S=V[(r[:,2]<-.088)&(r[:,0]*s>0)]
    H=hull(P[:,:2]); c=H.mean(0); L=np.vstack([H,H[:1]]); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]; t=np.linspace(0,d[-1],n,endpoint=False); O=np.stack([np.interp(t,d,L[:,i]) for i in (0,1)],1)
    for _ in range(6): O=(np.roll(O,1,0)+2*O+np.roll(O,-1,0))/4
    T=np.roll(O,-1,0)-np.roll(O,1,0); N=np.stack([T[:,1],-T[:,0]],1); N/=np.linalg.norm(N,axis=1,keepdims=True); O=O+N*(grow+.002)
    A=np.linalg.lstsq(np.c_[S[:,1],S[:,1]**2,np.ones(len(S))],S[:,2],rcond=None)[0]; lo,hi=S[:,1].min(),S[:,1].max()
    def z(x,y): y=np.clip(y,lo,hi); return A[0]*y+A[1]*y*y+A[2]
    return O,z,(lo,hi)
def sole(name,side,m,grow=.007,rim=.006,taper=.985,bevel=.004,ground=G,rows=14,wedge=1.0,profile=None,thick=None):
    """solid platform from the foot down to the ground. thick: constant thickness (m) follows the arch, used with heel(); profile(v)->outline scale, v 0 top..1 bottom"""
    O,z,(lo,hi)=outline(side,grow); c=O.mean(0); n=len(O); V=[];F=[]
    for j in range(rows):
        v=j/(rows-1); k=(profile(v) if profile else lerp(1,taper,v)); 
        if j==0 or j==rows-1: k*=1-bevel/.045
        for (x,y) in O:
            top=float(z(x,y))+rim; bot=ground if thick is None else min(top-.008,max(ground,top-thick)); X=c[0]+(x-c[0])*k; Yy=c[1]+(y-c[1])*k; vv=[0,.03]+[.03+.94*(i/(rows-3)) for i in range(1,rows-3)]+[.97,1]; V.append((X,Yy,lerp(top,bot,vv[j])))
    for j in range(rows-1):
        for i in range(n): F.append((j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n))
    F.append(tuple(range(n))); F.append(tuple((rows-1)*n+i for i in range(n))[::-1]); me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); me.attributes.new('rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array(V,'f').ravel())
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    for ms in (m if isinstance(m,(list,tuple)) else [m]): me.materials.append(ms)
    fixn(o); 
    for p in me.polygons: p.use_smooth=len(p.vertices)==4
    return o
def stripes(o,edges,rows=14):
    """edges=[(v0,v1,slot)] : assign material slots to horizontal bands of a sole (v 0 top..1 bottom)"""
    n=(len(o.data.vertices))//rows
    for p in o.data.polygons:
        if len(p.vertices)==4:
            v=min(p.vertices)//n/(rows-1)
            for a,b,s in edges:
                if a<=v<b: p.material_index=s
def fixn(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
def heel(name,side,m,r0=.022,r1=.012,ground=G,square=False,back=.012):
    """separate heel block under the rear of the foot (use with sole(thick=...))"""
    O,z,(lo,hi)=outline(side,0); i=O[:,1].argmax(); x=float(O[O[:,1]>hi-.03][:,0].mean()); y=hi-r0-back; top=float(z(x,y))+.002; bm=bmesh.new(); rows=[]
    for j in range(9):
        t=j/8; r=lerp(r0,r1,t**.7); zz=lerp(top,ground,t); rows.append([bm.verts.new((x+(r*math.cos(a) if not square else r*max(-.86,min(.86,1.25*math.cos(a)))),y+(r*math.sin(a) if not square else r*max(-.86,min(.86,1.25*math.sin(a))))+t*.006,zz)) for a in [k/24*2*math.pi for k in range(24)]])
    for a,b in zip(rows,rows[1:]):
        for k in range(24): bm.faces.new((a[k],b[k],b[(k+1)%24],a[(k+1)%24]))
    bm.faces.new(rows[-1]); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.attributes.new('rest','FLOAT_VECTOR','POINT'); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); fixn(o)
    for p in me.polygons: p.use_smooth=len(p.vertices)==4
    return o
def upper(name,f,off=.006,toe=26,level=1,edit=None,round_toe=.012,panels=()):
    """shoe or boot upper cut from the feet/legs in rest space; toes are melted into one smooth toe box"""
    body=bpy.data.objects['Body']; keep=body.data; body.data=body.data.copy()
    doll.smooth(body,lambda p:ss(-.030,-.055,p.y)*ss(-.03,-.05,p.z)*(1 if p.z<-.02 else 0),toe,.7)
    mw=body.matrix_world; im=mw.inverted()
    for v in body.data.vertices:
        p=mw@v.co
        if p.z<-.03 and p.y<-.03: t=ss(-.03,-.09,p.y); p.z+=round_toe*1.3*t*ss(-.118,-.085,p.z); p.y-=round_toe*.7*t; v.co=im@p
    o=cut(name,f,off=off,parts=2,level=level,edit=edit,panels=panels); d=body.data; body.data=keep; bpy.data.meshes.remove(d); body.modifiers['sub'].levels=1; return o
def laces(o,rows,m,x0=.104,w=.02,rad=.0022,sides=(1,-1)):
    """criss-cross laces over the instep. rows = rest-space (y,z) pairs from toe to ankle"""
    L=[]
    r=rest(o); C=[v.co+v.normal*.003 for v in o.data.vertices]
    def near(x,y,z): d=((r-np.array([x,y,z]))**2).sum(1); return C[int(d.argmin())]
    for s in sides:
        P=[(near(s*x0-w,*q),near(s*x0,*q),near(s*x0+w,*q)) for q in rows]
        for a,b in zip(P,P[1:]):
            for u,v in((0,2),(2,0)): mid=(a[1]+b[1])/2; mid=mid+(mid-(a[u]+b[v])/2)*.5; L.append([a[u],a[u].lerp(b[v],.25).lerp(mid,.3),mid,a[u].lerp(b[v],.75).lerp(mid,.3),b[v]])
    return tubes(L,'lace',rad,m)
def box(name,w,h,d,r,m,bulge=.0,taper=1.0,seg=5,sub=2):
    """rounded, softly puffed box, centred at the origin: bags, phones, buckles"""
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.name=name; bm=bmesh.new(); bm.from_mesh(o.data)
    for v in bm.verts: k=taper if v.co.z>0 else 1; v.co=Vector((v.co.x*w*k,v.co.y*d,v.co.z*h))
    bmesh.ops.bevel(bm,geom=bm.edges[:],offset=r,segments=seg,profile=.5,affect='EDGES'); bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.02],cuts=10,use_grid_fill=True)
    for v in bm.verts:
        c=v.co; k=max(0,1-(2*c.x/w)**2)*max(0,1-(2*c.z/h)**2); c.y+=math.copysign(bulge*k,c.y)
    bm.to_mesh(o.data); bm.free(); a=o.data.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.array([v.co for v in o.data.vertices],'f').ravel()); o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth=True
    return o
def place(o,loc,rot=(0,0,0)):
    M=Matrix.Translation(Vector(loc))@Matrix.Rotation(math.radians(rot[2]),4,'Z')@Matrix.Rotation(math.radians(rot[1]),4,'Y')@Matrix.Rotation(math.radians(rot[0]),4,'X')
    if o.type=='MESH': o.data.transform(M)
    else: o.matrix_world=M@o.matrix_world
    return o
def tohead(o):
    """model it round the REST head (eyes at y=-.106,z=1.721; head half-width about .10; crown z about 1.86), then attach to the posed head"""
    M=bonemat('Head'); 
    if o.type=='MESH': o.data.transform(M)
    else: o.matrix_world=M@o.matrix_world
    return o
def handpos(side): rig=bpy.data.objects['Rig']; return {n:rig.matrix_world@rig.pose.bones[f'{n}_{side}'].head for n in('hand','index_01','middle_01','middle_03','pinky_01','thumb_02','lowerarm','upperarm')}

LAST={}
def last(side,toe_h=.050,grow=.007,rnd=1.0,calf=.46,voxel=.0045,leg=.004):
    """smooth shoe last: foot loft + leg, merged. World space, with 'rest' coordinates so the same rest-space functions work. Cut it with cutlast()."""
    body=bpy.data.objects['Body']; sg=1 if side=='l' else -1; V,r=feet(); O,z,(lo,hi)=outline(side,grow)
    # loft along the foot axis
    q=(r[:,2]<-.03)&(r[:,0]*sg>0); P=V[q]; c=O.mean(0); u,sv,vt=np.linalg.svd(O-c,full_matrices=False); ax=vt[0]*(1 if vt[0][1]>0 else -1); nx=np.array([ax[1],-ax[0]]); a=(O-c)@ax; b=(O-c)@nx; a0,a1=a.min(),a.max()
    pa=(P[:,:2]-c)@ax; m=48; k=44; VV=[];FF=[]; lo_=a[:]; idx=np.r_[np.arange(len(O)),0]
    def width(s):
        X=[]
        for i,j in zip(idx,idx[1:]):
            if (a[i]-s)*(a[j]-s)<=0 and a[i]!=a[j]: t=(s-a[i])/(a[j]-a[i]); X.append(b[i]+(b[j]-b[i])*t)
        return (min(X),max(X)) if X else (0,0)
    st=[a0+(a1-a0)*(.5-.5*math.cos(math.pi*(.03+.94*i/(m-1)))) for i in range(m)]
    tp=np.array([P[np.abs(pa-s)<.012][:,2].max() if (np.abs(pa-s)<.012).any() else -9 for s in st]); 
    for i in range(1,m):  tp[i]=max(tp[i],tp[i-1]-.002)
    for i,s in enumerate(st):
        w0,w1=width(s); mid=c+ax*s; f=(s-a0)/(a1-a0); zb=float(z(*mid)); prof=toe_h*min(1,(max(f,0)/.10))**.5; top=max(zb+prof,(tp[i]+.004) if f>.10 else -9); top=min(top,zb+.115)
        cy=(w0+w1)/2; hw=(w1-w0)/2; zc=zb; hh=top-zb
        for j in range(k):
            t=2*math.pi*j/k; cs,sn=math.cos(t),math.sin(t); e=2/(2.5 if sn>0 else 5)
            xx=cy+hw*math.copysign(abs(cs)**e,cs); zz=zb+ (hh*abs(sn)**(e*.95) if sn>0 else -.004*abs(sn)**.5); pt=mid+nx*xx; VV.append((pt[0],pt[1],zz))
    for i in range(m-1):
        for j in range(k): FF.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
    FF.append(tuple(range(k))[::-1]); FF.append(tuple((m-1)*k+j for j in range(k))); me=bpy.data.meshes.new('last'+side); me.from_pydata(VV,[],FF); o=bpy.data.objects.new('last'+side,me); bpy.context.scene.collection.objects.link(o); fixn(o)
    # leg from the body, slightly grown, capped
    L=cut('leg'+side,[lambda p:p.z-calf,lambda p:-(p.x*sg-.01),lambda p:-(p.z+.10)],off=leg,level=1)
    bm=bmesh.new(); bm.from_mesh(L.data); bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0); bm.to_mesh(L.data); bm.free(); L.data.materials.clear()
    active(o); L.select_set(True); bpy.ops.object.join(); o=bpy.context.view_layer.objects.active; o.data.remesh_voxel_size=voxel; o.data.remesh_voxel_adaptivity=0; bpy.ops.object.voxel_remesh()
    bm=bmesh.new(); bm.from_mesh(o.data)
    for _ in range(int(10*rnd)): bmesh.ops.smooth_vert(bm,verts=bm.verts,factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bm.to_mesh(o.data); bm.free(); W=np.array([v.co for v in o.data.vertices]); MF=np.array(bonemat('foot_'+side).inverted()); MC=np.array(bonemat('calf_'+side).inverted()); h=np.c_[W,np.ones(len(W))]
    rf=(h@MF.T)[:,:3]; rc=(h@MC.T)[:,:3]; t=np.clip((rc[:,2]+.05)/.07,0,1)[:,None]; t=t*t*(3-2*t); R_=rf*(1-t)+rc*t
    at_=o.data.attributes.get('rest') or o.data.attributes.new('rest','FLOAT_VECTOR','POINT'); at_.data.foreach_set('vector',R_.astype('f').ravel())
    for p in o.data.polygons: p.use_smooth=True
    return o
def cutlast(name,f,sides='lr',off=.002,panels=(),mats=(),**k):
    """keep the parts of both lasts where every f(rest)<0. panels: clean seam lines for region()"""
    out=[]
    for s in sides:
        o=last(s,**k); me=o.data; L=me.attributes['rest']; bm=bmesh.new(); bm.from_mesh(me); ly=bm.verts.layers.float_vector['rest']
        class MW:  # snapcut calls mw@co, so evaluate through the rest layer instead
            pass
        for g,dele in [(g,True) for g in (f if isinstance(f,(list,tuple)) else [f])]+[(g,False) for g in panels]: snaplast(bm,g,ly,dele)
        bm.normal_update()
        for v in bm.verts: v.co+=v.normal*off
        bm.to_mesh(me); bm.free(); out.append(o)
    o=join(out,name,0) if len(out)>1 else out[0]; o.data.materials.clear(); [o.data.materials.append(m) for m in mats]
    for p in o.data.polygons: p.use_smooth=True; p.material_index=0
    return o
def snaplast(bm,f,ly,delete=True):
    val={v:f(Vector(v[ly])) for v in bm.verts}
    for e in bm.edges:
        a,b=e.verts; fa,fb=val[a],val[b]
        if fa*fb<0:
            t=fa/(fa-fb)
            if t<.22: a.co=a.co.lerp(b.co,t); a[ly]=Vector(a[ly]).lerp(Vector(b[ly]),t); val[a]=0.0
            elif t>.78: b.co=b.co.lerp(a.co,1-t); b[ly]=Vector(b[ly]).lerp(Vector(a[ly]),1-t); val[b]=0.0
    for e in list(bm.edges):
        a,b=e.verts; fa,fb=val[a],val[b]
        if fa*fb<0: t=fa/(fa-fb); ra,rb=Vector(a[ly]),Vector(b[ly]); _,v=bmesh.utils.edge_split(e,a,t); v[ly]=ra.lerp(rb,t); val[v]=0.0
    for fc in list(bm.faces):
        z=[v for v in fc.verts if val[v]==0.0]
        if len(z)>=2 and any(val[v]>0 for v in fc.verts) and any(val[v]<0 for v in fc.verts):
            n=len(fc.verts); L=list(fc.verts); i,j=L.index(z[0]),L.index(z[-1])
            if (j-i)%n not in(1,n-1):
                try: bmesh.utils.face_split(fc,z[0],z[-1])
                except ValueError: pass
    if delete:
        bmesh.ops.delete(bm,geom=[fc for fc in bm.faces if any(val[v]>1e-9 for v in fc.verts) or all(val[v]==0 for v in fc.verts)],context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bmesh.ops.triangulate(bm,faces=[fc for fc in bm.faces if len(fc.verts)>4])
