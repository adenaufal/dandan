"""Accessory helpers (bags, face, head, neck, belt, held). Everything here is world space unless noted; 'rest' = local model coordinates, so procedural materials stick to the object."""
import sys; sys.path[:0]=['./bl','./g']
from shoes import *
A=R+'g/art/'; FINAL='final' in sys.argv; pi=math.pi
def link(o): bpy.context.scene.collection.objects.link(o); return o
def setrest(o,P=None):
    a=o.data.attributes.get('rest') or o.data.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.array(P if P is not None else [v.co for v in o.data.vertices],'f').ravel()); return o
def sharp(o,deg=38):
    for p in o.data.polygons: p.use_smooth=True
    o.data.set_sharp_from_angle(angle=math.radians(deg)); return o
def mesh(name,V,F,mats=(),uv=None,mi=None,deg=None,restp=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V],[],F); o=link(bpy.data.objects.new(name,me)); setrest(o,restp)
    if uv is not None:
        u=me.uv_layers.new(name='cloth'); U=np.array(uv,'f'); 
        for l in me.loops: u.data[l.index].uv=U[l.vertex_index]
    for m in (mats if isinstance(mats,(list,tuple)) else [mats]): me.materials.append(m)
    if mi is not None:
        for p,i in zip(me.polygons,mi): p.material_index=i
    for p in me.polygons: p.use_smooth=True
    if deg: sharp(o,deg)
    return o
def frombm(name,bm,mats,deg=None):
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=link(bpy.data.objects.new(name,me)); setrest(o)
    for m in (mats if isinstance(mats,(list,tuple)) else [mats]): me.materials.append(m)
    for p in me.polygons: p.use_smooth=True
    if deg: sharp(o,deg)
    return o
def tomesh(o):
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg); me.transform(o.matrix_world); n=link(bpy.data.objects.new(o.name,me)); bpy.data.objects.remove(o); setrest(n)
    for p in me.polygons: p.use_smooth=True
    return n
def xf(objs,M):
    for o in (objs if isinstance(objs,(list,tuple)) else [objs]):
        if o.type=='MESH': o.data.transform(M)
        elif o.type=='CURVES':
            a=np.zeros(len(o.data.points)*3,'f'); o.data.points.foreach_get('position',a); a=a.reshape(-1,3); T=np.array(M); a=a@T[:3,:3].T+T[:3,3]; o.data.points.foreach_set('position',a.astype('f').ravel())
        else: o.matrix_world=M@o.matrix_world
    return objs
def pose(loc,rot=(0,0,0),s=1):
    return Matrix.Translation(Vector(loc))@Matrix.Rotation(math.radians(rot[2]),4,'Z')@Matrix.Rotation(math.radians(rot[1]),4,'Y')@Matrix.Rotation(math.radians(rot[0]),4,'X')@Matrix.Scale(s,4)
def frame(p,n,spin=0,s=1,up=Vector((0,0,1))):
    """matrix that puts a model whose front is -Y and top is +Z at p, facing along n"""
    n=Vector(n).normalized(); y=-n; x=y.cross(up); x=x.normalized() if x.length>1e-4 else Vector((1,0,0)); z=x.cross(y); M=Matrix((x,y,z)).transposed().to_4x4(); M.translation=Vector(p); return M@Matrix.Rotation(math.radians(spin),4,'Y')@Matrix.Scale(s,4)
# ---- 2D outlines in the X-Z plane ----
def heart(w,n=60):
    t=np.linspace(0,2*pi,n,endpoint=False); x=16*np.sin(t)**3; y=13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t); return np.c_[x,y+1.5]*w/32
def star(w,k=5,inner=.52,n=70,r0=.0):
    t=np.linspace(0,2*pi,n,endpoint=False); a=(t*k/(2*pi))%1; a=np.abs(a-.0-np.round(a)); rr=1/(1+a*2*(1/inner-1)); P=np.c_[np.sin(t)*rr,np.cos(t)*rr]*w/2
    for _ in range(2): P=(np.roll(P,1,0)+3*P+np.roll(P,-1,0))/5
    return P
def flower(w,k=5,d=.22,n=80):
    t=np.linspace(0,2*pi,n,endpoint=False); r=1-d+d*np.abs(np.cos(k*t/2))**.7*1.3-.05; return np.c_[np.sin(t)*r,np.cos(t)*r]*w/2
