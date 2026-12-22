"""Plastic bead stack: 5 strands (rounds, stars, gumballs, chain links, hearts) and 4 bracelets on her left wrist."""
import sys; sys.path.insert(0,'./g')
from _acc import *
load(); PC={'pelangi':['#ff2f78','#ffdc3c','#35c853','#2aa6ff','#ff7419','#a457ff'],'biru':['#1f7dff','#7fd0ff','#e9f8ff','#1fc3d6','#3650d8','#b9e6ff']}
S={k:[candy(c,f'{k}{i}') for i,c in enumerate(v)]+[pearl('#fff6ee','w'+k),plastic(v[0],'p0'+k),plastic(v[1],'p1'+k),plastic(v[3],'p3'+k),cotton('#ffffff','cord'+k)] for k,v in PC.items()}; s=S['pelangi']; W_,CD=s[6],s[10]; O=[]; rng=random.Random(3)
def round_(P,r,seq,gap=1.96): Q=resample(P,r*gap); O.append(balls('rd',[(p,r,seq[i%len(seq)]) for i,p in enumerate(Q)],s[:7]))
def cord(P): O.append(tubes([P],'cord',.0012,CD,smooth=0))
def nrm(P,i): t=Vector(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); return t
# 1 short: seed rounds
P=strand(1.452,.054,1.496,.011,1.6,.02); round_(P,.0062,[0,0,1,1,2,2,3,3,4,4,5,5])
# 2 stars with white spacers
P=strand(1.412,.058,1.493,.013,1.8,.03,skew=.004,bulge=.06); cord(P); Q=resample(P,.0135)
for i,p in enumerate(Q):
    if i%2: O.append(balls('sp',[(p,.0046,6)],s[:7],14,9)); continue
    t=nrm(Q,i); n=Vector((p[0]*1.2,-1,.15)).normalized(); o=puff('sb',star(.0225,5,.52),.0052,s[7+(i//2)%3],rings=6,p=1.8,back=.8); xf(o,frame(p,n,rng.uniform(-30,30))); O.append(o)
# 3 gumballs
P=strand(1.362,.061,1.490,.017,2.0,.05,skew=-.005,bulge=.16); cord(P); round_(P,.0108,[1,4,0,5,3,2])
# 4 plastic chain links
P=strand(1.300,.064,1.488,.017,2.1,.09,skew=.008,bulge=.24); O.append(chain('links',P,.0265,.0185,.0031,[s[7],s[8],s[9],W_],mi=lambda i:[0,3,1,3,2,3][i%6],step=.70,res=9))
# 5 long: big and small, hearts, one star pendant
P=strand(1.222,.067,1.486,.021,2.2,.15,skew=-.006,bulge=.34); cord(P); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; pat=[('b',.0130,3),('s',.0050,6),('s',.0070,1),('s',.0050,6),('h',.0120,0),('s',.0050,6),('s',.0070,2),('s',.0050,6),('b',.0130,5),('s',.0050,6),('s',.0070,4),('s',.0050,6)]
mid=d[int(np.argmin(P[:,2]))]
for sd in(1,-1):
    q=.0135; i=0
    while 0<mid+sd*q<d[-1]:
        k,r,c=pat[i%len(pat)]; q+=r; p=Vector([np.interp(mid+sd*q,d,P[:,a]) for a in range(3)])
        if k=='h': o=puff('hb',heart(.030),.0072,s[7+(i//12)%3],(0,.001),rings=7,back=.8); xf(o,frame(p,(p.x*1.5,-1,.1),rng.uniform(-22,22))); O.append(o)
        else: O.append(balls('lb',[(p,r,c)],s[:7]))
        q+=r; i+=1
p=Vector(P[int(np.argmin(P[:,2]))]); O.append(balls('pb',[(p,.0105,1)],s[:7])); o=puff('pend',star(.050,5,.50),.0105,s[7],rings=9,p=1.7,back=.7); xf(o,frame(p+Vector((.002,-.004,-.038)),(.1,-1,.05),9)); O.append(o); O.append(tubes([[p+Vector((.001,-.002,-.008)),p+Vector((.002,-.004,-.020))]],'pc',.0018,W_,smooth=0))
# bracelets
a,b=Vector((.196,.057,1.173)),Vector((.276,-.005,.964)); ax=(b-a).normalized(); sel=lambda r:(r[:,0]>.36)&(r[:,0]<.66)
def ring(f,off,tx,ty): P,N=girth(a.lerp(b,f),ax+Vector((tx,ty,0)),sel,off,step=.002,smooth=6); return np.vstack([P,P[:1]])
P=ring(.945,.0070,.10,-.10); round_(P,.0078,[3,6,0,6,1,6]); P=ring(.862,.0095,-.12,.05); round_(P,.0098,[4,2,5,1,0,3]); P=ring(.785,.0060,.06,.12); O.append(chain('bl',P,.0205,.0145,.0025,[s[7],s[8],s[9],W_],mi=lambda i:[3,0,3,1,3,2][i%6],step=.70,res=8))
P=ring(.715,.0050,-.08,-.10); O.append(tubes([P],'bangle',.0052,s[9],smooth=0))
run(O,'a_beads',{k:swapper(S,k,O) for k in S},[dict(w=700,h=700,scale=.62,cx=.07,cz=1.26),dict(w=700,h=640,scale=.36,cx=.015,cz=1.40),dict(w=500,h=800)])
