"""silver cropped puffer: modelled + pressure-simulated baffles"""
import sys; sys.path.insert(0,'./g')
from _outer import *
FINAL='final' in sys.argv
load()
XC=.020; Z0=1.225; HEM=1.105; TOP=1.578; ARM=.150; CUFF=.572
TZ=[1.140,1.192,1.247,1.302,1.357,1.412]           # torso seams
SX=[ARM,.212,.272,.330,.388,.446,.500,.550]        # sleeve seams
czf=lambda y:1.462+.28*np.clip(y,-.02,.11)          # collar seam height
def wop(z): return .058*sst(Z0,1.44,z)**.85-.020*sst(1.45,1.51,z)
def opening(p):
    if p.y>.045 or p.z<Z0-.01: return -.1
    return float(wop(np.array(p.z)))-abs(p.x-XC)
fs=[lambda p:p.z-TOP,lambda p:abs(p.x)-CUFF,lambda p:HEM-p.z,opening]
sl=lambda p:abs(p.x)-ARM
P_=[lambda p,z=z:(p.z-z if abs(p.x)<ARM+.004 else 1) for z in TZ]+[lambda p,x=x:abs(p.x)-x if p.z>1.3 else -1 for x in SX]
P_+=[lambda p:(p.z-float(czf(p.y)) if abs(p.x)<.11 else -1), lambda p:p.x-XC if p.y<.03 and p.z<Z0+.02 else -1]
def field(R):
    """seam distance, baffle phase t, seam-wise coordinate, baffle height, id"""
    x,y,z=R.T; ax=np.abs(x); S=ax>ARM; cz=czf(y); col=(z>cz)&~S
    ed=np.array([HEM]+TZ); n=len(R); lo=np.zeros(n); hi=np.zeros(n); q=np.zeros(n); idn=np.zeros(n,int); al=np.zeros(n)
    i=np.clip(np.searchsorted(ed,z)-1,0,len(ed)-1); lo=ed[i]; hi=np.where(i<len(ed)-1,ed[np.minimum(i+1,len(ed)-1)],cz); q=z.copy(); idn=i.copy(); al=np.arctan2(x,.0-(y-.02))*.115
    lo=np.where(col,cz,lo); hi=np.where(col,TOP,hi); idn=np.where(col,20,idn); al=np.where(col,np.arctan2(x,.04-y)*.07,al)
    es=np.array(SX+[CUFF]); j=np.clip(np.searchsorted(es,ax)-1,0,len(es)-2); lo=np.where(S,es[j],lo); hi=np.where(S,es[j+1],hi); q=np.where(S,ax,q); idn=np.where(S,30+j+(x>0)*10,idn); al=np.where(S,np.arctan2(z-1.415,y-.055)*.055,al)
    t=np.clip((q-lo)/np.maximum(hi-lo,1e-4),0,1); return t,hi-lo,al,idn,S,col
def openedge(R):
    x,y,z=R.T; f=(y<.045)&(z>Z0-.01); w=wop(z); d=np.where(f,np.abs(x-XC)-w,9.); return d,np.sign(x-XC)
def zipd(R): 
    d,_=openedge(R); x,y,z=R.T; return np.where((y<.03)&(z<Z0+.01),np.abs(x-XC),d)
def off(R):
    x,y,z=R.T; ax=np.abs(x); t,h,al,idn,S,col=field(R)
    f=np.where(S,.0215-.006*sst(.45,.57,ax),.027); f=np.where((z<TZ[0])&~S,.019,f); f=np.where(S&(ax>SX[-1]),.0105,f)
    f=np.where(col,.030+.022*np.minimum(t*1.4,1),f); return f
def edit(Q,R,N,o):
    w=.13*np.exp(-((R[:,2]-1.14)/.085)**2)*(np.abs(R[:,0])<ARM); Q=Q.copy(); Q[:,0]*=1+w; Q[:,1]*=1+w*.6
    return roll(Q,R,o,openedge,lambda R:.034*sst(1.255,1.36,R[:,2])*(1-.35*sst(1.45,1.50,R[:,2])),rad=.010,lift=.003)