def rrect(w,h,r,n=8):
    P=[]
    for cx,cz,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(n+1): a=math.radians(a0+90*i/n); P.append((cx+r*math.cos(a),cz+r*math.sin(a)))
    return np.array(P)
def ell(w,h,n=48): t=np.linspace(0,2*pi,n,endpoint=False); return np.c_[np.cos(t)*w/2,np.sin(t)*h/2]
def catmull(P,n=10,closed=True):
    P=np.array(P,float); N=len(P); out=[]
    for i in range(N if closed else N-1):
        a,b,c,d=(P[(i-1)%N],P[i],P[(i+1)%N],P[(i+2)%N]) if closed else (P[max(i-1,0)],P[i],P[i+1],P[min(i+2,N-1)])
        for k in range(n): t=k/n; out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    if not closed: out.append(P[-1])
    return np.array(out)
# butterfly: right side wings (upper, lower) as control points, unit width 1
WU=[(.03,.02),(.09,.20),(.24,.37),(.43,.40),(.50,.29),(.44,.13),(.28,.02),(.12,-.01)]
WL=[(.03,-.02),(.14,-.03),(.30,-.05),(.37,-.16),(.31,-.29),(.24,-.37),(.17,-.30),(.09,-.17)]
def wing(P,w,s=1): Q=catmull(P,8)*w; Q[:,0]*=s; return Q if s>0 else Q[::-1]
def shape(name,polys,depth,bev,m,res=2,deg=32):
    """extruded plate with holes and rounded edges, front = -Y, centred"""
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=max(0,depth/2-bev); cu.bevel_depth=bev; cu.bevel_resolution=res; cu.offset=-bev
    for P in polys:
        sp=cu.splines.new('POLY'); sp.points.add(len(P)-1); sp.use_cyclic_u=True
        for q,(x,y) in zip(sp.points,P): q.co=(x,y,0,1)
    if m: cu.materials.append(m)
    o=tomesh(link(bpy.data.objects.new(name,cu))); o.data.transform(Matrix.Rotation(pi/2,4,'X')); setrest(o); return sharp(o,deg)
def puff(name,P,h,m,c=(0,0),rings=9,p=2.3,back=.35,uvbox=None):
    """inflated plate (star-shaped outline P round c): glossy hearts, stars, wings"""
    P=np.array(P,float); c=np.array(c,float); n=len(P); V=[];F=[];mi=[]
    for sgn in(-1,1):
        o0=len(V); V.append((c[0],sgn*(h if sgn<0 else h*back),c[1]))
        for j in range(1,rings+1):
            rho=math.sin(pi/2*j/rings); y=(1-rho**p)**(1/p) if rho<1 else 0
            for q in P: X=c+(q-c)*rho; V.append((X[0],sgn*(h if sgn<0 else h*back)*y,X[1]))
        for i in range(n):
            k=(i+1)%n; F.append((o0,o0+1+i,o0+1+k) if sgn<0 else (o0,o0+1+k,o0+1+i))
            for j in range(rings-1):
                a,b=o0+1+j*n+i,o0+1+j*n+k; d,e=a+n,b+n; F.append((a,d,e,b) if sgn<0 else (a,b,e,d))
    uv=None
    if uvbox: x0,z0,x1,z1=uvbox; uv=[((v[0]-x0)/(x1-x0),(v[2]-z0)/(z1-z0)) for v in V]
    o=mesh(name,V,F,m,uv=uv); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def butterfly(name,w,mw,mb,h=.10,fold=24,holes=False,gm=None):
    """inflated butterfly: 4 wings folded forward by `fold` degrees, body and antennae. returns list of objects"""
    O=[]
    for s in(1,-1):
        for P,cc in((WU,(.27,.20)),(WL,(.23,-.16))):
            o=puff(name+'w',wing(P,w,s),w*h,mw,(cc[0]*w*s,cc[1]*w),rings=7); xf(o,Matrix.Rotation(math.radians(fold)*-s,4,'Z')); O.append(o)
            if gm:
                for k,(gx,gz,gr) in enumerate(((.29,.21,.066),(.41,.30,.046)) if P is WU else ((.25,-.17,.056),)):
                    q=Matrix.Rotation(math.radians(fold)*-s,4,'Z')@Vector((gx*w*s,-w*h*.80,gz*w)); O.append(gems('g',[(q,Vector((s*math.sin(math.radians(fold))*-1,-1,0)))],w*gr,gm))
    b=puff(name+'b',ell(.075*w,.50*w,20),w*.075,mb,(0,0),rings=6,back=1); xf(b,Matrix.Translation((0,-w*.03,.01*w))); O.append(b)
    O.append(tubes([[(s*w*.015,-w*.05,w*.22),(s*w*.05,-w*.07,w*.33),(s*w*.12,-w*.08,w*.42)] for s in(1,-1)],name+'a',w*.016,mb,smooth=1)); return O
