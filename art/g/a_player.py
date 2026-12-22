"""Candy music player: gel pill shell, click ring, blue LCD, white cord with in-ear buds hanging."""
import sys; sys.path.insert(0,'./g')
from _acc import *
load(); W_,H_=.067,.128
lcd,lp=base('lcd2',.10,Coat_Weight=1.); N_,K_=nd(lcd); t_=image(lcd,A+'a_mp3.png',uvmap(lcd)); K_(t_.outputs['Color'],lp.inputs['Base Color']); K_(t_.outputs['Color'],lp.inputs['Emission Color']); lp.inputs['Emission Strength'].default_value=.45
S={k:[candy(c,'g'+k,alpha=1,light=.10),plastic(d,'d'+k,rough=.25)] for k,c,d in(('hijau','#86e03c','#3f8f12'),('oranye','#ff8c34','#c24a06'),('biru','#48c0ff','#0b6fbf'))}; s=S['hijau']; WH=plastic('#f7f8f8','wh',rough=.14); GR=plastic('#c3c8cf','gr',rough=.3); CH=y2k('#e4e9f0','chp',.10); BK=plastic('#10141a','bk',rough=.08); IC=plastic('#7d858f','ic',rough=.3); O=[]
P0=rrect(W_,H_,W_/2-.0005,20)
bk=shape('back',[P0],.0110,.0042,WH,res=4,deg=50); xf(bk,Matrix.Translation((0,.0060,0))); fr=shape('front',[P0],.0125,.0055,s[0],res=6,deg=60); xf(fr,Matrix.Translation((0,-.0052,0))); O+=[bk,fr]; tr=shape('trim',[P0*1.012],.0024,.0009,CH); xf(tr,Matrix.Translation((0,.0008,0))); O.append(tr); FY=-.0116
# inner gel face: slightly domed second layer
gl=puff('dome',rrect(W_-.010,H_-.010,(W_-.010)/2-.0005,20),.0030,s[0],rings=8,p=3,back=0); xf(gl,Matrix.Translation((0,FY+.0004,0))); O.append(gl)
# screen: bezel, glass, picture
bz=shape('bez',[rrect(.049,.034,.0070)],.0040,.0013,CH); xf(bz,Matrix.Translation((0,FY-.0026,.0275))); O.append(bz); gz=shape('gz',[rrect(.0455,.0305,.0055)],.0030,.0006,BK); xf(gz,Matrix.Translation((0,FY-.0038,.0275))); O.append(gz)
q=mesh('pic',[(x*.0205,FY-.0056,.0275+z*.0128) for x,z in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],lcd,uv=[(0,0),(1,0),(1,1),(0,1)]); O.append(q)
# click ring
zc=-.0245; rn=shape('ring',[ell(.047,.047,72),ell(.0185,.0185,48)],.0052,.0020,WH,res=4,deg=50); xf(rn,Matrix.Translation((0,FY-.0034,zc))); O.append(rn); gv=shape('gv',[ell(.0495,.0495,72)],.0030,.0006,s[1]); xf(gv,Matrix.Translation((0,FY-.0020,zc))); O.append(gv); cb=puff('cb',ell(.0165,.0165,40),.0034,s[0],rings=7,p=3); xf(cb,Matrix.Translation((0,FY-.0036,zc))); O.append(cb)
def icon(polys,x,z,rot=0): o=shape('ic',polys,.0012,.0003,IC); xf(o,pose((x,FY-.0062,zc+z),(0,rot,0))); O.append(o)
tri=lambda w,x=0:np.array([(x-w/2,-w*.55),(x+w/2,0),(x-w/2,w*.55)]); r=.0163
icon([rrect(.0070,.0017,.0005,2)],0,r); icon([rrect(.0017,.0070,.0005,2)],0,r); icon([rrect(.0070,.0017,.0005,2)],0,-r); icon([tri(.0040,-.0019)],r,0); icon([tri(.0040,.0021)],r,0); icon([tri(.0040,-.0019)],-r,0,180); icon([tri(.0040,.0021)],-r,0,180)
for z in(.030,.018): b=box('sk',.0035,.0060,.0085,.0014,CH); xf(b,Matrix.Translation((-W_/2,.002,z))); O.append(b)
jk=tubes([[(-.010,.001,H_/2-.004),(-.010,.001,H_/2+.0025)]],'jk',.0052,CH,smooth=0,res=6); pl=tubes([[(-.010,.001,H_/2+.002),(-.010,.001,H_/2+.0145)]],'pl',.0042,WH,smooth=0,res=6); O+=[jk,pl]; O.append(tubes([[(-.010,.001,H_/2+.004+i*.003),(-.010,.001,H_/2+.0050+i*.003)] for i in range(3)],'rb',.0047,GR,smooth=0,res=6))
Mp=pose((.219,-.036,.862),(4,-7,8)); xf(O,Mp)
# cord in world space: up out of the jack, over, down in front of the thigh, Y split, buds
a=Mp@Vector((-.010,.001,H_/2+.0145)); up=(Mp.to_3x3()@Vector((0,0,1))); K=[a,a+up*.012+Vector((-.002,-.004,0)),a+Vector((-.020,-.018,.022)),a+Vector((-.044,-.030,.004)),a+Vector((-.054,-.036,-.045)),a+Vector((-.050,-.036,-.110)),a+Vector((-.040,-.040,-.165)),a+Vector((-.026,-.044,-.205))]
def clear(P):
    out=[]
    for p in P: y=fronty(p.x,p.z); out.append(Vector((p.x,min(p.y,y-.014) if y<.1 else p.y,p.z)))
    return out
C_=clear([Vector(p) for p in catmull(K,14,False)]); O.append(tubes([C_],'cord',.0020,WH,smooth=6)); y=C_[-1]; sp=box('split',.0075,.0060,.013,.002,WH); xf(sp,Matrix.Translation(y)); O.append(sp); sl=box('slide',.0085,.0065,.0075,.002,GR); xf(sl,Matrix.Translation(C_[-16])); O.append(sl)
for (dx,dz,mx),spn in(((-.020,-.092,-.018),18),((.030,-.066,.024),-24)):
    e=y+Vector((dx,-.006,dz)); L=clear([Vector(p) for p in catmull([y,y+Vector((mx*.35,-.002,-.022)),y+Vector((mx*1.15,-.005,dz*.62)),e],12,False)]); O.append(tubes([L],'ec',.0016,WH,smooth=3)); e=L[-1]
    F_=frame(e,(math.sin(math.radians(spn)),-1,0),spn*.6); g=[tubes([[(0,0,.004),(0,-.001,-.012)]],'stem',.0032,WH,smooth=0,res=6),balls('bud',[((0,-.004,-.018),.0092,0)],[WH],22,14)]; g.append(shape('bring',[ell(.0162,.0162,40),ell(.0118,.0118,36)],.0030,.0010,CH)); xf(g[-1],Matrix.Translation((0,-.0100,-.018))); tp=puff('tip',ell(.0112,.0112,30),.0085,s[1],rings=8,p=2.6,back=0); xf(tp,Matrix.Translation((0,-.0100,-.018))); g.append(tp); xf(g,F_); O+=g
run(O,'a_player',{k:swapper(S,k,O) for k in S},[dict(w=640,h=760,scale=.46,cx=.21,cz=.79),dict(w=500,h=800)])
