import sys; sys.path.insert(0,'./g')
from _shoes import *
FINAL='final' in sys.argv; load(); CFG.update(toe=2.25,L=.064,ext=.012)
top=lambda p:p.z-.222
SX=lambda p:abs(p.x)-.106
VAMP=lambda p:p.z+.052-1.05*(p.y-.004)+6.*SX(p)**2 if p.y<.05 else .03      # tongue-shaped vamp seam over the instep
CNT=lambda p:p.y-.060-.3*(p.z+.07)
sue=suede('#c79a6b','sue'); sue2=suede('#b98a5a','sue2'); fle=velour('#f2e3cc','fle'); fm=furmat('fm','#eccf9f','#fff0d2'); sol=rubber('#ead9bd','sol'); out=rubber('#7a5a3c','out'); th=cotton('#8a6238','th')
u=cutlast('fb',[top],panels=[VAMP,CNT],off=.004,mats=[sue,sue2],toe_h=.062,calf=.32,leg=.007,rnd=1.3)
n1=snoise(21,(1,2,3)); n2=snoise(33,(1,2,3)); n3=snoise(41,(1,2))
C_=[(-.006,.0065,.0105,n1,.2),(.028,.0085,.0125,n2,.9),(.064,.0090,.0130,n3,2.1),(.102,.0078,.0135,n1,3.3),(.142,.0060,.0140,n2,4.4),(.182,.0042,.0130,n3,5.0)]
def pf(p):
    t_=theta(p); k=ss(-.055,.005,p.z); w=.010*k+.004*ss(.04,.20,p.z)
    f=1.45*sum(a*(.70+.45*nn(t_*1+ph*2))*math.exp(-abs((p.z-z0-.013*nn(t_+ph)-.007*math.cos(t_+ph*.5))/wd)**2.2) for z0,a,wd,nn,ph in C_)
    return w+f*ss(-.045,-.01,p.z)
disp(u,pf); region(u,lambda p:CNT(p)>0 and p.z<.0,1,.0016); region(u,lambda p:VAMP(p)<0 and p.y<.05,0,.0014)
finish(u,.0035,1); t=surf(u); O=[u]
# exterior seam ridges
O.append(isoline(u,VAMP,'vamp',.0024,sue2,lift=.0022,filt=lambda p:p.y<.045)); O.append(isoline(u,lambda p:VAMP(p)+.0062,'vst',.0009,th,dash=(.0042,.0024),lift=.0044,filt=lambda p:p.y<.04)); O.append(isoline(u,CNT,'cnt',.0022,sue2,lift=.0026,filt=lambda p:p.z<.0))
L=[];K=[]
for s in 'lr':
    for wx in(-1.05,1.0):
        a=facing(s,wx); L.append([sp(t,s,a+.05*math.sin(z*17),z,.0010)[0] for z in np.linspace(.212,-.008,60)])
        for d in(-.13,.13): K.append([sp(t,s,a+d+.05*math.sin(z*17),z,.0010)[0] for z in np.linspace(.210,.0,60)])
O.append(tubes(L,'sr',.0026,sue2,smooth=2)); O.append(tubes(K,'ss',.0008,th,dash=(.0042,.0024),smooth=2))
# fleece cuff
nn=snoise(4,(1,2,3))
def cuff(s):
    def f(a,v):
        ph=math.pi*1.25*(v)-.35; z=.232+.020*math.cos(ph)+.003*nn(a)-.004*math.cos(a); return z,.0165+.0125*math.sin(max(0,min(math.pi,ph)))-.010*(1 if ph<0 else 0)*min(1,-ph/.35 if ph<0 else 0)
    c=sleeve('cuff'+s,s,f,72,18,{'calf_'+s:1}); c.data.materials.append(fle); return c
CF=[cuff(s) for s in 'lr']; O+=CF
for i,c in enumerate(CF): O.append(fur('fur'+str(i),c,lambda p:p.y<c.data.vertices[0].co.y+.02,26000,.019,fm,seed=5+i,clumps=520,r0=.0008,droop=.45,curl=.42))
RP=lambda i,d:.0007*math.cos(d/.0058*2*math.pi)
P=[(0,.0010,0),(.02,.0046,0),(.05,.0058,0),(.10,.0050,0),(.115,.0030,0),(.13,.0044,0,RP),(.45,.0062,0,RP),(.80,.0052,0,RP),(.835,.0050,0),(.845,.0024,1),(.86,.0024,1),(.87,.0060,1),(.98,.0058,1),(1,.0040,1)]
for s in 'lr': O.append(slab('sole'+s,s,[sol,out],P,grow=.012,rim=.008,spring=.008))
O.append(welt('wst','lr',th,.0011,.012,.0062,lambda s,x,y,z,f:z+.0045-.004,dash=(.006,.0034)))
bodymask(lambda p:p.z<.19)
def V(k,a,b,fl,f0,f1,so,ou,t_): return {'sue':suede(a,k+'a'),'sue2':suede(b,k+'b'),'fle':velour(fl,k+'f'),'fm':furmat(k+'fm',f0,f1),'sol':rubber(so,k+'s'),'out':rubber(ou,k+'o'),'th':cotton(t_,k+'t')}
VS=swap(O,{'cokelat':{},'pink':V('pink','#f4a8c6','#ec90b5','#fff3f7','#fbdde8','#fffcfd','#fbe6ee','#d9678f','#cf5f8c'),'gelap':V('gelap','#3b2b25','#2f211c','#d9c6ae','#b89c7c','#f3e7d3','#54413a','#1d1512','#a07a55')})
run('s_fur',O,VS,FINAL,h=760,w=620,scale=.60,cz=-.01)
