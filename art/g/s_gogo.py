import sys; sys.path.insert(0,'./g')
from _shoes import *
FINAL='final' in sys.argv; load(); CFG.update(toe=2.9,L=.052,ext=.010)
top=lambda p:p.z-(.408+.016*math.cos(theta(p)))
VAMP=lambda p:p.z+.030-.75*(p.y-.012) if p.y<.07 else .03
vin=vinyl('#e8edf3','vin',rough=.09); sol=plastic('#d5dde6','sol',rough=.16); edge=vinyl('#b9c4d1','edge',rough=.2); met=chrome('#dfe5ec','met',.1); tape=cotton('#e2e7ee','tape'); out=rubber('#9aa3b0','out')
u=cutlast('gg',[top],panels=[VAMP],off=.003,mats=[vin],toe_h=.052,calf=.50,leg=.005)
n1=snoise(5,(1,2,3)); n2=snoise(9,(1,2,3)); n3=snoise(14,(1,2))
C_=[(-.012,.0040,.0060,n1,.0),(.006,.0052,.0062,n2,.6),(.024,.0048,.0066,n1,2.2),(.044,.0036,.0075,n3,1.0),(.066,.0024,.009,n2,3.0),(.10,.0014,.012,n1,4.0)]
def pf(p):
    th=theta(p); k=ss(-.05,.0,p.z); w=.0035*k+.0065*ss(.06,.38,p.z)+.003*ss(.34,.41,p.z)
    f=1.7*sum(a*math.exp(-abs((p.z-z0-.010*nn(th+ph)-.006*math.cos(th))/wd)**1.7)*(.75+.35*math.cos(2*th+ph)) for z0,a,wd,nn,ph in C_)
    f+=.0032*math.exp(-((p.z-.30-.03*math.sin(th+1))/.012)**2)+.0028*math.exp(-((p.z-.22+.03*math.sin(th))/.014)**2)
    return w+f*ss(-.045,-.015,p.z)
disp(u,pf); finish(u,.003,1); t=surf(u); O=[u]
P=[(0,.0004,0),(.02,.0034,0),(.05,.0042,0),(.12,.0040,0),(.14,.0014,1),(.165,.0012,1),(.185,.0036,0),(.40,.0052,0),(.70,.0050,0),(.885,.0038,0),(.90,.0010,2),(.915,.0010,2),(.925,.0044,2),(.985,.0042,2),(1,.002,2)]
for s in 'lr':
    O.append(slab('plat'+s,s,[sol,edge,out],P,grow=.010,rim=.006,bot=arch(.44,.62,.115),spring=.007)); O.append(block('heel'+s,s,[vin,out],f0=.66,grow=.007,k1=1.0,wst=.10,rim=-.004))
O.append(isoline(u,lambda p:top(p)+.002,'bind',.0030,edge,lift=.0004)); O.append(isoline(u,lambda p:top(p)+.013,'bst',.0008,tape,dash=(.0045,.0022),lift=.0034))
O.append(isoline(u,VAMP,'vseam',.0014,edge,lift=.0030,filt=lambda p:p.y<.06)); O.append(isoline(u,lambda p:VAMP(p)+.006,'vst',.0007,tape,dash=(.0035,.0018),lift=.0034,filt=lambda p:p.y<.05))
L=[]
for s in 'lr':
    sg=1 if s=='l' else -1; a=facing(s,-sg*1.15); Z,Pz,X=zipper(t,s,[(a+.05*math.sin(z*8),z) for z in np.linspace(.392,.020,70)],met,tape); O+=Z
    p,n=Pz[3]; D=(Pz[8][0]-Pz[3][0]).normalized(); x=X[3]; O+=[frameplate('pull',p+D*.017+n*.004,x,D,.0095,.024,.0017,met,.5)]; b=box('sl',.010,.012,.006,.0025,met); b.data.transform(Matrix.Translation(p+n*.003)@Matrix((x,-n,-D)).transposed().to_4x4()); O.append(b)
    # long front shaping seam
    a=facing(s,sg*.62); L.append([sp(t,s,a,z,.0004)[0] for z in np.linspace(.40,.060,60)])
O.append(tubes(L,'fs',.0012,edge,smooth=3))
bodymask(lambda p:p.z<.36)
def V(k,a,b,e,ti,m=0): return {'vin':vinyl(a,k+'v',m,.10 if not m else .16),'sol':plastic(b,k+'s',rough=.18) if not m else foil(b,k+'s',.2),'edge':vinyl(e,k+'e',m,rough=.2),'tape':cotton(ti,k+'t')}
VS=swap(O,{'putih':{},'pink':V('pink','#f08fb8','#f3a9c8','#ea7fac','#fde3ee'),'perak':V('perak','#e6ebf1','#dfe6ee','#8d99a8','#eef2f6',.62)})
run('s_gogo',O,VS,FINAL,h=900,w=560,scale=.80,cz=.09)
