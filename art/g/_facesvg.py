"""Face decal sheets for the layered face (python, not Blender). Uses bl/face.py paint, with larger, brighter eyes. Writes face/l_*.png"""
import sys; sys.path.insert(0,'bl')
import face,random,math
from face import *
SC=1.27; face.EZ=SC; EXX=296; EYY=1046
UPC="M-150,34 C-112,0 -60,-26 0,-31 C62,-36 112,-30 166,-8"
def eye_open(i,iris,look=(0,0),cool=0,side=1):
    a,b,c,d=iris; ix,iy=4+look[0],-6+look[1]; rx,ry=(86,92); up=UPC if cool else UP
    s=f'''<g><clipPath id="e{i}"><path d="{up} {LO}"/></clipPath><path d="{up} {LO}" fill="#ffffff"/><g clip-path="url(#e{i})">
<path d="M-160,40 C-150,10 -120,-20 -108,-40 L-104,70Z" fill="#f0a99b" opacity=".5" filter="url(#b8)"/>
<ellipse cx="{ix}" cy="{iy}" rx="{rx}" ry="{ry}" fill="{a}"/><ellipse cx="{ix}" cy="{iy}" rx="{rx-8}" ry="{ry-8}" fill="url(#ir{i})"/>'''
    r=random.Random(5)
    for k in range(54):
        t=k/54*2*math.pi+r.uniform(-.05,.05); r0=34; r1=r.uniform(54,76)
        s+=f'<path d="{taper([(ix+math.cos(t)*r0,iy+math.sin(t)*r0),(ix+math.cos(t+.03)*(r0+r1)/2,iy+math.sin(t+.03)*(r0+r1)/2),(ix+math.cos(t)*r1,iy+math.sin(t)*r1*1.06)],6,.8)}" fill="{d if k%2 else b}" opacity="{r.uniform(.3,.65):.2f}"/>'
    s+=f'''<path d="M{ix-64},{iy+26} A70,74 0 0 0 {ix+64},{iy+26} A76,50 0 0 1 {ix-64},{iy+26}Z" fill="{d}" opacity=".95" filter="url(#b4)"/>
<ellipse cx="{ix}" cy="{iy}" rx="35" ry="39" fill="#120a10"/>
<path d="{up} L164,40 C120,{-2 if cool else -26} 80,{-14 if cool else -58} 20,{-14 if cool else -62} C-50,{-14 if cool else -62} -110,{16 if cool else -16} -152,50Z" fill="#40252f" opacity=".32" filter="url(#b8)"/>
<g transform="translate({ix},{iy+(20 if cool else 0)}) scale({side},1)"><path d="M-54,-40 q6,-27 38,-29 q22,0 21,24 q-5,27 -34,29 q-26,0 -25,-24Z" fill="#fff"/><ellipse cx="38" cy="38" rx="14" ry="11" fill="#fff"/></g></g>'''
    if cool:
        s+=f'<path d="M-152,30 C-120,-44 -40,-104 34,-98 C98,-92 142,-54 168,-14 C112,-30 62,-36 0,-31 C-60,-26 -112,0 -152,30Z" fill="#8a4a38" opacity=".26" filter="url(#b2)"/>'
        s+=f'<path d="M-158,36 C-112,-14 -60,-48 0,-54 C70,-58 130,-44 212,-56 C180,-28 174,-14 166,-2 C112,-24 60,-30 0,-25 C-60,-20 -110,6 -158,36Z" fill="url(#lash)"/>'
    else:
        s+=f'<path d="M-160,36 C-124,-46 -42,-124 36,-120 C104,-116 146,-70 218,-66 C192,-40 176,-24 164,-4 C138,-46 96,-82 34,-88 C-40,-92 -112,-32 -160,36Z" fill="url(#lash)"/>'
    L=[(-84,-66,-100,-90,-118,-98,7),(-58,-86,-72,-112,-90,-122,8),(-30,-100,-38,-130,-54,-144,9),(0,-108,-2,-142,-14,-160,10),(32,-112,38,-150,32,-172,11),(62,-106,78,-146,80,-172,12),(90,-98,116,-134,126,-162,13),(116,-86,152,-116,170,-146,14),(142,-72,186,-94,210,-122,15),(170,-60,212,-72,240,-94,14)]
    dy=54 if cool else 0
    for x0,y0,x1,y1,x2,y2,w in L: s+=f'<path d="{taper([(x0,y0+dy),(x1,y1+dy*1.25),(x2,y2+dy*1.5)],w,.8)}" fill="#1d1013"/>'
    for x0,y0,x1,y1,x2,y2,w in [(138,26,160,40,174,58,7),(122,40,142,58,150,76,7),(100,53,114,72,118,90,6.5),(72,64,82,82,84,98,6),(42,72,48,88,46,102,5)]: s+=f'<path d="{taper([(x0,y0),(x1,y1),(x2,y2)],w,.6)}" fill="#2a171b" opacity=".85"/>'
    s+=f'<path d="{taper([(166,-10),(116,72),(-60,80)],9,2)}" fill="#3b2026" opacity=".8"/>'
    if not cool: s+=f'<path d="{taper([(-132,-46),(-10,-180),(150,-106)],2,3,9)}" fill="#7a3f35" opacity=".5"/>'
    return s+'</g>'
