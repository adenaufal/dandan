"""Trouser helpers (denim washes, seams, patch pockets, ribbons, fray). Used by b_*.py. Needs cloth.py."""
import sys; sys.path.insert(0,'./bl')
from cloth import *
from shoes import snaplast
ART=R+'g/art/'
PX0,PZ0,PX1,PZ1=-.32,-.30,.32,1.05     # domain of the painted front masks (pattern space)
def ay(z): return float(np.interp(z,[-.02,.03,.2,.3,.5,.7,.86,.95],[.075,.080,.086,.084,.047,.032,.030,.036]))
def ax(z): return float(np.interp(z,[-.02,.03,.2,.3,.5,.7,.86],[.108,.108,.111,.110,.102,.100,.090]))
def setpat(o,edit=None,name='pat'):
    """store the flat pattern position (rest position after edit). fine texture follows this, so stretched parts keep their grain"""
    r=rest(o); q=np.array([edit(Vector(p)) if edit else p for p in r],'f'); a=o.data.attributes.get(name) or o.data.attributes.new(name,'FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',q.ravel())
def att(m,name='pat'):
    N,K=nd(m); a=N.new('ShaderNodeAttribute'); a.attribute_name=name; return a.outputs['Vector']
def frontimg(m,img,name='pat',color=False):
    """image projected from the front in pattern space. returns the colour socket"""
    N,K=nd(m); s=N.new('ShaderNodeSeparateXYZ'); K(att(m,name),s.inputs[0]); cv=N.new('ShaderNodeCombineXYZ')
    for i,(o,a,b) in enumerate(((0,PX0,PX1),(2,PZ0,PZ1))):
        q=N.new('ShaderNodeMapRange'); q.clamp=False; q.inputs[1].default_value=a; q.inputs[2].default_value=b; K(s.outputs[o],q.inputs[0]); K(q.outputs[0],cv.inputs[i])
    t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(ART+img,check_existing=True); t.extension='EXTEND'
    if not color: t.image.colorspace_settings.name='Non-Color'
    K(cv.outputs[0],t.inputs[0]); return t.outputs['Color']
def math_(m,op,a,b=None):
    N,K=nd(m); n=N.new('ShaderNodeMath'); n.operation=op
    for i,v in enumerate((a,b)):
        if v is None: continue
        if isinstance(v,(int,float)): n.inputs[i].default_value=v
        else: K(v,n.inputs[i])
    return n.outputs[0]
def jean(stops,wash,name,bumpk=.5,slub=.10,gain=1.0):
    """stops: colours dark -> pale for wash 0..1. wash: painted grey mask. slub yarn streaks + twill, sized to survive at game scale"""
    m,p=base(name,.86,Sheen_Weight=.12,Specular_IOR_Level=.25); N,K=nd(m); v=att(m)
    w=frontimg(m,wash) if wash else None
    st=noise(m,1,3,scaled(m,v,(420,420,38)),.6); fl=noise(m,1,2,scaled(m,v,(60,60,420)),.5); tw=waves(m,scaled(m,v,(1,0,.62)),78,'DIAGONAL')
    x=math_(m,'MULTIPLY',w,gain) if w else None
    grain=math_(m,'ADD',math_(m,'MULTIPLY',math_(m,'SUBTRACT',st,.5),slub*3.2),math_(m,'ADD',math_(m,'MULTIPLY',math_(m,'SUBTRACT',fl,.5),slub*1.0),math_(m,'MULTIPLY',math_(m,'SUBTRACT',tw,.5),slub*.30)))
    x=math_(m,'ADD',x if x is not None else .33,grain)
    fo=N.new('ShaderNodeAttribute'); fo.attribute_name='fold'; x=math_(m,'ADD',x,math_(m,'MULTIPLY',fo.outputs['Fac'],.20))     # worn ridges, dark valleys
    K(ramp(m,x,[(i/(len(stops)-1)*.98+.01,srgb(c)) for i,c in enumerate(stops)]),p.inputs['Base Color'])
    h=math_(m,'ADD',math_(m,'MULTIPLY',tw,.35),math_(m,'MULTIPLY',st,.65)); bump(m,p,h,bumpk,.0014); return m
