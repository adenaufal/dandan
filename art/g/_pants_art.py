"""zebra print for the capri: warped stripes with fork dislocations, like the real coat. u=arc length around the leg, z=height. domain u -.40..40, z -.10..1.05"""
import numpy as np
from PIL import Image,ImageFilter
S=2200; W,H=int(.80*S),int(1.15*S); u=np.linspace(-.4,.4,W)[None,:]; z=np.linspace(1.05,-.10,H)[:,None]
r=np.random.default_rng(11)
def vn(n,m,sd): return np.asarray(Image.fromarray(np.random.default_rng(sd).random((n,m)).astype('f')).resize((W,H),Image.BICUBIC))-.5
s=np.sign(u); a=np.abs(u)-.10
ph=2*np.pi*(z*30+a*a*85+a*4.5*s+vn(9,7,2)*1.7+vn(24,18,3)*.45)
for i in range(46): c=(r.uniform(-.33,.33),r.uniform(0,1.0)); ph=ph+r.choice([-1,1])*np.arctan2(z-c[1],u-c[0])
v=np.sin(ph)+vn(40,26,5)*.55+.08
im=Image.fromarray((np.clip(v*9+.5,0,1)*255).astype('u1')).filter(ImageFilter.GaussianBlur(1.4)); im=im.point(lambda x:max(0,min(255,int((x-128)*2.4+128))))
im.save('g/art/zebra.png'); im.resize((W//3,H//3)).save('view/pz.png')
