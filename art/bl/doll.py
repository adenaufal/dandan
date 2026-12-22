"""Builds the vinyl fashion doll body (rest + pose). Base mesh: Quaternius CC0."""
import bpy,bmesh,math,glob,os
from mathutils import Matrix,Vector
R=__import__('os').getcwd().replace('\\','/')+'/'
SRC=[p for p in glob.glob(R+'research/quaternius/**/*.gltf',recursive=True) if 'Superhero_Female' in p][0]
X,Y,Z=Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))
def ss(a,b,x):
    t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def lerp(a,b,t): return a+(b-a)*t
HB=1.553; HS=1.62  # head pivot and scale
def warp(p):
    x,y,z=p; ax=abs(x); s=1 if x>=0 else -1
    arm=ss(.135,.20,ax)*ss(1.30,1.345,z)*(1-ss(1.50,1.53,z))
    # arms: thinner and a little shorter
    if arm>0:
        hand=ss(.62,.68,ax); k=lerp(.86,.90,hand); k=lerp(1,k,arm)
        y=.055+(y-.055)*k; z=1.418+(z-1.418)*k
        ax2=ax-.022*ss(.10,.17,ax); ax=lerp(ax,ax2-.03*ss(.2,.62,ax),1)
    # torso
    if z>.80 and arm<1:
        t=1-arm
        w=lerp(1,.96,ss(.80,.95,z)*(1-ss(1.00,1.08,z)))        # hips
        w*=lerp(1,.83,ss(1.02,1.12,z)*(1-ss(1.18,1.29,z)))     # waist
        w*=lerp(1,.93,ss(1.22,1.30,z)*(1-ss(1.47,1.50,z)))     # ribs/shoulders
        d=lerp(1,.95,ss(.80,.95,z)*(1-ss(1.47,1.5,z)))
        ax=ax*lerp(1,w,t); y=.02+(y-.02)*lerp(1,d,t)
    # legs
    if z<.93:
        l=1-ss(.80,.93,z)
        k=lerp(.94,.84,1-ss(.45,.85,z)); k=lerp(k,.88,1-ss(.25,.45,z)); k=lerp(k,.92,1-ss(.06,.14,z))
        cx=.111; cxn=.104
        nx=cxn+(ax-cx)*k; ny=.05+(y-.05)*k
        ax=lerp(ax*.95,max(nx,0.0012 if ax>.001 else 0),l); y=lerp(y,ny,l)
    x=s*ax
    zz=z
    if z<.90: zz=.90+(z-.90)*1.12
    # neck and head
    if z>1.47:
        n=ss(1.47,1.50,z)*(1-ss(1.555,1.60,z)); 
        if abs(x)<.12:
            x*=lerp(1,.88,n); y=.03+(y-.03)*lerp(1,.88,n)
        zz=z+.028*ss(1.47,1.56,z)
        h=ss(1.545,1.60,z+max(0,(-y-.02))*.55)
        if h>0:
            hs=lerp(1,HS,h); x*=hs; y=.01+(y-.01)*hs; zz=HB+.028+(zz-HB-.028)*hs
    return Vector((x,y,zz))
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=SRC)
    arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
    body=[o for o in bpy.data.objects if o.name.startswith('Superhero')][0]
    global EYE,LIP
    e=[o for o in bpy.data.objects if o.name=='Eyes'][0]; bpy.context.view_layer.update()
    vs=[e.matrix_world@v.co for v in e.data.vertices]; L=[v for v in vs if v.x>0]
    c=Vector((min(v.x for v in L)+max(v.x for v in L),2*min(v.y for v in L),min(v.z for v in L)+max(v.z for v in L)))/2
    EYE=warp(c); print('EYE raw',c,'warped',EYE)
    for o in list(bpy.data.objects):
        if o not in (arm,body): bpy.data.objects.remove(o)
    bpy.context.view_layer.update()
    # bake transforms so mesh data are world space
    for o in (body,arm):
        bpy.ops.object.select_all(action='DESELECT')
    body.name='Body'; arm.name='Rig'
    mw=body.matrix_world.copy()
    bm=bmesh.new(); bm.from_mesh(body.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4)
    inv=mw.inverted()
    for v in bm.verts: v.co=inv@warp(mw@v.co)
    bm.to_mesh(body.data); bm.free(); body.data.validate()
    bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='EDIT')
    am=arm.matrix_world.copy(); ai=am.inverted()
    pts={b.name:(warp(am@b.head),warp(am@b.tail),b.roll) for b in arm.data.edit_bones}
    for b in arm.data.edit_bones:
        b.use_connect=False
    for b in arm.data.edit_bones:
        h,t,r=pts[b.name]; b.head=ai@h; b.tail=ai@t; b.roll=r
    bpy.ops.object.mode_set(mode='OBJECT')
    return arm,body
