import sys; sys.path.insert(0,'./g')
from _shoes import *
FINAL='final' in sys.argv; load(); CFG.update(toe=2.35,L=.060,ext=.010)
top=lambda p:p.z-(-.020-.012*ss(-.02,.05,p.y)+.016*ss(.06,.11,p.y))
CAP=lambda p:-.066-p.y+.25*(p.z+.09); CNT=lambda p:p.y-.058-.3*(p.z+.07); SX=lambda p:abs(abs(p.x)-.108)-.10*max(0,p.z+.055); STAY=lambda p:SX(p)-.029; GAP=lambda p:SX(p)-.0145; FOX=lambda p:abs(p.z+.066-.34*(p.y-.01)+.010*math.sin((p.y+.02)*38))-.0075
PN=[CAP,CNT,STAY,GAP,FOX]
main=leather('#f0338f','main',.3); sec=leather('#f4f3f1','sec',.36); wh=rubber('#f4f3f1','wh'); acc=rubber('#f0338f','acc'); tr=rubber('#c4c8d2','tr'); lin=velour('#f7a9cd','lin'); lace=cotton('#ffffff','lace'); eye=chrome('#dfe5ec','eye'); mesh_=knit('#f58bc0','mesh_',rib=700); 
u=cutlast('snk',[top],panels=PN,off=.003,mats=[main,sec,lin,mesh_],toe_h=.054)
notcap=lambda p:CAP(p)<0
region(u,lambda p:notcap(p) and CNT(p)<0 and STAY(p)>0,3)
region(u,lambda p:notcap(p) and STAY(p)<0 and GAP(p)>0 and p.y<.055,1,.0024); region(u,lambda p:notcap(p) and GAP(p)<0 and p.y<.055,2)
region(u,lambda p:CAP(p)>0,0,.0020); region(u,lambda p:CNT(p)>0,0,.0018); region(u,lambda p:FOX(p)<0 and notcap(p) and CNT(p)<0 and STAY(p)>0,1,.0022)
O=[u]; S=[]
rid=ridges(.0011,.0046,.7)
P=[(0,.0008,0),(.010,.0046,0),(.03,.0060,0),(.050,.0060,0),(.058,.0048,0,rid),(.145,.0046,0,rid),(.152,.0036,0),(.165,-.0012,0),(.18,-.0012,0),(.20,.0022,0),(.30,.0050,0),(.42,.0062,0),(.52,.0056,0),(.555,.0040,0),(.565,.0018,1),(.58,.0018,1),(.59,.0050,1),(.60,.0058,1),(.70,.0060,1),(.71,.0052,1),(.722,.0018,1),(.735,.0018,0),(.745,.0054,0),(.76,.0060,0),(.86,.0050,0),(.87,.0035,2),(.88,.0045,2,lugs(.004,.013,.42)),(.985,.0040,2,lugs(.004,.013,.42)),(1,.002,2,lugs(.004,.013,.42))]
for s in 'lr': S.append(slab('sole'+s,s,[wh,acc,tr],P,grow=.010,rim=.009))
finish(u,.003,1); O+=S; t=surf(u)
# padded collar, seams
O.append(isoline(u,lambda p:top(p)+.003,'collar',.0062,lin,lift=.0005))
O.append(isoline(u,lambda p:CAP(p)-.0,'capseam',.0012,main,lift=.0036)); O.append(isoline(u,lambda p:CAP(p)-.0045,'capst',.0008,sec,dash=(.0035,.0018),lift=.0040))
O.append(isoline(u,lambda p:STAY(p)+.003,'stst',.0008,main,dash=(.0035,.0018),lift=.0045,filt=lambda p:notcap(p) and p.y<.05))
O.append(isoline(u,lambda p:CNT(p)-.0,'cntseam',.0011,sec,lift=.003))
# puffy tongue: rides on the instep and stands above the collar
QM={s:qmax(t,s)-.003 for s in 'lr'}; print(QM)
def tongue(s):
    ax,nx=lastaxis(s); Z=Vector((0,0,1)); path=[ins(t,s,q,0,.002)[0] for q in np.linspace(QM[s]-.046,QM[s],7)]; print(s,[tuple(round(x,3) for x in p) for p in path]); e=path[-1]; up=(Z*.93-ax*.30).normalized(); path+=[e+up*k for k in (.012,.022,.032,.040)]; P_=resample(path,.004); V=[];F=[]; m=len(P_); k=28; LV=[]
    for i,p in enumerate(P_):
        v=i/(m-1); T=Vector(P_[min(m-1,i+1)]-P_[max(0,i-1)]).normalized(); nn=(T.cross(nx)).normalized(); nn=nn if nn.dot(ax)<0 else -nn; w=(.0205+.008*v)*(1-max(0,(v-.80)/.2)**2.6*.62); th=.0035+.0065*ss(.25,.7,v); th*=(1-max(0,(v-.88)/.12)**2*.55)
        for j in range(k): a=2*math.pi*j/k; cs,sn=math.cos(a),math.sin(a); u_=w*math.copysign(abs(cs)**.8,cs); V.append(Vector(p)+nx*u_+nn*(th*math.copysign(abs(sn)**.75,sn)-(abs(u_)/w)**2*.004+.002)); LV.append((u_,v))
    for i in range(m-1):
        for j in range(k): F.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
    F+= [tuple(range(k)),tuple((m-1)*k+j for j in range(k))]; o=mesh('tong'+s,V,F,[lin,main]); 
    b=o.modifiers.new('s','SUBSURF'); b.render_levels=1; b.levels=0
    # label patch
    q=int(m*.80); T=Vector(P_[q+1]-P_[q-1]).normalized(); nn=T.cross(nx).normalized(); nn=nn if nn.dot(ax)<0 else -nn; pb=box('lab',.026,.014,.004,.0016,sec); pb.data.transform(Matrix.Translation(Vector(P_[q])+nn*.0125)@Matrix((nx,-nn,T)).transposed().to_4x4()); 
    dot=ring('lb',[(Vector(P_[q])+nn*.0152,nn)],.0032,.0011,main)
    return [o,pb,dot]
