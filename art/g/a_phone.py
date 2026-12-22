"""Decoden flip phone (closed) held between thumb and fingers: pearl edge, outer LCD, bow, gems, stub aerial, three strap charms."""
import sys; sys.path.insert(0,'./g')
from _acc import *
load(); W_,H_=.070,.122
lcd,lp=base('lcd',.10,Coat_Weight=1.); N_,K_=nd(lcd); t_=image(lcd,A+'a_lcd.png',uvmap(lcd)); K_(t_.outputs['Color'],lp.inputs['Base Color']); K_(t_.outputs['Color'],lp.inputs['Emission Color']); lp.inputs['Emission Strength'].default_value=.35
def st(k,c,c2,g1,g2,b,mt): return [vinyl(c,'b'+k,metal=.12 if k!='perak' else .30,rough=.16),vinyl(c2,'d'+k,rough=.2),gem(g1,'g1'+k),gem(g2,'g2'+k),plastic(b,'bw'+k,rough=.1),y2k(mt,'m'+k,.10),candy(g1,'c1'+k),candy(b,'c2'+k)]
S={'pink':st('pink','#f58bb2','#e55c92','#ff5fa8','#ffffff','#ff3f8e','#e4e9f0'),'perak':st('perak','#d3dbe4','#8d99a8','#5fc4ff','#ffffff','#2f8fe6','#eef2f6'),'putih':st('putih','#fbfaf8','#d9d5d2','#ff86b8','#ffe08a','#ff6fa8','#f3c777')}; s=S['pink']; PL=pearl('#fff4ea'); PK=pearl('#ffe3ee','pearlp'); O=[]
P0=rrect(W_,H_,.021,12); bs=shape('base',[P0*np.array([1,1])],.0125,.0042,s[0],res=4,deg=50); xf(bs,Matrix.Translation((0,.0070,0))); ld=shape('lid',[P0*np.array([.985,.99])],.0110,.0046,s[0],res=5,deg=50); xf(ld,Matrix.Translation((0,-.0058,0))); O+=[bs,ld]
sm=shape('seam',[P0*.965],.0030,.0004,s[1]); xf(sm,Matrix.Translation((0,.0002,0))); O.append(sm); FY=-.0113
# hinge barrel, aerial, side keys
hg=tubes([[(-.024,-.001,H_/2-.003),(.018,-.001,H_/2-.003)]],'hinge',.0078,s[0],smooth=0,res=8); O.append(hg); O+= [tubes([[(x,-.001,H_/2-.003),(x+.0016,-.001,H_/2-.003)]],'hr',.0084,s[5],smooth=0,res=8) for x in(-.0255,.0175)]
O.append(tubes([[(.0255,.004,H_/2-.012),(.0255,.004,H_/2+.018)]],'aer',.0052,s[1],smooth=0,res=6)); O.append(tubes([[(.0255,.004,H_/2+.003),(.0255,.004,H_/2+.0055)]],'aer2',.0061,s[5],smooth=0,res=6)); O.append(balls('aerb',[((.0255,.004,H_/2+.0195),.0064,0)],[s[5]]))
for z in(.018,.004): q=box('key',.004,.007,.010,.0016,s[5]); xf(q,Matrix.Translation((-W_/2,.006,z))); O.append(q)
# outer LCD in a chrome ring + camera
rg=shape('ring',[ell(.041,.041,60),ell(.0315,.0315,60)],.0052,.0018,s[5]); xf(rg,Matrix.Translation((0,FY-.0008,.0235))); O.append(rg); r_=.0162; n=40; O.append(mesh('lcd',[(0,FY-.0014,.0235)]+[(r_*math.cos(2*pi*i/n),FY-.0012,.0235+r_*math.sin(2*pi*i/n)) for i in range(n)],[(0,1+(i+1)%n,1+i) for i in range(n)],lcd,uv=[(.5,.5)]+[(.5+.5*math.cos(2*pi*i/n),.5+.5*math.sin(2*pi*i/n)) for i in range(n)])); fixn(O[-1])
# pearls and stones along the edge
E=rrect(W_-.0125,H_-.0125,.0155,12); E=resample(np.c_[np.vstack([E,E[:1]]),np.zeros(len(E)+1)],.00655)[:-1]; pb=[];g1=[];g2=[]
for i,(x,z,_) in enumerate(E):
    if i%3==0: pb.append(((x,FY-.0012,z),.0036,0))
    elif i%3==1: g1.append(((x,FY-.0004,z),(0,-1,0),.0031))
    else: g2.append(((x,FY-.0004,z),(0,-1,0),.0031))
