"""Garment kit. Everything is cut in REST space (T-pose, metres, +X = her left, -Y = front), then posed and cloth-simulated.
Landmarks in rest space (after warp): crotch z~.86, waist z~1.12, bust z~1.32, shoulder z~1.44, neck base z~1.50,
knee z~.49, ankle z~-.02, wrists |x|~.60, leg axis x=+-.104 y=.05, arm axis y=.055 z=1.418, chin z~1.60, eyes z=1.712."""
import bpy,bmesh,math,sys,os,numpy as np,random,json
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=__import__('os').getcwd().replace('\\','/')+'/'; sys.path.insert(0,R+'bl')
import doll
from doll import srgb,ss,lerp
def load():
    bpy.ops.wm.open_mainfile(filepath=R+'bl/doll.blend')
    p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.refresh_devices()
    for d in p.devices: d.use=(d.type=='OPTIX')
    bpy.context.scene.cycles.denoising_use_gpu=True   # same picture, one third of the CPU time
    light(); return bpy.data.objects['Rig'],bpy.data.objects['Body']
def light():
    """OpenSubdiv limit surfaces cost 28 s and 4 GB per evaluation on this triangulated body. The plain surface needs 1 s and moves 0.1 mm on average."""
    for o in bpy.data.objects:
        for m in o.modifiers:
            if m.type=='SUBSURF' and m.use_limit_surface: m.use_limit_surface=False
