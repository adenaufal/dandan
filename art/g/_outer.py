"""helpers for the outerwear items (o_*)"""
import sys; sys.path.insert(0,'./bl')
from cloth import *
import cloth
def pts(o):
    a=np.zeros(len(o.data.vertices)*3,'f'); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3).astype(float)
def nrm(o):
    a=np.zeros(len(o.data.vertices)*3,'f'); o.data.vertices.foreach_get('normal',a); return a.reshape(-1,3).astype(float)
def setp(o,P): o.data.vertices.foreach_set('co',np.asarray(P,'f').ravel()); o.data.update()
def sst(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def topo(o):
    m=o.data; E=np.zeros(len(m.edges)*2,'i'); m.edges.foreach_get('vertices',E); E=E.reshape(-1,2); n=len(m.vertices)
    cnt=np.zeros(len(m.edges),'i'); L=np.zeros(len(m.loops),'i'); m.loops.foreach_get('edge_index',L); np.add.at(cnt,L,1); be=cnt==1; bv=np.zeros(n,bool); bv[E[be].ravel()]=True
    return E,E[be],bv
def lap(P,E,n):
    s=np.stack([np.bincount(E[:,0],P[E[:,1],i],n)+np.bincount(E[:,1],P[E[:,0],i],n) for i in range(3)],1); c=np.bincount(E.ravel(),minlength=n); return s/np.maximum(c,1)[:,None]
def relax(P,T,k,w=1.,bw=.5):
    """k laplacian steps. w = per vertex weight. borders are smoothed along the border only"""
    E,EB,bv=T; n=len(P); w=np.broadcast_to(w,(n,))[:,None]; P=P.copy()
    for _ in range(k):
        Q=lap(P,E,n); QB=lap(P,EB,n); Q[bv]=QB[bv]*bw+P[bv]*(1-bw); P+=(Q-P)*w*.6
    return P
def bodybvh(posed=True):
    b=bpy.data.objects['Body']; mw=b.matrix_world
    if posed:
        e=b.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=e.to_mesh(); t=BVHTree.FromPolygons([mw@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]); e.to_mesh_clear(); return t
    return BVHTree.FromPolygons([mw@v.co for v in b.data.vertices],[tuple(p.vertices) for p in b.data.polygons])
def push(P,t,gap):
    g=np.broadcast_to(gap,(len(P),)); P=P.copy()
    for i,p in enumerate(P):
        v=Vector(p); l,n,_,d=t.find_nearest(v,.12)
        if l is None: continue
        s=(v-l).dot(n)
        if d<g[i] or s<0: 
            q=(v-l) if s>0 and d>1e-4 else n; P[i]=l+q.normalized()*g[i]
    return P
def pushfast(P,t,gap):   # same, sided by normal
    return push(P,t,gap)
def shell(name,fs,off,panels=(),level=2,k=0,w=None,gap=None,edit=None,post=3,parts=1):
    """like cut(), but the rest-space shell is relaxed (bridges the bust) and kept at a minimum distance before posing.
    off(R)->array, w(R)->0..1 relax weight, gap(R)->min distance, edit(Q,R,N)->Q ; all vectorised on rest arrays"""
    body=bpy.data.objects['Body']; o=body.copy(); o.data=body.data.copy(); o.name=name; bpy.context.scene.collection.objects.link(o)
    for m in list(o.modifiers):
        if m.type!='ARMATURE': o.modifiers.remove(m)
    active(o); mw=o.matrix_world.copy(); bm=bmesh.new(); bm.from_mesh(o.data)
    far=set(v for v in bm.verts if any(g(mw@v.co)>.05 for g in fs)); bmesh.ops.delete(bm,geom=[q for q in bm.faces if all(v in far for v in q.verts)],context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(o.data); bm.free()
    for m in list(o.modifiers): m.show_viewport=False
    s=o.modifiers.new('s','SUBSURF'); s.levels=level; bpy.ops.object.modifier_move_to_index(modifier='s',index=0); bpy.ops.object.modifier_apply(modifier='s')
    bm=bmesh.new(); bm.from_mesh(o.data)
    for g in fs: snapcut(bm,g,mw)
    for g in panels: snapcut(bm,g,mw,delete=False)
    if parts: keep_islands(bm,parts)
    bm.normal_update(); L=bm.verts.layers.float_vector.get('rest')
    for v in bm.verts: v[L]=mw@v.co
    bm.to_mesh(o.data); bm.free(); o.data.materials.clear()
    R=rest(o).astype(float); T=topo(o); Mi=np.array(mw.inverted()); N=nrm(o)@np.array(mw.to_3x3()).T; N/=np.linalg.norm(N,axis=1)[:,None]
    f=off(R); Q=R+N*f[:,None]
    if k:
        t=bodybvh(False); W=w(R) if w else 1.; G=gap(R) if gap else f*.8
        for i in range(max(1,k//20)): Q=relax(Q,T,20,W); Q=push(Q,t,G)
        Q=relax(Q,T,4,W)
    def back(Q): return Q@Mi[:3,:3].T+Mi[:3,3]
    if edit: setp(o,Q); Q=edit(Q,R,nrm(o),o)
    setp(o,back(Q))
    for m in list(o.modifiers): m.show_viewport=True; bpy.ops.object.modifier_apply(modifier=m.name)
    m=o.matrix_world.copy(); o.parent=None; o.data.transform(m); o.matrix_world=Matrix()
    if post: setp(o,relax(pts(o),T,post))
    for p in o.data.polygons: p.use_smooth=True
    return o
def keep_islands(bm,parts):
    seen=set(); isl=[]
    for v in bm.verts:
        if v in seen: continue
        st=[v]; seen.add(v); c=[]
        while st:
            u=st.pop(); c.append(u)
            for e in u.link_edges:
                x=e.other_vert(u)
                if x not in seen: seen.add(x); st.append(x)
        isl.append(c)
    isl.sort(key=len,reverse=True); bmesh.ops.delete(bm,geom=[v for c in isl[parts:] for v in c],context='VERTS')
def roll(Q,R,o,edge,L,rad=.009,lift=.0):
    """fold the free front edge outward. edge(R)-> signed distance from the material edge (0 at edge, + inside), side (+1/-1). L(R) = folded width"""
    d,sg=edge(R); LL=L(R); s=LL-d; I=np.where((s>0)&(LL>.002))[0]
    t=BVHTree.FromPolygons([Vector(p) for p in Q],[tuple(p.vertices) for p in o.data.polygons]); P=Q.copy()
    for i in I:
        r=min(rad,LL[i]*.45); th=min(math.pi,s[i]/r); lat=r*math.sin(th)-max(0,s[i]-math.pi*r); h=r*(1-math.cos(th))
        x=Q[i,0]-sg[i]*s[i]*-1*1.0 if False else Q[i,0]+sg[i]*(s[i]-lat)
        l,n,_,_=t.ray_cast(Vector((x,-1,Q[i,2])),Vector((0,1,0)))
        if l is None or l.y>.06: l,n,_,_=t.find_nearest(Vector((x,Q[i,1],Q[i,2])))
        if n.y>0: n=-n
        P[i]=l+n*(h+lift)
    return P
def subdiv(o,n=1):
    active(o); s=o.modifiers.new('s','SUBSURF'); s.levels=n; bpy.ops.object.modifier_apply(modifier='s')
def lines(o,fn,filt=None,lift=.0):
    c=isoline(o,fn,'tmp',lift=lift,filt=filt); out=[np.array([p.co[:3] for p in s.points]) for s in c.data.splines]; bpy.data.objects.remove(c); return out
def border(o,filt):
    """ordered open/closed polylines of mesh border where filt(rest) ; returns list of index lists"""
    E,EB,bv=topo(o); r=rest(o); adj={}
    for a,b in EB:
        if filt(r[a]) and filt(r[b]): adj.setdefault(int(a),[]).append(int(b)); adj.setdefault(int(b),[]).append(int(a))
    used=set(); out=[]
    for st in sorted(adj,key=lambda k:len(adj[k])):
        if st in used: continue
        L=[st]; used.add(st)
        while True:
            nx=[q for q in adj[L[-1]] if q not in used]
            if not nx: break
            L.append(nx[0]); used.add(nx[0])
        if len(adj[L[-1]])>1 and st in adj[L[-1]] and len(L)>3: L.append(st)
        if len(L)>3: out.append(L)
    return sorted(out,key=len,reverse=True)
def boxes(name,items,m=None,bev=.0006):
    """items=[(pos,xaxis,normal,(sx,sy,sz))] small bevelled blocks: zip teeth, pullers, snaps"""
    bm=bmesh.new()
    for c,x,n,s in items:
        x=Vector(x).normalized(); n=Vector(n); n=(n-x*n.dot(x)).normalized(); y=n.cross(x); M=Matrix((x,y,n)).transposed().to_4x4(); M.translation=Vector(c); bmesh.ops.create_cube(bm,size=1,matrix=M@Matrix.Diagonal((*s,1)))
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2
    for p in me.polygons: p.use_smooth=True
    if m: me.materials.append(m)
    return o
def zipteeth(name,L,t,m,pitch=.0055,width=.0085,h=.0035,half=0,lift=.002):
    """teeth along polyline L (n,3); t=BVH of the garment for the normals. half=+-1 = one row of an open zip"""
    P=resample(L,pitch); IT=[]
    for i in range(1,len(P)-1):
        d=Vector(P[i+1]-P[i-1]).normalized(); l,n,_,_=t.find_nearest(Vector(P[i])); 
        if n.y>0: n=-n
        s=n.cross(d).normalized(); sd=half if half else (1 if i%2 else -1)
        IT.append((Vector(P[i])+n*lift+s*sd*width*.24,s,n,(width*.62,pitch*.58,h)))
    return boxes(name,IT,m)
def puller(name,pos,t,m,down=Vector((0,0,-1)),L=.03,wd=.009,lift=.006,tilt=.15):
    """slider body + ring + flat tab hanging down"""
    l,n,_,_=t.find_nearest(Vector(pos)); n=-n if n.y>0 else n; p=Vector(pos)+n*lift; x=n.cross(down).normalized(); d2=(down+x*tilt).normalized(); x2=n.cross(d2).normalized()
    a=boxes(name,[(p,x,n,(wd*1.35,.012,.006)),(p+n*.004,x,n,(wd*.4,.009,.005)),(p+n*.0045+d2*(L*.5+.006),x2,n,(wd,L,.0022))],m,.0011)
    r=tubes([[p+n*.0045+d2*(.007)+(x2*math.cos(q)+d2*math.sin(q))*.0045 for q in np.linspace(0,2*math.pi,14)]],name+'r',.0011,m); return [a,r]
def fbm1(x,seed=0):
    """smooth 1d noise in -1..1, vectorised"""
    rs=np.random.RandomState(seed).uniform(-1,1,4096); f=np.floor(x).astype(int); t=x-f; t=t*t*(3-2*t); return rs[f%4096]*(1-t)+rs[(f+1)%4096]*t
def lining(o,thick,sub=1,slots=1):
    """solidify outward with the inner side in material slot +slots"""
    s=o.modifiers.new('so','SOLIDIFY'); s.thickness=thick; s.offset=1; s.use_rim=True; s.material_offset=slots
    if sub: b=o.modifiers.new('su','SUBSURF'); b.levels=0; b.render_levels=sub
    return o
# ---------- shared jacket block ----------
ARM=.150
def czf(y): return 1.462+.28*np.clip(y,-.02,.11)
class J: pass
def jacket(name,XC=0.,Z0=1.22,HEM=1.0,TOP=None,CUFF=.58,t_off=.018,s_off=.015,open_w=.05,bot_w=0.,roll_w=.0,neck_w=.036,panels=(),k=80,box=0.,flare=None,post=6,sgap=.8,collar_off=None,seed=1,wr=.0,wrs=.0,rad=.007,cuffpush=1.,hemoff=None):
    """body+sleeves in one shell with a front opening. Z0: the zip is closed below. bot_w: half gap at the hem for a fully open front"""
    j=J(); j.XC=XC; j.Z0=Z0
    def wop(z):
        z=np.asarray(z,float); lo=bot_w; w=lo+(open_w-lo)*sst(Z0,1.42,z)**.85; return w-(np.maximum(open_w-neck_w,0))*sst(1.44,1.50,z)
    j.wop=wop
    def opening(p):
        if p.y>.045 or (bot_w==0 and p.z<Z0-.01) : return -.1
        return float(wop(p.z))-abs(p.x-XC)
    top=(lambda p:p.z-TOP) if TOP else (lambda p:p.z-float(czf(p.y)) if abs(p.x)<.11 else -1)
    fs=[top,lambda p:abs(p.x)-CUFF,lambda p:HEM-p.z,opening]
    def openedge(R):
        x,y,z=R.T; f=(y<.045)&((z>Z0-.01)|(bot_w>0)); return np.where(f,np.abs(x-XC)-wop(z),9.),np.sign(x-XC)
    j.openedge=openedge
    def zipd(R):
        d,_=openedge(R); x,y,z=R.T; return d if bot_w>0 else np.where((y<.03)&(z<Z0+.01),np.abs(x-XC),d)
    j.zipd=zipd
    def off(R):
        ax=np.abs(R[:,0]); f=t_off+(s_off-t_off)*sst(.125,.175,ax); cz=czf(R[:,1])
        if hemoff is not None: f=np.where((ax<ARM)&(R[:,2]<HEM+.05),hemoff+(t_off-hemoff)*sst(HEM+.02,HEM+.05,R[:,2]),f)
        if collar_off is not None: f=np.where((R[:,2]>cz)&(ax<ARM),collar_off(R,(R[:,2]-cz)/max(1e-3,(TOP or 1.5)-1.47)),f)
        return f
    def edit(Q,R,N,o):
        if box:
            ax=np.abs(R[:,0]); m=np.where(ax<ARM,1,0)*sst(1.33,1.24,R[:,2]); w=box*np.exp(-((R[:,2]-1.14)/.085)**2)*m; Q=Q.copy(); Q[:,0]*=1+w; Q[:,1]=.0+(Q[:,1]-.0)*(1+w*.8)
        if flare: Q=flare(Q,R)
        if roll_w:
            Q=roll(Q,R,o,openedge,lambda R:roll_w*sst(max(Z0,1.0)+.03,Z0+.13,R[:,2])*(1-.5*sst(1.44,1.50,R[:,2])),rad=rad,lift=.002)
        return Q
    P_=list(panels)
    if bot_w==0: P_.append(lambda p:p.x-XC if p.y<.03 and p.z<Z0+.02 else -1)
    o=shell(name,fs,off,P_,level=2,k=k,w=lambda R:np.where(np.abs(R[:,0])<ARM,1,.55),gap=lambda R:off(R)*sgap,edit=edit,post=post)
    j.o=o; R=rest(o).astype(float); j.R=R
    if wr or wrs:      # seed wrinkles
        x,y,z=R.T; ax=np.abs(x); th=np.arctan2(z-1.415,y-.055); ph=np.arctan2(x,.02-y); S=sst(.14,.18,ax)
        a=fbm1((ax+.010*np.sin(th*2+ax*40))/.017+(x>0)*50,seed)*(.6+.4*np.cos(th-1))*wrs; b=(fbm1((z+.035*np.sin(ph*2.3+seed))/.021,seed+4)*.6+fbm1((ph*.1+z*.5)/.02,seed+9)*.7)*wr*sst(HEM+.02,HEM+.07,z)*sst(1.36,1.26,z)
        elb=1+1.0*np.exp(-((ax-.357)/.07)**2); setp(o,pts(o)+nrm(o)*((a*S*elb*sst(CUFF-.03,CUFF-.07,ax)+b*(1-S))*sst(0,.02,zipd(R)))[:,None])
    return j
def psim(o,pin,**k):
    it=iter(np.asarray(pin,float)); return sim(o,lambda p:float(next(it)),**k)
def tapeon(L,w,name,t,m,lift=.004,thick=.0012,step=.004):
    P=resample(L,step); q=[]
    for i in range(len(P)):
        d=Vector(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); l,n,_,_=t.find_nearest(Vector(P[i])); n=-n if n.y>0 else n; s=n.cross(d).normalized(); q+=[Vector(P[i])+n*lift+s*w/2,Vector(P[i])+n*lift-s*w/2]
    me=bpy.data.meshes.new(name); me.from_pydata(q,[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(P)-1)]); ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob); me.materials.append(m); s=ob.modifiers.new('s','SOLIDIFY'); s.thickness=thick; return ob
def edges(j):
    """front opening edges as two polylines from bottom to top: [(L, side)]"""
    o=j.o; V_=o.data.vertices; w=j.wop; XC=j.XC
    bl=border(o,lambda p:p[1]<.05 and (p[2]>j.Z0-.004 or float(w(0.))>0) and abs(abs(p[0]-XC)-float(w(p[2])))<.003)
    ZL=[np.array([V_[i].co[:] for i in L]) for L in bl[:2]]
    if len(ZL)==1: L=ZL[0]; i=int(L[:,2].argmin()); ZL=[L[:i+1][::-1],L[i:]]
    out=[]
    for L in ZL:
        if L[0,2]>L[-1,2]: L=L[::-1]
        out.append(L)
    mx=[L[:,0].mean() for L in out]; return [(L,1 if x==max(mx) else -1) for L,x in zip(out,mx)]
def zipper(j,m,tm,thick=.003,pitch=.006,width=.0095,tw=.016,open_=True,L=.026):
    """closed zip on the centre line + one row of teeth on each open edge + slider. returns (objects, tapes)"""
    o=j.o; t=surf(o); c=max(lines(o,lambda p:p.x-j.XC,filt=lambda p:p.y<.03 and p.z<j.Z0+.002),key=len); c=c[c[:,2].argsort()]; j.ctr=c; j.t=t
    T=[tapeon(c,tw,'tp0',t,tm,lift=thick+.0006)]; O=[zipteeth('z0',c,t,m,pitch=pitch,width=width,h=.0036,lift=thick+.0022)]
    if open_:
        for i,(E_,s) in enumerate(edges(j)): T.append(tapeon(E_,tw*.6,f'tp{i+1}',t,tm,lift=thick+.0006)); O.append(zipteeth(f'z{i+1}',E_,t,m,pitch=pitch,width=width*.95,h=.0036,half=s,lift=thick+.0022))
    O+=puller('pul',c[-1],t,m,L=L,wd=.009,lift=thick+.005); return O+T,T
def neckring(j,R0,n=60,ang=2.25,off=.02):
    """points on the neck seam, from the wearer's right front (-) round the back to the left front (+). rest space"""
    t=bodybvh(False); out=[]
    for i in range(n):
        a=-ang+2*ang*i/(n-1); d=Vector((math.sin(a),math.cos(a),0)); c=Vector((0,.045,1.49)); 
        for _ in range(3):
            l,nn,_,_=t.ray_cast(c+d*.2,-d); l=l or c+d*.05; c=Vector((0,.045,float(czf(l.y))))
        out.append((l+d*off,d))
    return out
def sheet(name,fn,nu,nv,weights=None): return grid(name,fn,nu,nv,closed=False,weights=weights)
def poseline(L,weights=None):
    """pose rest points with the nearest body weights"""
    me=bpy.data.meshes.new('l'); me.from_pydata([tuple(p) for p in L],[],[]); o=bpy.data.objects.new('l',me); bpy.context.scene.collection.objects.link(o); skin(o,weights); P=pts(o); bpy.data.objects.remove(o); return P
def slots(o,ms):
    o.data.materials.clear()
    for m in ms: o.data.materials.append(m)
def recol(table):
    """table = {variant:[(object,slot,material),...]} -> variants for final()"""
    def mk(L):
        def f():
            for o,i,m in L: o.data.materials[i]=m
        return f
    return {k:mk(L) for k,L in table.items()}
def ribknit(c,name,scale=95,axis='X',depth=.45):
    """fat rib for cuffs and hems; coordinate runs round the body"""
    m,p=base(name,.85,Sheen_Weight=.5); N,K=nd(m); r=restco(m); col=srgb(c); w=waves(m,ribvec(m,r),scale,axis); K(mixc(m,ramp(m,w,[(.05,0.0),(.6,1.0)]),tuple(x*.55 for x in col),col),p.inputs['Base Color']); bump(m,p,w,.6,.003); return m
# ---------- round 2: smooth zips, domed buttons, nap ----------
def frames(L,t,step,lift,sm=14,win=4):
    """smooth centre line + normals that never sink into the cloth"""
    P=resample(L,step); n0=len(P)
    for _ in range(sm): P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
    N=[]; H=[]
    for p in P:
        l,n,_,_=t.find_nearest(Vector(p)); n=-n if n.y>0 else n; N.append(n)
    N=np.array(N)
    for _ in range(sm): N[1:-1]=(N[:-2]+2*N[1:-1]+N[2:])/4
    N/=np.linalg.norm(N,axis=1)[:,None]
    for p,n in zip(P,N):
        l,nn,_,_=t.ray_cast(Vector(p+n*.03),Vector(-n),.05); H.append((np.array(l)-p)@n if l is not None else 0.)
    H=np.array([max(H[max(0,i-win):i+win+1]) for i in range(n0)])
    for _ in range(sm): H[1:-1]=(H[:-2]+2*H[1:-1]+H[2:])/4
    return P+N*(H+lift)[:,None],N
def ztape(P,N,w,name,m,thick=.0014):
    q=[]
    for i in range(len(P)):
        d=P[min(i+1,len(P)-1)]-P[max(i-1,0)]; s=np.cross(N[i],d); s/=np.linalg.norm(s); q+=[P[i]+s*w/2,P[i],P[i]-s*w/2]
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in q],[],[f for i in range(len(P)-1) for f in ((3*i,3*i+1,3*i+4,3*i+3),(3*i+1,3*i+2,3*i+5,3*i+4))]); ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob); me.materials.append(m); s=ob.modifiers.new('s','SOLIDIFY'); s.thickness=thick; s.offset=0; return ob
def zteeth(P,N,name,m,width,pitch,h=.0034,half=0):
    IT=[]
    for i in range(0,len(P)-1):
        d=P[min(i+1,len(P)-1)]-P[max(i-1,0)]; s=np.cross(N[i],d); s/=np.linalg.norm(s); sd=half if half else (1 if i%2 else -1); IT.append((Vector(P[i]+N[i]*.0012+s*sd*width*.20),Vector(s),Vector(N[i]),(width*.60,pitch*(.62 if half else .86),h)))
    return boxes(name,IT,m,.0005)
