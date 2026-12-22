import bpy
bpy.ops.wm.open_mainfile(filepath=__import__('os').getcwd().replace('\\','/')+'/bl/doll.blend'); n=0
for o in bpy.data.objects:
    for m in o.modifiers:
        if m.type=='SUBSURF' and m.use_limit_surface: m.use_limit_surface=False; n+=1
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=__import__('os').getcwd().replace('\\','/')+'/bl/doll.new.blend',copy=True,compress=False); print('FIXED',n)
