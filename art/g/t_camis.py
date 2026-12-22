"""Double camis: long rib cami with lace + short satin-jersey cami. ./run.sh g/t_camis.py [-- all | -- final]"""
import sys; sys.path.insert(0,'./g')
from _tara import *
load(); T=Torso(); Q=T.field(.6,.6); Q2=T.field(.75,.33); wr=lambda a:abs(math.remainder(a,TAU))
def edge_z(c,pk,side,a0):      # neckline: dip in the middle, peaks at the straps, low under the arms
    def g(a):
        b=wr(a); return c+(pk-c)*ss(.05,a0,b)**1.2 if b<a0 else pk-(pk-side)*ss(a0,1.45,b)-.015*ss(1.6,2.6,b)
    return g
T1=edge_z(1.372,1.392,1.335,.64); T2=edge_z(1.338,1.374,1.318,.52); H1=lambda a:1.012+.004*math.sin(2*a+1); H2=lambda a:1.128-.014*math.cos(a-.5)+.004*math.sin(3*a)
C={'kuning':('#f2d94e','#ffffff','#fff6c4'),'koral':('#e77a86','#fff4ec','#fbd3d2'),'cokelat':('#5a3b2e','#8fd6c8','#c9a183')}
M={k:{'lo':jersey(a,k+'lo',.2),'up':jersey({'cokelat':'#7cc0b2'}.get(k,b),k+'up',.08),'lace':lace(c,k+'lace'),'s1':satin(W(a),k+'s1'),'s2':satin(W({'cokelat':'#7cc0b2'}.get(k,b)),k+'s2'),'pl':plastic(b if k!='kuning' else '#fdfdfd',k+'pl'),'pl2':plastic(a,k+'pl2')} for k,(a,b,c) in C.items()}
for k in M: q=M[k]['up'].node_tree.nodes['Principled BSDF']; q.inputs['Roughness'].default_value=.5; q.inputs['Sheen Weight'].default_value=.5
m=M['kuning']; O=[]
# long cami: fine rib, close to the body
nu,nv=132,61; NR=132
g=grid('lo',lambda u,v:T.p(Q,(u+.5)*TAU,lerp(T1((u+.5)*TAU),H1((u+.5)*TAU),v),.0058+.004*ss(.75,1,v)),nu,nv)
def d1(u,v,P,N):
    a=(u+.5)*TAU; f=0
    for c,am,w,k in((.55,.0022,.016,1.2),(.66,.0030,.018,-1.),(.76,.0034,.018,.8),(.86,.0030,.018,-.7),(.94,.0020,.014,1.)): f=f+am*np.exp(-((v-c-.018*np.sin(a*k+c*20))/w)**2)*(.4+.6*np.clip(np.sin(1.6*a+c*31),0,1))
    return ((.5+.5*np.cos(u*NR*TAU))**.8*.0015+f)*npss(.0,.045,v-.005)*npss(.965,.945,v)
lo=dense(g,nu,nv,8,3,'CamiLong',True,d1,m=m['lo']); O.append(lo); underhand(lo)
def lacestrip(z0,z1,rep,off,name,Q=Q,wave=.0,flare=0,nv=9):
    g=grid(name,lambda u,v:T.p(Q,(u+.5)*TAU,lerp(z0((u+.5)*TAU),z1((u+.5)*TAU),v),off+flare*v),132,nv)
    return dense(g,132,nv,6,2,name+'L',True,lambda u,v,P,N:wave*v*np.sin(u*rep*TAU),m=m['lace'],uvs=(rep,1))
O.append(l1:=lacestrip(lambda a:T1(a)-.010,lambda a:T1(a)+.026,21,.0105,'laceB')); O.append(l2:=lacestrip(lambda a:H1(a)+.014,lambda a:H1(a)-.036,15,.0155,'laceH',wave=.0028,flare=.004)); underhand(l2)
# short cami: smoother, looser, gathered between the cups
def f2(u,v):
    a=(u+.5)*TAU; b=math.remainder(a,TAU); z=lerp(T2(a),H2(a),v); return T.p(Q2,a,z,.0118+.007*ss(.45,1,v)+.0062*ss(.40,1,v)*math.sin(6*a+.6+.8*math.sin(2*a)))
