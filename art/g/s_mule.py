import sys; sys.path.insert(0,'./g')
from _shoes import *
import _shoes
FINAL='final' in sys.argv; load(); CFG.update(toe=4.6,L=.036,ext=.012); _shoes.DROP.update(l=0.)
clr=clearpvc('#ddf2ff','clr',.16,.85); edg=clearpvc('#bfe4fb','edg',.75,.95); pl=vinyl('#ddf2ff','pl',rough=.12); gl=glitter('#c0c7d1','gl'); met=chrome('#dfe5ec','met',.1); out=rubber('#8f9aa8','out'); thr=cotton('#9fcdea','thr'); gm=gem('#bfe6ff','gm')
# clear vamp band, cut from a last that stands off the toes
B0=lambda p:p.y-(-.034); B1=lambda p:-(p.y+.106); FL=lambda p:-(p.z+.118)
b=cutlast('bandv',[B0,B1],off=.0045,mats=[clr],toe_h=.044,grow=.0085)
bm=bmesh.new(); bm.from_mesh(b.data); bm.normal_update(); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.normal.z<-.35],context='FACES'); bm.to_mesh(b.data); bm.free()
finish(b,.0028,1); O=[b]
for f,nm in((B0,'e0'),(B1,'e1')): O.append(isoline(b,lambda p,f=f:f(p)+.002,nm,.0027,edg,lift=.0012)); 
O.append(isoline(b,lambda p:B0(p)+.0075,'st0',.0008,thr,dash=(.004,.0022),lift=.0034)); O.append(isoline(b,lambda p:B1(p)+.0075,'st1',.0008,thr,dash=(.004,.0022),lift=.0034))
P=[(0,-.0012,0),(.012,.0012,0),(.03,.0030,0),(.10,.0032,0),(.115,.0006,2),(.13,.0006,1),(.142,.0036,1),(.215,.0038,1),(.23,.0008,2),(.243,.0008,0),(.255,.0036,0),(.50,.0044,0),(.515,.0014,2),(.525,.0014,1),(.535,.0042,1),(.64,.0042,1),(.65,.0014,2),(.66,.0014,0),(.67,.0044,0),(.86,.0040,0),(.88,.0018,3),(.895,.0034,3),(.98,.0034,3),(1,.0014,3)]
for s in 'lr':
    O.append(slab('plat'+s,s,[pl,gl,met,out],P,grow=.0095,rim=-.0005,bot=arch(.42,.60,.10),spring=.003,capslot=1))
    O.append(block('heel'+s,s,[gl,out,met],f0=.67,grow=.006,k1=1.02,wst=.06,rim=-.006,rows=((0,0,0),(.03,.0006,0),(.90,.0006,2),(.915,.0014,2),(.935,.0014,1),(.99,.0008,1),(1,-.0008,1))))
# jewel buckle on the band
t=surf(b); PT=[]
for s in 'lr':
    c,ax,nx,a0,a1=frame(s); V_,r_=None,None; best=None
    for q in np.linspace(-.075,.02,90):
        l,n=ins(t,s,q,0,.0)
        if l is not None: best=(l,n) if best is None else best; last_=(l,n)
    if best is None: print('no band hit'); continue
    l=best[0].lerp(last_[0],.42); l,n,_,_=t.find_nearest(l); n=n if n.z>0 else -n; X=Vector((nx[0],nx[1],0)); Y=n.cross(X).normalized(); PT.append((l,n,X,Y))
    n2=(n*.55+Vector((0,-1,.25)).normalized()).normalized(); up=n2.cross(X).normalized(); up=up if up.z>0 else -up; cx=l+n*.0075; X2=up.cross(n2).normalized()
    O.append(stones('js',[(cx+(X2*math.cos(k)+up*math.sin(k))*.0082,n2) for k in [i*2*math.pi/5+math.pi/2 for i in range(5)]],.0052,gm)); O.append(stones('jc',[(cx+n2*.0012,n2)],.0042,met)); O.append(ring('jr',[(cx-n2*.0008,n2)],.0084,.0022,met))
def V(k,c,e,p,g,m,o,t_,j): return {'clr':clearpvc(c,k+'c',.16,.85),'edg':clearpvc(e,k+'e',.75,.95),'pl':vinyl(p,k+'p',rough=.12),'gl':glitter(g,k+'g'),'met':chrome(m,k+'m',.1),'out':rubber(o,k+'o'),'thr':cotton(t_,k+'t'),'gm':gem(j,k+'j')}
VS=swap(O,{'biru':{},'pink':V('pink','#ffd3e6','#ffb0d2','#ffd3e6','#e7b84f','#f0c869','#b98a35','#f07fb2','#ff8fc4')})
run('s_mule',O,VS,FINAL)