O+=[balls('pearls',pb,[PL]),gems('ge',g1,.003,s[2],h=.8),gems('ge2',g2,.003,s[3],h=.8)]
# decoden pile on the lower half: bow, heart, stars, pearls, paved stones
B=bow(.044,s[4],s[4],tails=False); xf(B,pose((.002,FY-.0040,-.014),(0,-9,0))); O+=B; O.append(gems('bk',[((.002,FY-.0125,-.014),(0,-1,0))],.0040,s[3]))
h=puff('ht',heart(.025),.0072,s[6],(0,.001),rings=8); xf(h,pose((-.0115,FY-.0005,-.0365),(0,14,0))); O.append(h); q=puff('stt',star(.020,5,.5),.0050,PK,rings=7,p=1.7); xf(q,pose((.0140,FY-.0005,-.0335),(0,-12,0))); O.append(q)
O.append(balls('pl2',[((.0035,FY-.0022,-.0455),.0052,0),((.0135,FY-.0014,-.0455),.0036,0),((-.0015,FY-.0014,-.0305),.0036,0),((.0225,FY-.001,-.0235),.0032,0),((-.0225,FY-.001,-.0225),.0034,0)],[PK]))
rr=random.Random(5); pv=[((x+rr.uniform(-.0008,.0008),FY-.0003,z),(0,-1,0),.0021) for x in np.arange(-.024,.025,.0052) for z in np.arange(-.050,.052,.0052) if (abs(x)>.0215 or z<-.02 or z>.047) and not(abs(x)<.020 and -.045<z<-.004) and (x*x+(z-.0235)**2)>.0235**2]; O.append(gems('pave',pv,.0021,s[3],h=.7,seg=8))
Mp=pose((.215,-.043,.858),(4,-7,23)); xf(O,Mp)
# strap: three cords from the lower corner eyelet, hang straight down in the world
e=Mp@Vector((-W_/2+.013,-.009,-H_/2+.001)); fy=lambda p,m:Vector((p.x,min(p.y,min(fronty(p.x-.010,p.z),fronty(p.x,p.z))-m) if min(fronty(p.x-.010,p.z),fronty(p.x,p.z))<.1 else p.y,p.z)); e=fy(e,.010)
O.append(tubes([[e+Vector((.0060*math.cos(a),-.001,-.0035+.0070*math.sin(a))) for a in np.linspace(0,2*pi,26)]],'ey',.0018,s[5],smooth=0)); O.append(balls('eyk',[(e+Vector((0,-.001,-.0105)),.0042,0)],[s[5]]))
def drop(dx,L,yy): return [fy(e+Vector((dx*f**.6+.003*math.sin(f*5),-.002-yy*f,-.010-L*f)),.011+.007*f) for f in np.linspace(0,1,24)]
for (dx,L,yy),c in(((-.016,.052,.020),s[1]),((.004,.088,.026),PL),((.023,.060,.022),s[4])): O.append(tubes([drop(dx,L,yy)],'cd',.0015,c))
p=drop(-.016,.052,.020)[-1]; q=puff('c1',star(.036,5,.5),.0085,s[7],rings=8,p=1.7,back=.7); xf(q,frame(p+Vector((0,0,-.019)),(-.2,-1,0),-14)); O.append(q)
p=drop(.004,.088,.026)[-1]; O.append(balls('c2',[(p+Vector((0,0,-.004)),.0058,0),(p+Vector((0,0,-.018)),.0100,1),(p+Vector((.0005,0,-.0315)),.0058,0)],[PL,s[6]])); q=puff('c2h',heart(.024),.0065,s[4],(0,.001),rings=8,back=.7); xf(q,frame(p+Vector((.001,0,-.049)),(.1,-1,0),8)); O.append(q)
p=drop(.023,.060,.022)[-1]; B=bow(.036,PK,s[4]); xf(B,frame(p+Vector((0,0,-.008)),(.2,-1,0),10)); O+=B
run(O,'a_phone',{k:swapper(S,k,O) for k in S},[dict(w=640,h=640,scale=.40,cx=.23,cz=.82),dict(w=500,h=800)])