def zipper(j,m,tm,thick=.003,pitch=.0040,width=.0105,tw=.020,open_=True,L=.028,wd=.0095,lift=0.):
    o=j.o; t=surf(o); c=max(lines(o,lambda p:p.x-j.XC,filt=lambda p:p.y<.03 and p.z<j.Z0+.002),key=len); c=c[c[:,2].argsort()]; j.t=t
    P,N=frames(c,t,pitch,thick+.0012); j.ctr=P; T=[ztape(P,N,tw,'tp0',tm)]; O=[zteeth(P,N,'z0',m,width,pitch)]
    if open_:
        for i,(E_,s) in enumerate(edges(j)):
            E_=np.vstack([P[-1]-N[-1]*(thick+.0012),E_[2:]]); Q,M_=frames(E_,t,pitch*1.35,thick+.0010); T.append(ztape(Q,M_,tw*.62,f'tp{i+1}',tm)); O.append(zteeth(Q,M_,f'z{i+1}',m,width,pitch*1.35,half=-s))
    n=Vector(N[-1]); O+=puller('pul',P[-1]-N[-1]*0,t,m,L=L,wd=wd,lift=thick+.006+lift); return O+T,T
def domes(name,pn,r,m,flat=.45,rim=True):
    """pressed snaps and shank buttons: smooth dome with a rolled rim"""
    bm=bmesh.new()
    for l,n in pn:
        q=Matrix.Translation(l)@n.to_track_quat('Z','Y').to_matrix().to_4x4(); prof=[(0,flat*.75),(.3,flat*.72),(.55,flat*.58),(.70,flat*.36),(.76,flat*.30),(.84,flat*.42),(.93,flat*.40),(1,flat*.2),(1,-.15)] if rim else [(0,flat),(.35,flat*.94),(.65,flat*.72),(.88,flat*.4),(1,0),(1,-.15)]
        rings=[]
        for a,b in prof:
            rings.append([bm.verts.new(q@Vector((r*a*math.cos(k*math.tau/24),r*a*math.sin(k*math.tau/24),r*b))) for k in range(24)] if a>0 else [bm.verts.new(q@Vector((0,0,r*b)))])
        for A,B in zip(rings,rings[1:]):
            for k in range(24):
                k2=(k+1)%24; bm.faces.new((A[0],B[k],B[k2]) if len(A)==1 else (A[k],B[k],B[k2],A[k2]))
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    for p in me.polygons: p.use_smooth=True
    return o
