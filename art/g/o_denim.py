"""white cropped denim jacket"""
import sys; sys.path.insert(0,'./g')
from _outer import *
FINAL='final' in sys.argv
load()
HEM=1.085; HB=HEM+.034; CUFF=.470; CB=.432; YK=1.372
pf=lambda p:max(abs(abs(p.x)-.100)-.030,p.z-YK+.004,(YK-.036-.012*(1-abs(abs(p.x)-.100)/.030))-p.z)     # pointed flap
pk=lambda p:max(abs(abs(p.x)-.100)-.028+.10*max(0,YK-.03-p.z)*.4,p.z-YK+.02,(YK-.092-.010*(1-abs(abs(p.x)-.100)/.028))-p.z)
vs=lambda p:abs(p.x)-(.076+.20*max(0,p.z-HB))                                           # V seams, wide at the yoke, narrow at the hem
j=jacket('denim',Z0=1.02,HEM=HEM,CUFF=CUFF,t_off=.0215,s_off=.0215,open_w=.056,bot_w=.026,roll_w=0,neck_w=.050,hemoff=.019,box=.17,
  panels=[lambda p:p.z-HB,lambda p:abs(p.x)-CB if p.z>1.3 else -1,lambda p:pf(p) if p.y<.02 else 1,lambda p:pk(p) if p.y<.02 else 1,lambda p:p.z-YK if abs(p.x)<ARM else 1,lambda p:abs(p.x)-ARM if p.z>1.3 else -1],wr=.0030,wrs=.0105,seed=11)
o=j.o; R=j.R; x,y,z=R.T; ax=np.abs(x); bv=topo(o)[2]
pin=np.where((z<HB)&(ax<ARM)|(ax>CB)|(z>1.44)&(ax<.10),1,0)+.6*(j.zipd(R)<.018)
psim(o,pin,frames=16,shrink=-.045,bend=3.0,stiff=35,mass=.35,gap=.004,bodygap=.012)
calm(o,3,.8); jfolds(o,1.1,.6); unclip(o,.010)
C={'krem':('#F2EEE6',.0,'#c79a5a'),'biru':('#7F9FC0',.35,'#c98a3b'),'pink':('#F7A9C4',.15,'#fff3f7')}
M={}
for k,(c,f,tc) in C.items():
    d=denim({'krem':'#DDD6C8','biru':'#6E90B4','pink':'#EE93B2'}[k],'d_'+k,fade=f,light='#dfe9f2' if k=='biru' else None); 
    for q in d.node_tree.nodes:
        if q.type=='TEX_WAVE': q.inputs['Scale'].default_value=165
        if q.type=='VALTORGB' and abs(q.color_ramp.elements[-1].color[0]-.33)<.01: q.color_ramp.elements[-1].color=(.20,.20,.20,1)
        if q.type=='BUMP': q.inputs['Strength'].default_value=.14
    M[k]=(d,cotton({'krem':'#d8d0c2','biru':'#b9c9da','pink':'#f9cfdc'}[k],'di_'+k),cotton(tc,'dt_'+k))
slots(o,M['krem'][:2])
region(o,lambda p:p.y<.02 and pk(p)<0,0,.0016); region(o,lambda p:p.y<.02 and pf(p)<0,0,.0042); region(o,lambda p:p.z<HB and abs(p.x)<ARM or abs(p.x)>CB,0,.0025); region(o,lambda p:j.zipd(np.array([p[:]]))[0]<.026 and p.z>HB,0,.0022)
# collar
NR=neckring(j,0,n=70,ang=2.30,off=.013)
def collar(u,v):
    i=u*(len(NR)-1); a=int(min(i,len(NR)-2)); f=i-a; p=NR[a][0].lerp(NR[a+1][0],f); d=NR[a][1].lerp(NR[a+1][1],f).normalized(); s=abs(2*u-1); sg=1 if u>.5 else -1
    H=.030-.013*ss(.5,1,s); F=.050+.026*ss(.6,1,s)
    if v<.35: t=v/.35; q=p+d*(.004*t+.006*ss(.6,1,t)); z=q.z+H*t
    else:
        t=(v-.35)/.65; q=p+d*(.010+.010*ss(0,.15,t)+F*.86*t); z=q.z+H-F*.62*t**1.1+.004*math.sin(t*3.1)
        q=q+Vector((sg*.010*ss(.72,1,s)*t,-.004*t,0))      # long points swing outward
    return (q.x,q.y,z)
