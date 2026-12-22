import sys; sys.path.insert(0,'./g')
from _shoes import *
FINAL='final' in sys.argv; load(); CFG.update(toe=2.1,L=.070,ext=.012)
SX=lambda p:abs(p.x)-.106
top=lambda p:p.z-(lerp(.10,-.066,ss(-.066+16*SX(p)**2,-.050+16*SX(p)**2,p.y))+.030*ss(.05,.11,p.y))
pat=vinyl('#cf3241','pat',rough=.16); lin=leather('#f3e2cd','lin',.45); rand=rubber('#f6efe2','rand'); sol=vinyl('#cf3241','sol',rough=.2); out=rubber('#5a2a22','out'); met=chrome('#f0d9a0','met',.12); hol=rubber('#5e0f18','hol'); th=cotton('#ffd9d2','th')
u=cutlast('ts',[top],off=.0035,mats=[pat],toe_h=.050,leg=.003); SL=[]
# T-bar and ankle strap from a tighter last
v=cutlast('tb',[lambda p:p.z-.06],off=.0036,toe_h=.046,leg=.001,grow=.005,rnd=.8)
AZ=lambda p:p.z-(-.002+.10*(p.y-.05)); bar=band(v,[lambda p:abs(SX(p))-.0070,lambda p:p.y-.055,lambda p:AZ(p)-.004,lambda p:-(p.y+.070)],pat,.0012,'bar'); ank=band(v,[lambda p:abs(AZ(p))-.0078],pat,.0024,'ank')
bpy.data.objects.remove(v); [finish(o,.0026,1) for o in(u,bar,ank)]; O=[u,bar,ank]; t=surf(u); ta=surf(ank)
O.append(isoline(u,lambda p:top(p)+.0015,'bind',.0021,sol,lift=.0010)); O.append(isoline(u,lambda p:top(p)+.0095,'st',.0008,th,dash=(.0036,.002),lift=.0036))
# punched flower-arc on the vamp
C_=[]
for s in 'lr':
    qm=qmax(t,s)
    for k in range(-3,4):
        l0=ins(t,s,qm-.004,0)[0]; l,n=front(t,l0.x+k*.0098,l0.z-.0125-.0010*k*k)
        if l is not None: C_.append((l,n))
O.append(stones('dots',C_,.0032,hol)); O.append(ring('dr',C_,.0036,.0010,th))
P=[(0,-.001,0),(.012,.0010,0),(.03,.0034,0),(.085,.0036,0),(.10,.0008,0),(.115,.0010,1),(.14,.0026,1),(.45,.0040,1),(.86,.0036,1),(.885,.0016,2),(.90,.0036,2),(.985,.0034,2),(1,.0014,2)]
for s in 'lr':
    O.append(slab('plat'+s,s,[rand,sol,out],P,grow=.0095,rim=.006,bot=arch(.42,.60,.11),spring=.008,capslot=0)); O.append(block('heel'+s,s,[sol,out],f0=.65,grow=.006,k1=1.04,wst=.10,rim=-.003))
O.append(welt('rs','lr',hol,.0008,.0095,.0036,lambda s,x,y,z,f:z+.0005,dash=(.004,.0024)))
for s in 'lr':
    sg=1 if s=='l' else -1; up=(bonemat('calf_'+s).to_3x3()@Vector((0,0,1))).normalized(); a=facing(s,sg*.55); l,n=None,None
    for z in np.linspace(.02,-.02,41):
        c,d=sp(ta,s,a,z); h_=ta.find_nearest(c); cx_,cy_,_=leg(s)(0,z); ctr=bonemat('calf_'+s)@Vector((cx_,cy_,z))
        if h_[3] is not None and h_[3]<1e-4 and (c-ctr).dot(d)>.012 and (l is None or (c-l).length<.02): l,n=(c,d) if l is None else (l,n); l1=c
    if l is None: print('no ankle hit',s); continue
    l=(l+l1)/2; print('buckle',s,l,n); O+=buckle(l,n,up,.017,.0225,met,r=.0019,keeper=-sg*.0165)
    # loop where the T-bar meets the strap
    a=facing(s,0); 
bodymask(lambda p:p.y<-.066 and p.z<-.05)
def V(k,a,l_,ra,o,m,h,t_): return {'pat':vinyl(a,k+'a',rough=.16),'sol':vinyl(a,k+'s',rough=.2),'rand':rubber(ra,k+'r'),'out':rubber(o,k+'o'),'met':chrome(m,k+'m',.12),'hol':rubber(h,k+'h'),'th':cotton(t_,k+'t')}
VS=swap(O,{'merah':{},'hitam':V('hitam','#1c1c1c','#ddd','#e9e4da','#3a3a3d','#e5e9ee','#000000','#d8d8d8'),'kuning':V('kuning','#f0c23c','#fff','#fff6df','#8a5a22','#e5e9ee','#7a4a10','#fff3cf')})
run('s_tstrap',O,VS,FINAL)
