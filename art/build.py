"""layers -> WebP + js/assets.js. Incremental."""
import json,os,sys,re,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageFilter
SP=__import__('os').getcwd().replace('\\','/')+'/'; O=SP+'out/'; W='../'
D=json.loads(subprocess.run(['node','-e',"const d=require(process.argv[1]+'js/data.js');console.log(JSON.stringify(d.ITEMS.map(i=>[i.id,i.slot,i.v.map(v=>v.k)])))",W],capture_output=True,text=True).stdout)
base=np.asarray(Image.open(O+'base_nofilter.png').convert('RGBA')).astype('f'); LB=base[...,:3]@np.array([.3,.59,.11],'f'); MB=base[...,3]>200
f32=np.float32
def true(b,W=1250,H=2000):
    """where Blender really starts the crop (it truncates the border in float32)"""
    x0=int(f32(b[0]/W)*f32(W)); x1=int(f32(b[2]/W)*f32(W)); y0=int(f32(1-b[3]/H)*f32(H)); y1=int(f32(1-b[1]/H)*f32(H)); return [x0,H-y1,x1,H-y0]
def fix(b,size): t=true(b); return t if (b[2]-b[0],b[3]-b[1])!=size and (t[2]-t[0],t[3]-t[1])==size else b
new=lambda s,d: not os.path.exists(d) or os.path.getmtime(d)<os.path.getmtime(s)
def sv(im,p,q=88): im.save(p,quality=q,alpha_quality=92,method=5)
def layer(n):
    s=O+n+'.png'; d=W+f'img/w/{n}.webp'
    if new(s,d): sv(Image.open(s).convert('RGBA'),d)
def sheet(n,vs,shade):
    """all colours of one item side by side, then its shadow at half size"""
    J=json.load(open(O+n+'.json')); J['box']=fix(J['box'],Image.open(O+f'{n}_{vs[0]}.png').size); x0,y0,x1,y1=J['box']; w,h=x1-x0,y1-y0; S=[O+f'{n}_{v}.png' for v in vs]; d=W+f'img/w/{n}.webp'; sb=J.get('shbox') if shade and os.path.exists(O+n+'_sh_lit.png') else None
    if sb: sb=fix(sb,Image.open(O+n+'_sh_lit.png').size)
    sw=(sb[2]-sb[0]+1)//2 if sb else 0; sh=(sb[3]-sb[1]+1)//2 if sb else 0
    if any(new(q,d) for q in S+([O+n+'_sh_lit.png'] if sb else [])) or Image.open(d).size!=((w+4)*len(vs)+sw,max(h,sh)):
        A=Image.new('RGBA',((w+4)*len(vs)+sw,max(h,sh)))
        for i,q in enumerate(S):
            im=Image.open(q).convert('RGBA'); im=im.crop((x0,y0,x1,y1)) if im.size==(1250,2000) and (w,h)!=(1250,2000) else im; assert max(abs(im.width-w),abs(im.height-h))<=2,(n,im.size,(w,h)); im=im.crop((0,0,w,h)); A.paste(im,((w+4)*i,0))
        if sb: A.paste(shadow(n,sb).resize((sw,sh),Image.LANCZOS),((w+4)*len(vs),0))
        sv(A,d)
    g={'box':J['box'],'v':vs}
    if sb: g['sh']=sb; g['shr']=[(w+4)*len(vs),0,sw,sh]
    return g
def shadow(n,b):
    a=np.asarray(Image.open(O+n+'_sh_lit.png').convert('RGBA')).astype('f'); x0,y0,x1,y1=b
    if a.shape[:2]==(2000,1250): a=a[y0:y1,x0:x1]
    H,W_=min(a.shape[0],y1-y0),min(a.shape[1],x1-x0); q0=np.zeros((y1-y0,x1-x0,4),'f'); q0[:H,:W_]=a[:H,:W_]; a=q0   # Blender rounds the border by one pixel
    lb=LB[y0:y1,x0:x1]; m=MB[y0:y1,x0:x1]&(a[...,3]>200); r=np.where(m,1-(a[...,:3]@np.array([.3,.59,.11],'f'))/np.maximum(lb,1),0); r=np.clip((r-.035)/.965,0,.8)
    t=Image.fromarray((r*255).astype('uint8')).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.GaussianBlur(1.6)); q=Image.new('RGBA',t.size,(30,12,20,255)); q.putalpha(t); return q
TW,TH=260,224
def tsrc(i,s,v): t=SP+f'th/{i}_{v}.png'; return t if os.path.exists(t) and i!='s_sneak' else O+f'{i}{"_f" if s=="hair" else ""}_{v}.png'
def thumb(id,slot,v):
    if slot=='hair':
        C=Image.new('RGBA',(1250,2000)); bb=json.load(open(O+id+'_b.json'))['box']; fb=json.load(open(O+id+'_f.json'))['box']; C.alpha_composite(Image.open(O+f'{id}_b_{v}.png').convert('RGBA').crop((0,0,bb[2]-bb[0],bb[3]-bb[1])),(bb[0],bb[1])); C.alpha_composite(Image.open(O+'base_sawo.png').convert('RGBA').crop((0,0,1250,900))); tb=json.load(open(O+'base_top.json'))['box']; C.alpha_composite(Image.open(O+'base_top_putih.png').convert('RGBA'),(tb[0],tb[1])); fx=json.load(open(O+'face.json'))['box']
        for l in('f_lid_polos','f_brow_normal_hitam','f_eye_open_cokelat','f_lip_smile_pink'): C.alpha_composite(Image.open(O+l+'.png').convert('RGBA'),(fx[0],fx[1]))
        C.alpha_composite(Image.open(O+f'{id}_f_{v}.png').convert('RGBA'),(fb[0],fb[1])); im=C.crop((322,0,960,550)); return im.resize((TW,TH),Image.LANCZOS)   # same portrait window for every style
    else:
        im=Image.open(tsrc(id,slot,v)).convert('RGBA')
        if id=='o_rain': im.paste((0,0,0,0),(560-342,895-386,560-342+105,im.height))   # back hem scrap
        im=im.crop(im.getbbox())
    k=min(TW/im.width,TH/im.height,1.6); return im.resize((max(1,round(im.width*k)),max(1,round(im.height*k))),Image.LANCZOS)
