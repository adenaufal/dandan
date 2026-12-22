"""Tops A artwork: butterfly plastisol prints, scalloped lace tile, embroidery. python g/_tara_art.py -> g/art/ta_*.png"""
import math,random,numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
UPW="M10,-26 C36,-150 150,-318 322,-352 C420,-370 476,-330 452,-252 C438,-206 430,-186 436,-150 C440,-96 372,-34 262,-10 C170,8 70,8 10,-26Z"
LOW="M10,-6 C96,10 214,6 292,44 C356,78 352,142 300,166 C306,206 268,232 236,226 C240,276 262,316 250,372 C214,352 186,306 168,262 C120,236 40,140 10,-6Z"
def wing(c,k):
    """one side; c = (dark,main,light,accent)"""
    d,m,l,a=c; o=[]
    o.append(f'<path d="{UPW}" fill="{d}"/><path d="{LOW}" fill="{d}"/>')
    o.append(f'<clipPath id="u{k}"><path d="{UPW}"/></clipPath><clipPath id="l{k}"><path d="{LOW}"/></clipPath>')
    # cells, drawn one by one like a cut stencil
    cells=['M40,-52 C70,-140 140,-236 226,-288 C214,-214 150,-108 40,-52Z','M60,-46 C160,-104 232,-206 248,-298 C290,-318 338,-326 372,-318 C340,-236 220,-110 60,-46Z','M78,-38 C220,-94 336,-206 384,-312 C420,-304 426,-276 414,-240 C404,-210 398,-196 398,-178 C300,-110 180,-56 78,-38Z','M96,-28 C200,-48 310,-100 400,-160 C404,-108 340,-56 250,-36 C190,-24 140,-22 96,-28Z']
    fills=[m,l,m,a]
    o+= [f'<path d="{p}" fill="{f}"/>' for p,f in zip(cells,fills)]
    low=['M34,16 C110,34 200,28 268,58 C312,82 312,116 284,132 C200,120 96,82 34,16Z','M42,38 C104,94 190,136 270,146 C276,176 254,198 230,196 C160,170 84,112 42,38Z','M50,64 C96,130 150,178 208,204 C214,250 222,290 228,330 C206,304 192,276 182,244 C130,216 84,144 50,64Z']
    o+= [f'<path d="{p}" fill="{f}"/>' for p,f in zip(low,(a,m,l))]
    # halftone inside the big cells
    H=[]
    for i in range(26):
        for j in range(26):
            x=30+i*17+(j%2)*8.5; y=-350+j*15; r=max(0,6.6*(1-math.hypot(x-60,y+40)/330))
            if r>1: H.append(f'<circle cx="{x}" cy="{y}" r="{r:.1f}"/>')
    o.append(f'<g clip-path="url(#u{k})" fill="{d}" opacity=".85">'+''.join(H)+'</g>')
    dots=[(300,-338,7),(340,-342,8),(384,-338,9),(424,-318,10),(438,-284,9),(430,-250,8),(420,-212,7),(418,-176,7),(414,-138,8),(392,-104,7),(356,-76,6),(318,74,8),(330,104,9),(316,136,8),(290,170,7),(282,196,8),(256,212,6),(236,250,6),(240,286,5)]
    o+= [f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff"/>' for x,y,r in dots]
    o.append('<path d="M58,-92 C100,-190 170,-262 214,-278 C170,-224 104,-160 58,-92Z" fill="#fff" opacity=".9"/><path d="M60,32 C120,46 190,42 240,62 C180,64 110,58 60,32Z" fill="#fff" opacity=".85"/>')
    return ''.join(o)
def star(x,y,r,f,rot=0):
    p=[]
    for i in range(8): a=math.radians(rot+i*45); q=r if i%2==0 else r*.2; p.append(f'{x+q*math.sin(a):.1f},{y-q*math.cos(a):.1f}')
    return f'<polygon points="{" ".join(p)}" fill="{f}"/>'
def butterfly(c):
    d,m,l,a=c
    body=f'<path d="M0,-92 C13,-84 15,-60 11,-40 C18,-10 14,60 0,150 C-14,60 -18,-10 -11,-40 C-15,-60 -13,-84 0,-92Z" fill="{d}"/><path d="M-3,-70 C4,-40 4,20 -1,90 C-7,30 -8,-30 -3,-70Z" fill="{l}"/><path d="M4,-88 C14,-150 40,-196 86,-214 M-4,-88 C-14,-146 -46,-186 -88,-196" fill="none" stroke="{d}" stroke-width="8" stroke-linecap="round"/><circle cx="90" cy="-215" r="11" fill="{a}" stroke="{d}" stroke-width="5"/><circle cx="-92" cy="-197" r="11" fill="{a}" stroke="{d}" stroke-width="5"/>'
    sw=f'<path d="M-330,300 C-210,352 -90,330 -10,268 C60,214 130,250 104,300 C84,334 40,318 54,288" fill="none" stroke="{d}" stroke-width="15" stroke-linecap="round"/><path d="M-330,300 C-210,352 -90,330 -10,268 C60,214 130,250 104,300" fill="none" stroke="{a}" stroke-width="6" stroke-linecap="round"/>'
    g=f'{sw}<g transform="translate(6,-14) rotate(-9) scale(.88)"><g transform="scale(1.02,1)">{wing(c,"r")}</g><g transform="scale(-.90,.97) rotate(5)">{wing(c,"q")}</g>{body}</g>'+star(-392,196,62,a)+star(-318,120,30,m)+star(300,-418,42,a,10)+star(318,268,32,m)
    return f'<svg width="1200" height="1000" viewBox="-520 -500 1040 867" xmlns="http://www.w3.org/2000/svg">{g}</svg>'
def crack(f,seed=3):
    from scipy.spatial import cKDTree
    im=np.array(Image.open(f)).astype(float); h,w=im.shape[:2]; r=np.random.default_rng(seed)
    yy,xx=np.mgrid[0:h,0:w]
    def low(s,sd):
        q=np.random.default_rng(sd).random((h//s+3,w//s+3)); return np.array(Image.fromarray((q*255).astype('u1')).resize((w,h),Image.BICUBIC)).astype(float)/255
    wx=xx+26*(low(60,5)-.5)+8*(low(14,6)-.5); wy=yy+26*(low(60,7)-.5)+8*(low(14,8)-.5)
    pts=r.random((620,2))*[w,h]; t=cKDTree(pts*[1,1.5]); D,_=t.query(np.stack([wx.ravel(),wy.ravel()*1.5],1),k=2); e=(D[:,1]-D[:,0]).reshape(h,w)
    wear=low(150,11); wid=np.clip((wear-.38)*12,0,4.0); cut=np.clip((e-wid)/1.6,0,1); cut[wid<.3]=1
    sp=(low(5,21)>.86)&(wear>.62); cut[sp]*=.15
    im[...,3]*=cut; Image.fromarray(im.astype('u1')).save(f)
def lace():
    """one repeat 480x400. v=0 bottom = scallops. White, holes transparent."""
    W=480; o=[]
    P=lambda d,s=9,f='none':f'<path d="{d}" fill="{f}" stroke="#fff" stroke-width="{s}" stroke-linecap="round" stroke-linejoin="round"/>'
    # ground net
    net=''.join(P(f'M{x},0 L{x+200},400 M{x},0 L{x-200},400',3.6) for x in range(-240,760,24))
    body=f'<clipPath id="c"><path d="M-20,0 H500 V250 C470,250 440,270 420,300 C360,392 120,392 60,300 C40,270 10,250 -20,250Z"/></clipPath><g clip-path="url(#c)"><rect width="480" height="400" fill="#fff" opacity=".18"/>{net}</g>'
    top=P('M0,14 H480',26)+P('M0,46 H480',7)+''.join(f'<circle cx="{x}" cy="68" r="9" fill="#fff"/>' for x in range(20,480,40))
    sc='M0,262 C30,262 52,276 70,304 C130,384 350,384 410,304 C428,276 450,262 480,262'
    edge=P(sc,22)+P('M0,236 C40,236 70,250 92,282 C140,350 340,350 388,282 C410,250 440,236 480,236',7)
    pic=''.join(f'<circle cx="{240+172*math.sin(a):.0f}" cy="{294+78*math.cos(a):.0f}" r="13" fill="none" stroke="#fff" stroke-width="8"/>' for a in [math.radians(q) for q in range(-76,77,19)])
    def flower(x,y,r,n=6,s=9):
        z=''
        for i in range(n):
            a=360/n*i; z+=f'<g transform="translate({x},{y}) rotate({a})"><path d="M0,-{r*.2} C{r*.55},-{r*.5} {r*.45},-{r} 0,-{r} C-{r*.45},-{r} -{r*.55},-{r*.5} 0,-{r*.2}Z" fill="#fff" fill-opacity=".92" stroke="#fff" stroke-width="{s*.5}"/></g>'
        return z+f'<circle cx="{x}" cy="{y}" r="{r*.2}" fill="#fff"/>'
    lf=lambda x,y,a,k=1:f'<g transform="translate({x},{y}) rotate({a}) scale({k})"><path d="M0,0 C26,-18 30,-52 0,-84 C-30,-52 -26,-18 0,0Z" fill="#fff"/></g>'
    f=flower(240,204,74)+flower(0,160,46,5)+flower(480,160,46,5)+lf(150,236,-70)+lf(330,236,70)+lf(152,176,-46,.8)+lf(328,176,46,.8)+P('M70,176 C110,210 130,230 160,238 M410,176 C370,210 350,230 320,238',8)+lf(92,128,20,.6)+lf(388,128,-20,.6)
    return f'<svg width="480" height="400" viewBox="0 0 480 400" xmlns="http://www.w3.org/2000/svg">{body}{top}{pic}{edge}{f}</svg>'
def stitchfill(d,col,ang,k,sp=4.2,w=3.4):
    """satin-stitch look: parallel thread lines clipped to a shape"""
    L=''.join(f'<path d="M-400,{y} H400" />' for y in np.arange(-400,400,sp)); return f'<clipPath id="{k}"><path d="{d}"/></clipPath><path d="{d}" fill="{col}" opacity=".9"/><g clip-path="url(#{k})"><g transform="rotate({ang})" stroke="#000" stroke-opacity=".22" stroke-width="1.3" fill="none">{L}</g></g>'
_n=[0]
def motif(x,y,a,s,kind,c):
    _n[0]+=1; k=f'm{_n[0]}'
    leaf='M0,0 C30,-20 34,-62 0,-100 C-34,-62 -30,-20 0,0Z'; pet='M0,-12 C26,-24 36,-66 0,-82 C-36,-66 -26,-24 0,-12Z'
    if kind=='leaf': g=stitchfill(leaf,c,24,k)
    else:
        g=''.join(f'<g transform="rotate({i*60})">{stitchfill(pet,c[0],0,k+str(i))}</g>' for i in range(6))+f'<circle r="17" fill="{c[1]}"/>'+''.join(f'<circle cx="{25*math.cos(t):.1f}" cy="{25*math.sin(t):.1f}" r="5" fill="{c[1]}"/>' for t in np.linspace(0,6.28,9)[:-1])
    return f'<g transform="translate({x},{y}) rotate({a}) scale({s})">{g}</g>'
def placket(c):
    """420x1200 front placket: two borders, vine and flowers. c=(main,accent,leaf)"""
    m,a,l=c; o=f'<path d="M22,0 V1200 M398,0 V1200" stroke="{m}" stroke-width="20" stroke-dasharray="15 6"/><path d="M50,0 V1200 M370,0 V1200" stroke="{a}" stroke-width="7" stroke-dasharray="16 9"/>'
    v='M210,30 '+' '.join(f'C{330 if i%2 else 90},{30+i*285+80} {330 if i%2 else 90},{30+i*285+205} 210,{30+(i+1)*285}' for i in range(4)); o+=f'<path d="{v}" fill="none" stroke="{l}" stroke-width="13" stroke-dasharray="20 4"/>'
    for i in range(4):
        s=1 if i%2 else -1; y=30+i*285+142; o+=motif(210-s*62,y,20*i,.98,'fl',(m,a))+motif(210+s*96,y-76,s*62,.72,'leaf',l)+motif(210+s*98,y+70,s*118,.72,'leaf',l)
        o+=''.join(f'<circle cx="{210+s*q}" cy="{y+p}" r="11" fill="{a}"/>' for q,p in((128,-10),(120,18)))
    return f'<svg width="420" height="1200" viewBox="0 0 420 1200" xmlns="http://www.w3.org/2000/svg">{o}</svg>'
def border(c):
    """480x200 repeat for cuffs and hem"""
    m,a,l=c; o=f'<path d="M0,16 H480 M0,184 H480" stroke="{m}" stroke-width="18" stroke-dasharray="15 5"/><path d="M0,38 H480 M0,162 H480" stroke="{a}" stroke-width="6" stroke-dasharray="15 9"/><path d="M0,100 C60,40 180,40 240,100 C300,160 420,160 480,100" fill="none" stroke="{l}" stroke-width="11" stroke-dasharray="20 4"/>'
    o+=motif(120,112,10,.62,'fl',(m,a))+motif(360,88,40,.62,'fl',(m,a))+motif(226,60,40,.42,'leaf',l)+motif(256,140,220,.42,'leaf',l)+motif(30,62,-60,.42,'leaf',l)+motif(450,138,120,.42,'leaf',l)
    return f'<svg width="480" height="200" viewBox="0 0 480 200" xmlns="http://www.w3.org/2000/svg">{o}</svg>'
BF={'pink':('#6d1040','#e83e8c','#ffe9f3','#19b7b4'),'biru':('#123a73','#2f7fd1','#e6f6ff','#ff9a2e'),'putih':('#1d5a24','#7ac943','#f1ffd8','#ff4f9e')}
EM={'krem':('#c85a32','#e9a92f','#4f7a4a'),'hijau':('#f6e7b4','#e8743b','#c9dc8a')}
if __name__=='__main__':
    J=[(f'g/art/ta_bf_{k}.png',butterfly(c),1200,1000) for k,c in BF.items()]+[('g/art/ta_lace.png',lace(),480,400)]
    for k,c in EM.items(): J+=[(f'g/art/ta_pl_{k}.png',placket(c),420,1200),(f'g/art/ta_bo_{k}.png',border(c),480,200)]
    with sync_playwright() as p:
        b=p.chromium.launch(); pg=b.new_page()
        for f,s,w,h in J: pg.set_viewport_size(dict(width=w,height=h)); pg.set_content('<style>*{margin:0}svg{display:block}</style>'+s); pg.screenshot(path=f,omit_background=True)
        b.close()
    for i,k in enumerate(BF): crack(f'g/art/ta_bf_{k}.png',3+i)
