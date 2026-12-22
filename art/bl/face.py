"""Painted face decals (2048 px = 0.32 m, eye line at y=1024). Hand-authored vector paint, rasterised by Chromium."""
import json,sys,random,math
C=1024; EX=292; EY=1044; EZ=1.14
def taper(pts,w0,w1,wm=None):
    """tapered ink stroke polygon along a quadratic p0,p1,p2; width w0->wm->w1"""
    (x0,y0),(x1,y1),(x2,y2)=pts; L=[];Rr=[]; n=22
    for i in range(n+1):
        t=i/n; x=(1-t)**2*x0+2*t*(1-t)*x1+t*t*x2; y=(1-t)**2*y0+2*t*(1-t)*y1+t*t*y2
        dx=2*(1-t)*(x1-x0)+2*t*(x2-x1); dy=2*(1-t)*(y1-y0)+2*t*(y2-y1); d=math.hypot(dx,dy) or 1
        w=(w0*(1-t)+w1*t) if wm is None else (w0*(1-t)**2+2*wm*2*t*(1-t)*.5+w1*t*t+ (wm-(w0+w1)/2)*0)
        L.append((x-dy/d*w/2,y+dx/d*w/2)); Rr.append((x+dy/d*w/2,y-dx/d*w/2))
    P=L+Rr[::-1]; return 'M'+' L'.join(f'{a:.1f},{b:.1f}' for a,b in P)+'Z'