def active(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
def snapcut(bm,f,mw,near=.22,delete=True):
    """implicit cut: keep f(rest)<0. Splits faces exactly on the border, so every hem is clean."""
    val={v:f(mw@v.co) for v in bm.verts}
    for e in bm.edges:       # slide vertices that already sit close to the border
        a,b=e.verts; fa,fb=val[a],val[b]
        if fa*fb<0:
            t=fa/(fa-fb)
            if t<near: a.co=a.co.lerp(b.co,t); val[a]=0.0
            elif t>1-near: b.co=b.co.lerp(a.co,1-t); val[b]=0.0
    for e in list(bm.edges):
        a,b=e.verts; fa,fb=val[a],val[b]
        if fa*fb<0: _,v=bmesh.utils.edge_split(e,a,fa/(fa-fb)); val[v]=0.0
    for fc in list(bm.faces):
        z=[v for v in fc.verts if val[v]==0.0]
        if len(z)>=2 and any(val[v]>0 for v in fc.verts) and any(val[v]<0 for v in fc.verts):
            n=len(fc.verts); L=list(fc.verts); i,j=L.index(z[0]),L.index(z[-1])
            if (j-i)%n not in(1,n-1):
                try: bmesh.utils.face_split(fc,z[0],z[-1])
                except ValueError: pass
    if not delete: bmesh.ops.triangulate(bm,faces=[fc for fc in bm.faces if len(fc.verts)>4]); return
    bmesh.ops.delete(bm,geom=[fc for fc in bm.faces if any(val[v]>1e-9 for v in fc.verts) or all(val[v]==0 for v in fc.verts)],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bmesh.ops.triangulate(bm,faces=[fc for fc in bm.faces if len(fc.verts)>4])
def cut(name,f,off=.006,edit=None,level=1,parts=1,offf=None,panels=()):
    """copy the body where f(p)<0 (rest space), push out by off, reshape with edit(p)->p, then pose. returns object in world space"""
    body=bpy.data.objects['Body']; o=body.copy(); o.data=body.data.copy(); o.name=name; bpy.context.scene.collection.objects.link(o)
    for m in list(o.modifiers):
        if m.type!='ARMATURE': o.modifiers.remove(m)
    active(o); fs=f if isinstance(f,(list,tuple)) else [f]; mw=o.matrix_world.copy(); bm=bmesh.new(); bm.from_mesh(o.data)   # coarse trim first: much faster
    far=[v for v in bm.verts if any(g(mw@v.co)>.05 for g in fs)]; far=set(far); bmesh.ops.delete(bm,geom=[q for q in bm.faces if all(v in far for v in q.verts)],context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(o.data); bm.free()
    for m in list(o.modifiers): m.show_viewport=False
    s=o.modifiers.new('s','SUBSURF'); s.use_limit_surface=False; s.levels=level; bpy.ops.object.modifier_move_to_index(modifier='s',index=0); bpy.ops.object.modifier_apply(modifier='s')
    mw=o.matrix_world.copy(); inv=mw.inverted(); bm=bmesh.new(); bm.from_mesh(o.data)
    for g in (f if isinstance(f,(list,tuple)) else [f]): snapcut(bm,g,mw)
    for g in panels: snapcut(bm,g,mw,delete=False)   # clean seam lines for region()/isoline()
    if parts:   # drop crumbs
        seen=set(); isl=[]
        for v in bm.verts:
            if v in seen: continue
            st=[v]; seen.add(v); c=[]
            while st:
                u=st.pop(); c.append(u)
                for e in u.link_edges:
                    w=e.other_vert(u)
                    if w not in seen: seen.add(w); st.append(w)
            isl.append(c)
        isl.sort(key=len,reverse=True); bmesh.ops.delete(bm,geom=[v for c in isl[parts:] for v in c],context='VERTS')
    bm.normal_update(); sc=mw.to_scale().x; N={v:v.normal.copy() for v in bm.verts}; L=bm.verts.layers.float_vector.get('rest')
    for v in bm.verts:
        p=mw@v.co; v[L]=p; v.co=v.co+N[v]*((offf(p) if offf else off)/sc)
        if edit: v.co=inv@Vector(edit(mw@v.co))
    bm.to_mesh(o.data); bm.free(); o.data.materials.clear()
    for m in list(o.modifiers): m.show_viewport=True; bpy.ops.object.modifier_apply(modifier=m.name)
    m=o.matrix_world.copy(); o.parent=None; o.data.transform(m); o.matrix_world=Matrix()
    for p in o.data.polygons: p.use_smooth=True
    return o
def rest(o):
    a=np.zeros(len(o.data.vertices)*3,'f'); o.data.attributes['rest'].data.foreach_get('vector',a); return a.reshape(-1,3)
def grid(name,fn,nu,nv,closed=True,weights=None):
    """parametric sheet in REST space: fn(u,v)->(x,y,z), u around (0..1), v down (0..1). Skinned to the nearest body weights, then posed."""
    V=[fn(i/nu if closed else i/(nu-1),j/(nv-1)) for j in range(nv) for i in range(nu)]
    F=[(j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i) for j in range(nv-1) for i in range(nu if closed else nu-1)]
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); a=me.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.array(V,'f').ravel())
    u=me.uv_layers.new(name='cloth')
    for l in me.loops:
        i,j=l.vertex_index%nu,l.vertex_index//nu; u.data[l.index].uv=(i/nu,1-j/(nv-1))
    for p in me.polygons:     # fix the seam
        us=[u.data[k].uv[0] for k in p.loop_indices]
        if closed and max(us)-min(us)>.5:
            for k in p.loop_indices:
                if u.data[k].uv[0]<.5: u.data[k].uv[0]+=1
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); skin(o,weights)
    for p in me.polygons: p.use_smooth=True
    return o
def skin(o,weights=None):
    """pose a rest-space mesh. weights: None = nearest body vertex; 'Bone' = rigid; {'pelvis':.8,...} = fixed mix"""
    body=bpy.data.objects['Body']; rig=bpy.data.objects['Rig']; am=rig.matrix_world
    B={b.name:am@rig.pose.bones[b.name].matrix@b.matrix_local.inverted()@am.inverted() for b in rig.data.bones}
    if isinstance(weights,str): weights={weights:1}
    if weights:
        for v in o.data.vertices: p=v.co.copy(); v.co=sum(((B[k]@p)*w for k,w in weights.items()),Vector())/sum(weights.values())
    else:
        mw=body.matrix_world; gn={g.index:g.name for g in body.vertex_groups}; from mathutils.kdtree import KDTree
        k=KDTree(len(body.data.vertices)); W=[]
        for v in body.data.vertices: k.insert(mw@v.co,v.index); W.append([(gn[g.group],g.weight) for g in v.groups if g.weight>.001 and gn[g.group] in B])
        k.balance()
        for v in o.data.vertices:
            p=v.co.copy(); acc=Vector(); tot=0
            for co,i,d in k.find_n(p,6):
                q=1/(d+.004)
                for n,w in W[i]: acc+=(B[n]@p)*(w*q); tot+=w*q
            v.co=acc/tot
    o.data.update()