def nap(m,rim=(1,1,1),deep=(.66,.56,.64)):
    """velour turns pale at the rim and deep where it faces you"""
    p=m.node_tree.nodes['Principled BSDF']; N,K=nd(m); L=p.inputs['Base Color'].links[0].from_socket; lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.45
    d=mixc(m,ramp(m,lw.outputs['Facing'],[(.10,.0),(.80,1.0)]),deep,rim); c=mixc(m,1.0,L,d,'MULTIPLY'); r=restco(m); br=ramp(m,noise(m,1,3,scaled(m,r,(30,30,13))),[(.42,0.0),(.62,.30)]); sp=ramp(m,noise(m,480,2),[(.40,.86),(.62,1.06)]); K(mixc(m,1.0,mixc(m,br,c,L),sp,'MULTIPLY'),p.inputs['Base Color']); return m
def calm(o,k,w=1.): setp(o,relax(pts(o),topo(o),k,w))
def fold(P,N,folds):
    """add explicit tension folds: [(point, direction, length, width, height)] in posed space"""
    Q=P.copy()
    for c,d,L,w,h in folds:
        c=np.array(c,float); d=np.array(d,float); d/=np.linalg.norm(d); r=P-c; a=r@d; s=np.linalg.norm(r-a[:,None]*d,axis=1); 
        Q+=N*(h*np.exp(-(s/w)**2)*np.clip(1-(a/L)**2,0,1)**1.2)[:,None]
    return Q