UP="M-152,30 C-120,-40 -40,-104 34,-98 C98,-92 138,-52 164,-14"
LO="C132,44 58,84 -22,80 C-84,77 -128,56 -152,30Z"
def eye_open(i,iris,look=(0,0),cool=0,wide=0,side=1):
    a,b,c,d=iris   # rim, dark, mid, light
    ix,iy=2+look[0],-4+look[1]
    rx,ry=(74,80)
    s=f'''<g><clipPath id="e{i}"><path d="{UP} {LO}"/></clipPath>
<path d="{UP} {LO}" fill="#fbf7f4"/>
<g clip-path="url(#e{i})">
<path d="M-160,40 C-150,10 -120,-20 -100,-40 L-90,70Z" fill="#e8a99b" opacity=".55" filter="url(#b8)"/>
<path d="M170,-20 C150,10 130,30 110,50 L190,60Z" fill="#c9b3bd" opacity=".6" filter="url(#b8)"/>
<ellipse cx="{ix}" cy="{iy}" rx="{rx}" ry="{ry}" fill="{a}"/>
<ellipse cx="{ix}" cy="{iy}" rx="{rx-7}" ry="{ry-7}" fill="url(#ir{i})"/>'''
    rnd=random.Random(5)
    for k in range(54):
        t=k/54*2*math.pi+rnd.uniform(-.05,.05); r0=30; r1=rnd.uniform(48,66)
        s+=f'<path d="{taper([(ix+math.cos(t)*r0,iy+math.sin(t)*r0),(ix+math.cos(t+.03)*(r0+r1)/2,iy+math.sin(t+.03)*(r0+r1)/2),(ix+math.cos(t)*r1,iy+math.sin(t)*r1*1.06)],5,.6)}" fill="{d if k%2 else b}" opacity="{rnd.uniform(.25,.6):.2f}"/>'
    s+=f'''<path d="M{ix-56},{iy+26} A60,64 0 0 0 {ix+56},{iy+26} A66,46 0 0 1 {ix-56},{iy+26}Z" fill="{d}" opacity=".85" filter="url(#b4)"/>
<ellipse cx="{ix}" cy="{iy}" rx="31" ry="34" fill="#120a10"/>
<path d="{UP} L164,40 C120,-20 80,-50 20,-52 C-50,-52 -110,-10 -152,50Z" fill="#40252f" opacity=".5" filter="url(#b8)"/>
<g transform="translate({ix},{iy}) scale({side},1)"><path d="M-46,-40 q6,-22 32,-24 q18,0 17,20 q-4,22 -28,24 q-22,0 -21,-20Z" fill="#fff"/><ellipse cx="32" cy="34" rx="10" ry="8" fill="#fff" opacity=".9"/><path d="M14,-58 q20,6 30,26 q-14,-14 -34,-18Z" fill="#fff" opacity=".55"/></g>
</g>'''
    if cool:
        s+=f'<path d="M-152,30 C-120,-44 -40,-108 34,-102 C98,-96 142,-54 168,-14 C110,-34 60,-40 0,-36 C-60,-32 -110,-4 -152,30Z" fill="SKINLID"/>'
        s+=f'<path d="M-156,32 C-110,-8 -60,-40 0,-46 C70,-50 130,-36 206,-46 C176,-24 172,-14 164,-4 C110,-24 60,-32 0,-28 C-60,-24 -110,4 -156,32Z" fill="url(#lash)"/>'
        crease="M-128,-34 Q-10,-140 128,-88"
    else:
        s+=f'<path d="M-160,36 C-124,-46 -42,-122 36,-118 C104,-114 146,-70 214,-62 C190,-40 176,-24 164,-4 C138,-44 96,-80 34,-86 C-40,-90 -112,-32 -160,36Z" fill="url(#lash)"/>'
    # upper lashes
    lash=[(-84,-66,-100,-90,-118,-98,6),(-58,-86,-72,-112,-90,-122,7),(-30,-100,-38,-130,-54,-144,8),(0,-108,-2,-142,-14,-160,9),(32,-112,38,-150,32,-172,10),(62,-106,78,-146,80,-172,11),(90,-98,116,-134,126,-162,12),(116,-86,152,-116,170,-146,13),(142,-72,186,-94,210,-122,14),(170,-60,212,-72,240,-94,13),(46,-108,56,-138,58,-152,7),(104,-92,130,-118,142,-136,8),(156,-66,192,-80,206,-96,8)]
    dy=54 if cool else 0
    for x0,y0,x1,y1,x2,y2,w in lash: s+=f'<path d="{taper([(x0,y0+dy),(x1,y1+dy*1.25),(x2,y2+dy*1.5)],w,.8)}" fill="#1d1013"/>'
    for x0,y0,x1,y1,x2,y2,w in [(138,26,160,40,174,58,6),(122,40,142,58,150,76,6),(100,53,114,72,118,90,5.5),(72,64,82,82,84,98,5),(42,72,48,88,46,102,4.6),(12,77,14,92,10,102,4)]: s+=f'<path d="{taper([(x0,y0),(x1,y1),(x2,y2)],w,.6)}" fill="#2a171b" opacity=".85"/>'
    s+=f'<path d="{taper([(166,-10),(116,72),(-60,80)],8,2)}" fill="#3b2026" opacity=".8"/>'
    s+=f'<path d="{taper([(-132,-46),(-10,-176),(150,-104)],2,3,9)}" fill="#7a3f35" opacity=".62"/>'
    s+=f'<path d="{taper([(-156,30),(-164,40),(-176,42)],7,1)}" fill="#6d352f" opacity=".7"/></g>'
    return s
def eye_closed(i,down=False):
    if down: # soft blink
        s=f'<path d="{taper([(-152,30),(10,112),(166,4)],6,12,17)}" fill="#1d1013"/>'
        L=[(-70,66,-84,92,-104,104,7),(-26,76,-30,108,-46,126,8),(22,76,28,112,20,134,9),(66,66,84,100,86,122,10),(108,48,136,76,146,96,11),(144,24,180,44,200,56,11)]
    else: # smiling arc
        s=f'<path d="{taper([(-150,56),(8,-92),(168,40)],6,12,20)}" fill="#1d1013"/>'
        L=[(66,-14,92,-46,98,-72,9),(108,4,142,-20,156,-44,10),(144,26,184,12,208,-8,11)]
    for x0,y0,x1,y1,x2,y2,w in L: s+=f'<path d="{taper([(x0,y0),(x1,y1),(x2,y2)],w,.8)}" fill="#1d1013"/>'
    s+=f'<path d="{taper([(-126,-40),(-10,-150),(140,-86)],2,3,8)}" fill="#7a3f35" opacity=".5"/>'
    return s
