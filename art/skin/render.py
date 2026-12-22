import bpy,numpy as np,sys,math
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; name=A[0]; D=__import__('os').getcwd().replace('\\','/')+'/skin/'; z=np.load(D+name+'.npz'); S=int(z['S']);W=int(z['W']);H=int(z['H'])
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
h=z['h']; n,m=h.shape; X,Y=np.meshgrid(np.arange(m)/S,np.arange(n)/S); V=np.stack([X,-Y,h],-1).reshape(-1,3)/100
idx=np.arange(n*m).reshape(n,m); keep=(z['O'][:-1,:-1]<.4)&(z['O'][1:,1:]<.4); F=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1)[keep]
me=bpy.data.meshes.new('s'); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype('f').ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.astype('i').ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype='i')); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
c=me.attributes.new('c','FLOAT_COLOR','POINT'); c.data.foreach_set('color',np.concatenate([z['col'],np.ones((n,m,1),'f')],-1).ravel())
for k in('rough','metal'): a=me.attributes.new(k,'FLOAT','POINT'); a.data.foreach_set('value',z[k].ravel())
o=bpy.data.objects.new('s',me); sc.collection.objects.link(o)
mt=bpy.data.materials.new('m'); mt.use_nodes=True; N=mt.node_tree.nodes; K=mt.node_tree.links.new; p=N['Principled BSDF']
for k,i,s in(('c','Base Color','Color'),('rough','Roughness','Fac'),('metal','Metallic','Fac')): a=N.new('ShaderNodeAttribute'); a.attribute_name=k; K(a.outputs[s],p.inputs[i])
p.inputs['Coat Weight'].default_value=.55; p.inputs['Coat Roughness'].default_value=.06; me.materials.append(mt)
# metallic paint grain
t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=90; t.inputs['Detail'].default_value=2; tc=N.new('ShaderNodeTexCoord'); K(tc.outputs['Object'],t.inputs[0]); b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.02; b.inputs['Distance'].default_value=.01; K(t.outputs[0],b.inputs['Height']); K(b.outputs[0],p.inputs['Normal'])
# studio: sky dome with a dark horizon gives chrome its crease
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; N=w.node_tree.nodes; K=w.node_tree.links.new; tc=N.new('ShaderNodeTexCoord'); sp=N.new('ShaderNodeSeparateXYZ'); K(tc.outputs['Generated'],sp.inputs[0]); r=N.new('ShaderNodeValToRGB'); mp=N.new('ShaderNodeMapRange'); mp.inputs[1].default_value=-1; mp.inputs[2].default_value=1; K(sp.outputs[1],mp.inputs[0]); K(mp.outputs[0],r.inputs[0]); e=r.color_ramp.elements
st=[(0,(.62,.70,.78)),(.30,(.50,.57,.64)),(.44,(.07,.09,.12)),(.50,(.05,.06,.09)),(.53,(.62,.70,.78)),(.72,(.95,.98,1)),(1,(1.15,1.18,1.2))]
while len(e)<len(st): e.new(.5)
for x,(q,cc) in zip(e,st): x.position=q; x.color=(*cc,1)
K(r.outputs[0],N['Background'].inputs[0]); N['Background'].inputs[1].default_value=.72
def L(loc,en,sx,sy,tgt):
    l=bpy.data.lights.new('l','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=en; q=bpy.data.objects.new('l',l); sc.collection.objects.link(q); q.location=loc; q.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
cx,cy=W/200,-H/200; k=W/640
L((cx-3.6*k,cy+7*k,7*k),600*k*k,6*k,2.2*k,(cx,cy,0)); L((cx+5*k,cy-2*k,6*k),90*k*k,3*k,3*k,(cx,cy,0))
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); cam.type='ORTHO'; cam.ortho_scale=max(W,H)/100; co.location=(cx,cy,20); sc.camera=co
sc.render.engine='CYCLES'; pr=bpy.context.preferences; pr.addons['cycles'].preferences.compute_device_type='OPTIX'; pr.addons['cycles'].preferences.refresh_devices(); sc.cycles.device='GPU'; sc.cycles.samples=96; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'
sc.render.resolution_x=W*2; sc.render.resolution_y=H*2; sc.render.film_transparent=True; sc.render.filepath=D+name+'.png'; bpy.ops.render.render(write_still=True)