# ---------- round 3: tension folds, smooth stitches ----------
def jfolds(o,k=1.,torso=1.,extra=()):
    """drag lines at the elbows, armpits and above the hem, seen from the front (x,z plane, posed space)"""
    F=[((-.232,1.262),(-1,.42),.075,.0085,.0060),((-.226,1.236),(-1,.05),.070,.0080,.0055),((-.212,1.215),(-1,-.35),.060,.0080,.0045),((-.200,1.300),(-.75,.8),.060,.0090,.0045),((-.170,1.335),(-.5,.9),.050,.0090,.0040),((-.190,1.165),(.95,-.55),.055,.0080,.0045),((-.165,1.190),(.8,-.75),.050,.0080,.0040),
       ((.190,1.215),(1,.34),.052,.0080,.0055),((.200,1.188),(1,.10),.055,.0078,.0060),((.206,1.158),(1,-.22),.050,.0078,.0050),((.228,1.085),(1,.30),.045,.0080,.0045),((.238,1.050),(1,.18),.045,.0075,.0045),((.170,1.290),(.6,.9),.055,.0090,.0040),((.165,1.255),(.9,.55),.045,.0085,.0040),
       ((-.085,1.345),(.75,-.55),.065,.0090,.0040*torso),((-.092,1.315),(.85,-.25),.055,.0085,.0035*torso),((.100,1.340),(-.75,-.60),.065,.0090,.0040*torso),((.100,1.305),(-.9,-.25),.055,.0085,.0035*torso),
       ((-.075,1.150),(.9,.32),.060,.0090,.0045*torso),((-.070,1.120),(1,.05),.065,.0085,.0045*torso),((.085,1.155),(-.9,.38),.060,.0090,.0045*torso),((.075,1.122),(-1,.12),.070,.0085,.0050*torso),((.090,1.090),(-1,-.15),.050,.0080,.0040*torso)]+list(extra)
    P=pts(o); N=nrm(o); D=np.zeros(len(P))
    for c,d,L,w,h in F:
        d=np.array(d,float); d/=np.linalg.norm(d); rx=P[:,0]-c[0]; rz=P[:,2]-c[1]; a=rx*d[0]+rz*d[1]; s=-rx*d[1]+rz*d[0]+.012*np.sin(a*38+c[0]*90)*.5; e=np.clip(1-(a/L)**2,0,1)**1.1
        D+=h*e*(np.exp(-(s/w)**2)-.62*np.exp(-((s+w*1.75)/(w*.85))**2))
    setp(o,P+N*(D*k)[:,None])