def eyes(expr,iris):
    d=dict(open=('o','o'),look=('l','l'),cool=('c','c'),happy=('h','h'),wink=('o','h'),blink=('b','b'))[expr]
    out=''
    for k,m in enumerate(d):
        i=k; sx=-1 if k==0 else 1   # k0 = screen left (her right)
        g={'o':lambda:eye_open(i,iris,side=sx),'l':lambda:eye_open(i,iris,look=(26*sx,0),side=sx),'c':lambda:eye_open(i,iris,look=(0,8),cool=1,side=sx),'h':lambda:eye_closed(i),'b':lambda:eye_closed(i,True)}[m]()
        # catchlights must not mirror: flip them back
        out+=f'<g transform="translate({C+sx*EX},{EY}) scale({sx*EZ:.3f},{EZ}) rotate(-3)">{g}</g>'
    return out
def brows(col,expr='open'):
    out=''
    for sx in (-1,1):
        up=-18 if (expr=='cool' and sx==1) else (-10 if expr in('happy','surprise') else 0)
        out+=f'<g transform="translate({C+sx*EX},{EY+up}) scale({sx*1.08:.3f},1.08)"><path d="M-138,-176 C-96,-214 -20,-262 74,-262 C132,-260 176,-226 206,-186 C166,-222 126,-240 72,-242 C-14,-240 -84,-198 -132,-156 C-142,-160 -142,-170 -138,-176Z" fill="{col}" filter="url(#b1)"/>'
        rnd=random.Random(3)
        for j in range(26):
            t=j/26; x=-134+t*320; y=-166-86*math.sin(min(1,t*1.02)*math.pi*.60)+(max(0,t-.7)**1.5)*330
            out+=f'<path d="{taper([(x,y+4),(x+9,y-5),(x+24,y-8-6*(1-t))],3.4,.6)}" fill="#1a0d0a" opacity=".35"/>'
        out+='</g>'
    return out