def smooth(body,fn,it=6,f=.5):
    """laplacian smoothing weighted by fn(world rest position)"""
    bm=bmesh.new(); bm.from_mesh(body.data); mw=body.matrix_world
    w={v:fn(mw@v.co) for v in bm.verts}; act=[v for v in bm.verts if w[v]>0 and not v.is_boundary]
    for _ in range(it):
        new={v:v.co.lerp(sum((e.other_vert(v).co for e in v.link_edges),Vector())/len(v.link_edges),f*w[v]) for v in act}
        for v,c in new.items(): v.co=c
    bm.to_mesh(body.data); bm.free()
def face(body):
    bm=bmesh.new(); bm.from_mesh(body.data); mw=body.matrix_world
    near=lambda p,r,rz=None: (((abs(p.x)-EYE.x)/r)**2+((p.z-EYE.z)/(rz or r))**2)**.5 if p.y<.0 else 9
    be=[e for e in bm.edges if e.is_boundary and near(mw@e.verts[0].co,.06)<1]
    r=bmesh.ops.holes_fill(bm,edges=be,sides=0); bmesh.ops.triangulate(bm,faces=r['faces'])
    bm.to_mesh(body.data); bm.free()
    smooth(body,lambda p: 1-ss(.75,1.25,near(p,.064,.062)),160,.8)
    smooth(body,lambda p: .9*(1-ss(.7,1.3,(((abs(p.x)-.066)/.050)**2+((p.z-EYE.z+.071)/.071)**2)**.5)) if p.y<.01 and abs(p.x)>.027 else 0,60,.7)
    smooth(body,lambda p: (1-ss(.7,1.3,((p.x/.06)**2+((p.z-EYE.z-.053)/.036)**2)**.5)) if p.y<-.02 else 0,40,.6)
    mz=EYE.z-.121
    smooth(body,lambda p: .8*(1-ss(.6,1.3,((p.x/.053)**2+((p.z-mz)/.033)**2)**.5)) if p.y<-.02 else 0,10,.6)
    im=mw.inverted()
    for v in body.data.vertices:   # fuller cheeks, softer jaw and a real chin
        p=mw@v.co
        if p.y<.03 and p.z>EYE.z-.21:
            g=math.exp(-(((abs(p.x)-.062)/.031)**2+((p.z-EYE.z+.083)/.040)**2)); h=math.exp(-((p.x/.036)**2+((p.z-EYE.z+.169)/.026)**2)); s=1 if p.x>0 else -1
            p.x+=s*.0055*g; p.y-=.0075*g+.004*h; v.co=im@p
    for v in body.data.vertices:   # slightly domed painted eyes, as on a vinyl head
        p=mw@v.co
        if p.y<0:
            g=math.exp(-(((abs(p.x)-EYE.x)/.031)**2+((p.z-EYE.z)/.026)**2)); p.y-=.0055*g; v.co=im@p
def pose(arm):
    bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='POSE'); pb=arm.pose.bones
    def rot(b,axis,deg):
        bpy.context.view_layer.update(); p=pb[b]; M=p.matrix.copy(); h=M.to_translation()
        p.matrix=Matrix.Translation(h)@Matrix.Rotation(math.radians(deg),4,axis)@Matrix.Translation(-h)@M
        bpy.context.view_layer.update()
    def lrot(b,deg,ax='X'): # about bone local axis
        bpy.context.view_layer.update(); p=pb[b]; p.rotation_mode='XYZ'
        M=p.matrix.copy(); p.matrix=M@Matrix.Rotation(math.radians(deg),4,ax); bpy.context.view_layer.update()
    rot('pelvis',Y,-4.5); rot('pelvis',Z,-6); rot('spine_01',Y,4.5); rot('spine_02',Y,3); rot('spine_03',Y,4); rot('spine_03',Z,5)
    rot('neck_01',Y,-3); rot('neck_01',X,6); rot('Head',Y,-5); rot('Head',Z,9); rot('Head',X,-3)
    # her left arm (screen right) hangs, a little away from the body
    rot('clavicle_l',Y,3); rot('upperarm_l',Y,64); rot('lowerarm_l',Y,-4); rot('lowerarm_l',X,-14); rot('hand_l',Z,-62); rot('hand_l',Y,-6)
    # her right hand on the hip
    rot('clavicle_r',Y,-2); rot('upperarm_r',Y,-50); rot('upperarm_r',Z,14); rot('lowerarm_r',Y,-88); rot('hand_r',Y,-24)
    # legs: weight on her right leg, left one forward and out
    rot('thigh_r',Y,3); rot('thigh_l',Y,.5); rot('thigh_l',X,-9); rot('calf_l',X,9); rot('thigh_l',Z,16)
    for s in 'lr': rot('foot_'+s,X,34); rot('ball_'+s,X,-36)
    bpy.ops.object.mode_set(mode='OBJECT')
    return rot