wr=lambda R:np.where(np.abs(R[:,0])<ARM,1,.6)
o=shell('puffer',fs,off,P_,level=2,k=80,w=wr,gap=lambda R:off(R)*.85,edit=edit,post=6)
# pillows
R=rest(o).astype(float); T=topo(o); P=pts(o); N=nrm(o); t,h,al,idn,S,col=field(R); dz=zipd(R); d_op,_=openedge(R)
band=((idn==0)&~S)|(S&(np.abs(R[:,0])>SX[-1]))
prof=np.clip(1-np.abs(2*t-1)**2.3,0,1)**.62; side=np.sqrt(1-(1-np.clip((dz-.007)/.022,0,1))**2); arm=np.where(S,1,np.sqrt(1-(1-np.clip((ARM-np.abs(R[:,0]))/.03,0,1))**2)); arm=np.where(col,1,arm)
rise=np.where(S,.0175,.0215)*np.clip(h/.055,.5,1.25); rise=np.where(col,.021,rise)
rolled=(1-sst(.022,.044,d_op))*sst(1.27,1.33,R[:,2]); rise=rise*(1-.8*rolled); rise[band]=.0
var=1+.16*fbm1(al/.035+idn*17,3)
ds=np.minimum(t,1-t)*h; puck=(fbm1(al/.0065+idn*31,5)*.6+fbm1(al/.012+idn*13,8)*.7)*np.exp(-ds/.011)*np.clip(ds/.003,0,1)
P2=P+N*(rise*prof*side*arm*var+np.where(band,0,.0042*puck*side*(1-rolled)))[:,None]; setp(o,P2)
print('verts',len(P2))
if 'nosim' not in sys.argv:
    g={}; seam=(ds<.0008)|band|(np.minimum(np.abs(np.abs(R[:,0])-ARM),1)<.0008)|(dz<.006)|T[2]|(rolled>.55)
    key={tuple(np.round(r,5)):(1.0 if s else 0.0) for r,s in zip(rest(o),seam)}
    sim(o,lambda p:key[tuple(np.round(np.array(p,'f'),5))],frames=16,shrink=-.07,bend=.12,stiff=22,mass=.15,gravity=.15,gap=.002,pressure=6.0)
# ---- materials
def ribm(c,name):
    m,p=base(name,.55,Sheen_Weight=.2); N_,K=nd(m); r=restco(m); a=N_.new('ShaderNodeAttribute'); a.attribute_name='rest'; p.inputs['Base Color'].default_value=(*srgb(c),1); w=waves(m,ribvec(m,r),75,'X'); bump(m,p,w,.6,.003); return m
C={'perak':('#C8D2DC','#35D0FF',1.,.27),'putih':('#F0F4F8','#FF7A1A',.0,.30),'magenta':('#BF307C','#951540',.0,.26)}
def shellm(c,k,metal,rough):
    m,p=base('shell_'+k,rough,Coat_Weight=.55,Coat_Roughness=.12); p.inputs['Metallic'].default_value=metal*.62; p.inputs['Base Color'].default_value=(*srgb(c),1); bump(m,p,noise(m,70,4,rough=.6),.30,.003); return m
M={k:(shellm({'putih':'#CBD2DA'}.get(k,c),k,a,r),nylon(l,'lin_'+k)) for k,(c,l,a,r) in C.items()}
M={k:v+(ribm({'perak':'#B4BFCB','putih':'#C6CDD6','magenta':C[k][1]}[k],'rib_'+k),v[1]) for k,v in M.items()}
for m in M['perak']: o.data.materials.append(m)
region(o,lambda p:(abs(p.x)<ARM and p.z<TZ[0]) or abs(p.x)>SX[-1],2)
ch=chrome(); th=cotton('#8d9aa8','thr'); acc={k:nylon(v[1],'tape_'+k) for k,v in C.items()}
j=J(); j.o=o; j.XC=XC; j.Z0=Z0; j.wop=lambda z:wop(np.asarray(z,float))*(np.asarray(z)>Z0-.01)
Z,TP=zipper(j,ch,acc['perak'],thick=.0040,pitch=.0044,width=.0125,tw=.023,L=.034,wd=.012,lift=.013)
t0=j.t; e=Vector(j.ctr[-1])
crd=boxes('pul2',[(e+Vector((.006,-.030,-.062)),(1,0,.12),(0,-1,0),(.013,.026,.006))],acc['perak'],.002); O=Z+[crd]
lining(o,.0035,1)
O=[o]+O; TPO=TP+[crd]
def col_(k):
    def f():
        for i in range(4): o.data.materials[i]=M[k][i]
        for q in TPO: q.data.materials[0]=acc[k]
    return f
save(O,'o_puffer'); V={k:col_(k) for k in C}
if FINAL: final(O,'o_puffer',V); V['perak']()
look(O,cloth.R+'bl/o/o_puffer.png',w=1000,h=1000,scale=.95,cz=1.33)