def item(t):
    id,slot,vs=t; ns=[id+'_b',id+'_f'] if slot=='hair' else [id]
    for n in ns:
        if not os.path.exists(O+n+'.json'): return id,None,['json '+n]
        if json.load(open(O+n+'.json'))['box']==[0,0,1250,2000]: return id,None,['box penuh '+n]
    miss=[f'{n}_{v}' for n in ns for v in vs if not os.path.exists(O+f'{n}_{v}.png')]
    if miss: return id,None,miss
    return id,{n:sheet(n,vs,not n.endswith('_b') or slot!='hair') for n in ns},[]
def tsheet(c):
    cid,L=c; cells=[(i,s,v) for i,s,vs in L for v in vs]
    if not cells: return cid,None
    cols=min(8,len(cells)); rows=-(-len(cells)//cols); d=W+f'img/t/{cid}.webp'; src=[tsrc(i,s,v) for i,s,v in cells]; key=json.dumps([cells,'v2']); kf=SP+f'cache_t_{cid}.txt'
    if any(new(q,d) for q in src) or not os.path.exists(kf) or open(kf).read()!=key:
        A=Image.new('RGBA',(cols*TW,rows*TH))
        for n,(i,s,v) in enumerate(cells): im=thumb(i,s,v); A.paste(im,(n%cols*TW+(TW-im.width)//2,n//cols*TH+(TH-im.height)//2))
        sv(A,d,84); open(kf,'w').write(key)
    return cid,{'c':cols,'r':rows,'p':{f'{i}_{v}':n for n,(i,s,v) in enumerate(cells)}}
def faces():
    J=json.load(open(O+'face.json')); x0,y0,x1,y1=J['box']; w,h=x1-x0,y1-y0; N=[l for l in J['layers'] if os.path.exists(O+l+'.png')]; d=W+'img/w/face.webp'; cols=8
    if any(new(O+l+'.png',d) for l in N) or not os.path.exists(d):
        A=Image.new('RGBA',(cols*w,-(-len(N)//cols)*h))
        for i,l in enumerate(N): A.paste(Image.open(O+l+'.png').convert('RGBA'),(i%cols*w,i//cols*h))
        A.save(d,quality=92,alpha_quality=100,method=6)
    return {'box':J['box'],'c':cols,'p':{l:i for i,l in enumerate(N)}}
def masks():
    """where a top may show while a jacket is worn: one sheet, half size"""
    N=[f[:-4] for f in sorted(os.listdir(SP+'g/clip')) if f.endswith('.png')]; b=[300,360,900,1160]; w,h=(b[2]-b[0])//2,(b[3]-b[1])//2; A=Image.new('RGBA',(w*len(N),h)); d=W+'img/w/clip.webp'
    for i,n in enumerate(N):
        m=Image.open(SP+f'g/clip/{n}.png').convert('L').crop(b).resize((w,h),Image.LANCZOS); q=Image.new('RGBA',(w,h),(255,255,255,255)); q.putalpha(m); A.paste(q,(i*w,0))
    A.save(d,quality=80,alpha_quality=90,method=6); return {'box':b,'w':w,'h':h,'p':{n:i for i,n in enumerate(N)}}
os.makedirs(W+'img/w',exist_ok=True)
CAT={'top':'top','bottom':'bottom','dress':'dress','outer':'outer','shoes':'shoes','socks':'socks','bag':'bag','held':'bag','neck':'acc','belt':'acc','face':'acc','hat':'acc','hair':'hair'}
with ThreadPoolExecutor(6) as ex:
    fz=ex.submit(faces); list(ex.map(layer,['base_terang','base_sawo','base_tan','base_gelap'])); res=list(ex.map(item,D)); good={r[0] for r in res if r[1]}
    ts=dict(ex.map(tsheet,[(c,[d for d in D if CAT[d[1]]==c and d[0] in good]) for c in dict.fromkeys(CAT.values())]))
items={}; bad=[]
for id,r,miss in res:
    if r: items.update(r)
    if miss: bad.append((id,miss[:3]))
for n in('base_top','base_bot'): items[n]=sheet(n,['putih'],True)
r=json.load(open(SP+'skin/riser.json')); th={i:1 for i in good}
A={'items':items,'thumb':th,'thumbs':ts,'face':fz.result(),'mask':masks(),'riser':r,'foot':{'x':647,'base':1970,'tag':1914},'plinth':[197,1653,1097,2113],'wideClip':json.load(open(SP+'clip.json'))}
cr=open(SP+'credits.js',encoding='utf8').read()
open(W+'js/assets.js','w',encoding='utf8',newline='\n').write('/* Letak setiap lapisan pada kanvas 1250 x 2000. */\nwindow.ASSET = '+re.sub(r'\n\s+(-?\d+),?(?=\n|\s)',lambda m:' '+m[0].strip(),json.dumps(A,indent=1))+';\n'+cr)
print(len(th),'of',len(D),'items'); print(bad); print('files',sum(len(f) for _,_,f in os.walk(W))); sz=sum(os.path.getsize(os.path.join(p,f)) for p,_,fs in os.walk(W+'img') for f in fs); print('img MB',round(sz/1e6,2))