class Surf:
    """exact lookup garment(rest x,z) -> (world position, normal), on the front, back or around a leg"""
    def __init__(s,o):
        s.r=rest(o); s.co=[v.co.copy() for v in o.data.vertices]; s.n=[v.normal.copy() for v in o.data.vertices]; s.f=[tuple(p.vertices) for p in o.data.polygons]; s.t=BVHTree.FromPolygons([Vector(p) for p in s.r],s.f)
    def hit(s,org,d):
        l,n,i,_=s.t.ray_cast(Vector(org),Vector(d).normalized())
        if l is None: l,n,i,_=s.t.find_nearest(Vector(org)+Vector(d)*1.0)
        return s._at(l,i)
    def _at(s,l,i):
        f=s.f[i]; from mathutils.interpolate import poly_3d_calc
        w=poly_3d_calc([Vector(s.r[k]) for k in f],l); return sum((s.co[k]*a for k,a in zip(f,w)),Vector()),sum((s.n[k]*a for k,a in zip(f,w)),Vector()).normalized()
    def pt(s,x,z,back=False): 
        l,n,i,_=s.t.ray_cast(Vector((x,3 if back else -3,z)),Vector((0,-1 if back else 1,0)))
        if l is None: l,n,i,_=s.t.find_nearest(Vector((x,.1 if back else -.05,z)))
        return s._at(l,i)
    def leg(s,side,th,z):
        """th in degrees: 0 = front, 90 = outer side, -90 = inner"""
        a=math.radians(th); return s.hit((side*ax(z),ay(z),z),(side*math.sin(a),-math.cos(a),0))
def smoothp(P,k=3):
    P=[Vector(p) for p in P]
    for _ in range(k): P=[P[0]]+[(P[i-1]+P[i]*2+P[i+1])/4 for i in range(1,len(P)-1)]+[P[-1]]
    return P
