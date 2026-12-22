import sys; sys.path.insert(0,'./bl')
from cloth import *
load()
hz=lambda p:1.335+(.028*ss(.02,.085,abs(p.x)) if p.y<.03 else -.05)
top=lambda p:p.z-hz(p)
cami=cut('BaseCami',[top,lambda p:-(p.z-1.02),lambda p:abs(p.x)-(.150 if p.y<.03 else .150)],off=.0035,level=2)
unclip(cami,.0025); c=knit('#f4f3f0','basek',rib=260); cami.data.materials.append(c)
sh=cut('BaseShorts',[lambda p:p.z-.985,lambda p:-(p.z-(.765+.02*ss(.06,.16,abs(p.x))))],off=.0035,level=2); unclip(sh,.0025); sh.data.materials.append(c)
tr=satin('#f4f3f0','baset')
E=[isoline(cami,lambda p:top(p)+.002,'BaseTopE1',.0022,tr,lift=0),isoline(cami,lambda p:p.z-1.022,'BaseTopE2',.0018,tr,lift=0),isoline(sh,lambda p:p.z-.983,'BaseBotE1',.0028,tr,lift=0),isoline(sh,lambda p:p.z-(.767+.02*ss(.06,.16,abs(p.x))),'BaseBotE2',.0018,tr,lift=0)]
# straps follow the skin over the shoulder
b=cut('strapsrc',[lambda p:-(p.z-1.27),lambda p:p.z-1.52,lambda p:abs(p.x)-.16],off=.003,level=2)
E.append(isoline(b,lambda p:abs(p.x)-.088,'BaseTopStrap',.0032,tr,lift=0,filt=lambda p:p.z>(1.345 if p.y<.03 else 1.275)))
bpy.data.objects.remove(b)
finish(cami,.0014,1); finish(sh,.0014,1); O=[cami,sh]+E; look(O,R+'bl/o/basel.png'); bpy.ops.wm.save_as_mainfile(filepath=R+'bl/doll.blend')