def bonemat(name):
    rig=bpy.data.objects['Rig']; am=rig.matrix_world; b=rig.data.bones[name]; return am@rig.pose.bones[name].matrix@b.matrix_local.inverted()@am.inverted()
def join(objs,name,weld=.0015):
    for o in objs[1:]: pass
    active(objs[0]); [o.select_set(True) for o in objs]; bpy.ops.object.join(); o=bpy.context.view_layer.objects.active; o.name=name
    if weld:
        bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=[v for v in bm.verts if v.is_boundary],dist=weld); bm.to_mesh(o.data); bm.free()
    return o
def sim(o,pin,frames=26,shrink=0.0,bend=.25,stiff=25,mass=.2,gravity=1,gap=.003,selfc=False,extra=(),pressure=0,bodygap=.003,damp=5):
    """pin: function(rest p)->0..1 (1 = fixed). shrink>0 pulls fabric tight, <0 adds loose fabric (folds)."""
    body=bpy.data.objects['Body']; active(o); g=o.vertex_groups.new(name='PIN'); r=rest(o)
    for i,p in enumerate(r): g.add([i],max(0,min(1,pin(Vector(p)))),'REPLACE')
    c=o.modifiers.new('cl','CLOTH'); s=c.settings; s.vertex_group_mass='PIN'; s.quality=6; s.mass=mass; s.tension_stiffness=stiff; s.compression_stiffness=stiff; s.shear_stiffness=stiff*.35; s.bending_stiffness=bend
    s.tension_damping=damp; s.compression_damping=damp; s.shear_damping=damp; s.air_damping=2; s.shrink_min=shrink; s.shrink_max=shrink; s.effector_weights.gravity=gravity
    if pressure: s.use_pressure=True; s.uniform_pressure_force=pressure
    c.collision_settings.distance_min=gap; c.collision_settings.collision_quality=3; c.collision_settings.use_self_collision=selfc; c.collision_settings.self_distance_min=.003
    body.modifiers['sub'].levels=0
    for b in (body,)+tuple(extra):
        if not any(m.type=='COLLISION' for m in b.modifiers): b.modifiers.new('co','COLLISION')
        b.collision.thickness_outer=bodygap; b.collision.cloth_friction=12
    c.point_cache.frame_start=1; c.point_cache.frame_end=frames; sc=bpy.context.scene
    for f in range(1,frames+1): sc.frame_set(f)
    freeze(o); return o
def freeze(o):
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); o.modifiers.clear(); o.data=me; o.vertex_groups.clear()
    for p in me.polygons: p.use_smooth=True
def unclip(o,gap=.0025):
    """push any vertex that is still inside the body back out"""
    body=bpy.data.objects['Body']; dg=bpy.context.evaluated_depsgraph_get(); e=body.evaluated_get(dg); m=e.to_mesh(); mw=e.matrix_world
    t=BVHTree.FromPolygons([mw@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]); e.to_mesh_clear()
    for v in o.data.vertices:
        l,n,_,d=t.find_nearest(v.co,.03)
        if l is not None and (v.co-l).dot(n)<gap: v.co=l+n*gap
def finish(o,thick=.0022,sub=1):
    s=o.modifiers.new('so','SOLIDIFY'); s.thickness=thick; s.offset=1; s.use_rim=True
    b=o.modifiers.new('su','SUBSURF'); b.use_limit_surface=False; b.levels=0; b.render_levels=sub; return o
