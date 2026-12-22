"""wave-stripe track jacket, sheen tricot"""
import sys; sys.path.insert(0,'./g')
from _outer import *
FINAL='final' in sys.argv
load()
HEM=1.005; HB=HEM+.036; CB=.556; TOP=1.545
def ragf(p):      # raglan seam: neck to underarm
    s=(1.47-p.z)/.115; return abs(p.x)-(.052+.100*max(-.3,min(1.15,s))**.85 if s>0 else .052)
def ragl(p): return ragf(p) if p.z>1.33 else (abs(p.x)-ARM)
def wave(p):
    ax=abs(p.x); t=(ax-.06)/.50; c=1.424+.017*math.sin(t*12.0+.3)-.004*t; w=.0115+.0045*math.sin(t*12+1.6)-.003*t; return abs(p.z-c)-w
wv=lambda p:max(wave(p),ragl(p)*-1+.000,abs(p.x)-CB,p.y-.055)
j=jacket('track',Z0=1.255,HEM=HEM,TOP=TOP,CUFF=.590,t_off=.0175,s_off=.0180,open_w=.050,roll_w=.016,neck_w=.037,hemoff=.0125,box=.16,collar_off=lambda R,t:.013+.012*np.clip(t,0,1),
  panels=[lambda p:p.z-HB,lambda p:abs(p.x)-CB if p.z>1.3 else -1,lambda p:wv(p),lambda p:ragl(p) if p.z<float(czf(p.y)) else -1,lambda p:p.z-float(czf(p.y)) if abs(p.x)<.1 else -1],wr=.0065,wrs=.0080,seed=21)
o=j.o; R=j.R; x,y,z=R.T; ax=np.abs(x); bv=topo(o)[2]
pin=np.where((z<HB)&(ax<ARM)|(ax>CB)|bv|(z>1.445)&(ax<.10),1,0)+.35*(j.zipd(R)<.012)
psim(o,pin,frames=20,shrink=-.055,bend=.22,stiff=20,mass=.2,gap=.003,bodygap=.009)
calm(o,4,.8); jfolds(o,1.05); unclip(o,.008)
def tricot(c,name):
    m,p=base(name,.56,Sheen_Weight=.8,Sheen_Roughness=.35,Specular_IOR_Level=.42,Coat_Weight=.04,Coat_Roughness=.3); p.inputs['Base Color'].default_value=(*srgb(c),1); r=restco(m); bump(m,p,waves(m,r,420,'X'),.12,.0008); return m
C={'biru':('#1D4ED8','#FFFFFF'),'merah':('#C81E3A','#FFE8A3'),'hijau':('#1E7F5C','#FFFFFF')}
M={k:(tricot({'biru':'#1846C4'}.get(k,a),'t_'+k),tricot(a,'ti_'+k),tricot(b,'tw_'+k),tricot(a,'ti2_'+k),ribknit(a,'tr_'+k),tricot(a,'ti3_'+k)) for k,(a,b) in C.items()}
slots(o,M['biru']); region(o,lambda p:p.z>1.3 and wv(p)<0,2); region(o,lambda p:(p.z<HB and abs(p.x)<ARM) or abs(p.x)>CB,4)
col=lambda p:p.z-float(czf(p.y)) if abs(p.x)<.1 else -1
region(o,lambda p:col(p)>0 and p.z>TOP-.017,2)
W=M['biru'][2]; B_=M['biru'][0]
pp=[isoline(o,lambda p:ragl(p),'rg',.0021,W,lift=.0020,filt=lambda p:col(p)<0 and 1.335<p.z),
    isoline(o,lambda p:col(p),'cs',.0014,W,lift=.0022,filt=lambda p:abs(p.x)<.1),
    isoline(o,lambda p:abs(p.x)-(.118-.42*(p.z-1.06)),'pkt',.0024,W,lift=.0022,filt=lambda p:p.y<.02 and 1.062<p.z<1.150)]
dk={k:cotton({'biru':'#123187','merah':'#7f0f22','hijau':'#0f4f38'}[k],'tk_'+k) for k in C}
st=[isoline(o,lambda p:wv(p),'we',.0011,dk['biru'],lift=.0026,filt=lambda p:p.z>1.3 and p.y<.05 and abs(p.x)<CB-.004),
    isoline(o,lambda p:p.z-HB-.004,'h1',.0011,dk['biru'],dash=(.005,.0025),lift=.0032,filt=lambda p:abs(p.x)<ARM),isoline(o,lambda p:abs(p.x)-CB+.004,'h2',.0011,dk['biru'],dash=(.005,.0025),lift=.0032,filt=lambda p:p.z>1.3)]
ch=chrome(); Z,TP=zipper(j,ch,W,thick=.0028)
lining(o,.0026,2); O=[o]+pp+st+Z
V=recol({k:[(o,i,M[k][i]) for i in range(6)]+[(q,0,M[k][2]) for q in pp+TP]+[(q,0,dk[k]) for q in st] for k in C})
if FINAL: final(O,'o_track',V)
else: save(O,'o_track'); look(O,cloth.R+'bl/o/o_track.png',w=1000,h=1050,scale=1.0,cz=1.28)