def gems(name,pts,r,m,h=.62,seg=10):
    """faceted flat-back stones, flat shaded: table + crown"""
    bm=bmesh.new()
    for k,q in enumerate(pts):
        l,n=q[0],q[1]; rr=q[2] if len(q)>2 else r; Q=Matrix.Translation(Vector(l))@Vector(n).to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Rotation(k*1.7,4,'Z')
        L=[[bm.verts.new(Q@Vector((rr*a*math.cos(2*pi*(i+o)/seg),rr*a*math.sin(2*pi*(i+o)/seg),rr*z))) for i in range(seg)] for a,z,o in((1,0,0),(1,.12,0),(.82,h*.7,.5),(.5,h,0))]
        for U,W in zip(L,L[1:]):
            for i in range(seg):
                j=(i+1)%seg
                if W is L[1]: bm.faces.new((U[i],U[j],W[j],W[i]))
                elif W is L[2]: bm.faces.new((U[i],U[j],W[i])); bm.faces.new((U[j],W[j],W[i]))
                else: bm.faces.new((U[i],U[j],W[j])); bm.faces.new((U[i],W[j],W[i]))
        bm.faces.new(L[-1])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); o=frombm(name,bm,m)
    for p in o.data.polygons: p.use_smooth=False
    return o
def balls(name,pts,mats,u=18,v=11):
    """[(pos,r,material index)]"""
    bm=bmesh.new()
    for p,r,i in pts:
        n0=len(bm.faces); bmesh.ops.create_uvsphere(bm,u_segments=u,v_segments=v,radius=r,matrix=Matrix.Translation(Vector(p))@Matrix.Rotation(1.1,4,'X')); bm.faces.ensure_lookup_table()
        for f in bm.faces[n0:]: f.material_index=i
    return frombm(name,bm,mats)
def sweep(name,path,N,width,thick,m,closed=False,uvs=1.0,bev=None,widthf=None):
    """flat strap along a path. N = outward normals. rest = (length, across, 0) in metres; uv = same * uvs"""
    P=np.array(path,float); N=np.array(N,float); n=len(P); T=(np.roll(P,-1,0)-np.roll(P,1,0)) if closed else np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); N=N-T*(N*T).sum(1,keepdims=True); N/=np.linalg.norm(N,axis=1,keepdims=True); B=np.cross(T,N)
    b=bev or thick*.42; w=width/2; h=thick/2; C=[(-w+b*(1-math.cos(a)),h-b*(1-math.sin(a))) for a in np.linspace(0,pi/2,4)]; C=C+[(x,h) for x in np.linspace(-w+b,w-b,9)[1:-1]]+[(-x,y) for x,y in C[::-1]]; C=C+[(x,-y) for x,y in C[::-1]]; k=len(C)
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([P,P[:1]]) if closed else P,axis=0),axis=1))]; V=[];rp=[];F=[]
    m_=n+1 if closed else n
    for i in range(m_):
        q=i%n; ws=widthf(i/(m_-1)) if widthf else 1
        for x,y in C: V.append(P[q]+B[q]*x*ws+N[q]*y); rp.append((d[i],x,0))
    for i in range(m_-1):
        for j in range(k): F.append((i*k+j,(i+1)*k+j,(i+1)*k+(j+1)%k,i*k+(j+1)%k))
    if not closed: F.append(tuple(range(k))); F.append(tuple((m_-1)*k+j for j in range(k))[::-1])
    o=mesh(name,V,F,m,uv=[(a*uvs,(b_+w)*uvs) for a,b_,_ in rp],restp=rp); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def chain(name,path,L,w,r,m,flat=0,step=.74,res=6,mi=None):
    """oval links along a path, alternately turned"""
    P=resample(path,L*step); bm=bmesh.new(); T=np.gradient(P,axis=0)
    for i,(p,t) in enumerate(zip(P,T)):
        Q=Matrix.Translation(Vector(p))@Vector(t).to_track_quat('X','Z').to_matrix().to_4x4()@Matrix.Rotation(pi/2*(i%2)+flat+pi/4,4,'X'); a=L/2-r; b=w/2-r; n=14; rows=[]
        for k in range(n):
            th=2*pi*k/n; c=Vector((a*math.copysign(abs(math.cos(th))**.8,math.cos(th)),b*math.copysign(abs(math.sin(th))**.8,math.sin(th)),0)); o=Vector((math.cos(th),math.sin(th),0)); rows.append([bm.verts.new(Q@(c+o*(r*math.cos(2*pi*j/res))+Vector((0,0,r*math.sin(2*pi*j/res))))) for j in range(res)])
        for k in range(n):
            for j in range(res): bm.faces.new((rows[k][j],rows[(k+1)%n][j],rows[(k+1)%n][(j+1)%res],rows[k][(j+1)%res])).material_index=mi(i) if mi else 0
    return frombm(name,bm,m)