def region(o,fn,mi,raise_=0):
    """faces whose rest centre satisfies fn get material slot mi and are raised (waistbands, cuffs, pockets, panels)"""
    r=rest(o); up=set()
    for p in o.data.polygons:
        c=Vector(r[list(p.vertices)].mean(0))
        if fn(c): p.material_index=mi; up.update(p.vertices)
    if raise_:
        N=[v.normal.copy() for v in o.data.vertices]
        for i in up: o.data.vertices[i].co+=N[i]*raise_
def isoline(o,fn,name,rad=.0016,m=None,dash=None,lift=.0012,filt=None):
    """tube or dashed stitching along fn(rest)=0 on a finished garment (topstitch, piping, straps)"""
    r=rest(o); val=[fn(Vector(p)) for p in r]; co=[v.co+v.normal*lift for v in o.data.vertices]; seg={}
    for p in o.data.polygons:
        if filt and not filt(Vector(r[list(p.vertices)].mean(0))): continue
        vs=list(p.vertices); pts=[]
        for a,b in zip(vs,vs[1:]+vs[:1]):
            if (val[a]<0)!=(val[b]<0): t=val[a]/(val[a]-val[b]); pts.append((tuple(sorted((a,b))),co[a].lerp(co[b],t)))
        if len(pts)==2: 
            for (k,q),(k2,q2) in ((pts[0],pts[1]),(pts[1],pts[0])): seg.setdefault(k,[q,[]])[1].append(k2)
    lines=[]; used=set()
    for st in sorted(seg,key=lambda k:len(seg[k][1])):
        if st in used: continue
        L=[seg[st][0]]; used.add(st); cur=st
        while True:
            nx=[k for k in seg[cur][1] if k not in used]
            if not nx: break
            cur=nx[0]; used.add(cur); L.append(seg[cur][0])
        if len(seg[cur][1])>1 and st in seg[cur][1] and len(L)>3: L.append(L[0])
        if len(L)>3: lines.append(L)
    return tubes(lines,name,rad,m,dash)
def resample(L,step):
    P=np.array(L,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=max(2,int(d[-1]/step)+1); t=np.linspace(0,d[-1],n); return np.stack([np.interp(t,d,P[:,i]) for i in range(3)],1)
def tubes(lines,name,rad=.0016,m=None,dash=None,smooth=2,res=3):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=rad; cu.bevel_resolution=res; cu.use_fill_caps=True
    for L in lines:
        P=resample(L,.0035 if not dash else .0012)
        for _ in range(smooth): P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
        if dash:
            on,offs=dash; k=int(on/.0012); s=int((on+offs)/.0012); chunks=[P[i:i+k+1] for i in range(0,len(P)-k,s)]
        else: chunks=[P]
        for c in chunks:
            sp=cu.splines.new('POLY'); sp.points.add(len(c)-1); sp.points.foreach_set('co',np.c_[c,np.ones(len(c))].ravel())
    o=bpy.data.objects.new(name,cu); bpy.context.scene.collection.objects.link(o)
    if m: cu.materials.append(m)
    return o
def surf(o):
    """BVH of an object, evaluated, for placing buttons, stones, prints"""
    dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg); m=e.to_mesh(); mw=e.matrix_world; t=BVHTree.FromPolygons([mw@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]); e.to_mesh_clear(); return t
def front(t,x,z): 
    l,n,_,_=t.ray_cast(Vector((x,-3,z)),Vector((0,1,0))); return l,n
def at(o,x,z,back=False):
    """(position, normal) on a garment for a REST-space x,z on its front (or back)"""
    r=rest(o); d=(r[:,0]-x)**2+(r[:,2]-z)**2+np.where((r[:,1]>.03)!=back,1,0); i=int(d.argmin()); v=o.data.vertices[i]; return v.co.copy(),v.normal.copy()
def stones(name,pts,r=.0028,m=None,seg=1):
    """rhinestones / studs / beads. pts = [(pos,normal)]"""
    bm=bmesh.new()
    for l,n in pts:
        q=n.to_track_quat('Z','Y').to_matrix().to_4x4(); bmesh.ops.create_cone(bm,cap_ends=True,segments=8,radius1=r,radius2=r*.55,depth=r*.8,matrix=Matrix.Translation(l+n*r*.35)@q)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    return o
