"""Skin bases and face decal layers.  ./run.sh g/_facer.py -- [base] [layers] [skinpreview]"""
import sys; sys.path.insert(0,'./bl')
from cloth import *
import glob
A=sys.argv; SK={'terang':'#F1C6A8','sawo':'#E0A47C','tan':'#B9774F','gelap':'#7A4A32'}; SK={k:v for k,v in SK.items() if not any(a.startswith('skin=') for a in A) or 'skin='+k in A}
load(); b=bpy.data.objects['Body']
for o in bpy.data.objects:
    if o.name.startswith('Base') or (o.type in('MESH','CURVE','CURVES') and o!=b): o.hide_render=True
print('boundary',sum(1 for e in (lambda bm:(bm.from_mesh(b.data),bm)[1])(bmesh.new()).edges if e.is_boundary)); doll.smooth(b,lambda p:(1-ss(.75,1.25,((p.x/.092)**2+((p.z-1.842)/.052)**2)**.5)) if p.y<-.02 else 0,120,.8)   # forehead pits
m=b.data.materials[0]; N=m.node_tree.nodes; K=m.node_tree.links.new; tex,sk,p,out=N['FaceTex'],N['SkinMix'],N['Principled BSDF'],[n for n in N if n.type=='OUTPUT_MATERIAL'][0]
img=lambda f:bpy.data.images.load(R+f'face/{f}.png',check_existing=False); b.is_holdout=False; b.hide_render=False
if 'base' in A:
    sc=camera(samples=64); tex.image=img('l_detail')
    for k,c in SK.items(): sk.inputs[6].default_value=(*srgb(c),1); shot(R+f'out/base_{k}.png')
if 'layers' in A:
    BOX=[470,110,750,370]; sc=camera(samples=48); _border=sys.modules['cloth']._border; _border(sc,BOX); r=sc.render; r.border_min_x+=1e-5; r.border_max_x+=1e-5; r.border_min_y+=1e-5; r.border_max_y+=1e-5; sc.render.use_persistent_data=True
    al=sk.inputs[0].links[0].from_socket; K(tex.outputs['Color'],p.inputs['Base Color'])   # surface = pure paint
    h=N.new('ShaderNodeHoldout'); x=N.new('ShaderNodeMixShader'); K(al,x.inputs[0]); K(h.outputs[0],x.inputs[1]); K(p.outputs[0],x.inputs[2]); K(x.outputs[0],out.inputs[0]); K(tex.outputs['Color'],p.inputs['Emission Color'])
    p.inputs['Subsurface Weight'].default_value=0; L=sorted(os.path.basename(f)[2:-4] for f in glob.glob(R+'face/l_f_*.png')); sel=[a[4:] for a in A if a.startswith('sel=')]
    for n in L:
        if sel and not any(s in n for s in sel): continue
        im=img('l_'+n); old=tex.image; tex.image=im; p.inputs['Emission Strength'].default_value=.30 if '_eye_' in n else .10; shot(R+f'out/{n}.png')
    json.dump({'box':BOX,'layers':L},open(R+'out/face.json','w'))