def stitch(o,fn,filt=None,m=None,rad=.0009,dash=(.0044,.0024),lift=.004,name='st',sm=10,minlen=.02,t=None):
    t=t or surf(o); out=[]
    for L in lines(o,fn,filt=filt):
        if len(L)<4 or np.linalg.norm(np.diff(L,axis=0),axis=1).sum()<minlen: continue
        P=resample(L,.003); cl=np.linalg.norm(L[0]-L[-1])<.004
        if len(P)<4: continue
        N=[]
        for _ in range(sm):
            if cl: P=(np.roll(P,1,0)+2*P+np.roll(P,-1,0))/4
            else: P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
        for i,p in enumerate(P): l,n,_,_=t.find_nearest(Vector(p)); P[i]=np.array(l+n*lift)
        if cl: P=np.vstack([P,P[:1]])
        out.append(P)
    return tubes(out,name,rad,m,dash=dash,smooth=3)
def motif(o,cx,cz,pts2,lift=.003):
    """flat 2D points round a rest-space anchor, dropped on the posed front surface"""
    c,_=at(o,cx,cz); t=surf(o); out=[]
    for a,b in pts2:
        l,n=front(t,c.x+a,c.z+b)
        if l is not None: out.append((l+n*lift,n))
    return out

def ribvec(m,r):
    """rib coordinate: x on the hem, height on the cuffs, so ribs always run along the limb"""
    N,K=nd(m); s=N.new('ShaderNodeSeparateXYZ'); K(r,s.inputs[0]); a=N.new('ShaderNodeMath'); a.operation='ABSOLUTE'; K(s.outputs[0],a.inputs[0]); g=N.new('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=.3; K(a.outputs[0],g.inputs[0])
    y=N.new('ShaderNodeMath'); y.operation='MULTIPLY_ADD'; K(s.outputs[1],y.inputs[0]); y.inputs[1].default_value=.55; K(s.outputs[2],y.inputs[2]); x=N.new('ShaderNodeMix'); K(g.outputs[0],x.inputs[0]); K(s.outputs[0],x.inputs[2]); K(y.outputs[0],x.inputs[3]); c=N.new('ShaderNodeCombineXYZ'); K(x.outputs[0],c.inputs[0]); return c.outputs[0]
