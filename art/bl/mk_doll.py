import sys; sys.path.insert(0,'./bl')
import doll,bpy,json,numpy as np
arm,body=doll.make(); sc,cam=doll.stage()
rig=bpy.data.objects['Rig']; am=rig.matrix_world
dg=bpy.context.evaluated_depsgraph_get(); e=body.evaluated_get(dg); m=e.to_mesh(); mw=e.matrix_world; V=np.array([mw@v.co for v in m.vertices]); r=np.zeros(len(V)*3,'f'); m.attributes['rest'].data.foreach_get('vector',r); r=r.reshape(-1,3)
print('EYE',tuple(doll.EYE)); json.dump({'ez':doll.EYE.z,'ex':doll.EYE.x,'ey':doll.EYE.y},open(doll.R+'bl/doll.json','w'))
for n,q in (('foot_l',(r[:,2]<-.0)&(r[:,0]>0)),('foot_r',(r[:,2]<-.0)&(r[:,0]<0))): print(n,V[q].min(0),V[q].max(0),'rest',r[q].min(0),r[q].max(0))
for z in (1.5,1.44,1.32,1.12,1.0,.93,.86,.49,.1): q=abs(r[:,2]-z)<.012; q&=abs(r[:,0])<.17; print('rest z',z,'x',r[q,0].min().round(3),r[q,0].max().round(3),'y',r[q,1].min().round(3),r[q,1].max().round(3))
bpy.ops.wm.save_as_mainfile(filepath=doll.R+'bl/doll.blend',compress=True)