T0=surf(o); cl=sheet('collar',collar,130,34); setp(cl,relax(push(pts(cl),T0,.006),topo(cl),6)); slots(cl,M['krem'][:2])
rcl=pts(cl).reshape(34,130,3); ncl=nrm(cl).reshape(34,130,3); up=np.where(ncl[...,2:]<0,-1,1)
TH=lambda q,nm,r=.0011,lift=.0045,dash=(.0052,.0026):isoline(o,q,nm,r,M['krem'][2],dash=dash,lift=lift)
fr=lambda p:p.y<.02
fr2=lambda p:float(j.zipd(np.array([p[:]]))[0])>.024
T9=surf(o)
def SL(q,nm,filt,lift=.0040): return stitch(o,q,filt,M['krem'][2],lift=lift,name=nm,t=T9)
st=[SL(lambda p:p.z-HB+.004,'s1',lambda p:abs(p.x)<ARM,.006),SL(lambda p:p.z-HEM-.005,'s2',lambda p:abs(p.x)<ARM,.006),
    SL(lambda p:p.z-YK-.005,'s3',lambda p:abs(p.x)<ARM and fr2(p)),
    SL(lambda p:pf(p)+.004,'s5',lambda p:fr(p) and pf(p)<.004 and fr2(p),.0058),SL(lambda p:pk(p)+.004,'s6',lambda p:fr(p) and pk(p)<.004 and pf(p)>.001 and fr2(p),.0045),
    SL(lambda p:vs(p),'s7',lambda p:fr(p) and fr2(p) and HB+.008<p.z<YK-.100),SL(lambda p:vs(p)-.007,'s8',lambda p:fr(p) and fr2(p) and HB+.012<p.z<YK-.108),
    SL(lambda p:abs(p.x)-ARM+.005,'s9',lambda p:p.z>1.3),SL(lambda p:abs(p.x)-ARM+.011,'s10',lambda p:p.z>1.3),
    SL(lambda p:abs(p.x)-CB-.004,'s11',lambda p:p.z>1.3,.006),SL(lambda p:abs(p.x)-CUFF+.005,'s12',lambda p:p.z>1.3,.006),
    SL(lambda p:float(j.zipd(np.array([p[:]]))[0])-.024,'s13',lambda p:p.z>HB,.0055),SL(lambda p:float(j.zipd(np.array([p[:]]))[0])-.004,'s14',lambda p:p.z>HB,.0055)]
seam=[isoline(o,lambda p:p.z-YK,'m1',.0013,M['krem'][0],lift=.003,filt=lambda p:abs(p.x)<ARM),isoline(o,lambda p:abs(p.x)-ARM,'m2',.0016,M['krem'][0],lift=.003,filt=lambda p:p.z>1.3),isoline(o,lambda p:vs(p)-.0035,'m3',.0013,M['krem'][0],lift=.0028,filt=lambda p:fr(p) and fr2(p) and HB<p.z<YK-.095)]
E=[rcl[31]+ncl[31]*up[31]*.0046]; e2=[rcl[13:32,3]+ncl[13:32,3]*up[13:32,3]*.0046,rcl[13:32,126]+ncl[13:32,126]*up[13:32,126]*.0046]
st.append(tubes(E+e2,'cst',.0009,M['krem'][2],dash=(.0044,.0024)))
# shank buttons: domed, with a rim
sv=chrome('#dfe3e8','silver',.18)
def shank(pn,r=.0082): return [domes('b1',pn,r,sv,flat=.55)]
bt=[]
for zz in (HEM+.017,1.165,1.215,1.265,1.315): l,n=at(o,j.XC+float(j.wop(zz))+.013,zz); bt.append((l+n*.0055,n))
for s in(-1,1): l,n=at(o,s*.100,YK-.034); bt.append((l+n*.0065,n))
bh=[]
for zz in (HEM+.017,1.165,1.215,1.265,1.315): l,n=at(o,j.XC-float(j.wop(zz))-.013,zz); bh.append([l+n*.006+Vector((d,0,0)) for d in(-.007,-.003,.003,.007)])
bn=tubes(bh,'holes',.0015,M['krem'][2])
b=shank(bt)
lining(o,.0032,1); lining(cl,.0034,1)
# border hem rolls, abraded edge
O=[o,cl,bn]+st+seam+b
V=recol({k:[(o,0,M[k][0]),(o,1,M[k][1]),(cl,0,M[k][0]),(cl,1,M[k][0]),(bn,0,M[k][2])]+[(q,0,M[k][2]) for q in st]+[(q,0,M[k][0]) for q in seam] for k in C}); V['krem']()
save(O,'o_denim')
if FINAL: final(O,'o_denim',V); V['krem']()
look(O,cloth.R+'bl/o/o_denim.png',w=1000,h=1000,scale=.95,cz=1.33)
