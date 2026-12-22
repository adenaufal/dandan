"""Hanky halter. ./run.sh g/t_halter.py [-- all | -- final]"""
import sys; sys.path.insert(0,'./g')
from _tara import *
load(); T=Torso(); Q=T.field(.75,.30); PT=.10     # PT: the point sits a little to her left
AX=.066
def top(a):
    b=abs(math.remainder(a,TAU)); x=b/.50            # .50 rad = strap anchor
    if x<1: return 1.418-.034*math.cos(x*math.pi/2)**1.3
    return 1.418-(1.418-1.285)*ss(1,2.35,x)-.02*ss(2.2,4.5,x)
def hem(a):
    b=abs(math.remainder(a-PT,TAU)); return 1.040+min(b,1.45)*.098+.004*math.sin(3*a)
def f(u,v):
    a=(u+.5)*TAU; z=lerp(top(a),hem(a),v); b=math.remainder(a,TAU)
    cow=.030*math.exp(-(b/.34)**2)*math.exp(-((v-.10)/.16)**2); fre=.020*math.exp(-((b-PT)/.75)**2)*ss(.45,1,v)
    fl=.007*ss(.4,1,v)*math.sin(6.3*(b-PT)+.8)*math.exp(-(b/1.5)**4)
    x,y,z=T.p(Q,a,z,.007+cow+fre+fl); return x,y,z-.012*math.exp(-(b/.34)**2)*(1-v)**3
nu,nv=144,61; o=grid('halter',f,nu,nv)
def pin(p):
    b=math.atan2(p.x,-(p.y-CY)); t=top(b); return max(ss(.022,.008,abs(abs(b)-.50)*.11+max(0,t-p.z)*.8), ss(1.35,1.7,abs(b)))
sim(o,pin,frames=34,shrink=-.045,bend=.06,stiff=14,mass=.28,gap=.004); unclip(o,.0045)
def ck(u,v,P,N):    # cowl: hanging folds between the two anchors, plus pulls from them
    b=(u-.5)*TAU; w=np.exp(-(b/.40)**4); s=v*.36+.030*(1-(b/.50)**2)*0; dip=v*.38-.052*np.clip(1-(b/.52)**2,0,1); 
    c=w*.0062*np.sin((dip+.050)/.030*TAU+.6*np.sin(b*3))*np.exp(-((dip-.004)/.060)**2)
    pull=0
    for sg in(-1,1):
        db=b-sg*.50; r=np.hypot(db*.13,v*.36); an=np.arctan2(db*.13,v*.36+1e-4); pull=pull+.0030*np.sin(an*9+sg)*np.exp(-((r-.05)/.05)**2)*(r>.0)
    # hankie folds that hang from the bust and run together at the point
    dx=(b-PT)*.13; dy=(1-v)*.36+.012; r=np.hypot(dx,dy); an=np.arctan2(dx,dy); low=npss(.42,.62,v)*npss(1.9,1.2,np.abs(b))
    fold=low*(.0050*np.sin(an*7.5+.9)+.0026*np.sin(an*15+2.2*np.sin(r*22)))*np.exp(-((r-.10)/.10)**2)
    side=.0030*np.exp(-((np.abs(b)-1.0)/.35)**2)*np.sin(v*30+b*3)*np.exp(-((v-.55)/.22)**2)
    return c+pull+fold+side
g=dense(o,nu,nv,4,4,'Halter',True,ck,sm=(2,2))
def lame(c,n,rough=.24,met=1.,sh=0):
    m,p=base(n,rough,Metallic=met,Sheen_Weight=sh,Specular_IOR_Level=.6); p.inputs['Base Color'].default_value=(*srgb(c),1); q=noise(m,48,4,rough=.6); b=bump(m,p,q,.10,.003); r=noise(m,1400,1); K=nd(m)[1]; b2=nd(m)[0].new('ShaderNodeBump'); b2.inputs['Strength'].default_value=.10; b2.inputs['Distance'].default_value=.0006; K(r,b2.inputs['Height']); K(b.outputs[0],b2.inputs['Normal']); K(b2.outputs[0],p.inputs['Normal']); return m
M={'perak':{'s':lame('#c9d3de','hperak',.23)},'emas':{'s':lame('#e3c27a','hemas',.24)},'lilac':{'s':lame('#a98bff','hlilac',.33,.62,.3)}}
underhand(g); m=M['perak']['s']; g.data.materials.append(m)
h=rows(g,-1); tp=rows(g,0); clo=lambda P:np.vstack([P,P[:1]])
E=[tubes([clo(h)],'hem',.0025,m),tubes([clo(tp)],'tophem',.0024,m)]
# neck straps: rolled ties up the chest, round the neck, bow on her left side
n=g['nu']; iA=[int(((s*.50)/TAU+.5)*n)%n for s in(-1,1)]; S=[]
KN=(.062,.012,1.515)
L,Ln=skinline([(-AX,-.060,1.42),(-.064,-.045,1.455),(-.058,-.010,1.492),(-.055,.030,1.520),(-.040,.075,1.530),(0,.092,1.530),(.036,.078,1.528),(.053,.040,1.522),KN],90,.0045)
Rr,Rn=skinline([(AX,-.060,1.42),(.069,-.045,1.452),(.066,-.018,1.485),KN],40,.0045)
def tie(P,i,k):
    a=tp[i]+np.array([0,-.002,0]); d=a-P[0]
    for j in range(k): P[j]+=d*(1-ss(0,k,j))
    P[1:]=smooth1(P[None],30,False,1)[0][1:]; return hug(P,.0045)[0]
L=tie(L,iA[0],26); Rr=tie(Rr,iA[1],22)
S.append(tubes([L,Rr],'strap',.0042,m,smooth=2,res=4))
kn=Rr[-1]; nn=Rn[-1]; kn=kn+nn*.004; up=np.array([0,0,1.]); si=np.cross(nn,up); si/=np.linalg.norm(si); 
S.append(ball('knot',[(kn,.0088),(kn+si*.004-up*.003,.0074)],m,.85))
def loop(d1,d2,L,w):
    t=np.linspace(0,1,30); r=np.sin(t*math.pi); P=kn[None]+d1[None]*(L*r)[:,None]+d2[None]*(w*np.sin(t*TAU))[:,None]+nn[None]*(.006+.008*r)[:,None]; return P
S.append(tubes([loop(si*.9+up*.25,up*.95-si*.1,.050,.014),loop(-si*.85+up*.05,up,.044,.013)],'bow',.0044,m))
def tail(pts): P=np.array([kn+nn*(.006+.004*k)+si*a+up*b for k,(a,b) in enumerate(pts)]); P=cr(P,40); return hug(P,.006)[0]
tl=[tail([(0,0),(.010,-.022),(.012,-.055),(.022,-.090),(.018,-.128)]),tail([(0,0),(-.012,-.020),(-.020,-.050),(-.016,-.080),(-.026,-.106)])]
S.append(tubes(tl,'tails',.0042,m)); S.append(ball('ends',[(t[-1],.0068) for t in tl],m,1.2))
S.append(ball('anch',[(tp[i]+[0,-.002,0],.0060) for i in iA],m,1.1))
finish(g,.0018,0); go([g]+E+S,'t_halter',M)
