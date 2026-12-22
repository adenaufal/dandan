"""Butterfly choker: fine snake chain with 3 butterflies, plus a longer chain with a drop pendant."""
import sys; sys.path.insert(0,'./g')
from _acc import *
load()
def mk(k,c,w,g): return [y2k(c,'m'+k,.10,dark=.20),y2k(w,'w'+k,.18,dark=.62),gem(g,'g'+k),gem('#ffffff','d'+k),y2k(c,'c'+k,.14,.26)]
S={'perak':mk('p','#e2e8f0','#c0c7d1','#5fc4ff'),'emas':mk('e','#f3c777','#e3b768','#ff6fa8')}; s=S['perak']; O=[]
P,N=girth((.018,.045,1.532),(.02,-.34,1),lambda r:(np.abs(r[:,0])<.09)&(r[:,2]>1.47)&(r[:,2]<1.60),.0048,step=.003,smooth=8)
Q=[Vector(p) for p in P]+[Vector(P[0])]; O.append(tubes([Q],'snake',.0026,s[4],smooth=1)); pts=resample(Q,.0092); O.append(balls('bead',[(p,.0040,0) for p in pts],[s[0]],12,8))
def atang(d): a=np.degrees(np.arctan2(P[:,0]-.018,-(P[:,1]-.045))); i=int(np.argmin(np.abs(a-d))); return Vector(P[i]),Vector(N[i])
for d,w,spin,dz in((3,.052,-5,.000),(-47,.038,9,-.001),(50,.037,-12,.002)):
    p,n=atang(d); n=(n+Vector((0,-.45,.0))).normalized(); B=butterfly('bf',w,s[1],s[0],h=.085,fold=22,gm=s[2]); xf(B,frame(p+n*.0065+Vector((0,0,dz)),n,spin)); O+=B
# long chain and pendant
zb=1.372; st=strand(zb,.051,1.506,off=.010,k=1.75,over=.05); O.append(chain('long',st,.0094,.0068,.00145,s[4])); i=int(np.argmin(st[:,2])); p=Vector(st[i]); 
O.append(tubes([[p+Vector((.0045*math.cos(a),-.0005,-.0045+.0052*math.sin(a))) for a in np.linspace(0,2*pi,26)]],'jump',.0013,s[0],smooth=0))
B=butterfly('pf',.034,s[1],s[0],h=.09,fold=18,gm=s[2]); xf(B,pose((p.x,p.y-.009,p.z-.020),(8,4,0))); O+=B
dp=catmull([(0,.019),(.0075,.004),(.0092,-.006),(0,-.0145),(-.0092,-.006),(-.0075,.004)],8); dr=shape('setting',[dp*1.18,dp*.86],.0056,.0015,s[0]); gg=puff('drop',dp*.92,.0052,s[2],(0,-.004),rings=7,p=1.5); 
for o in(dr,gg): xf(o,pose((p.x+.001,p.y-.012,p.z-.052),(4,2,0))); O.append(o)
O.append(tubes([[p+Vector((.0005,-.010,-.026)),p+Vector((.001,-.012,-.034))]],'lk',.0016,s[0],smooth=0))
for sx,k in((-1,.36),(1,.33)): # tiny stations on the long chain
    j=int(len(st)*(.5+sx*k*.5)); O.append(balls('sta',[(st[j],.0043,0)],[s[2]]))
run(O,'a_choker',{k:swapper(S,k,O) for k in S},[dict(w=700,h=640,scale=.34,cx=.015,cz=1.45),dict(w=500,h=800)])