def ribbon(name,pts,w,t=.0022,m=None,lift=.003,sm=3,taper=None,sub=1):
    """flat woven strap along [(pos,normal)]: rounded box section w x t"""
    P=smoothp([p+n*lift for p,n in pts],sm); NN=smoothp([n for _,n in pts],sm); V=[];F=[]; k=8; n=len(P)
    sec=[(-.5,-.3),(-.47,.5),(-.3,.5),(.3,.5),(.47,.5),(.5,-.3),(.3,-.5),(-.3,-.5)]
    for i in range(n):
        T=(P[min(i+1,n-1)]-P[max(i-1,0)]).normalized(); S=T.cross(NN[i]).normalized(); U=S.cross(T).normalized(); ww=w*(taper(i/(n-1)) if taper else 1)
        V+=[P[i]+S*(a*ww)+U*(b*t+t*.5) for a,b in sec]
    F=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n-1) for j in range(k)]+[tuple(range(k))[::-1],tuple((n-1)*k+j for j in range(k))]
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); me.update(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    for a in ('rest','pat'):
        q=me.attributes.new(a,'FLOAT_VECTOR','POINT'); q.data.foreach_set('vector',np.array([v[:] for v in V],'f').ravel())
    for p in me.polygons: p.use_smooth=True
    if m: me.materials.append(m)
    b=o.modifiers.new('su','SUBSURF'); b.levels=0; b.render_levels=sub; return o
def patch(o,fs,name,m,lift=.0015,thick=.003,bulge=0,bw=.02,sub=1,shape=None):
    """second layer cut from the finished garment where every f(rest)<0: waistbands, pockets, flaps, cuffs, yokes"""
    q=o.copy(); q.data=o.data.copy(); q.name=name; q.modifiers.clear(); bpy.context.scene.collection.objects.link(q); q.data.materials.clear(); q.data.materials.append(m)
    bm=bmesh.new(); bm.from_mesh(q.data); ly=bm.verts.layers.float_vector['rest']; bm.normal_update()
    for g in fs: snaplast(bm,g,ly)
    bm.normal_update()
    for v in bm.verts:
        p=Vector(v[ly]); d=-max(g(p) for g in fs); v.co+=v.normal*(lift+bulge*ss(0,bw,d)*(shape(p) if shape else 1))
    bm.to_mesh(q.data); bm.free()
    for p in q.data.polygons: p.use_smooth=True; p.material_index=0
    finish(q,thick,sub); return q
def displace(o,fn):
    """sculpted wrinkles: fn(rest p)->metres along the normal"""
    r=rest(o); N=[v.normal.copy() for v in o.data.vertices]
    for v,p,n in zip(o.data.vertices,r,N): v.co+=n*fn(Vector(p))
    o.data.update()
def relax(o,fn,k=2):
    """laplacian smoothing with weight fn(rest)"""
    bm=bmesh.new(); bm.from_mesh(o.data); ly=bm.verts.layers.float_vector['rest']; W={v:fn(Vector(v[ly])) for v in bm.verts if not v.is_boundary}
    for _ in range(k):
        C={v:sum((e.other_vert(v).co for e in v.link_edges),Vector())/len(v.link_edges) for v,w in W.items() if w>0}
        for v,c in C.items(): v.co=v.co.lerp(c,W[v]*.6)
    bm.to_mesh(o.data); bm.free(); o.data.update()
def hemloops(o,test):
    """ordered boundary vertices with test(rest)"""
    bm=bmesh.new(); bm.from_mesh(o.data); ly=bm.verts.layers.float_vector['rest']; bm.verts.ensure_lookup_table(); bm.normal_update(); out=[]; used=set()
    for v in bm.verts:
        if v in used or not v.is_boundary or not test(Vector(v[ly])): continue
        L=[v]; used.add(v)
        while True:
            nx=[e.other_vert(L[-1]) for e in L[-1].link_edges if e.is_boundary]; nx=[w for w in nx if w not in used and test(Vector(w[ly]))]
            if not nx: break
            L.append(nx[0]); used.add(nx[0])
        if len(L)>6: out.append([(w.co.copy(),w.normal.copy()) for w in L])
    bm.free(); return out
def fray(o,test,m,n=420,ln=(.004,.016),rad=.0006,seed=3,out=.4):
    """loose threads hanging from a raw hem"""
    rnd=random.Random(seed); lines=[]
    for L in hemloops(o,test):
        for _ in range(n):
            i=rnd.randrange(len(L)); a,na=L[i]; b,_n=L[(i+1)%len(L)]
            if (a-b).length>.03: continue
            p=a.lerp(b,rnd.random())+na*rnd.uniform(0,.003); l=rnd.uniform(*ln)*(1 if rnd.random()<.85 else 1.7); d=Vector((rnd.gauss(0,.45),rnd.gauss(0,.35),-1))+na*out*rnd.random(); d.normalize(); c=Vector((rnd.gauss(0,.35),rnd.gauss(0,.3),.1))
            lines.append([p+Vector((0,0,.002)),p+d*l*.35,p+(d+c*.35).normalized()*l*.7,p+(d+c*.8).normalized()*l])
    cu=bpy.data.curves.new('fray','CURVE'); cu.dimensions='3D'; cu.bevel_depth=rad; cu.bevel_resolution=1
    for c in lines:
        sp=cu.splines.new('POLY'); sp.points.add(len(c)-1)
        for q,p in zip(sp.points,c): q.co=(*p,1)
    q=bpy.data.objects.new('fray',cu); bpy.context.scene.collection.objects.link(q); cu.materials.append(m); return q
def shoeblock():
    """convex blocks around the shipped sneaker so hems break over a shoe. returns (colliders, shoe objects to delete or keep for a proof)"""
    S=wear('s_sneak'); C=[]
    for sgn in(1,-1):
        bm=bmesh.new()
        for o in S:
            if o.type!='MESH': continue
            for v in o.data.vertices:
                c=o.matrix_world@v.co
                if (c.x>.05)==(sgn>0): bm.verts.new(c)
        bm.verts.ensure_lookup_table(); g=bmesh.ops.convex_hull(bm,input=bm.verts); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        me=bpy.data.meshes.new('block'); bm.to_mesh(me); bm.free(); q=bpy.data.objects.new('block',me); bpy.context.scene.collection.objects.link(q); q.hide_render=True; C.append(q)
    return C,S
def drop(objs):
    for o in objs: bpy.data.objects.remove(o,do_unlink=True)
def stitch(o,fn,m,filt=None,lift=.0045,rad=.0010,dash=(.0062,.0030),name='st'): return isoline(o,fn,name,rad,m,dash=dash,lift=lift,filt=filt)
def colour(slots):
    """slots: [(object, slot, material)] -> function for final() variants"""
    def f():
        for o,i,m in slots: o.data.materials[i]=m
    return f
def shots(O,name,FINAL,V,extra=(),slot='bottom',views=()):
    """proof of every variant, or production"""
    arms()
    if FEET[0]: bodymask(lambda p:p.z<.05)     # the bare foot must not punch a hole in the hem
    if FINAL: drop(extra); final(O,name,V); return
    save(O,name); only=[a[2:] for a in sys.argv if a.startswith('v=')]; k0=list(V)[0]
    for k,f in V.items():
        if only and k not in only: continue
        if f: f()
        look(O,R+f'bl/o/{name}_{k}.png',slot=slot)
        if k==(only[0] if only else k0):
            for i,(sc,cx,cz) in enumerate(views): look(O,R+f'bl/o/{name}_z{i}.png',w=900,h=1100,slot=slot,scale=sc,cx=cx,cz=cz,samples=32)

def legc(p):
    """leg coordinates of a rest point: side, angle in degrees (0 front, 90 outer, -90 inner), radius"""
    s=1 if p.x>0 else -1; dx=s*p.x-ax(p.z); dy=p.y-ay(p.z); return s,math.degrees(math.atan2(dx,-dy)),math.hypot(dx,dy)
def adiff(a,b): return (a-b+180)%360-180
def wrinkles(L):
    """L=[(side,z0,th0,half width deg,tilt m,width m,amp m)] -> fn for displace(). each one is a soft ridge with a valley under it"""
    def f(p):
        s,th,_=legc(p); v=0
        for sd,z0,t0,tw,tilt,w,a in L:
            if sd!=s or abs(p.z-z0)>.12: continue
            d=adiff(th,t0)
            if abs(d)>tw: continue
            q=(p.z-(z0+tilt*d/60+.004*math.sin(math.radians(d)*3+z0*90)))/w; win=math.cos(d/tw*math.pi/2)**.8
            v+=a*win*(math.exp(-q*q)-.45*math.exp(-(q+1.5)**2))
        return v
    return f
def lathe(name,p,n,prof,m,seg=28):
    """button, rivet, eyelet, cord end. prof=[(radius,height)] along the normal"""
    q=n.to_track_quat('Z','Y').to_matrix(); V=[p+q@Vector((r*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg),h)) for r,h in prof for i in range(seg)]
    F=[(j*seg+i,j*seg+(i+1)%seg,(j+1)*seg+(i+1)%seg,(j+1)*seg+i) for j in range(len(prof)-1) for i in range(seg)]+[tuple((len(prof)-1)*seg+i for i in range(seg))]
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); me.update(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    for f in me.polygons: f.use_smooth=True
    return o
def button(p,n,m,r=.0105,l=.005,m2=None):
    a=lathe('btn',p+n*l,n,[(r,0),(r,.0018),(r*.92,.0034),(r*.74,.0036),(r*.68,.0026),(r*.30,.0026),(r*.22,.0036),(.0001,.0038)],m); return [a]
def rivetat(p,n,m,r=.0042,l=.0035): return lathe('riv',p+n*l,n,[(r,0),(r,.001),(r*.7,.0022),(r*.3,.0030),(.0001,.0032)],m,16)
def overlay(S,xz,lift=.006,n=10,k=2,back=False):
    """smooth path on the garment front through rest (x,z) or (x,z,extra lift) points -> [(pos,normal)]"""
    Q=[np.array([*(q if len(q)>2 else (*q,0))],float) for q in xz]; out=[]
    for i in range(len(Q)-1):
        a,b,c,d=Q[max(i-1,0)],Q[i],Q[i+1],Q[min(i+2,len(Q)-1)]
        for j in range(n if i<len(Q)-2 else n+1):
            t=j/n; v=.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3); p,nn=S.pt(v[0],v[1],back); out.append((p+nn*(lift+v[2]),nn))
    P=smoothp([p for p,_ in out],k); N=smoothp([q for _,q in out],k); return list(zip(P,[q.normalized() for q in N]))