# ---------- materials ----------
def nd(m): return m.node_tree.nodes,m.node_tree.links.new
def base(name,rough=.5,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Roughness'].default_value=rough
    for a,v in k.items(): p.inputs[a.replace('_',' ')].default_value=v
    return m,p
def restco(m):
    N,K=nd(m); a=N.new('ShaderNodeAttribute'); a.attribute_name='rest'; return a.outputs['Vector']
def bump(m,p,h,strength=.3,dist=.002):
    N,K=nd(m); b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=strength; b.inputs['Distance'].default_value=dist; K(h,b.inputs['Height']); K(b.outputs[0],p.inputs['Normal']); return b
def mixc(m,fac,a,b,mode='MIX'):
    N,K=nd(m); x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=mode
    for s,v in((0,fac),(6,a),(7,b)):
        if isinstance(v,(int,float)): x.inputs[s].default_value=v
        elif isinstance(v,tuple): x.inputs[s].default_value=(*v[:3],1)
        else: K(v,x.inputs[s])
    return x.outputs[2]
def noise(m,scale,detail=3,vec=None,rough=.5):
    N,K=nd(m); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail; n.inputs['Roughness'].default_value=rough; K(vec or restco(m),n.inputs['Vector']); return n.outputs[0]
def ramp(m,v,stops):
    N,K=nd(m); r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements
    while len(e)<len(stops): e.new(.5)
    for x,(p,c) in zip(e,stops): x.position=p; x.color=(*(c if isinstance(c,tuple) else (c,c,c)),1)
    K(v,r.inputs[0]); return r.outputs[0]
def scaled(m,v,s):
    N,K=nd(m); n=N.new('ShaderNodeMapping'); n.inputs['Scale'].default_value=s; K(v,n.inputs[0]); return n.outputs[0]
def waves(m,vec,scale,axis='X',prof='SIN'):
    N,K=nd(m); w=N.new('ShaderNodeTexWave'); w.bands_direction=axis; w.wave_profile=prof; w.inputs['Scale'].default_value=scale; K(vec,w.inputs[0]); return w.outputs[0]
def denim(c,name='denim',fade=.8,light=None):
    m,p=base(name,.78,Sheen_Weight=.15); N,K=nd(m); r=restco(m); col=srgb(c); lt=srgb(light) if light else tuple(min(1,x*2.6+.07) for x in col)
    tw=waves(m,scaled(m,r,(1,1,.55)),260,'DIAGONAL'); n=noise(m,900,2); w=noise(m,9,4)
    # sanding on the thigh and knee fronts, from rest position
    s=N.new('ShaderNodeSeparateXYZ'); K(r,s.inputs[0]); ab=N.new('ShaderNodeMath'); ab.operation='ABSOLUTE'; K(s.outputs[0],ab.inputs[0]); d=N.new('ShaderNodeMath'); d.operation='SUBTRACT'; K(ab.outputs[0],d.inputs[0]); d.inputs[1].default_value=.104
    a2=N.new('ShaderNodeMath'); a2.operation='ABSOLUTE'; K(d.outputs[0],a2.inputs[0]); v=N.new('ShaderNodeMapRange'); v.interpolation_type='SMOOTHSTEP'; v.inputs[1].default_value=.012; v.inputs[2].default_value=.055; v.inputs[3].default_value=1; v.inputs[4].default_value=0; K(a2.outputs[0],v.inputs[0])
    f=N.new('ShaderNodeMath'); f.operation='MULTIPLY'; K(v.outputs[0],f.inputs[0]); K(ramp(m,w,[(.32,.15),(.68,1.0)]),f.inputs[1]); g=N.new('ShaderNodeMath'); g.operation='MULTIPLY'; g.inputs[1].default_value=fade; K(f.outputs[0],g.inputs[0])
    c0=mixc(m,g.outputs[0],col,lt); c1=mixc(m,ramp(m,tw,[(.3,.0),(.7,.33)]),c0,tuple(min(1,x*1.9+.05) for x in col)); c2=mixc(m,ramp(m,n,[(.42,0.0),(.75,.4)]),c1,(.75,.82,.9)); K(c2,p.inputs['Base Color']); bump(m,p,tw,.25,.0008); return m
def satin(c,name='satin'):
    m,p=base(name,.44,Specular_IOR_Level=.55,Sheen_Weight=.35,Sheen_Roughness=.4,Anisotropic=.4); p.inputs['Base Color'].default_value=(*srgb(c),1); p.inputs['Metallic'].default_value=.10; bump(m,p,noise(m,420,2),.05,.001); return m
def vinyl(c,name='vinyl',metal=0,rough=.13):
    m,p=base(name,rough,Coat_Weight=1.,Coat_Roughness=.05); p.inputs['Base Color'].default_value=(*srgb(c),1); p.inputs['Metallic'].default_value=metal; bump(m,p,noise(m,30,3),.05,.004); return m
def foil(c,name='foil',rough=.22):
    m,p=base(name,rough,Metallic=1.0); p.inputs['Base Color'].default_value=(*srgb(c),1); bump(m,p,noise(m,55,4),.18,.003); return m
def velour(c,name='velour'):
    m,p=base(name,.85,Sheen_Weight=1.,Sheen_Roughness=.32); col=srgb(c); p.inputs['Sheen Tint'].default_value=(*[min(1,x*1.5+.25) for x in col],1); N,K=nd(m); K(mixc(m,ramp(m,noise(m,24,4),[(.35,0.0),(.7,.3)]),col,tuple(min(1,x*1.35+.03) for x in col)),p.inputs['Base Color']); bump(m,p,noise(m,700,2),.15,.001); return m
def cotton(c,name='cotton',print_=None,box=None):
    """print_: PNG projected from the front in rest space; box=(x0,z0,x1,z1)"""
    m,p=base(name,.82,Sheen_Weight=.2); N,K=nd(m); col=srgb(c); p.inputs['Base Color'].default_value=(*col,1); r=restco(m); bump(m,p,noise(m,850,2),.12,.0007)
    if print_: decal(m,p,print_,box)
    return m
def decal(m,p,img,box,rough=None,frontonly=True):
    N,K=nd(m); r=restco(m); s=N.new('ShaderNodeSeparateXYZ'); K(r,s.inputs[0]); x0,z0,x1,z1=box; cv=N.new('ShaderNodeCombineXYZ')
    for i,(o,a,b) in enumerate(((0,x0,x1),(2,z0,z1))):
        q=N.new('ShaderNodeMapRange'); q.clamp=False; q.inputs[1].default_value=a; q.inputs[2].default_value=b; K(s.outputs[o],q.inputs[0]); K(q.outputs[0],cv.inputs[i])
    t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img,check_existing=True); t.extension='CLIP'; K(cv.outputs[0],t.inputs[0]); a=t.outputs['Alpha']
    if frontonly:
        l=N.new('ShaderNodeMath'); l.operation='LESS_THAN'; l.inputs[1].default_value=.01; K(s.outputs[1],l.inputs[0]); q=N.new('ShaderNodeMath'); q.operation='MULTIPLY'; K(l.outputs[0],q.inputs[0]); K(a,q.inputs[1]); a=q.outputs[0]
    L=p.inputs['Base Color'].links; prev=L[0].from_socket if L else tuple(p.inputs['Base Color'].default_value); K(mixc(m,a,prev,t.outputs['Color']),p.inputs['Base Color'])