# ---- body measuring ----
_B={}
def bodymesh():
    if not _B:
        body=bpy.data.objects['Body']; body.modifiers['sub'].levels=1; dg=bpy.context.evaluated_depsgraph_get(); dg.update(); e=body.evaluated_get(dg); m=e.to_mesh(); mw=e.matrix_world
        _B['V']=np.array([mw@v.co for v in m.vertices]); r=np.zeros(len(m.vertices)*3,'f'); m.attributes['rest'].data.foreach_get('vector',r); _B['r']=r.reshape(-1,3).astype(float); _B['F']=[tuple(p.vertices) for p in m.polygons]; e.to_mesh_clear()
        _B['T']=BVHTree.FromPolygons([Vector(v) for v in _B['V']],_B['F']); _B['TR']=BVHTree.FromPolygons([Vector(v) for v in _B['r']],_B['F'])
    return _B
def girth(p0,n,sel,off,step=.004,smooth=4,rest=False):
    """tight loop round the body in the plane (p0,n): convex hull of the section, pushed out by off. sel(rest array)->bool keeps the wanted body part. returns path (counter-clockwise from above), outward normals"""
    b=bodymesh(); V=b['r'] if rest else b['V']; ok=sel(b['r']); p0=np.array(p0,float); n=np.array(n,float); n/=np.linalg.norm(n); s=(V-p0)@n; e1=np.cross([0,1,0],n); e1/=np.linalg.norm(e1); e2=np.cross(n,e1); Q=[]
    for f in b['F']:
        if not all(ok[i] for i in f): continue
        for i,j in zip(f,f[1:]+f[:1]):
            if s[i]*s[j]<0: q=V[i]+(V[j]-V[i])*s[i]/(s[i]-s[j]); Q.append(((q-p0)@e1,(q-p0)@e2))
    H=hull(np.array(Q)); H=np.vstack([H,H[:1]]); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(H,axis=0),axis=1))]; k=int(d[-1]/step); t=np.linspace(0,d[-1],k,endpoint=False); O=np.stack([np.interp(t,d,H[:,i]) for i in(0,1)],1)
    for _ in range(smooth): O=(np.roll(O,1,0)+2*O+np.roll(O,-1,0))/4
    T=np.roll(O,-1,0)-np.roll(O,1,0); N=np.stack([T[:,1],-T[:,0]],1); N/=np.linalg.norm(N,axis=1,keepdims=True); O=O+N*off; return p0+O[:,:1]*e1+O[:,1:]*e2, N[:,:1]*e1+N[:,1:]*e2
def fronty(x,z,over=0):
    """y of the body front at (x,z); over>0 also looks up to that height above (things hang from the bust)"""
    T=bodymesh()['T']; y=9
    for dz in ([0] if not over else np.arange(0,over,.01)):
        l,n,_,_=T.ray_cast(Vector((x,-3,z+dz)),Vector((0,1,0)))
        if l and l.y<.2: y=min(y,l.y)
    return y
def headray(d,c=(0,.02,1.78),rest=True):
    """distance from the head centre to the skin along d (rest space)"""
    l,n,_,_=bodymesh()['TR'].ray_cast(Vector(c)+Vector(d)*.6,-Vector(d)); return (l-Vector(c)).length,n
HEAD=lambda:bonemat('Head')
# ---- materials ----
def uvmap(m,scale=None):
    N,K=nd(m); u=N.new('ShaderNodeUVMap'); u.uv_map='cloth'; return scaled(m,u.outputs[0],scale) if scale else u.outputs[0]