def waistloop(S,z,lift=.006,n=160,z2=None):
    """closed path round the hips at rest height z(p.x). returns [(pos,normal)]"""
    L=[]
    for i in range(n):
        a=2*math.pi*i/n; d=Vector((math.sin(a),-math.cos(a),0)); o=Vector((0,.035,0)); zz=z(Vector((d.x*.16,d.y,0))) if callable(z) else z; o.z=zz; p,nn=S.hit(o,d); L.append((p+nn*lift,nn))
    for _ in range(2): L=[((L[i-1][0]+L[i][0]*2+L[(i+1)%n][0])/4,(L[i-1][1]+L[i][1]*2+L[(i+1)%n][1]).normalized()) for i in range(n)]
    return L
def dots(name,pts,r,ms,seed=1):
    """faceted rhinestones, tilted a little at random so they sparkle one by one. ms: materials picked at random"""
    rnd=random.Random(seed); G=[[] for _ in ms]
    for l,n in pts: G[rnd.choices(range(len(ms)),[6,2,1][:len(ms)])[0]].append((l,(n+Vector((rnd.gauss(0,.16),0,rnd.gauss(0,.16)))).normalized()))
    return [stones(name,g,r,m) for g,m in zip(G,ms) if g]
def crinkle(c,name,rough=.36,k=.55,metal=0):
    """washed parachute nylon: ridged creases in two sizes over a ripstop grid"""
    m,p=base(name,rough,Sheen_Weight=.18,Sheen_Roughness=.3,Coat_Weight=.08,Coat_Roughness=.35,Metallic=metal); col=srgb(c); N,K=nd(m); v=att(m)
    def rid(sc,d): return math_(m,'ABSOLUTE',math_(m,'SUBTRACT',noise(m,sc,d,scaled(m,v,(1.25,1,1)),.5),.5))
    a=rid(17,3); b=rid(46,3); h=math_(m,'ADD',math_(m,'MULTIPLY',a,1.0),math_(m,'MULTIPLY',b,.45)); K(mixc(m,ramp(m,a,[(0.0,.0),(.10,1.0)]),tuple(min(1,x*1.10+.015) for x in col),col),p.inputs['Base Color']); bump(m,p,h,k,.011); return m