for s in 'lr': O+=tongue(s)
# eyelets + fat laces + bow
W=[.0190,.0205,.0220,.0235]; E_=[]; L=[]
for s in 'lr':
    Q=[QM[s]-.046+k for k in(0,.0135,.027,.040)]; A=[[ins(t,s,q,sd*w,.0035) for sd in(-1,1)] for q,w in zip(Q,W)]; C_=[ins(t,s,q,0,.0085)[0] for q in Q]; E_+=[x for a in A for x in a]
    for i,a in enumerate(A):
        up=a[0][1]; L.append([a[0][0]-up*.002,a[0][0]+up*.003,a[0][0].lerp(C_[i],.5)+up*.0015,C_[i]+up*.001,a[1][0].lerp(C_[i],.5)+up*.0015,a[1][0]+up*.003,a[1][0]-up*.002])
        if i+1<len(A):
            for x,y,h in((0,1,.0035),(1,0,.006)): m=(C_[i]+C_[i+1])/2; L.append([a[x][0],a[x][0].lerp(m,.4)+up*h*.8,m+up*h,A[i+1][y][0].lerp(m,.4)+up*h*.8,A[i+1][y][0]])
    ax,nx=lastaxis(s); k=C_[-1]+A[-1][0][1]*.009+Vector((0,0,.002)); f=-ax; Z=Vector((0,0,1))
    for sd,l,dr in((-1,.030,.012),(1,.034,.018)): L.append([k,k+nx*sd*l*.45+Z*.010+f*.006,k+nx*sd*l*.95+Z*.004+f*.007,k+nx*sd*l-Z*dr*.6+f*.006,k+nx*sd*l*.55-Z*dr*.55+f*.007,k])
    for sd,l,dr in((-1,.020,.030),(1,.016,.036)): L.append([k,k+nx*sd*l*.5-Z*dr*.3+f*.007,k+nx*sd*l-Z*dr*.7+f*.009,k+nx*sd*(l+.003)-Z*dr+f*.010])
    L.append([k-Z*.004+f*.003,k+f*.006,k+Z*.004+f*.003])
O.append(ring('eyel',E_,.0036,.0013,eye)); O.append(tubes(L,'lace',.0024,lace,smooth=3))
bodymask(lambda p:p.z<-.058)
def V(k,a,b,sl,lc,tn,mm,tt): return {'main':leather(a,k+'m',.3),'sec':leather(b,k+'s',.36),'acc':rubber(b if k!='pink' else a,k+'a'),'wh':rubber(sl,k+'w'),'lin':velour(lc,k+'l'),'mesh_':knit(mm,k+'k',rib=700),'tr':rubber(tt,k+'t'),'lace':cotton(tn,k+'c')}
VS=swap([o for o in O if o.type in('MESH','CURVE')],{'pink':{},'putih':V('putih','#ffffff','#38bdf8','#fbfcfd','#bfe6fb','#ffffff','#e4ebf0','#38bdf8'),'hitam':V('hitam','#141416','#a6ff3d','#1b1b1e','#2a2a2e','#a6ff3d','#2c2d31','#0f0f10')})
if FINAL: final(O,'s_sneak',VS)
else:
    save(O,'s_sneak'); close(O,'s_sneak')
    if 'all' in sys.argv:
        for k in('putih','hitam'): VS[k](); close(O,'s_sneak_'+k)
