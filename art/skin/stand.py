import bpy,math,sys
from mathutils import Vector
D=__import__('os').getcwd().replace('\\','/')+'/skin/'; src=open(D+'render.py').read(); P=math.radians(9)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def mat(n,c,r=.18,m=0,coat=1,tr=0,em=None):
    q=bpy.data.materials.new(n); q.use_nodes=True; p=q.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*[((v/255+.055)/1.055)**2.4 if v>10 else v/3295 for v in c],1); p.inputs['Roughness'].default_value=r; p.inputs['Metallic'].default_value=m; p.inputs['Coat Weight'].default_value=coat; p.inputs['Coat Roughness'].default_value=.04
    if em: p.inputs['Emission Color'].default_value=(*em,1); p.inputs['Emission Strength'].default_value=1
    return q
def lathe(n,pts,mt,x=0,y=0,z=0,N=160):
    V=[];F=[]
    for r,h in pts:
        for i in range(N): a=2*math.pi*i/N; V.append((x+r*math.cos(a),y+r*math.sin(a),z+h))
    for j in range(len(pts)-1):
        for i in range(N): F.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i))
    F.append(tuple(range((len(pts)-1)*N,len(pts)*N))); me=bpy.data.meshes.new(n); me.from_pydata(V,[],F); me.materials.append(mt); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o)
    for p in me.polygons: p.use_smooth=len(p.vertices)<10
    return o
def rnd(r,h0,h1,b): return [(r,h0)]+[(r-b+b*math.cos(t*math.pi/16),h1-b+b*math.sin(t*math.pi/16)) for t in range(9)]
white=mat('w',(238,242,246)); chrome=mat('c',(205,214,222),.07,1); gel=mat('g',(74,150,232),.12,0,1,em=(.02,.10,.26)); blue=mat('b',(120,170,240),.1,0,1,em=(.03,.09,.2))
which=sys.argv[sys.argv.index('--')+1]
if which=='plinth':
    lathe('top',rnd(3.25,-.52,0,.10)+[(3.0,0.0),(2.92,-.035),(0.01,-.035)],white); lathe('ring',[(3.30,-.66)]+[(3.34+.07*math.cos(t*math.pi/8-math.pi/2),-.59+.07*math.sin(t*math.pi/8-math.pi/2)) for t in range(9)]+[(3.2,-.5)],chrome); lathe('glow',rnd(3.52,-.98,-.62,.13),gel); lathe('foot',rnd(3.62,-1.10,-.94,.05),chrome)
    lathe('inset',[(2.62,-.03),(2.62,-.022),(2.56,-.02),(2.56,-.034)],chrome)
else:
    for x,h in((-1.31,.81),(1.32,1.05)): lathe('r',rnd(.62,0,h,.10),blue,x=x); lathe('rr',rnd(.66,0,.09,.03),chrome,x=x)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; N=w.node_tree.nodes; K=w.node_tree.links.new; tc=N.new('ShaderNodeTexCoord'); sp=N.new('ShaderNodeSeparateXYZ'); K(tc.outputs['Generated'],sp.inputs[0]); r=N.new('ShaderNodeValToRGB'); mp=N.new('ShaderNodeMapRange'); mp.inputs[1].default_value=-1; K(sp.outputs[2],mp.inputs[0]); K(mp.outputs[0],r.inputs[0]); e=r.color_ramp.elements
st=[(0,(.45,.55,.66)),(.44,(.30,.38,.48)),(.49,(.06,.09,.13)),(.52,(.75,.85,.93)),(.75,(.95,.98,1)),(1,(1.1,1.13,1.15))]
while len(e)<len(st): e.new(.5)
for q,(p,c) in zip(e,st): q.position=p; q.color=(*c,1)
K(r.outputs[0],N['Background'].inputs[0]); N['Background'].inputs[1].default_value=.62
def L(loc,en,sx,sy):
    l=bpy.data.lights.new('l','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=en; q=bpy.data.objects.new('l',l); sc.collection.objects.link(q); q.location=loc; q.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler()
L((-4,-7,7),620,5,2); L((6,-3,3),120,2,4); L((-1,2,8),260,6,3)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); cam.type='ORTHO'; cam.ortho_scale=8; co.rotation_euler=(math.pi/2-P,0,0); co.location=(0,-20*math.cos(P),20*math.sin(P)); sc.camera=co
sc.render.engine='CYCLES'; pr=bpy.context.preferences; pr.addons['cycles'].preferences.compute_device_type='OPTIX'; pr.addons['cycles'].preferences.refresh_devices(); sc.cycles.device='GPU'; sc.cycles.samples=128; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'
sc.render.resolution_x=800; sc.render.resolution_y=400; sc.render.film_transparent=True; sc.render.filepath=D+which+'.png'; bpy.ops.render.render(write_still=True)
