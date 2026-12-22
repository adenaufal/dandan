import json,numpy as np
from PIL import Image,ImageFilter,ImageDraw
SP=__import__('os').getcwd().replace('\\','/')+'/'; W='../'
# glass overlays: keep only the light and dark parts of the rendered recess
for k in 'AB':
    L=json.load(open(SP+f'skin/{k}.json')); im=Image.open(SP+f'skin/{k}_up.png').convert('RGB')
    for n in('lcd','win'):
        x0,y0,x1,y1=[v*2 for v in L[n][:4]]; a=np.asarray(im.crop((x0,y0,x1,y1))).astype(float); l=a@[.3,.59,.11]; h,w=l.shape; med=np.median(l[h//4:h*3//4,w//4:w*3//4]); up=np.clip((l-med-6)/(255-med),0,1)*(.95 if n=='lcd' else .6); dn=np.clip((med-l-4)/med,0,1)*.75
        o=np.zeros((h,w,4)); o[...,:3]=np.where((up>=dn)[...,None],255,[14,26,46]); o[...,3]=np.maximum(up,dn)*255; Image.fromarray(o.astype('uint8')).save(W+f'img/ui/glass{k}_{n}.webp',quality=90)
G=1857; cx=647
p=Image.open(SP+'skin/plinth.png').convert('RGBA'); C=Image.new('RGBA',(900,460)); sh=Image.new('L',C.size); d=ImageDraw.Draw(sh); d.ellipse((90,250,810,382),fill=150); sh=sh.filter(ImageFilter.GaussianBlur(17)); S=Image.new('RGBA',C.size,(8,20,34,255)); S.putalpha(sh); C.alpha_composite(S); C.alpha_composite(p,(50,0))
b=p.getbbox(); print('plinth bbox',b)
ct=Image.new('L',C.size); d=ImageDraw.Draw(ct); oy=200    # disc centre is y=200 in this canvas
for x in(517,771): d.ellipse((x-cx+450-74,oy-9,x-cx+450+74,oy+15),fill=150)
ct=ct.filter(ImageFilter.GaussianBlur(8)); S=Image.new('RGBA',C.size,(20,34,56,255)); S.putalpha(ct); t=Image.new('RGBA',C.size); t.paste(S,(0,0)); C.alpha_composite(t); C.save(W+'img/ui/plinth.webp',quality=92); C.save(SP+'view/plinth.png')
r=Image.open(SP+'skin/riser.png').convert('RGBA'); r.save(SP+'view/riser.png'); print('riser bbox',r.getbbox()); q=r.getbbox(); r.crop(q).save(W+'img/w/riser.webp',quality=90)
bg=Image.new('RGB',(1250,2000),(130,170,205)); bg.paste(C,(cx-450,G-4-oy),C); bg2=bg.copy(); bg2.paste(r,(cx-400,G-4-200),r); a=Image.open(SP+'out/base_nofilter.png').convert('RGBA'); bg2.paste(a,(0,0),a); s=Image.open(SP+'out/s_sneak_pink.png'); bx=json.load(open(SP+'out/s_sneak.json'))['box']; bg.paste(a,(0,0),a); bg.paste(s,(bx[0],bx[1]),s)
o=Image.new('RGB',(1800,560)); o.paste(bg.crop((200,1440,1100,2000)),(0,0)); o.paste(bg2.crop((200,1440,1100,2000)),(900,0)); o.save(SP+'view/stand.png')
json.dump([q[0]+247,q[1]+1653,q[2]+247,q[3]+1653],open(SP+'skin/riser.json','w'))
