"""Capri leggings: second-skin jersey, elastic waistband, flat-lock side seam, coverstitched hem with a side notch and bow, wrinkles at knee, hip and calf"""
import sys; sys.path.insert(0,'./g')
from _pants import *
FINAL='final' in sys.argv
load(); noarms()
HZ=.205; wl=lambda p:.990-.010*math.cos(p.x*9)
def notch(p):   # little V vent on the outside of the calf
    s,th,_=legc(p); return .030*max(0,1-abs(adiff(th,48))/20)
o=cut('capri',[lambda p:p.z-wl(p),lambda p:-(p.z-HZ-notch(p))],off=.0045,level=2); setpat(o)
rn=random.Random(21); L=[]
for s in(1,-1):
    for i in range(7): L.append((s,.435+.021*i+rn.uniform(-.004,.004),rn.choice([-75,78])+rn.uniform(-10,10),rn.uniform(55,85),rn.uniform(-.020,.020),.0068,.0044*rn.uniform(.7,1.2)))
    for i in range(3): L.append((s,.415+.03*i,rn.uniform(-15,15),rn.uniform(50,70),rn.uniform(-.01,.01),.0075,.0024))
    for i in range(5): L.append((s,.868-.020*i+rn.uniform(-.003,.003),-36+rn.uniform(-8,8),rn.uniform(40,62),-.022-.006*i,.0066,.0038*rn.uniform(.8,1.2)))
    for i in range(5): L.append((s,.232+.026*i+rn.uniform(-.004,.004),rn.uniform(-60,60),rn.uniform(60,110),rn.uniform(-.012,.012),.0070,.0030*rn.uniform(.7,1.3)))
    for i in range(3): L.append((s,.60+.055*i,rn.choice([-70,70]),50,rn.uniform(-.03,.03),.010,.0024))
displace(o,wrinkles(L)); unclip(o,.003)
# arc-length coordinate for the print
r=rest(o); A=o.data.attributes.new('zeb','FLOAT_VECTOR','POINT'); q=np.zeros((len(r),3),'f')
for i,p in enumerate(r):
    p=Vector(p); s,th,rd=legc(p); u=s*(.100+.053*math.radians(th)); k=ss(.80,.93,p.z); u=lerp(u,p.x*(1+.25*ss(.10,.17,abs(p.x))),k); q[i]=(u,0,p.z)
A.data.foreach_set('vector',q.ravel())
def zebra():
    m,p=base('zebra',.58,Sheen_Weight=.35,Sheen_Roughness=.35); N,K=nd(m); sx=N.new('ShaderNodeSeparateXYZ'); K(att(m,'zeb'),sx.inputs[0]); cv=N.new('ShaderNodeCombineXYZ')
    K(math_(m,'ADD',math_(m,'DIVIDE',sx.outputs[0],.80),.5),cv.inputs[0]); K(math_(m,'DIVIDE',math_(m,'ADD',sx.outputs[2],.10),1.15),cv.inputs[1])
    t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(ART+'zebra.png',check_existing=True); K(cv.outputs[0],t.inputs[0]); K(mixc(m,t.outputs['Color'],srgb('#17161a'),srgb('#f7f5f1')),p.inputs['Base Color']); bump(m,p,waves(m,att(m),95,'X'),.08,.0006); return m
M={'putih':jersey('#f4f4f3','putih'),'hitam':jersey('#141418','hitam'),'zebra':zebra()}; WB={'putih':knit('#f6f6f5','w1',rib=230),'hitam':knit('#24242a','w2',rib=230),'zebra':knit('#1c1b20','w3',rib=230)}
TH={'putih':cotton('#b9bec8','t1'),'hitam':cotton('#8b8d99','t2'),'zebra':cotton('#ff2f7d','t3')}; BO={'putih':satin('#8fd6f5','b1'),'hitam':satin('#ff4fa0','b2'),'zebra':satin('#ff2f7d','b3')}
D,W,T,B=M['putih'],WB['putih'],TH['putih'],BO['putih']; o.data.materials.append(D)
wb=patch(o,[lambda p:p.z-wl(p)-.001,lambda p:-(p.z-wl(p)+.034)],'wb',W,lift=.0008,thick=.0030,bulge=.0012,bw=.012); S=Surf(o); st=[]; hem=lambda p,g:p.z-HZ-notch(p)-g
st+=[isoline(wb,lambda p,q=q:p.z-(wl(p)-q),'st',.0009,T,dash=(.0055,.0028),lift=.0038) for q in(.006,.028)]
bnd=patch(o,[lambda p:-(p.z-HZ-notch(p)+.0004),lambda p:p.z-HZ-notch(p)-.022],'band',D,lift=.0006,thick=.0026)
st+=[isoline(bnd,lambda p,g=g:hem(p,g),'st',.0010,T,dash=(.0058,.0028),lift=.0034) for g in(.0125,.0185)]
side=lambda p:p.y-sidey(p.z); out=lambda p:abs(p.x)>ax(p.z)+.008 and HZ+.03<p.z<wl(p)-.035 and abs(p.x)<.3
st+=[isoline(o,lambda p,g=g:side(p)+g,'st',.0009,T,dash=(.0055,.0028),lift=.0028,filt=out) for g in(0,.006)]; cf=isoline(o,lambda p:p.x,'cf',.0010,D,lift=.0026,filt=lambda p:p.y<.03 and .862<p.z<wl(p)-.033)
bows=[]
for s in(1,-1):     # satin bow above each notch
    c=lambda th,z,l=0:(lambda pn:(pn[0]+pn[1]*(.005+l),pn[1]))(S.leg(s,th,z))
    z0=HZ+.066
    for g in(1,-1):
        lp=[c(48+g*a,z0+b,l) for a,b,l in crv(((0,0,.003),(13,.010,.009),(29,.019,.010),(39,.011,.006),(37,-.005,.004),(20,-.010,.007),(0,-.001,.005)))]; bows.append(ribbon('bow',lp,.0125,.0013,B,lift=0,sm=1,taper=lambda t:.45+.75*math.sin(math.pi*min(1,max(0,t)))))
        tl=[c(48+g*a,z0-b,l) for a,b,l in crv(((0,0,.004),(7,.012,.004),(14,.022,.003),(20,.030+.005*(g*s>0),.005)))]; bows.append(ribbon('tail',tl,.0105,.0012,B,lift=0,sm=1,taper=lambda t:.5+.6*t))
    p,n=c(48,z0,.004); bows.append(lathe('bk',p,n,[(.0062,0),(.0072,.003),(.0055,.006),(.0001,.0072)],B,16))
finish(o,.0020,1); O=[o,wb,bnd,cf]+st+bows
V={k:colour([(q,0,M[k]) for q in(o,bnd,cf)]+[(wb,0,WB[k])]+[(q,0,TH[k]) for q in st]+[(q,0,BO[k]) for q in bows]) for k in M}
shots(O,'b_capri',FINAL,V,views=[(.55,0,.80),(.62,.03,.35)])
