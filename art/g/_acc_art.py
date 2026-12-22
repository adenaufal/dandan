"""SVG -> PNG prints for the accessories (run with plain python)."""
import math,random,os
from playwright.sync_api import sync_playwright
os.chdir('./g/art')
J={}
def svg(w,h,b,vb=None): return w,h,f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{vb or f"0 0 {w} {h}"}">{b}</svg>'
CH='<g stroke-linejoin="round" stroke-linecap="round"><path d="M18,40 C10,96 44,150 120,150 C160,150 186,128 196,104 C160,122 120,112 96,78 C84,60 74,44 62,32 Z" fill="{r}" stroke="{k}" stroke-width="9"/><path d="M40,58 C42,96 70,126 112,132" fill="none" stroke="#fff" stroke-width="9" opacity=".8"/><path d="M12,44 C18,22 44,14 68,30 C58,46 34,54 12,44Z" fill="{g}" stroke="{k}" stroke-width="8"/><path d="M38,24 C36,8 24,2 10,2" fill="none" stroke="{k}" stroke-width="15"/><path d="M38,24 C36,8 24,2 12,2" fill="none" stroke="{g}" stroke-width="7"/></g>'
def patch(bg,ring,ink,acc,red):
    chili=CH.format(r=red,g='#3f9a3a',k=ink); 
    return svg(1100,620,f'''<rect x="6" y="6" width="1088" height="608" rx="70" fill="{ring}"/><rect x="34" y="34" width="1032" height="552" rx="50" fill="{bg}"/><rect x="50" y="50" width="1000" height="520" rx="40" fill="none" stroke="{ring}" stroke-width="7"/>
<g transform="translate(550,0)" text-anchor="middle" font-family="Impact" >
<g transform="skewX(-6)"><text x="-90" y="262" font-size="236" letter-spacing="6" fill="{ink}" stroke="{ink}" stroke-width="30" stroke-linejoin="round" transform="translate(9,10)">RATU</text><text x="-90" y="262" font-size="236" letter-spacing="6" fill="{acc}">RATU</text>
<text x="40" y="520" font-size="226" letter-spacing="2" fill="{ink}" stroke="{ink}" stroke-width="30" stroke-linejoin="round" transform="translate(9,10)">ANGKOT</text><text x="40" y="520" font-size="226" letter-spacing="2" fill="#fff">ANGKOT</text></g></g>
<g transform="translate(790,60) rotate(6) scale(1.12)">{chili}</g>''')
J['patch_pink']=patch('#f4dfb0','#e5226f','#2a1330','#ff3f8e','#e4231f'); J['patch_biru']=patch('#f2e2b6','#c7352b','#1c2440','#2f6fc4','#e4231f')
# badges: 6 round designs on a 3x2 atlas, 512 each
def bd(i,b): x,y=(i%3)*512,(i//3)*512; return f'<svg x="{x}" y="{y}" width="512" height="512" viewBox="0 0 512 512">{b}</svg>'
b=[]
b.append('<rect width="512" height="512" fill="#ffd42a"/><g fill="#ff6a1f">'+''.join(f'<path d="M256,256 L{256+400*math.cos(a)},{256+400*math.sin(a)} L{256+400*math.cos(a+.2)},{256+400*math.sin(a+.2)}Z" opacity=".95"/>' for a in [k*math.pi/8 for k in range(16)])+'</g><circle cx="256" cy="256" r="128" fill="#111"/><path d="M290,130 L190,275 L250,275 L222,385 L330,232 L266,232 Z" fill="#ffd42a"/>')
b.append('<rect width="512" height="512" fill="#ffd21f"/><circle cx="180" cy="215" r="34" fill="#111"/><path d="M285,215 q42,-52 84,0" fill="none" stroke="#111" stroke-width="26" stroke-linecap="round"/><path d="M130,310 Q256,440 382,310" fill="none" stroke="#111" stroke-width="28" stroke-linecap="round"/><path d="M280,372 q8,70 52,60 q38,-14 14,-88Z" fill="#ef3d5b" stroke="#111" stroke-width="16"/>')
b.append('<rect width="512" height="512" fill="#111"/>'+''.join(f'<rect x="{x*86-4}" y="{y*86-4}" width="86" height="86" fill="#f4f4f4"/>' for x in range(6) for y in range(6) if (x+y)%2)+'<rect x="0" y="190" width="512" height="132" fill="#ff3f8e"/><text x="256" y="294" text-anchor="middle" font-family="Impact" font-size="112" fill="#fff" letter-spacing="8">SKA!</text>')
b.append('<rect width="512" height="512" fill="#1f9fe0"/><g transform="translate(256,262)"><rect x="-160" y="-96" width="320" height="200" rx="24" fill="#fff" stroke="#10243c" stroke-width="16"/><rect x="-118" y="-60" width="236" height="84" rx="12" fill="#ff8a2a"/><circle cx="-62" cy="-18" r="30" fill="#fff" stroke="#10243c" stroke-width="14"/><circle cx="62" cy="-18" r="30" fill="#fff" stroke="#10243c" stroke-width="14"/><path d="M-90,104 L-64,54 L64,54 L90,104Z" fill="#10243c"/></g>')
b.append('<rect width="512" height="512" fill="#f4f4f4"/><circle cx="256" cy="256" r="196" fill="none" stroke="#111" stroke-width="30"/><text x="256" y="330" text-anchor="middle" font-family="Arial Black" font-weight="900" font-size="196" fill="#111">05</text>')
b.append('<rect width="512" height="512" fill="#77c93a"/><path d="M256,96 C150,96 104,170 112,246 C118,300 150,312 156,360 L356,360 C362,312 394,300 400,246 C408,170 362,96 256,96Z" fill="#fff" stroke="#14240c" stroke-width="18"/><circle cx="198" cy="240" r="42" fill="#14240c"/><circle cx="314" cy="240" r="42" fill="#14240c"/><path d="M256,276 l-20,40 h40Z" fill="#14240c"/><path d="M186,360 v44 M232,360 v50 M280,360 v50 M326,360 v44" stroke="#14240c" stroke-width="22"/>')
J['badges']=svg(1536,1024,''.join(bd(i,x) for i,x in enumerate(b)))
J['sticker']=svg(900,420,'''<path d="M40,60 Q20,20 70,24 L830,10 Q886,8 880,60 L866,360 Q862,402 812,400 L80,408 Q34,408 36,360Z" fill="#fff"/><path d="M64,70 Q60,48 82,48 L820,36 Q852,36 850,62 L838,346 Q836,372 806,372 L88,380 Q64,380 64,352Z" fill="#111"/><g transform="skewX(-10)"><text x="500" y="222" text-anchor="middle" font-family="Impact" font-size="206" fill="#fff" letter-spacing="4">BISING</text><text x="530" y="344" text-anchor="middle" font-family="Arial Black" font-weight="900" font-size="76" fill="#ff4a2b" letter-spacing="9">DISTRO 2004</text></g><path d="M84,250 l46,58 l-30,4 l40,66 l-74,-54 l32,-8Z" fill="#ffd42a"/>''')
# outer LCD of the phone and the player screen
J['lcd']=svg(512,512,'''<rect width="512" height="512" fill="#0e2a4c"/><rect width="512" height="512" fill="#7fd6ff" opacity=".78"/><g fill="#0b2440" font-family="Consolas" font-weight="700" text-anchor="middle"><text x="256" y="300" font-size="150">16:42</text><text x="256" y="390" font-size="64">SAB 14/02</text></g><g fill="#0b2440"><rect x="120" y="130" width="16" height="24"/><rect x="144" y="114" width="16" height="40"/><rect x="168" y="98" width="16" height="56"/><rect x="192" y="82" width="16" height="72"/><path d="M300,96 h92 v56 h-92Z M392,112 h12 v24 h-12Z"/></g><path d="M0,0 L230,0 L40,512 L0,512Z" fill="#fff" opacity=".22"/>''')
J['mp3']=svg(640,400,'''<rect width="640" height="400" fill="#1259d6"/><rect width="640" height="400" fill="#38a4ff" opacity=".45"/><g fill="#eaf8ff" font-family="Consolas" font-weight="700"><text x="36" y="92" font-size="66">02/16 LAGU</text><text x="36" y="180" font-size="66">02:47</text></g><g fill="#eaf8ff">'''+''.join(f'<rect x="{40+i*47}" y="{360-h}" width="34" height="{h}"/>' for i,h in enumerate([60,110,140,90,128,70,104,150,84,46,98,62]))+'''</g><path d="M470,120 h70 v44 h-70Z" fill="none" stroke="#eaf8ff" stroke-width="12"/><path d="M0,0 H330 L170,400 H0Z" fill="#fff" opacity=".12"/>''')
# scarf lattice (tileable 512): interlocking waves + knots
def scarf(ink,bg):
    s=f'<rect width="512" height="512" fill="{bg}"/><g fill="none" stroke="{ink}" stroke-linecap="square">'
    for y in range(-128,640,128):
        for k,(d,w) in enumerate(((0,26),(40,9))): s+=f'<path d="M-64,{y+d} '+' '.join(f'q32,{-52 if i%2 else 52} 64,0' for i in range(11))+f'" stroke-width="{w}"/>'
    for x in range(-64,640,128): s+=f'<path d="M{x},-64 '+' '.join(f'q{40 if i%2 else -40},32 0,64' for i in range(11))+f'" stroke-width="13"/>'
    s+='</g>'
    for y in range(-64,640,128):
        for x in range(0,640,128): s+=f'<rect x="{x-14}" y="{y+6}" width="28" height="28" transform="rotate(45 {x} {y+20})" fill="{ink}"/>'
    return svg(512,512,s)
J['scarf_hitam']=scarf('#111111','#f4f4f4'); J['scarf_merah']=scarf('#8E1530','#f4f4f4')
def dots(bg,fg,r=50): return svg(512,512,f'<rect width="512" height="512" fill="{bg}"/>'+''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fg}"/>' for x,y in((128,128),(384,384))))
J['polka']=dots('#d8172b','#fff',74)
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page()
    for n,(w,h,s) in J.items(): pg.set_viewport_size(dict(width=w,height=h)); pg.set_content('<style>*{margin:0}svg{display:block}</style>'+s); pg.screenshot(path='a_'+n+'.png',omit_background=True)
    b.close()