MY=1650
def lips(kind,p):
    liner,base,lite,dark=p; g=''
    W={'smile':160,'pout':122,'grin':172,'oh':104}[kind]
    if kind in('smile','pout'):
        cy=-16 if kind=='smile' else 6; h=46 if kind=='smile' else 58; b=72 if kind=='smile' else 88
        up=f'M{-W},{cy} C{-W*.62},{-h*.72} -48,{-h-8} -22,{-h-6} C-10,{-h-4} -6,{-h+8} 0,{-h+8} C6,{-h+8} 10,{-h-4} 22,{-h-6} C48,{-h-8} {W*.62},{-h*.72} {W},{cy} C{W*.6},{cy+16} 36,2 0,10 C-36,2 {-W*.6},{cy+16} {-W},{cy}Z'
        lo=f'M{-W+8},{cy+2} C{-W*.6},{cy+18} -36,4 0,12 C36,4 {W*.6},{cy+18} {W-8},{cy+2} C{W*.7},{b*.62} 52,{b} 0,{b} C-52,{b} {-W*.7},{b*.62} {-W+8},{cy+2}Z'
        g+=f'<path d="{up}" fill="url(#lu)" stroke="{liner}" stroke-width="3.5" stroke-linejoin="round"/><path d="{lo}" fill="url(#ll)" stroke="{liner}" stroke-width="3.5" stroke-linejoin="round"/>'
        g+=f'<path d="{taper([(-W-6,cy-2),(0,30 if kind=="smile" else 18),(W+6,cy-2)],5,5,11)}" fill="{dark}"/>'
        g+=f'<path d="{taper([(-62,34),(-20,50),(30,42)],3,3,22)}" fill="#fff" opacity=".85" filter="url(#b2)"/><ellipse cx="58" cy="30" rx="11" ry="6" fill="#fff" opacity=".75" filter="url(#b2)"/>'
        g+=f'<path d="{taper([(-56,-34),(-34,-46),(-20,-40)],2,2,9)}" fill="#fff" opacity=".6" filter="url(#b2)"/>'
        for q in range(-7,8): g+=f'<path d="{taper([(q*13,22),(q*14.5,40),(q*14,b-12)],2.4,.5)}" fill="{dark}" opacity=".16"/>'
    elif kind=='grin':
        up=f'M{-W},-34 C{-W*.6},-54 -48,-60 -22,-58 C-10,-56 -6,-46 0,-46 C6,-46 10,-56 22,-58 C48,-60 {W*.6},-54 {W},-34 C{W*.6},-22 40,-20 0,-20 C-40,-20 {-W*.6},-22 {-W},-34Z'
        g+=f'<path d="M{-W+4},-32 C-70,-18 70,-18 {W-4},-32 C{W*.72},48 60,66 0,66 C-60,66 {-W*.72},48 {-W+4},-32Z" fill="#4a1220"/>'
        g+=f'<path d="M{-W+18},-28 C-70,-16 70,-16 {W-18},-28 C{W*.7},12 60,32 0,32 C-60,32 {-W*.7},12 {-W+18},-28Z" fill="#fffdfa"/>'
        for q in (-3,-2,-1,0,1,2,3): g+=f'<path d="M{q*33+ (0)},-18 q{q*1.5},24 0,{46-abs(q)*7}" stroke="#d9c9c9" stroke-width="2.4" fill="none" opacity=".7"/>'
        g+=f'<path d="{up}" fill="url(#lu)" stroke="{liner}" stroke-width="3.5"/>'
        g+=f'<path d="M{-W+6},-26 C{-W*.66},40 -56,48 0,48 C56,48 {W*.66},40 {W-6},-26 C{W*.74},62 60,92 0,92 C-60,92 {-W*.74},62 {-W+6},-26Z" fill="url(#ll)" stroke="{liner}" stroke-width="3.5" stroke-linejoin="round"/>'
        g+=f'<path d="{taper([(-52,64),(-10,78),(34,70)],3,3,15)}" fill="#fff" opacity=".85" filter="url(#b2)"/>'
    else:
        g+=f'<path d="M-92,8 C-80,-44 -40,-66 -20,-62 C-8,-60 -6,-52 0,-52 C6,-52 8,-60 20,-62 C40,-66 80,-44 92,8 C80,72 44,92 0,92 C-44,92 -80,72 -92,8Z" fill="url(#ll)" stroke="{liner}" stroke-width="3.5"/><path d="M-54,10 C-44,-26 -20,-32 0,-32 C20,-32 44,-26 54,10 C44,46 20,54 0,54 C-20,54 -44,46 -54,10Z" fill="#4a1220"/><path d="M-44,0 C-36,-22 -18,-28 0,-28 C18,-28 36,-22 44,0 C30,-8 -30,-8 -44,0Z" fill="#fff"/><path d="{taper([(-40,70),(-6,82),(26,74)],3,3,12)}" fill="#fff" opacity=".8" filter="url(#b2)"/>'
    return f'<g transform="translate({C},{MY}) scale(1.08)">{g}</g>'
def shadow(p):
    lid,crease,shim,blush=p; o=''
    for sx in(-1,1):
        o+=f'''<g transform="translate({C+sx*EX},{EY}) scale({sx*EZ:.3f},{EZ}) rotate(-3)">
<path d="M-150,10 C-130,-70 -60,-150 40,-158 C130,-160 200,-120 240,-84 C200,-60 170,-30 160,-6 C120,-70 60,-92 20,-92 C-50,-90 -110,-40 -150,10Z" fill="{lid}" opacity=".88" filter="url(#b8)"/>
<path d="M-60,-120 C20,-190 150,-170 232,-92 C190,-110 100,-150 20,-140 C-10,-136 -40,-128 -60,-120Z" fill="{crease}" opacity=".7" filter="url(#b14)"/>
<ellipse cx="10" cy="-118" rx="62" ry="17" fill="{shim}" opacity=".9" filter="url(#b8)"/>
<path d="M-60,-196 C20,-240 110,-236 170,-196 C110,-214 30,-214 -60,-196Z" fill="{shim}" opacity=".5" filter="url(#b8)"/>
<ellipse cx="-168" cy="34" rx="22" ry="17" fill="{shim}" opacity=".85" filter="url(#b8)"/>
<ellipse cx="90" cy="270" rx="150" ry="86" fill="{blush}" opacity=".5" filter="url(#b40)" transform="rotate(-18 90 270)"/>'''
        rnd=random.Random(9)
        for _ in range(60):
            x=rnd.gauss(30,75); y=-112+rnd.gauss(0,18)-abs(x)*.02; o+=f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.uniform(1.2,3):.1f}" fill="#fff" opacity="{rnd.uniform(.3,.9):.2f}"/>'
        o+='</g>'
    return o