def image(m,png,vec,interp='Linear',ext='CLIP'):
    N,K=nd(m); t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(png,check_existing=True); t.extension=ext; K(vec,t.inputs[0]); return t
def printm(name,png,c='#ffffff',rough=.4,scale=None,ext='CLIP',coat=0,kind=None):
    """image over a base colour by uv 'cloth'"""
    m,p=base(name,rough,Coat_Weight=coat,Coat_Roughness=.05); N,K=nd(m); t=image(m,png,uvmap(m,scale),ext=ext); K(mixc(m,t.outputs['Alpha'],srgb(c),t.outputs['Color']),p.inputs['Base Color']); return m
def candy(c,name='candy',alpha=.88,light=.22):
    """translucent moulded plastic: pale core, saturated rim, wet coat"""
    m,p=base(name,.10,Coat_Weight=1.,Coat_Roughness=.03,Subsurface_Weight=.12); p.inputs['Subsurface Radius'].default_value=(.01,.01,.01); N,K=nd(m); col=tuple(x**1.35*.94 for x in srgb(c)); lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.45
    K(mixc(m,ramp(m,lw.outputs['Facing'],[(.05,0.0),(.65,1.0)]),tuple(x+(1-x)*light*.6 for x in col),tuple(x*.86 for x in col)),p.inputs['Base Color']); K(ramp(m,lw.outputs['Facing'],[(0,alpha),(.6,1.0)]),p.inputs['Alpha']); return m
def canvas(c,name='canvas',scale=1.0):
    """heavy cotton duck with a visible plain weave (rest coordinates in metres)"""
    m,p=base(name,.86,Sheen_Weight=.25); N,K=nd(m); r=restco(m); col=srgb(c); a=waves(m,r,150*scale,'X'); b=waves(m,r,150*scale,'Z'); x=mixc(m,.5,a,b); K(mixc(m,ramp(m,noise(m,38,4),[(.35,0.0),(.75,.35)]),mixc(m,ramp(m,x,[(.25,0.0),(.8,1.0)]),tuple(v*.78 for v in col),tuple(min(1,v*1.18+.012) for v in col)),tuple(min(1,v*1.35+.03) for v in col)),p.inputs['Base Color']); bump(m,p,x,.35,.0012); return m
def webbing(c,name='web',edge=None,w=.04):
    """seat-belt webbing on a sweep(): herringbone weave along the length, optional contrast edge lines"""
    m,p=base(name,.42,Sheen_Weight=.5,Coat_Weight=.15,Coat_Roughness=.3); N,K=nd(m); r=restco(m); col=srgb(c); d=waves(m,scaled(m,r,(1,.35,1)),75,'X'); y=waves(m,r,110,'Y'); x=mixc(m,.45,d,y); base_=mixc(m,ramp(m,x,[(.2,0.0),(.8,1.0)]),tuple(v*.62 for v in col),tuple(min(1,v*1.3+.02) for v in col))
    if edge:
        s=N.new('ShaderNodeSeparateXYZ'); K(r,s.inputs[0]); ab=N.new('ShaderNodeMath'); ab.operation='ABSOLUTE'; K(s.outputs[1],ab.inputs[0]); q=N.new('ShaderNodeMath'); q.operation='COMPARE'; q.inputs[1].default_value=w*.32; q.inputs[2].default_value=w*.055; K(ab.outputs[0],q.inputs[0]); base_=mixc(m,q.outputs[0],base_,srgb(edge))
    K(base_,p.inputs['Base Color']); bump(m,p,x,.4,.001); return m
def y2k(c='#e9edf2',name='y2k',rough=.10,dark=.10,bumps=0):
    """chrome with a drawn horizon: the reflection direction picks sky / dark band / warm ground"""
    m,p=base(name,rough,Metallic=1.0); N,K=nd(m); t=N.new('ShaderNodeTexCoord'); s=N.new('ShaderNodeSeparateXYZ'); K(t.outputs['Reflection'],s.inputs[0]); q=N.new('ShaderNodeMapRange'); q.inputs[1].default_value=-1; q.inputs[2].default_value=1; K(s.outputs[2],q.inputs[0])
    col=srgb(c); f=lambda k,w=(1,1,1):tuple(min(1,x*k*y) for x,y in zip(col,w)); K(ramp(m,q.outputs[0],[(0,f(.72,(1.12,1,.92))),(.27,f(.60)),(.355,f(dark,(.8,.95,1.25))),(.415,f(dark*1.6,(.8,.95,1.25))),(.50,f(.85)),(.64,f(1.25)),(1,f(.80,(.88,.98,1.15)))]),p.inputs['Base Color'])
    if bumps: bump(m,p,noise(m,55,4),bumps,.003)
    return m