def knit(c,name='knit',rib=170,axis='X'):
    m,p=base(name,.9,Sheen_Weight=.4); col=srgb(c); r=restco(m); w=waves(m,r,rib/6.28*2,axis); N,K=nd(m); K(mixc(m,ramp(m,w,[(.1,0.0),(.6,1.0)]),tuple(x*.62 for x in col),col),p.inputs['Base Color']); bump(m,p,w,.5,.002); return m
def nylon(c,name='nylon'):
    m,p=base(name,.32,Coat_Weight=.35,Coat_Roughness=.2,Sheen_Weight=.2); p.inputs['Base Color'].default_value=(*srgb(c),1); bump(m,p,noise(m,130,4,rough=.65),.22,.003); return m
def sheer(c,name='sheer',alpha=.42):
    m,p=base(name,.4,Sheen_Weight=.5); p.inputs['Base Color'].default_value=(*srgb(c),1); N,K=nd(m); lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; q=N.new('ShaderNodeMapRange'); q.inputs[3].default_value=alpha; q.inputs[4].default_value=.95; K(lw.outputs['Facing'],q.inputs[0]); K(q.outputs[0],p.inputs['Alpha']); return m
def chrome(c='#e9edf2',name='chrome',rough=.08):
    m,p=base(name,rough,Metallic=1.0); p.inputs['Base Color'].default_value=(*srgb(c),1); return m
