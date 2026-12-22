import sys; sys.path.insert(0,'./g')
from _shoes import *
FINAL='final' in sys.argv; load(); CFG.update(toe=2.5,L=.060,ext=.012)
TOP=.232; top=lambda p:p.z-(TOP+.008*math.cos(theta(p)))
CAP=lambda p:-.060-p.y+.25*(p.z+.09); CNT=lambda p:p.y-.066-.3*(p.z+.07); SIDE=lambda p:abs(theta(p))-1.15 if p.z>-.03 else abs(abs(p.x)-.106)-.030-.02*ss(-.03,-.07,p.z)
blk=leather('#17171b','blk',.27,.16); sol=rubber('#141418','sol'); pip=vinyl('#d2478a','pip',rough=.25); met=chrome('#e3e8ee','met',.12); strp=leather('#1d1d22','strp',.22,.08); hole=rubber('#050506','hole')
u=cutlast('bkl',[top],panels=[CAP,CNT],off=.003,mats=[blk],toe_h=.058,calf=.32,leg=.006)
n1=snoise(3,(1,2,3)); n2=snoise(8,(1,2,3))
def pf(p):
    th=theta(p); k=ss(-.05,.03,p.z); w=.007*k+.005*ss(.05,.22,p.z)          # stiff shaft stands off the leg, wider at the top
    f=0
    for z0,a,wd,ph,nn in((.004,.0032,.010,.4,n1),(.040,.0024,.010,1.9,n2),(.115,.0018,.013,3.1,n1)): f+=a*math.exp(-((p.z-z0-.012*nn(th+ph))/wd)**2)*(.6+.4*math.cos(th-ph*.4))
    return w+f*k
disp(u,pf); region(u,lambda p:CAP(p)>0,0,.0022); region(u,lambda p:CNT(p)>0 and p.z<.02,0,.0018)
O=[u]; ST=[]
SZ=[(-.040,.62,.0125),(.030,.05,.0130),(.098,-.04,.0130),(.166,.05,.0130)]
for i,(z0,sl,w) in enumerate(SZ):
    if i==0: f=lambda p,z0=z0,w=w:abs((p.z+.040)+(p.y+.022))*.707-w
    else: f=lambda p,z0=z0,sl=sl,w=w:abs(p.z-z0-sl*.3*(p.x-math.copysign(.104,p.x)))-w
    b=band(u,[f],strp,.0042+.0006*(i==0),f'str{i}'); ST.append(b)
finish(u,.003,1); [finish(b,.0030,1) for b in ST]; O+=ST; t=surf(u)
LUG=lugs(.0060,.021,.46); GR=lambda i,d:-.0012*(max(0,math.cos(d/.0105*2*math.pi))**6)
P=[(0,.0010,0),(.012,.0060,0),(.03,.0082,0),(.075,.0085,0),(.095,.0068,0),(.10,.0012,1),(.115,.0010,1),(.135,.0012,0),(.14,.0040,0,GR),(.30,.0056,0,GR),(.46,.0062,0,GR),(.50,.0062,0),(.51,.0040,0),(.525,.0040,0),(.535,.0078,0),(.57,.0080,0),(.59,.0078,0,LUG),(.80,.0082,0,LUG),(.96,.0084,0,LUG),(1,.0064,0,LUG)]
for s in 'lr': O.append(slab('sole'+s,s,[sol,pip],P,grow=.011,rim=.008,n=460,spring=.010))
O.append(welt('wst','lr',pip,.0010,.011,.0050,lambda s,x,y,z,f:z+.0082,dash=(.005,.0028)))
O.append(isoline(u,lambda p:top(p)+.002,'topp',.0032,pip,lift=.0008)); O.append(isoline(u,CAP,'capp',.0019,pip,lift=.0030)); O.append(isoline(u,CNT,'cntp',.0017,pip,lift=.0028,filt=lambda p:p.z<.02))
# piped front seams that run up the shaft
L=[]
for s in 'lr':
    sg=1 if s=='l' else -1
    for wx in(-.95,.95): th=facing(s,wx); L.append([sp(t,s,th+.10*math.sin(z*9),z,.0008)[0] for z in np.linspace(.226,-.004,30)])
O.append(tubes(L,'shp',.0017,pip,smooth=2))
BK=[]
for s in 'lr':
    sg=1 if s=='l' else -1; up=(bonemat('calf_'+s).to_3x3()@Vector((0,0,1))).normalized()
    for i,(z0,sl,w) in enumerate(SZ):
        ts=surf(ST[i])
        if i==0:
            c,ax,nx,a0,a1=frame(s); l,n=None,None
            for q in np.linspace(-.10,.06,161):
                l,n=ins(ts,s,q,.0,.0); 
                if l is not None: q0=q; break
            q1=q0; pl=l
            for q in np.arange(q0,.08,.0005):
                l,n=ins(ts,s,q,.0,.0)
                if l is None or (l-pl).length>.004: break
                q1=q; pl=l
            print('strap0',s,q0,q1); wu=.006*sg; l,n=ins(ts,s,(q0+q1)/2,wu,.0014); upv=(Vector((ax[0],ax[1],0))+Vector((0,0,1))).normalized()
        else: l,n=sp(ts,s,facing(s,sg*.18),z0+sl*.3*.0,.0014); upv=up
        if l is None: print('no buckle',s,i); continue
        BK+=buckle(l,n,upv,.027,.0335,met,r=.0025,keeper=-sg*.0265)
        Y=(upv-n*upv.dot(n)).normalized(); X=Y.cross(n).normalized(); hs=[]
        for k in(.024,.034): 
            q=l+X*sg*k; h_,nn,_,_=ts.find_nearest(q); hs.append((h_+nn*.0004,nn if nn.dot(n)>0 else -nn))
        BK.append(ring('ho',hs,.0022,.0009,met))
O+=BK
bodymask(lambda p:p.z<.20)
def V(k,a,b,sl,st,h): return {'blk':leather(a,k+'b',.27,.16),'strp':leather(st,k+'s',.22,.08),'sol':rubber(sl,k+'o'),'pip':vinyl(b,k+'p',rough=.25)}
VS=swap(O,{'hitam':{},'putih':V('putih','#e4eaf0','#4aa8ff','#cbd5e0','#f1f4f8',0)})
run('s_buckle',O,VS,FINAL,h=760,w=620,scale=.60,cz=-.01)
