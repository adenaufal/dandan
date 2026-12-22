"""woven and printed cloth tiles + studio reflection maps for skirts and dresses -> g/art/rok_*.png"""
import numpy as np
from PIL import Image, ImageFilter
A='g/art/rok_'; rng=np.random.default_rng(4)
h=lambda s:np.array([int(s[i:i+2],16) for i in(1,3,5)],float)/255
def save(a,n): Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).save(A+n+'.png')
# ---- tartan: one sett = 1024 px ; warp and weft stripes woven in a 2/2 twill
def tartan(name,main,dark,mid,lite,acc):
    N=1024; y,x=np.mgrid[0:N,0:N]; c={k:h(v) for k,v in dict(m=main,d=dark,g=mid,w=lite,a=acc).items()}
    sett=[('m',150),('d',34),('m',26),('d',150),('g',30),('d',70),('w',14),('d',70),('g',30),('d',150),('m',26),('d',34),('m',150),('a',18),('m',26),('a',18),('m',28)]
    S=[]; [S.extend([k]*n) for k,n in sett]; S=(S*2)[:N]; col=np.array([c[k] for k in S])
    tw=(((x//4+y//4)%4)<2); img=np.where(tw[...,None],col[x],col[y]); img*=(.93+.14*rng.random((N,N))[...,None]); img*=(1+.05*np.sin(x*np.pi/4))[...,None]; save(img,name)
tartan('tar_merah','#B3122B','#111111','#1d3a2a','#f4efe2','#e9b63a'); tartan('tar_pink','#FF4FA0','#111111','#5b1f46','#fff4fa','#8ff0ea'); tartan('tar_hijau','#4C7A34','#111111','#16301d','#f3f0dc','#e2502e')
# ---- houndstooth: 8x8 threads, 2/2 twill (true weave drafting)
def hound(name,a,b):
    T=8*4; s=16; a,b=h(a),h(b); y,x=np.mgrid[0:T,0:T]; dark=lambda t:(t%8)<4; up=((x-y)%4)<2; g=np.where(up,dark(x),dark(y)); g=np.kron(g,np.ones((s,s)))
    im=Image.fromarray((g*255).astype('uint8')); g=np.asarray(im.filter(ImageFilter.GaussianBlur(1.6)),float)/255; g=np.clip((g-.5)*3+.5,0,1)[...,None]; yy,xx=np.mgrid[0:T*s,0:T*s]; q=1+.05*np.sin(xx*np.pi/4)[...,None]*np.sin(yy*np.pi/4)[...,None]; save((a*g+b*(1-g))*q*(.965+.05*rng.random((T*s,T*s,1))),name)
hound('hound_hijau','#4f8a5e','#F4FDFB'); hound('hound_koral','#D2503F','#FFF6E8'); hound('hound_biru','#2f69bd','#FFFFFF')
# ---- studio reflection maps (equirect, only seen by glossy rays). azimuth 0 = towards the camera, + = screen right
W,H=2048,1024; v,u=np.mgrid[0:H,0:W]; az=(.25-(u+.5)/W)*360; az=(az+180)%360-180; el=90-(v+.5)/H*180
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def box(a0,a1,e0,e1,f=1.2): return sm(a0-f,a0+f,az)*(1-sm(a1-f,a1+f,az))*sm(e0-f,e0+f,el)*(1-sm(e1-f,e1+f,el))
g=lambda *c:np.array(c)
im=np.zeros((H,W,3))+g(.035,.04,.05); im+=sm(-90,90,el)[...,None]*g(.05,.055,.07)
im+=box(-78,-58,-35,70)[...,None]*g(1,1,1)*1.0+box(-44,-37,-50,60)[...,None]*g(.9,.95,1)+box(52,72,-30,60)[...,None]*g(.85,.95,1)*.9+box(28,31,-45,50)[...,None]*g(.6,.85,1)*.8+box(100,150,-60,60)[...,None]*g(.35,.6,1)*.35+box(-150,-105,-60,60)[...,None]*g(1,.55,.72)*.25+box(-24,-15,-40,72)[...,None]*g(.95,.98,1)+box(9,13,-30,70)[...,None]*g(.8,.9,1)*.9+box(-30,20,60,80)[...,None]*.8
save(im,'env_vinyl')
s=np.interp(el[:,0],[-90,-50,-22,-7,-5,5,8,14,40,62,90],[.80,.97,.86,.42,.13,.10,.55,.72,.80,1,1]); im=s[:,None,None]*np.ones((H,W,1))*g(.93,.97,1.0)
im+=box(-80,-55,-60,75)[...,None]*.6+box(48,66,-60,70)[...,None]*g(.45,.6,.75)-box(-52,-38,-70,70)[...,None]*.42-box(70,95,-70,70)[...,None]*.40-box(8,20,-70,50)[...,None]*.25+box(-36,-31,-60,60)[...,None]*g(.5,.2,.0)+box(24,30,-60,60)[...,None]*g(-.3,.15,.4)
save(im,'env_foil')