def plastic(c,name='plastic',alpha=None,rough=.12):
    m,p=base(name,rough,Coat_Weight=.6,Coat_Roughness=.04); p.inputs['Base Color'].default_value=(*srgb(c),1)
    if alpha is not None: p.inputs['Alpha'].default_value=alpha
    return m
def gem(c='#ffffff',name='gem'):
    m,p=base(name,.04,Metallic=.75,Coat_Weight=1.); p.inputs['Base Color'].default_value=(*srgb(c),1); return m
def rubber(c,name='rubber'):
    m,p=base(name,.55); p.inputs['Base Color'].default_value=(*srgb(c),1); bump(m,p,noise(m,300,2),.08,.001); return m
# ---------- render ----------
W,H=1250,2000; PX=2.44/H; CX,CZ=.035,.775      # canvas: 2.44 m high
def camera(w=W,h=H,scale=2.44,cx=CX,cz=CZ,samples=64):
    sc=bpy.context.scene; c=sc.camera; c.data.ortho_scale=scale*max(1,w/h); c.location=(cx,-8,cz); sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.resolution_percentage=100; sc.cycles.samples=samples; sc.render.film_transparent=True; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; return sc
def shot(path): light(); bpy.context.scene.render.filepath=path; bpy.ops.render.render(write_still=True)
SLOT_HIDES={'top':('BaseCami','BaseTop'),'dress':('BaseCami','BaseTop','BaseShorts','BaseBot'),'bottom':('BaseShorts','BaseBot')}
def wear(*names):
    """append finished garments (garm/<name>.blend) so you can test layering"""
    out=[]
    for n in names:
        with bpy.data.libraries.load(R+f'garm/{n}.blend') as (a,b): b.objects=a.objects
        for o in b.objects:
            if o: bpy.context.scene.collection.objects.link(o); out.append(o)
    return out
def look(objs,path,w=700,h=1120,slot=None,**k):
    """quick proof: garment on the dressed doll. slot 'top' | 'bottom' | 'dress' | None decides which base piece is replaced"""
    hid=SLOT_HIDES.get(slot,())
    for o in bpy.data.objects:
        if o.name.startswith('Base'): o.hide_render=o.name.startswith(hid) if hid else False
    sc=camera(w,h,samples=k.pop('samples',20),**k); sc.render.film_transparent=False; b=bpy.data.objects['Body']; b.is_holdout=False; b.hide_render=False; shot(path); sc.render.film_transparent=True
def bodymask(fn):
    """hide the part of the body where fn(rest) is true (feet inside shoes, hands inside gloves)"""
    b=bpy.data.objects['Body']; g=b.vertex_groups.get('HIDE') or b.vertex_groups.new(name='HIDE'); mw=b.matrix_world
    idx=[v.index for v in b.data.vertices if fn(Vector(b.data.attributes['rest'].data[v.index].vector))]; g.add(range(len(b.data.vertices)),0,'REPLACE'); g.add(idx,1,'REPLACE')
    m=b.modifiers.get('hide') or b.modifiers.new('hide','MASK'); m.vertex_group='HIDE'; m.invert_vertex_group=True; m.threshold=.5