def eye_closed(i,down=False):
    if down:
        s=f'<path d="{taper([(-152,24),(10,122),(170,-2)],8,16,24)}" fill="#1d1013"/>'
        L=[(-76,60,-90,92,-112,104,9),(-30,74,-34,112,-52,130,10),(20,76,26,118,18,142,11),(66,66,84,104,88,130,12),(108,46,138,78,150,102,13),(144,20,182,42,206,58,14)]
        s+=f'<path d="{taper([(-126,-30),(-10,-130),(140,-70)],2,3,9)}" fill="#7a3f35" opacity=".45"/>'
    else:
        s=f'<path d="{taper([(-150,58),(8,-108),(172,40)],9,16,30)}" fill="#1d1013"/>'
        L=[(74,-16,104,-52,112,-82,13),(112,4,150,-24,168,-52,14),(146,26,190,12,218,-10,15)]
        s+=f'<path d="{taper([(-120,-46),(-10,-158),(140,-90)],2,3,8)}" fill="#7a3f35" opacity=".4"/>'
    for x0,y0,x1,y1,x2,y2,w in L: s+=f'<path d="{taper([(x0,y0),(x1,y1),(x2,y2)],w,.8)}" fill="#1d1013"/>'
    return s
def eyes(expr,iris):
    d=dict(open='oo',look='ll',cool='cc',happy='hh',wink='oh',blink='bb')[expr]; out=''
    for k,m in enumerate(d):
        sx=-1 if k==0 else 1
        g={'o':lambda:eye_open(k,iris,side=sx),'l':lambda:eye_open(k,iris,look=(46*sx,-14),side=sx),'c':lambda:eye_open(k,iris,look=(0,20),cool=1,side=sx),'h':lambda:eye_closed(k),'b':lambda:eye_closed(k,True)}[m]()
        out+=f'<g transform="translate({C+sx*EXX},{EYY}) scale({sx*SC:.3f},{SC}) rotate(-3)">{g}</g>'
    return out
def brows(col,cool=False):
    out=''
    for sx in(-1,1):
        up=-22; rot=0
        if cool: up,rot=(-58,-5) if sx==1 else (14,10)
        out+=f'<g transform="translate({C+sx*EXX},{EYY+up}) scale({sx*1.14:.3f},1.14) rotate({rot})"><path d="M-138,-180 C-96,-220 -20,-268 74,-268 C132,-266 176,-230 206,-186 C166,-222 126,-238 72,-240 C-14,-238 -84,-194 -132,-154 C-144,-160 -144,-172 -138,-180Z" fill="{col}" filter="url(#b1)"/></g>'
    return out