def jersey(c,name,shade=None):
    m,p=base(name,.70,Sheen_Weight=.45 if sum(srgb(c))>.5 else .16,Sheen_Roughness=.35,Specular_IOR_Level=.35); col=srgb(c); N,K=nd(m); p.inputs['Base Color'].default_value=(*col,1); bump(m,p,waves(m,att(m),95,'X'),.10,.0006); return m
def twill(c,name,rough=.84):
    m,p=base(name,rough,Sheen_Weight=.2); col=srgb(c); N,K=nd(m); v=att(m); tw=waves(m,scaled(m,v,(1,0,.8)),105,'DIAGONAL'); K(mixc(m,ramp(m,tw,[(.2,.0),(.8,1.0)]),tuple(x*.965 for x in col),col),p.inputs['Base Color']); bump(m,p,tw,.12,.0008); return m

def glow(m,k):
    p=m.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value=(1,1,1,1); p.inputs['Emission Strength'].default_value=k; return m
def nap(m):
    """velour turns pale at the rim and deep where it faces you; brushed patches in pattern space"""
    p=m.node_tree.nodes['Principled BSDF']; N,K=nd(m); L=p.inputs['Base Color'].links[0].from_socket; lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.45
    d=mixc(m,ramp(m,lw.outputs['Facing'],[(.10,.0),(.80,1.0)]),(.87,.81,.85),(1,1,1)); c=mixc(m,1.0,L,d,'MULTIPLY'); br=ramp(m,noise(m,1,3,scaled(m,att(m),(26,26,9))),[(.40,0.0),(.62,.22)]); K(mixc(m,br,c,L),p.inputs['Base Color']); return m