def _bbox(objs,pad):
    dg=bpy.context.evaluated_depsgraph_get(); P=[]
    for o in objs:
        e=o.evaluated_get(dg)
        if o.type=='CURVES': a=np.zeros(len(o.data.points)*3,'f'); o.data.points.foreach_get('position',a); a=a.reshape(-1,3); P+=[e.matrix_world@Vector(c) for c in (a.min(0),a.max(0))] if len(a) else []; continue
        m=e.to_mesh(); n=len(m.vertices) if m else 0
        if n: a=np.zeros(n*3,'f'); m.vertices.foreach_get('co',a); a=a.reshape(-1,3); lo,hi=a.min(0),a.max(0); P+=[e.matrix_world@Vector((x,y,z)) for x in(lo[0],hi[0]) for y in(lo[1],hi[1]) for z in(lo[2],hi[2])]
        e.to_mesh_clear()
    x0,x1=min(p.x for p in P),max(p.x for p in P); z0,z1=min(p.z for p in P),max(p.z for p in P)
    f=lambda x:(x-CX)/PX+W/2; g=lambda z:H/2-(z-CZ)/PX
    return max(0,int(f(x0)-pad)),max(0,int(g(z1)-pad)),min(W,int(f(x1)+pad)),min(H,int(g(z0)+pad))
def _border(sc,bb):
    r=sc.render; r.use_border=True; r.use_crop_to_border=True; r.border_min_x=bb[0]/W; r.border_max_x=bb[2]/W; r.border_min_y=1-bb[3]/H; r.border_max_y=1-bb[1]/H
def final(objs,name,variants,shadow=True,samples=48,holdout=True,only=None):
    """production layers. variants = {'pink': fn_or_None, ...}; each fn() recolours the materials in place.
    writes out/<name>_<variant>.png (RGBA, cropped), out/<name>_sh_lit.png and out/<name>.json with the crop offsets"""
    from numpy import asarray
    if os.environ.get('TH'):   # garment alone (no body, no shadow) for the shop thumbnails
        sc=camera(samples=samples); b=bpy.data.objects['Body']; light(); sc.render.use_persistent_data=True
        for o in bpy.data.objects:
            if o.type in('MESH','CURVE','CURVES'): o.hide_render=o not in objs
        b.hide_render=True; bb=_bbox(objs,6)
        for v,fn in variants.items():
            if fn: fn()
            _border(sc,bb); shot(R+f'th/{name}_{v}.png')
        return
    sc=camera(samples=samples); b=bpy.data.objects['Body']; oth=[o for o in bpy.data.objects if o.type in('MESH','CURVE','CURVES') and o not in objs and o!=b]
    for o in oth: o.hide_render=True
    for o in objs: o.hide_render=False
    light(); sc.render.use_persistent_data=True; bb=_bbox(objs,6); meta={'name':name,'box':bb,'variants':{}}; b.is_holdout=holdout; b.hide_render=False
    if only!='sh':
        for v,fn in variants.items():
            if only and v!=only: continue
            if fn: fn()
            _border(sc,bb); shot(R+f'out/{name}_{v}.png'); meta['variants'][v]=f'{name}_{v}.png'
    if shadow and only in (None,'sh'):
        bs=_bbox(objs,70); _border(sc,bs); b.is_holdout=False
        for o in objs: o.visible_camera=False
        sc.cycles.samples=24; shot(R+f'out/{name}_sh_lit.png'); meta['shbox']=bs
        for o in objs: o.visible_camera=True
    sc.render.use_border=False
    for o in oth: o.hide_render=False
    old={}; f=R+f'out/{name}.json'
    if os.path.exists(f): old=json.load(open(f))
    old.update({k:v for k,v in meta.items() if k!='variants'}); old.setdefault('variants',{}).update(meta['variants']); json.dump(old,open(f,'w'))
def setcol(m,c):
    """recolour a simple material (satin, vinyl, foil, plastic, rubber, chrome, nylon, gem, sheer). For procedural ones (denim, velour, knit, cotton prints) build one material per colour and swap slots."""
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*srgb(c),1)
def save(objs,name):
    """store the finished garment so it can be recoloured and rendered later"""
    bpy.data.libraries.write(R+f'garm/{name}.blend',set(objs),fake_user=True)
