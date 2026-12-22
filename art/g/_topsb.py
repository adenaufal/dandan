"""helpers for TOPS B (vest, corset, distro tee, tie, mesh)"""
import sys; sys.path.insert(0,'./bl'); sys.path.insert(0,'./g')
from cloth import *
ART=R+'g/art/'; FINAL='final' in sys.argv
HWZ=[.94,1.0,1.03,1.06,1.09,1.12,1.15,1.18,1.21,1.24,1.27,1.30,1.33,1.36]; HWX=[.167,.159,.146,.135,.110,.099,.093,.092,.098,.107,.114,.120,.121,.126]
_z=np.linspace(.90,1.42,261); _w=np.interp(_z,HWZ,HWX); _k=np.exp(-(np.arange(-30,31)/12.)**2/2); _w=np.convolve(np.pad(_w,30,'edge'),_k/_k.sum(),'valid')
hw=lambda z:float(np.interp(z,_z,_w))
def smooth(o,n=3,k=.5,border=True,where=None):
    """laplacian smoothing on world positions; the border is smoothed along itself only"""
    me=o.data; N=len(me.vertices); co=np.zeros(N*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    E=np.zeros(len(me.edges)*2,int); me.edges.foreach_get('vertices',E); E=E.reshape(-1,2); cnt=np.zeros(len(E),int); em={tuple(sorted(e)):i for i,e in enumerate(E.tolist())}
    for p in me.polygons:
        for a in p.edge_keys: cnt[em[tuple(sorted(a))]]+=1
    B=cnt==1; isb=np.zeros(N,bool); isb[E[B].ravel()]=True
    w=np.ones(N) if where is None else np.array([where(Vector(q)) for q in rest(o)])
    for _ in range(n):
        acc=np.zeros((N,3)); d=np.zeros(N)
        for S,sel in((E[~B],~isb),(E[B],isb)):
            if S is E: pass
            for a,b in((0,1),(1,0)):
                ok=sel[S[:,a]]; np.add.at(acc,S[ok,a],co[S[ok,b]]); np.add.at(d,S[ok,a],1)
        m=d>0; 
        if not border: m&=~isb
        co[m]+=(acc[m]/d[m,None]-co[m])*(k*w[m,None])
    me.vertices.foreach_set('co',co.ravel()); me.update()
def attr(o,name,fn):
    r=rest(o); a=o.data.attributes.new(name,'FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.array([fn(Vector(p)) for p in r],'f').ravel())
def smoothattr(o,name,n=12):
    me=o.data; N=len(me.vertices); a=np.zeros(N*3,'f'); me.attributes[name].data.foreach_get('vector',a); a=a.reshape(-1,3).astype(float); E=np.zeros(len(me.edges)*2,int); me.edges.foreach_get('vertices',E); E=E.reshape(-1,2); E=E[np.abs(a[E[:,0],0]-a[E[:,1],0])<.1]
    d=np.bincount(E.ravel(),minlength=N).clip(1); y0=a[:,1].copy()
    for _ in range(n):
        s=np.zeros((N,3)); np.add.at(s,E[:,0],a[E[:,1]]); np.add.at(s,E[:,1],a[E[:,0]]); a=a*.4+.6*s/d[:,None]
    a[:,1]=y0; me.attributes[name].data.foreach_set('vector',a.astype('f').ravel())
def attrv(m,name):
    N,K=nd(m); a=N.new('ShaderNodeAttribute'); a.attribute_name=name; return a.outputs['Vector']
def wrap(p): return (math.atan2(p.x,-(p.y+.005))*.105,p.z,0)
def path(o,fn,filt=None,step=.004,lift=0):
    """points, normals, tangents along an isoline, longest piece, ordered from the top"""
    c=isoline(o,fn,'tmp',.001,filt=filt,lift=lift); S=max(c.data.splines,key=lambda s:len(s.points)); L=[Vector(q.co[:3]) for q in S.points]; bpy.data.objects.remove(c)
    if L[0].z<L[-1].z: L=L[::-1]
    P=[Vector(q) for q in resample(L,step)]; t=surf(o); N=[t.find_nearest(q)[1] for q in P]
    n=len(P); T=[(P[min(i+1,n-1)]-P[max(i-1,0)]).normalized() for i in range(n)]; return P,N,T
def frame(p,x,y,z): return Matrix((( x.x,y.x,z.x,p.x),(x.y,y.y,z.y,p.y),(x.z,y.z,z.z,p.z),(0,0,0,1)))
def ortho(p,n,t):
    """matrix with local x across, y along t, z out along n"""
    n=n.normalized(); x=t.cross(n).normalized(); return frame(p,x,n.cross(x).normalized(),n)
def boxes(name,mats,size,m=None,bev=.0006):
    bm=bmesh.new()
    for M in mats: bmesh.ops.create_cube(bm,size=1,matrix=M@Matrix.Diagonal((*size,1)))
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2
    for p in me.polygons: p.use_smooth=False
    return o
def beads(name,P,r,m,flat=.8):
    bm=bmesh.new()
    for p in P: bmesh.ops.create_uvsphere(bm,u_segments=10,v_segments=6,radius=r,matrix=Matrix.Translation(p))
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    for p in me.polygons: p.use_smooth=True
    return o
def shade(m,p,edge='#6f8091',amt=.5,ao=.6,dist=.03):
    """studio falloff: colour sinks toward `edge` where the cloth turns away and in creases"""
    N,K=nd(m); L=p.inputs['Base Color'].links; c0=L[0].from_socket if L else None
    if c0 is None: rgb=N.new('ShaderNodeRGB'); rgb.name='RGBcol'; rgb.outputs[0].default_value=tuple(p.inputs['Base Color'].default_value); c0=rgb.outputs[0]
    lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; f=ramp(m,lw.outputs['Facing'],[(.12,0.0),(.85,amt)]); c1=mixc(m,f,c0,srgb(edge),'MULTIPLY')
    a=N.new('ShaderNodeAmbientOcclusion'); a.inputs['Distance'].default_value=dist; a.samples=6; g=ramp(m,a.outputs['AO'],[(.35,ao),(.95,0.0)]); K(mixc(m,g,c1,srgb(edge),'MULTIPLY'),p.inputs['Base Color'])
def recol(m,c): m.node_tree.nodes['RGBcol'].outputs[0].default_value=(*srgb(c),1)
def ring(M,R_,rad,m,name='ring',sx=1): return tubes([[M@Vector((R_*sx*math.cos(a*math.pi/18),R_*math.sin(a*math.pi/18),0)) for a in range(37)]],name,rad,m)
def curvepts(c): return [[Vector(q.co[:3]) for q in s.points] for s in c.data.splines]
def zipper(o,fn,filt,ch,tape,pull=0.0,wt=.011,w=.0052,pitch=.0052,lift=.0025):
    """chunky doll zip: tape strip, alternating teeth, slider with ring puller at arc length `pull` from the top"""
    P,N,T=path(o,fn,filt,pitch/2,lift=0); A=[ortho(p+n*lift,n,t) for p,n,t in zip(P,N,T)]
    V=[];F=[]
    for i,M in enumerate(A): V+=[M@Vector((x,0,z-.0008)) for x,z in((-wt,-.0012),(-wt*.5,0),(0,0),(wt*.5,0),(wt,-.0012))]
    for i in range(len(A)-1):
        for k in range(4): F.append((i*5+k,i*5+k+1,i*5+k+6,i*5+k+5))
    me=bpy.data.meshes.new('tape'); me.from_pydata(V,[],F); tp=bpy.data.objects.new('tape',me); bpy.context.scene.collection.objects.link(tp); me.materials.append(tape); me.attributes.new('rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array(V,'f').ravel())
    for p in me.polygons: p.use_smooth=True
    te=boxes('teeth',[M@Matrix.Translation(((w*.32 if i%2 else -w*.32),0,.0009)) for i,M in enumerate(A)],(w,pitch*.36,.0028),ch,.0006)
    i=min(len(A)-1,int(pull/(pitch/2))); M=A[i]; sl=[boxes('slider',[M@Matrix.Translation((0,0,.003))],(.0135,.017,.0052),ch,.0022),boxes('bridge',[M@Matrix.Translation((0,.001,.0062))],(.0045,.011,.004),ch,.0015)]
    down=Vector((0,0,-1)); n=N[i]; q=M@Vector((0,-.007,.0085)); R_=.0140; Z=(Vector((.12,0,0))+n).normalized(); y=(down-Z*down.dot(Z)).normalized(); X=y.cross(Z)
    sl+=[ring(frame(q+y*(R_*.95),X,y,Z),R_,.0025,ch)]
    return [tp,te]+sl
def nohand(on=True):
    """take her right hand and forearm (on the hip) out of the collision body while simulating"""
    b=bpy.data.objects['Body']
    if on: bodymask(lambda p:p.x<-.42)
    else: b.modifiers.remove(b.modifiers['hide'])
def underhand(o,r=.02,gap=.003):
    """fabric that would swallow the hand on the hip goes back behind the hand"""
    b=bpy.data.objects['Body']; dg=bpy.context.evaluated_depsgraph_get(); e=b.evaluated_get(dg); m=e.to_mesh(); R0=np.zeros(len(m.vertices)*3,'f'); m.attributes['rest'].data.foreach_get('vector',R0); R0=R0.reshape(-1,3); vs=[v.co.copy() for v in m.vertices]
    H=[tuple(p.vertices) for p in m.polygons if R0[list(p.vertices),0].max()<-.55]; T=[tuple(p.vertices) for p in m.polygons if np.abs(R0[list(p.vertices),0]).max()<.2]; e.to_mesh_clear()
    th=BVHTree.FromPolygons(vs,H); tt=BVHTree.FromPolygons(vs,T); n=0
    for v in o.data.vertices:
        l,nn,_,d=th.find_nearest(v.co,.06)
        if l is None: continue
        k=ss(r+.03,r*.4,d); a,b_,_,_=tt.find_nearest(v.co,.08)
        if a is None or k<=0: continue
        g=(v.co-a).length; tgt=a+b_*min(g,gap)
        v.co=v.co.lerp(tgt,k); n+=1
    o.data.update(); return n
def tone(c,k):
    c=c.lstrip('#'); return '#'+''.join('%02x'%int(max(0,min(255,int(c[i:i+2],16)*k))) for i in(0,2,4))
def raster(jobs):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b=p.chromium.launch()
        for f,s,w,h in jobs: pg=b.new_page(viewport=dict(width=w,height=h)); pg.set_content('<style>*{margin:0}svg{display:block}</style>'+s); pg.screenshot(path=f,omit_background=True); pg.close()
        b.close()
def P2(name,o,O,**k):
    """proof: whole doll plus a close-up"""
    if 'full' in sys.argv: look(O,R+f'bl/o/{name}.png',slot='top',samples=16)
    look(O,R+f'bl/o/{name}_c.png',slot='top',w=1000,h=1000,scale=k.get('scale',.72),cz=k.get('cz',1.27),cx=k.get('cx',.01),samples=26)
