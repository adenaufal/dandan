"""Three-row pyramid stud belt, hangs crooked on the hips, double-prong buckle, loose tip and a swinging chain."""
import sys; sys.path.insert(0,'./g')
from _acc import *
load(); C={'hitam':'#141414','putih':'#f4f4f4','pink':'#ff3b7f'}; le=vinyl(C['hitam'],'leather',rough=.26); ed=rubber('#0a0a0a','edge'); ch=y2k('#e3e8ef','ch',.10); th=cotton('#8a8f98','thr')
sel=lambda r:(np.abs(r[:,0])<.24)&(r[:,2]<1.2)&(r[:,2]>.70)
P,N=girth((0,.03,.955),(-.085,-.05,1),sel,.021,step=.004,smooth=8); n=len(P); W_=.049
a=np.arctan2(P[:,0]-0,-(P[:,1]-.03)); i0=int(np.argmin(np.abs(a+.06))); P=np.roll(P,-i0,0); N=np.roll(N,-i0,0)
if P[10][0]<P[0][0]: P=np.roll(P[::-1],1,0); N=np.roll(N[::-1],1,0)
# tiny wobble so it does not look machined, and a dip in the front
u=np.arange(n)/n*2*pi; P[:,2]+=.0025*np.sin(3*u+1)-.004*np.exp(-((u-.6)/.5)**2)
O=[sweep('belt',P,N,W_,.0042,le,closed=True)]
T=np.roll(P,-1,0)-np.roll(P,1,0); T/=np.linalg.norm(T,axis=1,keepdims=True); B=np.cross(T,N); B*=np.sign(B[:,2:3])
s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([P,P[:1]]),axis=0),axis=1))]
def atS(q): q=q%s[-1]; i=min(n-1,int(np.searchsorted(s,q)-1)); i=max(i,0); f=(q-s[i])/(s[i+1]-s[i]); j=(i+1)%n; return Vector(P[i]*(1-f)+P[j]*f),Vector(N[i]*(1-f)+N[j]*f).normalized(),Vector(T[i]),Vector(B[i])
# studs
bm=bmesh.new(); pit=.0136; k=int((s[-1]-.105)/pit)
for i in range(k):
    q=.060+i*pit; l,nn,t,b=atS(q)
    if l.y>.10: continue
    for r in(-1,0,1):
        X=Matrix((t,nn.cross(t),nn)).transposed().to_4x4(); X.translation=l+b*r*pit+nn*.0021
        c=bmesh.ops.create_cone(bm,cap_ends=True,segments=4,radius1=.0086,radius2=.0012,depth=.0062,matrix=X@Matrix.Rotation(pi/4,4,'Z')@Matrix.Translation((0,0,.0031)))
st=frombm('studs',bm,ch); 
for p in st.data.polygons: p.use_smooth=False
bv=st.modifiers.new('b','BEVEL'); bv.width=.0006; bv.segments=1; O.append(st)
O.append(tubes([[Vector(P[i])+Vector(N[i])*.0024+Vector(B[i])*r*.0218 for i in range(n)] for r in(-1,1)],'edge',.0009,th,dash=(.004,.002)))
# buckle and tip
l,nn,t,b=atS(.004); F_=frame(l+nn*.0045,nn,-3,up=b); fr=shape('frame',[rrect(.058,.066,.012),rrect(.040,.048,.007)],.0075,.0026,ch,res=3); xf(fr,F_); O.append(fr)
O.append(tubes([[F_@Vector((-.024,-.004,z)),F_@Vector((-.010,-.0085,z)),F_@Vector((.012,-.0085,z)),F_@Vector((.0275,-.006,z))] for z in(-.011,.011)],'prong',.0028,ch))
bar=tubes([[F_@Vector((-.0245,-.001,-.024)),F_@Vector((-.0245,-.001,.024))]],'bar',.0032,ch); O.append(bar)
# loose tip: passes the buckle to her right, curls away and droops
tp=[];tn=[]
for i in range(34):
    q=-.012-i*.0034; l,nn,t,b=atS(q); f=i/33; tp.append(l+nn*(.0052+.0075*math.sin(f*2.4))-Vector((0,0,.020*f**2.2))); tn.append((nn+b*.25*f).normalized())
O.append(sweep('tip',tp,tn,.046,.004,le,widthf=lambda f:1 if f<.84 else max(.22,math.sqrt(max(0,1-((f-.84)/.17)**2)))))
hs=[]
for i in range(5):
    j=5+i*4
    for r in(-1,1): tt=Vector(tp[j+1]-tp[j-1]).normalized(); bb=tn[j].cross(tt); hs.append((tp[j]+tn[j]*.0022+bb*r*.011,tn[j]))
ey=bmesh.new()
for l,nn in hs: bmesh.ops.create_cone(ey,cap_ends=False,segments=16,radius1=.0052,radius2=.0030,depth=.0022,matrix=Matrix.Translation(l+nn*.0008)@nn.to_track_quat('Z','Y').to_matrix().to_4x4())
O.append(frombm('eyelets',ey,ch))
l,nn,t,b=atS(-.040); kp=sweep('keeper',[l+nn*.0105+b*x for x in np.linspace(-.029,.029,12)],[nn]*12,.012,.0032,le); O.append(kp)
# chain from the front-left loop to the side, two swags
def sw(q0,q1,drop,L,r):
    a,na,_,ba=atS(q0); c,nc,_,bc=atS(q1); a=a+na*.007-ba*.024; c=c+nc*.007-bc*.024; Q=[]
    for f in np.linspace(0,1,40):
        x=a.x+(c.x-a.x)*f; z=a.z+(c.z-a.z)*f-drop*4*f*(1-f)*(1-.25*(f-.5)); y=a.y+(c.y-a.y)*f; ff=fronty(x,z); y=min(y,ff-.036 if ff<1 else y); Q.append((x,y,z))
    Q=np.array(Q)
    for _ in range(4): Q[1:-1]=(Q[:-2]+2*Q[1:-1]+Q[2:])/4
    O.append(chain('chain',Q,L,L*.68,r,ch)); return a,c
E1=sw(.078,.214,.105,.0165,.0023); E2=sw(.092,.200,.055,.0125,.0017)
for a in(*E1,*E2): O.append(tubes([[a+Vector((.008*math.cos(x),0,.010*math.sin(x)+.004)) for x in np.linspace(0,2*pi,30)]],'jr',.0018,ch,smooth=0))
V={'hitam':lambda:(setcol(le,C['hitam']),setcol(th,'#9aa0a8')),'putih':lambda:(setcol(le,C['putih']),setcol(th,'#b4b8c0')),'pink':lambda:(setcol(le,C['pink']),setcol(th,'#ffd0e0'))}
run(O,'a_belt',V,[dict(w=720,h=560,scale=.52,cx=.01,cz=.93),dict(w=500,h=800)],wearing=('t_jean',) if not FINAL else ())
