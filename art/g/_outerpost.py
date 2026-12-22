"""post step for the o_* layers: python g/_outerpost.py o_puffer o_rain ...
1) rain: lift alpha where the PVC shines (needs the gloss pass from o_rain -- final)
2) all: close the hairline where the garment passes behind the neck, arm or hand (partial holdout pixel over a partial body pixel)
raw renders are kept in bl/o/<file>.raw.png, so it is safe to run twice"""
import sys,shutil,os,json,numpy as np
from PIL import Image,ImageFilter
S=__import__('os').getcwd().replace('\\','/')+'/'; L=lambda p:np.asarray(Image.open(p).convert('RGBA')).astype(float)/255
base=L(S+'out/base_nofilter.png')[...,3]
for n in sys.argv[1:]:
    m=json.load(open(S+f'out/{n}.json')); x,y,_,_=m['box']
    for v,f in m['variants'].items():
        p=S+'out/'+f; raw=S+'bl/o/'+f+'.raw.png'; src=L(p); tag=S+'bl/o/'+f+'.done'
        if not (os.path.exists(tag) and abs(float(open(tag).read())-os.path.getmtime(p))<.01): shutil.copy(p,raw)     # fresh render
        im=L(raw); a=im[...,3]; C=im[...,:3]
        if n=='o_rain':
            sp=Image.open(S+'bl/o/o_rain_spec.png').convert('RGBA').filter(ImageFilter.GaussianBlur(1.1)); sp=np.asarray(sp).astype(float)/255; h=np.clip((sp[...,:3].mean(2)-.12)*1.1,0,.80)*sp[...,3]
            A=h+a*(1-h); C=(h[...,None]+C*(a*(1-h))[...,None])/np.maximum(A,1e-4)[...,None]; a=A
        else:
            b=base[y:y+a.shape[0],x:x+a.shape[1]]; bd=np.asarray(Image.fromarray((b*255).astype('uint8')).filter(ImageFilter.MaxFilter(5)))/255.; ad=np.asarray(Image.fromarray((a*255).astype('uint8')).filter(ImageFilter.MaxFilter(5)))/255.; e=(bd>.5)&(b<.985)&(a>.02)&(ad>.95); q=np.zeros_like(C); w=np.zeros_like(a)
            for dy in(-2,-1,0,1,2):
                for dx in(-2,-1,0,1,2): sh=np.roll(a,(dy,dx),(0,1))**4/(1+dy*dy+dx*dx); q+=np.roll(C,(dy,dx),(0,1))*sh[...,None]; w+=sh
            C=np.where((a<.6)[...,None]&(w>.05)[...,None],q/np.maximum(w,1e-6)[...,None],C)      # garment colour pulled under the skin edge
            a=np.where(e,1-(1-a)*.2,a); e2=(b>.02)&(b<.985)&(ad>.95); a=np.where(e2,np.maximum(a,1-b**2),a)
        Image.fromarray((np.dstack([np.clip(C,0,1),a])*255+.5).astype('uint8')).save(p); open(tag,'w').write(repr(os.path.getmtime(p)))
        print(n,v,im.shape,'translucent share',round(float(((a>.05)&(a<.9)).sum()/(a>.05).sum()),3))