FEET=[False]
def noarms(feet=False):
    """leave the arms and hands out of the cloth collision, so trousers do not bunch around her hanging hand"""
    FEET[0]=feet; bodymask(lambda p:(abs(p.x)>.215 and p.z>1.15) or (feet and p.z<.05))   # feet=True: the hem hangs free, not on her bare foot
def arms():
    b=bpy.data.objects['Body']; m=b.modifiers.get('hide')
    if m: b.modifiers.remove(m)

def sidey(z): return ay(z)-float(np.interp(z,[-.02,.10,.25,.45,.6],[.006,.012,.018,.026,.030]))
def crv(Q,n=6):
    """catmull-rom through tuples"""
    Q=[np.array(q,float) for q in Q]; O=[]
    for i in range(len(Q)-1):
        a,b,c,d=Q[max(i-1,0)],Q[i],Q[i+1],Q[min(i+2,len(Q)-1)]
        for j in range(n if i<len(Q)-2 else n+1): t=j/n; O.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return O

def openback(o,z=.12):
    """drop the inside of the back hem. the game stacks trousers over shoes, so that inside would cover the toe under a raised front hem"""
    bm=bmesh.new(); bm.from_mesh(o.data); ly=bm.verts.layers.float_vector['rest']; bm.normal_update(); K=[]
    for f in bm.faces:
        c=sum((Vector(v[ly]) for v in f.verts),Vector())/len(f.verts)
        if c.z<z and (f.normal.y>0 or c.y>ay(c.z)+.022): K.append(f)
    bmesh.ops.delete(bm,geom=K,context='FACES'); seen=set(); isl=[]
    for v in bm.verts:      # drop scraps that lost their connection
        if v in seen: continue
        st=[v]; seen.add(v); c=[]
        while st:
            u=st.pop(); c.append(u)
            for e in u.link_edges:
                w=e.other_vert(u)
                if w not in seen: seen.add(w); st.append(w)
        isl.append(c)
    isl.sort(key=len,reverse=True); bmesh.ops.delete(bm,geom=[v for c in isl[1:] for v in c],context='VERTS'); bm.to_mesh(o.data); bm.free(); o.data.update()
fronthem=lambda p:p.y<ay(p.z)+.010

def foldattr(o,fn,k):
    """store the wrinkle height (scaled by k, about -1..1) so the wash wears on ridges and stays dark in valleys"""
    a=o.data.attributes.new('fold','FLOAT','POINT'); a.data.foreach_set('value',np.array([max(-1,min(1,fn(Vector(p))*k)) for p in rest(o)],'f'))