def fingers(arm):
    bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='POSE'); pb=arm.pose.bones
    def curl(n,deg):
        bpy.context.view_layer.update(); p=pb[n]; M=p.matrix.copy(); h=M.to_translation()
        side=n[-1]; hand=pb['hand_'+side].matrix.to_3x3(); d=(pb['pinky_01_'+side].matrix.to_translation()-pb['index_01_'+side].matrix.to_translation()).normalized()
        sg=1 if side=='l' else -1
        p.matrix=Matrix.Translation(h)@Matrix.Rotation(math.radians(deg*sg),4,d)@Matrix.Translation(-h)@M; bpy.context.view_layer.update()
    for s in 'lr':
        for f,k in (('index',.55),('middle',.8),('ring',1),('pinky',1.1)):
            for j,a in ((1,14),(2,20),(3,14)): curl(f'{f}_0{j}_{s}',a*k*(1 if s=='l' else .8))
    bpy.ops.object.mode_set(mode='OBJECT')
def mat(name,col,rough=.45,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=(*col,1); p.inputs['Roughness'].default_value=rough
    for a,v in k.items(): p.inputs[a.replace('_',' ')].default_value=v
    return m
def srgb(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in c)
def stage(w=700,h=1100,scale=2.25,cz=.93,samples=48,transparent=False):
    sc=bpy.context.scene; sc.render.engine='CYCLES'
    p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.refresh_devices()
    for d in p.devices: d.use=(d.type=='OPTIX')
    sc.cycles.device='GPU'; sc.cycles.samples=samples; sc.cycles.use_denoising=True; sc.cycles.denoiser='OPENIMAGEDENOISE'
    cam=bpy.data.cameras.new('Cam'); co=bpy.data.objects.new('Cam',cam); sc.collection.objects.link(co)
    cam.type='ORTHO'; cam.ortho_scale=scale; co.location=(0,-8,cz); co.rotation_euler=(math.pi/2,0,0); sc.camera=co
    def L(n,loc,e,s,c=(1,1,1),tz=1.1):
        l=bpy.data.lights.new(n,'AREA'); l.energy=e; l.size=s; l.color=c; o=bpy.data.objects.new(n,l); sc.collection.objects.link(o); o.location=loc
        o.rotation_euler=(Vector((0,0,tz))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    L('Key',(-1.4,-4.0,3.0),185,2.2,(1,.98,.95)); L('Face',(-.25,-3.2,1.75),16,.9,(1,.98,.96),1.7); L('Fill',(2.6,-3,1.2),28,2.5,(.86,.94,1)); L('RimR',(1.6,2.6,2.6),38,1.4,(.8,.93,1)); L('RimL',(-1.8,2.6,1.8),18,1.4,(1,.9,.95))
    wd=bpy.data.worlds.new('W'); sc.world=wd; wd.use_nodes=True; b=wd.node_tree.nodes['Background']; b.inputs[0].default_value=(.86,.93,1,1); b.inputs[1].default_value=.46
    sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.film_transparent=transparent; sc.view_settings.view_transform='Standard'
    return sc,co
FACE=R+'face/test.png'
def paint(m,img):
    n=m.node_tree; N=n.nodes; K=n.links.new; p=N['Principled BSDF']
    t=N.new('ShaderNodeTexImage'); t.name='FaceTex'; t.image=bpy.data.images.load(img,check_existing=True); t.extension='CLIP'
    u=N.new('ShaderNodeUVMap'); u.uv_map='face'; K(u.outputs[0],t.inputs[0])
    f=N.new('ShaderNodeAttribute'); f.attribute_name='front'; g=N.new('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=.5; K(f.outputs['Fac'],g.inputs[0])
    a=N.new('ShaderNodeMath'); a.operation='MULTIPLY'; K(t.outputs['Alpha'],a.inputs[0]); K(g.outputs[0],a.inputs[1])
    x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.name='SkinMix'; x.inputs[6].default_value=p.inputs['Base Color'].default_value; K(a.outputs[0],x.inputs[0]); K(t.outputs['Color'],x.inputs[7]); K(x.outputs[2],p.inputs['Base Color'])
def under(m):
    n=m.node_tree; N=n.nodes; K=n.links.new; p=N['Principled BSDF']; r=N.new('ShaderNodeAttribute'); r.attribute_name='rest'; s=N.new('ShaderNodeSeparateXYZ'); K(r.outputs['Vector'],s.inputs[0])
    def band(z0,z1):
        o=None
        for op,v in(('GREATER_THAN',z0),('LESS_THAN',z1)):
            a=N.new('ShaderNodeMath'); a.operation=op; a.inputs[1].default_value=v; K(s.outputs[2],a.inputs[0])
            if o: q=N.new('ShaderNodeMath'); q.operation='MULTIPLY'; K(o,q.inputs[0]); K(a.outputs[0],q.inputs[1]); o=q.outputs[0]
            else: o=a.outputs[0]
        return o
    q=N.new('ShaderNodeMath'); q.operation='MAXIMUM'; K(band(1.225,1.338),q.inputs[0]); K(band(.800,.935),q.inputs[1])
    x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.name='Under'; L=p.inputs['Base Color'].links[0]; K(L.from_socket,x.inputs[6]); x.inputs[7].default_value=(*srgb('#efeae6'),1); K(q.outputs[0],x.inputs[0]); K(x.outputs[2],p.inputs['Base Color'])
def make():
    arm,body=build()
    def soft(p):
        x,y,z=p; ax=abs(x)
        if z>1.50: return 0
        if ax>.56: return 0          # hands stay crisp
        if z<.06: return 0           # feet stay crisp
        return 1
    smooth(body,soft,5,.5); smooth(body,lambda p:ss(1.45,1.49,p.z)*(1-ss(1.55,1.585,p.z))*(1 if abs(p.x)<.13 else 0),30,.6); smooth(body,lambda p:ss(1.53,1.56,p.z)*(1-ss(1.60,1.635,p.z))*(1 if abs(p.x)<.14 and p.y>-.075 else 0),25,.6); face(body)
    uv=body.data.uv_layers.new(name='face'); mw=body.matrix_world
    fr=body.data.attributes.new('front','FLOAT','POINT')
    for v in body.data.vertices: p=mw@v.co; fr.data[v.index].value=1 if (p.y<-.012 and p.z>EYE.z-.20) else 0
    for l in body.data.loops: p=mw@body.data.vertices[l.vertex_index].co; uv.data[l.index].uv=(.5+p.x/.381,.5+(p.z-EYE.z)/.381)
    ra=body.data.attributes.new('rest','FLOAT_VECTOR','POINT')
    for v in body.data.vertices: ra.data[v.index].vector=mw@v.co
    pose(arm); fingers(arm)
    m=mat('Skin',srgb('#E9B795'),.42,Subsurface_Weight=.12,Subsurface_Scale=.02,Coat_Weight=.08,Coat_Roughness=.3)
    if FACE: paint(m,FACE)
    under(m)
    body.data.materials.clear(); body.data.materials.append(m)
    for p in body.data.polygons: p.use_smooth=True; p.material_index=0
    s=body.modifiers.new('sub','SUBSURF'); s.levels=1; s.render_levels=2
    return arm,body
if __name__=='__main__':
    import sys
    arm,body=make(); sc,cam=stage(samples=32)
    sc.render.filepath=R+'bl/o/body.png'; bpy.ops.render.render(write_still=True)
    hb=arm.matrix_world@arm.pose.bones['Head'].head
    cam.data.ortho_scale=.52; cam.location.z=hb.z+.13; cam.location.x=hb.x; sc.render.resolution_x=700; sc.render.resolution_y=700
    sc.render.filepath=R+'bl/o/head.png'; bpy.ops.render.render(write_still=True)
    dg=bpy.context.evaluated_depsgraph_get(); e=body.evaluated_get(dg); zs=[(e.matrix_world@v.co).z for v in e.data.vertices]; print('Z',min(zs),max(zs),'head',hb)
    bpy.ops.wm.save_as_mainfile(filepath=R+'bl/doll0.blend')
