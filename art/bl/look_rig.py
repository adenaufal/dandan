import bpy,sys
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
for o in bpy.data.objects:
    print('OBJ',o.name,o.type,len(o.data.vertices) if o.type=='MESH' else '', tuple(round(x,3) for x in o.dimensions), o.parent and o.parent.name)
a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for b in a.data.bones: print('B',b.name,b.parent and b.parent.name,[round(x,3) for x in a.matrix_world@b.head_local],[round(x,3) for x in a.matrix_world@b.tail_local])
import addon_utils
p=bpy.context.preferences.addons
try:
    c=bpy.context.preferences.addons['cycles'].preferences; c.refresh_devices(); print([(d.name,d.type) for d in c.devices])
except Exception as e: print('cyc',e)