def pearl(c='#f6eee6',name='pearl'):
    m,p=base(name,.18,Coat_Weight=1.,Coat_Roughness=.05,Sheen_Weight=.4); p.inputs['Base Color'].default_value=(*srgb(c),1); p.inputs['Metallic'].default_value=.12; return m
# ---- run ----
def run(O,id_,V,views,first=None,full=True,wearing=(),samples=18,shadow=True):
    """final layers, or proofs: views = [dict(scale,cx,cz,w,h)], every variant for view 0, the first variant for the others"""
    if FINAL: final(O,id_,V); return
    save(O,id_); 
    if wearing: wear(*wearing)
    ks=list(V); only=[a for a in sys.argv if a in V]; ks=only or ks
    for k in ks: 
        if V[k]: V[k]()
        look(O,R+f'bl/o/{id_}_{k}.png',samples=samples,**views[0])
    if V[ks[0]]: V[ks[0]]()
    for i,v in enumerate(views[1:]): look(O,R+f'bl/o/{id_}_v{i+1}.png',samples=samples,**v)
# ---- second part: necklaces, lenses ----
def strand(zb,hw,zt=1.488,off=.010,k=2.0,over=.12,n=120,skew=0,step=None,bulge=0):
    """necklace path: catenary in the front view laid on the chest, ends run behind the neck"""
    cx=lambda z:lerp(-.004,.014,ss(1.30,1.50,z)); Q=[]
    for s in np.linspace(-1,1,n):
        f=(math.cosh(k*s)-1)/(math.cosh(k)-1); z=zb+(zt-zb)*f; x=cx(z)+hw*s*(1+bulge*math.sin(pi*f**.6))+skew*(1-f); y=fronty(x,z,over); y=min(y,.05); Q.append((x,y-off,z))
    Q=np.array(Q); R,_n=girth((.014,.05,zt+.012),(.02,-.30,1),lambda r:(np.abs(r[:,0])<.09)&(r[:,2]>1.44)&(r[:,2]<1.60),off,step=.005,smooth=6)
    def tail(e,sd):   # from the end of the front run round the back of the neck
        c=R[:,0].mean(); q=R[(R[:,0]-c)*sd>-.004]; q=q[q[:,1]>max(e[1]+.004,.036)]; return q[np.argsort(q[:,1])]
    Q=np.vstack([tail(Q[0],-1)[::-1],Q,tail(Q[-1],1)]); Q=resample(Q,.003); T=bodymesh()['T']
    for it in range(3):
        for _ in range(5): Q[1:-1]=(Q[:-2]+2*Q[1:-1]+Q[2:])/4
        for i in range(len(Q)):
            l,nn,_,d=T.find_nearest(Vector(Q[i]),.05)
            if l and (Vector(Q[i])-l).dot(nn)<off*.7: Q[i]=np.array(l+nn*off*.7)
    Q[1:-1]=(Q[:-2]+2*Q[1:-1]+Q[2:])/4; return resample(Q,step or .003)