def shadow(p,cat=False,inner=None):
    face.EX,face.EY=EXX,EYY; o=face.shadow(p)
    o=o.replace('cx="90" cy="270" rx="150" ry="86"','cx="42" cy="262" rx="112" ry="76"').replace('opacity=".5" filter="url(#b40)" transform="rotate(-18 90 270)"','opacity=".56" filter="url(#b40)" transform="rotate(-18 42 262)"')
    if not inner: o=o.replace('rx="22" ry="17"','rx="18" ry="13"').replace(f'fill="{p[2]}" opacity=".85" filter="url(#b8)"/>',f'fill="{p[2]}" opacity=".42" filter="url(#b8)"/>')
    o+=f'<linearGradient id="lf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{p[0]}" stop-opacity=".88"/><stop offset=".55" stop-color="{p[0]}" stop-opacity=".60"/><stop offset="1" stop-color="{p[0]}" stop-opacity="0"/></linearGradient>'
    for sx in(-1,1): o+=f'<g transform="translate({C+sx*EXX},{EYY}) scale({sx*SC:.3f},{SC}) rotate(-3)"><path d="M-148,24 C-120,-44 -40,-104 34,-98 C98,-92 142,-54 166,-14 C140,30 60,52 0,50 C-60,48 -120,44 -148,24Z" fill="url(#lf)" filter="url(#b2)"/></g>'
    for sx in(-1,1):
        o+=f'<g transform="translate({C+sx*EXX},{EYY}) scale({sx*SC:.3f},{SC}) rotate(-3)">'
        if cat: o+=f'<path d="M60,-150 C130,-160 200,-130 262,-128 C226,-96 196,-60 166,-8 C150,-60 110,-100 60,-150Z" fill="{p[1]}" opacity=".85" filter="url(#b4)"/>'
        if inner: o+=f'<ellipse cx="-160" cy="30" rx="30" ry="24" fill="{inner}" filter="url(#b4)"/><path d="M-140,66 C-80,112 40,118 120,78 C60,98 -60,98 -140,66Z" fill="{inner}" opacity=".45" filter="url(#b4)"/>'
        o+='</g>'
    return o
IRIS=['cokelat','biru','hijau','abu','madu']; IR['madu']=('#4a2208','#a55a12','#e8a52c','#fff0a0'); IR['abu']=('#2a303c','#5c6a7e','#a9bccd','#f4fcff'); IR['cokelat']=('#24110d','#54291a','#a05a26','#f0b45a')
BR={'hitam':'#1b1210','cokelat':'#4a2a20','pirang':'#7d5428','merah':'#6e2220'}
LIPS=['nude','pink','merah','cokelat','frost','plum']
LID={'polos':(('#e0a184','#b77058','#ffeadd','#ec8474'),0,None),'biru':(('#86cdf2','#3f86c4','#f2fcff','#f08a8a'),0,None),'pink':(('#ff9ccb','#d9509a','#fff0f8','#f2779a'),1,None),'emas':(('#d99a3e','#87481c','#ffeeb0','#e07a5a'),0,None),'smoky':(('#5a5560','#26222c','#d5d2de','#d8786c'),0,None),'aqua':(('#5fdcd0','#1f97a6','#eaffff','#f59a86'),0,None),'perak':(('#cfd6e2','#79839a','#ffffff','#e58f86'),0,'#ffffff'),'hijau':(('#b6ea52','#4c9a3c','#fbffd2','#ee8a7a'),0,None)}
import inspect,re
_src=inspect.getsource(face.lips).replace("cy=-16 if kind=='smile'","cy=-34 if kind=='smile'").replace("(0,30 if kind==\"smile\" else 18)","(0,42 if kind==\"smile\" else 18)").replace("h=46 if kind=='smile'","h=50 if kind=='smile'")
exec(_src,face.__dict__); lips=face.lips
def jobs():
    J=[]
    A=lambda n,b,i=None,l=None:J.append((f'face/l_{n}.png',svg(b,IR[i] if i else None,LP[l] if l else None)))
    A('detail',''.join(f'<path d="{taper([(C+sx*20,1470),(C+sx*38,1452),(C+sx*52,1470)],3,3,10)}" fill="#7a3a2c" opacity=".5" filter="url(#b2)"/>' for sx in(-1,1)))
    for e in('open','look','cool','happy','wink','blink'):
        for i in(IRIS if e not in('happy','blink') else IRIS[:1]): A(f'f_eye_{e}_{i}',eyes(e,IR[i]),i)
    for e in('normal','cool'):
        for c in BR: A(f'f_brow_{e}_{c}',brows(BR[c],e=='cool'))
    for k in('smile','pout','grin','oh'):
        for p in LIPS: A(f'f_lip_{k}_{p}',lips(k,LP[p]).replace('scale(1.08)','scale(1.20)'),None,p)
    for k,(p,c,i) in LID.items(): A(f'f_lid_{k}',shadow(p,c,i))
    return J
if __name__=='__main__':
    J=jobs(); raster(J); print(len(J))