def detail():
    o=''
    for sx in(-1,1): o+=f'<path d="{taper([(C+sx*20,1470),(C+sx*38,1452),(C+sx*52,1470)],3,3,10)}" fill="#8a4a3c" opacity=".5" filter="url(#b2)"/>'
    o+=f'<circle cx="{C+EX+118}" cy="{EY+168}" r="8.5" fill="#4a2420" opacity=".85"/>'
    return o
IR={'cokelat':('#24110d','#4a2314','#8a4a1f','#e0a04a'),'biru':('#122347','#1f4f9a','#4f9be0','#c4efff'),'hijau':('#12301f','#2c6b3a','#6fb04a','#dcf59a'),'abu':('#22262f','#4a5564','#93a4b5','#e9f5fb'),'ungu':('#2a1440','#5a2f8a','#a274d8','#eed4ff')}
LP={'nude':('#8f4a3c','#cf8a76','#f0bfae','#5a2620'),'pink':('#b23a6c','#ee7fae','#ffc4dc','#6d1c3e'),'merah':('#7c0f22','#cc1f3c','#ff7a86','#4a0814'),'cokelat':('#4a2018','#94523c','#cf8f74','#2c100b'),'frost':('#a86f9a','#e2bcd9','#fff0fb','#6b3f63'),'plum':('#4d1238','#93306a','#d977ae','#2b0820')}
SH={'biru':('#7cc4ea','#3f86c4','#eafaff','#f08a8a'),'pink':('#f39cc4','#c95a94','#fff0f8','#f2779a'),'perak':('#c3cad6','#6d7688','#ffffff','#e58f86'),'emas':('#d9a24a','#8a5526','#fff3c4','#e07a5a'),'hijau':('#a6d85a','#4c9a3c','#f7ffd2','#ee8a7a'),'ungu':('#b79ae6','#6f4bb0','#f6eeff','#ee82a4'),'smoky':('#5a5560','#26222c','#d5d2de','#d8786c'),'polos':('#d99a80','#b06a52','#ffe9dc','#ec8474')}
def svg(body,iris=None,lip=None):
    a,b,c,d=iris or IR['cokelat']; l=lip or LP['pink']
    ir=''.join(f'<radialGradient id="ir{i}" cx=".5" cy=".62" r=".62"><stop offset="0" stop-color="{d}"/><stop offset=".42" stop-color="{c}"/><stop offset="1" stop-color="{b}"/></radialGradient>' for i in (0,1))
    F=''.join(f'<filter id="b{n}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="{n}"/></filter>' for n in (1,2,4,8,14,40))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="2048" height="2048"><defs>{ir}{F}
<linearGradient id="lash"><stop offset="0" stop-color="#4a2720"/><stop offset=".35" stop-color="#1d1013"/></linearGradient>
<linearGradient id="lu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{l[1]}"/><stop offset="1" stop-color="{l[0]}"/></linearGradient>
<radialGradient id="ll" cx=".5" cy=".5" r=".62"><stop offset="0" stop-color="{l[2]}"/><stop offset=".5" stop-color="{l[1]}"/><stop offset="1" stop-color="{l[0]}"/></radialGradient></defs>{body}</svg>'''
def raster(jobs):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b=p.chromium.launch(); pg=b.new_page(viewport=dict(width=2048,height=2048))
        for f,s in jobs:
            pg.set_content('<style>*{margin:0}</style>'+s); pg.screenshot(path=f,omit_background=True)
        b.close()
def full(e='open',m='smile',ir='cokelat',lp='pink',sh='biru',br='#3a201c'):
    return svg(shadow(SH[sh])+detail()+eyes(e,IR[ir])+brows(br,e)+lips(m,LP[lp]),IR[ir],LP[lp])
if __name__=='__main__':
    raster([('face/test.png',full()),('face/t2.png',full('happy','grin','biru','frost','perak')),('face/t3.png',full('cool','pout','hijau','plum','hijau')),('face/t4.png',full('wink','oh','ungu','merah','emas'))])