def lens(name,top,bot,at,ab,z0,z1,slope=.55,streaks=((-.030,.012,.55),(-.012,.004,.40)),metal=0,rough=.05,dark=None):
    """graded tinted lens in local coordinates: colour and alpha by height, hard diagonal reflections"""
    m,p=base(name,rough,Coat_Weight=1.,Coat_Roughness=.02); N,K=nd(m); r=restco(m); s=N.new('ShaderNodeSeparateXYZ'); K(r,s.inputs[0]); g=N.new('ShaderNodeMapRange'); g.inputs[1].default_value=z0; g.inputs[2].default_value=z1; K(s.outputs[2],g.inputs[0])
    st=[(0,srgb(bot)),(.45,tuple((a+b)/2 for a,b in zip(srgb(bot),srgb(top)))),(1,srgb(top))]; c=ramp(m,g.outputs[0],st); al=ramp(m,g.outputs[0],[(0,ab),(1,at)])
    q=N.new('ShaderNodeMath'); q.operation='MULTIPLY_ADD'; q.inputs[1].default_value=-slope; K(s.outputs[2],q.inputs[0]); K(s.outputs[0],q.inputs[2]); acc=None
    for x0,w,o in streaks:
        d=N.new('ShaderNodeMath'); d.operation='SUBTRACT'; K(q.outputs[0],d.inputs[0]); d.inputs[1].default_value=x0-slope*(z0+z1)/2; ab_=N.new('ShaderNodeMath'); ab_.operation='ABSOLUTE'; K(d.outputs[0],ab_.inputs[0]); f=N.new('ShaderNodeMapRange'); f.interpolation_type='SMOOTHSTEP'; f.inputs[1].default_value=w; f.inputs[2].default_value=w+.0016; f.inputs[3].default_value=o; f.inputs[4].default_value=0; K(ab_.outputs[0],f.inputs[0])
        if acc is None: acc=f.outputs[0]
        else: a=N.new('ShaderNodeMath'); a.operation='MAXIMUM'; K(acc,a.inputs[0]); K(f.outputs[0],a.inputs[1]); acc=a.outputs[0]
    K(mixc(m,acc,c,(1,1,1)),p.inputs['Base Color']); a=N.new('ShaderNodeMath'); a.operation='ADD'; a.use_clamp=True; h=N.new('ShaderNodeMath'); h.operation='MULTIPLY'; h.inputs[1].default_value=.35; K(acc,h.inputs[0]); K(al,a.inputs[0]); K(h.outputs[0],a.inputs[1]); K(a.outputs[0],p.inputs['Alpha']); p.inputs['Metallic'].default_value=metal; return m
def swapper(sets,k,O):
    """sets = {variant: [materials...]}; put the materials of variant k on every object in O"""
    def f():
        for o in O:
            for i,x in enumerate(o.data.materials):
                for S in sets.values():
                    if x in S: o.data.materials[i]=sets[k][S.index(x)]; break
    return f
import cloth as _c
def load(): _B.clear(); return _c.load()

_H={}
def hairsurf(d,c=(0,.02,1.78),names=('t_hair',),fallback=.036):
    """rest-space radius of the hair surface along d from the head centre (measured on a finished hair style)"""
    key=names
    if key not in _H:
        P=[]; IM=np.array(HEAD().inverted())
        for o in wear(*names):
            a=np.zeros(len(o.data.points)*3,'f'); o.data.points.foreach_get('position',a); a=a.reshape(-1,3)[::3]; P.append(a@IM[:3,:3].T+IM[:3,3]); bpy.data.objects.remove(o)
        P=np.vstack(P)-np.array(c); r=np.linalg.norm(P,axis=1); _H[key]=(P/r[:,None],r)
    U,r=_H[key]; d=np.array(Vector(d).normalized()); q=U@d>.9965; h=headray(Vector(d),c)[0]+fallback
    return max(h,float(np.percentile(r[q],90))) if q.sum()>20 else h
def bow(w,m,mk=None,tails=True):
    """puffy two-loop bow with knot and tails, front -Y"""
    O=[]; L=catmull([(.02,.05),(.18,.20),(.42,.27),(.51,.10),(.50,-.12),(.40,-.25),(.18,-.17),(.02,-.05)],7)
    for s in(1,-1):
        P=L*w; P[:,0]*=s; P=P if s>0 else P[::-1]; o=puff('loop',P,w*.17,m,(.29*w*s,0),rings=8,p=2.0,back=.25)
        for v in o.data.vertices: x=abs(v.co.x)/w; v.co.y+=w*.022*math.sin(v.co.z/w*30)*ss(.42,.08,x)*(1 if v.co.y<0 else 0)
        xf(o,Matrix.Rotation(math.radians(10*s),4,'Z')); O.append(o)
        if tails: T_=np.array([(.02,.02),(.10,.0),(.30,-.42),(.21,-.40),(.12,-.50),(-.01,-.05)])*w; T_[:,0]*=s; t=shape('tail',[T_ if s<0 else T_[::-1]],w*.045,w*.015,m); xf(t,Matrix.Translation((0,w*.045,0))@Matrix.Rotation(math.radians(6*s),4,'Y')); O.append(t)
    k=puff('knot',ell(.20*w,.25*w,24),w*.17,mk or m,(0,0),rings=7,back=.4); xf(k,Matrix.Translation((0,-w*.035,0))); O.append(k); return O