g=grid('up',f2,nu,49)
def d2(u,v,P,N):
    b=(u-.5)*TAU; a=b; dx=b*.13; dy=(v-.10)*.24; r=np.hypot(dx,dy)+1e-5; an=np.arctan2(dy,dx)
    ga=.0036*np.sin(an*13)*np.exp(-((r-.026)/.024)**2)*np.exp(-(b/.5)**4)-.0030*np.exp(-(r/.012)**2)
    f=0
    for c,am,w,k,x0 in((.43,.0062,.030,1.1,.8),(.54,.0058,.030,-1.0,-.8),(.67,.0056,.034,.8,.4),(.82,.0040,.03,-.6,-.5)): f=f+am*np.exp(-((v-c-.05*np.sin(a*k))/w)**2)*np.exp(-((b-x0)/.75)**2)
    return ga+f+.0016*np.sin(a*22+3*np.sin(a*3))*npss(.16,.02,v)
up=dense(g,nu,49,5,4,'CamiShort',True,d2,m=m['up']); O.append(up); underhand(up)
clo=lambda P:np.vstack([P,P[:1]]); hr=rows(up,-1); tr=rows(up,0); O.append(tubes([clo(hr)],'uphem',.0022,m['up']))
O.append(tubes([clo(rows(lo,-1))],'lohem',.0020,m['lo']))
# elastic picot edge on the short cami
Pn=respl(tr,560)[0]; NN=respl(nrm(up)[:up['nu']],560)[0]; O.append(tubes([clo(Pn)],'edge2',.0034,m['s2'])); O.append(ball('picot',[(Pn[i]+NN[i]*.001+np.array([0,0,.0040]),.0027) for i in range(0,560,5)],m['s2'],1,8))
st=[isoline(up,lambda p,q=q:p.z-H2(math.atan2(p.x,-(p.y-CY)))-q,'ust',.0009,m['s1'],dash=(.005,.003),lift=.0026) for q in(.010,.016)]; O+=st
# straps (long cami outside, short cami inside), sliders
def slider(P,N,i,w,h,mt,nm):
    T_,N_,B_=frame(P,N,False); c=P[i]+N_[i]*.0028; a=np.linspace(0,TAU,41); q=lambda t:np.sign(t)*abs(t)**.45; R1=np.array([c+B_[i]*q(math.cos(x))*w/2+T_[i]*q(math.sin(x))*h/2 for x in a]); return tubes([R1,np.array([c-B_[i]*w/2,c+B_[i]*0,c+B_[i]*w/2])+N_[i]*.0006],nm,.0019,mt,smooth=0)
for sg in(-1,1):
    for (xs,off,mt,pl,obj,zt,w,k) in((.092,.0045,'s1','pl',lo,T1,.0085,13),(.068,.0072,'s2','pl2',up,T2,.0085,19)):
        i=int(((sg*(.64 if obj is lo else .52))/TAU+.5)*obj['nu']); a=rows(obj,0)[i]+nrm(obj)[i]*.001
        P,N=skinline([(sg*xs,-.066,zt(.6)-.006),(sg*(xs-.001),-.052,1.425),(sg*(xs-.002),-.015,1.462),(sg*(xs-.004),.045,1.478),(sg*(xs-.006),.10,1.44),(sg*(xs-.008),.12,1.36)],70,off)
        d=a-P[0]
        for j in range(16): P[j]+=d*(1-ss(0,16,j))
        P=smooth1(P[None],5,False,1)[0]; N[0:3]=N[3]; kk=k+(3 if sg>0 else 0); O.append(ribbon(P,N,w,.0026,'strap',m[mt])); O.append(slider(P,N,kk,.0165,.0115,m[pl],'slider'))
        O.append(ball('tab',[(P[0]+N[0]*.001,.0052)],m[mt],.8,10))
# bow at the gather
t=surf(up); i0=up['nu']//2; c=rows(up,int(up['nv']*.10))[i0]+np.array([0,-.004,0]); X=np.array([1,0,.05]); Z=np.array([0,0,1.]); Y=np.array([0,-1,0])
def lp(sx,L,w): q=np.linspace(0,1,26); return c+X*(sx*L*np.sin(q*math.pi))[:,None]+Z*(w*np.sin(q*TAU)+.004*np.sin(q*math.pi))[:,None]+Y*(.002+.004*np.sin(q*math.pi))[:,None]
O.append(tubes([lp(-1,.021,.0085),lp(1,.019,.0085),cr([c,c+X*-.006-Z*.014+Y*.002,c-X*.010-Z*.028+Y*.001],16),cr([c,c+X*.007-Z*.012+Y*.002,c+X*.008-Z*.024+Y*.001],16)],'bow',.0021,m['s1'])); O.append(ball('bowk',[(c+Y*.003,.0045)],m['s1']))
finish(lo,.0018,0); finish(up,.002,0); go(O,'t_camis',M)
