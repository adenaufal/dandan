"""Painted denim wash masks (front projection, pattern space x -.32..32, z -.30..1.05). plain python + PIL + numpy"""
import numpy as np,random,math
from PIL import Image,ImageDraw,ImageFilter
S=2500; X0,Z0,X1,Z1=-.32,-.30,.32,1.05; W,H=int((X1-X0)*S),int((Z1-Z0)*S)
P=lambda x,z:((x-X0)*S,(Z1-z)*S)
xs=np.linspace(X0,X1,W)[None,:]; zs=np.linspace(Z1,Z0,H)[:,None]
def vn(sx,sz,seed):
    r=np.random.default_rng(seed); a=r.random((max(2,int((Z1-Z0)/sz)),max(2,int((X1-X0)/sx)))).astype('f'); return np.asarray(Image.fromarray(a).resize((W,H),Image.BICUBIC))
def sst(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def layer(strokes,blur):
    im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im)
    for pts,w,a in strokes:
        n=26; p0,p1,p2=[np.array(q) for q in pts]
        for i in range(n):
            t=i/(n-1); c=(1-t)**2*p0+2*t*(1-t)*p1+t*t*p2; r=w*S*(.25+.75*math.sin(math.pi*min(1,t*.9+.1)))/2; x,y=P(*c)
            d.ellipse((x-r*2.2,y-r,x+r*2.2,y+r),fill=int(255*a))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(blur*S)),'f')/255
def wash(f,base=.30,thigh=.42,whisk=.34,knee=.12,hem=.25,wl=.985,hemz=-.196,seed=1,cx=.104,hemk=1,ktop=.50,flare=0):
    R=random.Random(seed); a=np.full((H,W),base,'f')
    a+=(vn(.05,.09,seed)-.5)*.10+(vn(.012,.05,seed+1)-.5)*.06
    for s in(1,-1):
        cxz=s*(cx-.004); wx=.042+.012*sst(.5,.8,zs)
        g=np.exp(-((xs-cxz)/wx)**2*1.1)*sst(.40,.56,zs)*(1-sst(.80,.905,zs)); g*=.72+.55*vn(.02,.07,seed+5+s)
        a+=g*thigh
        k=np.exp(-((xs-s*cx)/.045)**2)*np.exp(-((zs-(ktop-.01))/.055)**2); a+=k*knee
        sh=np.exp(-((xs-s*cx)/.05)**2)*(1-sst(.0,.40,zs)); a+=sh*thigh*.28
        L=[];D=[]
        for i in range(6):          # whiskers fan from the crotch point to the hip bone
            z0=.872+.012*i+R.uniform(-.003,.003); x0=.020+.004*i; x1=.128+R.uniform(-.018,.018); z1=.852+.0235*i+R.uniform(-.004,.004); mid=((x0+x1)/2,(z0+z1)/2-.007+R.uniform(-.003,.003))
            L.append((((s*x0,z0),(s*mid[0],mid[1]),(s*x1,z1)),R.uniform(.0055,.0085),R.uniform(.75,1))); D.append((((s*x0,z0-.011),(s*mid[0],mid[1]-.011),(s*x1,z1-.011)),.006,.8))
        for i in range(4):          # knee honeycomb
            z=ktop-.03+.022*i; L.append((((s*(cx-.045),z+.008*(-1)**i),(s*cx,z-.006),(s*(cx+.040),z+.008*(-1)**(i+1))),.005,.45))
        a+=layer(L,.0022)*whisk-layer(D,.0028)*whisk*.55
        # outseam and inseam roping
        for xe in (.160,):
            q=np.exp(-((np.abs(xs)-xe)/.006)**2)*sst(.45,.55,zs)*(1-sst(.84,.88,zs)); a+=q*(.05+.10*sst(.3,.9,vn(.05,.008,seed+9+s)))
    h=1-sst(hemz+.004,hemz+.055,zs); a+=h*hem*(.55+.75*vn(.012,.02,seed+20)); a+=(1-sst(hemz+.002,hemz+.012,zs))*hem*.8
    a+=np.exp(-((zs-wl+.002)/.005)**2)*.18+np.exp(-((zs-wl+.036)/.003)**2)*.12
    Image.fromarray((np.clip(a,0,1)*255).astype('u1')).filter(ImageFilter.GaussianBlur(1)).save('g/art/'+f)
if __name__=='__main__':
    wash('wash_flare.png'); wash('wash_dark.png',base=.22,thigh=.36,whisk=.30,knee=.10,hem=.30,seed=4)
    wash('wash_skinny.png',base=.24,thigh=.30,whisk=.30,knee=.16,hem=.06,hemz=-.03,seed=8)
