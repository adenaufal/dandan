import sys,random,math; sys.path.insert(0,'./g')
S=__import__('os').getcwd().replace('\\','/')+'/g/art/'
def raster(jobs):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b=p.chromium.launch()
        for f,s,w,h in jobs: pg=b.new_page(viewport=dict(width=w,height=h)); pg.set_content('<style>*{margin:0}svg{display:block}</style>'+s); pg.screenshot(path=f,omit_background=True); pg.close()
        b.close()
# ---- rose tile 1024 px, seamless ----
def petal(a,r,w,d,f):
    """one petal: root on the centre, turned by a (deg)"""
    return f'<path transform="rotate({a:.0f})" d="M{-w*.45:.0f},{-d*.35:.0f} C{-w*1.05:.0f},{-r*.75:.0f} {-w*.55:.0f},{-r*1.08:.0f} {w*.05:.0f},{-r:.0f} C{w*.75:.0f},{-r*1.04:.0f} {w*1.02:.0f},{-r*.62:.0f} {w*.42:.0f},{-d*.3:.0f}Z" fill="{f}"/>'
def rose(x,y,r,rot,c,seed=1):
    dk,md,lt,hi=c; rd=random.Random(seed); s=f'<g transform="translate({x},{y}) rotate({rot})">'
    for i in range(5): s+=petal(i*72+rd.uniform(-9,9),r,r*.62,r*.3,[md,dk,md,lt,dk][i])+petal(i*72+rd.uniform(-9,9)+4,r*.9,r*.45,r*.3,[lt,md,lt,hi,md][i])
    for i in range(4): s+=petal(i*90+38+rd.uniform(-8,8),r*.66,r*.46,r*.2,[dk,md,dk,md][i])+petal(i*90+44,r*.58,r*.33,r*.2,[md,lt,md,hi][i])
    s+=f'<circle r="{r*.33}" fill="{dk}"/><path d="M{-r*.24},{r*.06} C{-r*.26},{-r*.26} {r*.2},{-r*.30} {r*.22},{-r*.02} C{r*.22},{r*.2} {-r*.08},{r*.2} {-r*.07},{r*.02} C{-r*.05},{-r*.09} {r*.08},{-r*.07} {r*.07},{r*.03}" fill="none" stroke="{hi}" stroke-width="{r*.085}" stroke-linecap="round"/></g>'
    return s
def leaf(x,y,l,a,f,v): return f'<g transform="translate({x},{y}) rotate({a})"><path d="M0,0 C{l*.25},{-l*.36} {l*.75},{-l*.30} {l},0 C{l*.7},{l*.24} {l*.25},{l*.26} 0,0Z" fill="{f}"/><path d="M{l*.08},0 C{l*.4},{-l*.05} {l*.6},{-l*.03} {l*.86},0" stroke="{v}" stroke-width="{l*.05}" fill="none"/></g>'
def spray(x,y,k,rot,c,g,seed):
    s=f'<g transform="translate({x},{y}) rotate({rot}) scale({k})"><path d="M-10,60 C-40,150 20,190 -14,270" stroke="{g[0]}" stroke-width="13" fill="none"/>'
    s+=leaf(70,50,120,28,*g)+leaf(-60,64,125,142,*g)+leaf(-14,170,92,200,*g)+leaf(0,190,84,-20,*g)+rose(0,0,128,0,c,seed)+f'<g transform="translate(-14,280)"><path d="M-30,-14 C-34,34 34,34 30,-14 C10,-34 -10,-34 -30,-14Z" fill="{c[1]}"/><path d="M-10,-22 C4,-4 4,14 -4,24" stroke="{c[3]}" stroke-width="8" fill="none"/></g>'
    return s+'</g>'
def tile(k):
    g0,st1,st2,c,lf={'krem':('#d6c5c0','#c4a6a4','#b0708a',('#7d2f52','#A64B73','#c9738f','#edb9c4'),('#7c8a63','#b9c19c')),
       'hitam':('#1A1A1F','#2f2d37','#7a1d3b',('#7a1230','#C0244F','#de4c70','#f7a3b2'),('#47664f','#8fb08e')),
       'h':('#777','#8a8a8a','#a5a5a5',('#aaa','#ccc','#e0e0e0','#fff'),('#b0b0b0','#d8d8d8'))}[k]
    s=f'<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024"><rect width="1024" height="1024" fill="{g0}"/>'
    for i in range(4): x=i*256; s+=f'<rect x="{x+20}" width="88" height="1024" fill="{st1}"/><rect x="{x+10}" width="10" height="1024" fill="{st2}"/><rect x="{x+108}" width="10" height="1024" fill="{st2}"/>'
    for i in range(4):   # tiny woven dots between stripes
        for j in range(16): s+=f'<rect x="{i*256+178}" y="{j*64+(20 if i%2 else 50)}" width="18" height="18" transform="rotate(45 {i*256+187} {j*64+(29 if i%2 else 59)})" fill="{st2}" opacity=".75"/>'
    for (x,y,q,ro,sd) in((290,190,1.0,-12,3),(800,690,1.0,16,8)):
        for dx in(-1024,0,1024):
            for dy in(-1024,0,1024): s+=spray(x+dx,y+dy,q*1.18,ro,c,lf,sd)
    return s+'</svg>'
# ---- robot playing the angklung, one colour, knocked out lines ----
def robot():
    W,H=1536,1792; K='#000'; F='#fff'   # mask: white = ink, black = gap
    a=lambda s:s
    s=f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><defs><filter id="rough" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="3" seed="4"/><feDisplacementMap in="SourceGraphic" scale="9"/></filter><filter id="grit" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency=".09 .05" numOctaves="4" seed="11"/><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 12 0 0 -8.3"/></filter><mask id="m"><rect width="{W}" height="{H}" fill="#000"/><g filter="url(#rough)" stroke-linejoin="round" stroke-linecap="round">'
    # sun disc of rays behind
    for i in range(30):
        an=math.radians(i*12+4); r0,r1=560,(735 if i%2 else 675); w=math.radians(2.7); cx,cy=640,760
        s+=f'<path d="M{cx+r0*math.cos(an-w*.4):.0f},{cy+r0*math.sin(an-w*.4):.0f} L{cx+r1*math.cos(an-w):.0f},{cy+r1*math.sin(an-w):.0f} L{cx+r1*math.cos(an+w):.0f},{cy+r1*math.sin(an+w):.0f} L{cx+r0*math.cos(an+w*.4):.0f},{cy+r0*math.sin(an+w*.4):.0f}Z" fill="{F}"/>'
    def box(x,y,w,h,r,f=F,st=K,sw=16,rot=0): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{st}" stroke-width="{sw}" transform="rotate({rot} {x+w/2} {y+h/2})"/>'
    def line(d,w,c=K): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}"/>'
    # legs: stacked rings and big boots
    for x,t in((420,-5),(650,7)):
        for i in range(4): s+=box(x-10+i*t*.9,1130+i*52,120,50,20)
        s+=f'<path d="M{x-50+t*4},1430 C{x-60+t*4},1340 {x+150+t*4},1330 {x+160+t*4},1430 L{x+170+t*4},1470 L{x-70+t*4},1470Z" fill="{F}" stroke="{K}" stroke-width="16"/>'+line(f'M{x-50+t*4},1436 H{x+150+t*4}',12)
    # body: a radio set
    s+=box(350,690,520,450,46)+box(392,738,250,170,18,K,K,2)
    for i in range(6): s+=line(f'M410,{762+i*25} H624',11,F)
    s+=f'<circle cx="752" cy="822" r="74" fill="{K}"/><circle cx="752" cy="822" r="55" fill="{F}"/>'+line('M752,822 L790,782',14)+''.join(line(f'M{752+64*math.cos(q):.0f},{822+64*math.sin(q):.0f} L{752+72*math.cos(q):.0f},{822+72*math.sin(q):.0f}',7,F) for q in [k*math.pi/6 for k in range(12)])
    s+=''.join(f'<circle cx="{430+i*74}" cy="980" r="24" fill="{F}" stroke="{K}" stroke-width="13"/>' for i in range(3))+box(660,944,170,72,12,F,K,13)+line('M690,994 L712,966 L738,992 L764,962 L800,984',10)+line('M372,1060 H848',12)+''.join(f'<circle cx="{400+i*84}" cy="1100" r="9" fill="{K}"/>' for i in range(6))
    # neck and head
    s+=box(560,636,110,64,14)+f'<path d="M356,340 C356,250 420,214 610,214 C800,214 866,250 866,340 L852,590 C850,634 820,650 780,650 L442,650 C400,650 372,634 370,590Z" fill="{F}" stroke="{K}" stroke-width="18"/>'
    s+=f'<circle cx="500" cy="412" r="92" fill="{K}"/><circle cx="500" cy="412" r="70" fill="{F}"/><circle cx="522" cy="400" r="36" fill="{K}"/><circle cx="534" cy="386" r="12" fill="{F}"/>'
    s+=f'<circle cx="724" cy="412" r="72" fill="{K}"/><circle cx="724" cy="412" r="52" fill="{F}"/><path d="M672,412 A52,52 0 0 1 776,412Z" fill="{K}"/>'
    s+=box(470,544,290,66,30,K,K,2)+''.join(box(486+i*44,554,34,46,6,F,F,1) for i in range(6))
    s+=line('M610,214 C610,150 560,150 566,96',20,F)+f'<circle cx="566" cy="80" r="32" fill="{F}"/>'+box(318,380,44,120,18)+box(862,380,44,120,18)
    # left arm hangs with a claw
    s+=line('M352,790 C230,800 190,900 214,1010',92,K)+line('M352,790 C230,800 190,900 214,1010',64,F)+''.join(line(f'M{a1},{b1} L{a2},{b2}',9) for a1,b1,a2,b2 in((292,764,306,832),(236,802,274,858),(196,862,254,890),(180,930,246,936)))
    s+=f'<path d="M160,1010 C150,1100 178,1140 200,1140 L206,1080 L232,1080 L240,1140 C272,1130 280,1080 268,1010Z" fill="{F}" stroke="{K}" stroke-width="14"/>'
    # right arm up to the angklung
    s+=line('M866,790 C980,850 1080,800 1090,690',92,K)+line('M866,790 C980,850 1080,800 1090,690',64,F)+''.join(line(f'M{a1},{b1} L{a2},{b2}',9) for a1,b1,a2,b2 in((918,780,900,846),(986,790,990,858),(1044,762,1086,808),(1060,712,1124,724)))
    # angklung: frame plus three bamboo tubes, cut on the slant
    g=f'<g transform="translate(1090,30) rotate(7)"><path d="M-120,40 H400 V640 H-120Z" fill="{K}" stroke="{K}" stroke-width="60"/>'
    g+=f'<rect x="-120" y="590" width="510" height="54" rx="24" fill="{F}"/>'
    for x in(-104,352): g+=f'<rect x="{x}" y="10" width="26" height="590" rx="8" fill="{F}"/>'
    g+=f'<rect x="-130" y="70" width="530" height="28" rx="12" fill="{F}"/>'
    for x,t,w in((-48,150,112),(100,250,96),(232,340,80)):
        g+=f'<path d="M{x+w*.5},{t+130} L{x+w*.5},{t+10} L{x+w},{t-34} L{x+w},540 Q{x+w},566 {x+w-14},566 L{x+14},566 Q{x},566 {x},540 L{x},{t+190} C{x},{t+150} {x+w*.5},{t+170} {x+w*.5},{t+130}Z" fill="{F}"/><path d="M{x},{t+250-(t-130)*.4} H{x+w} M{x},{t+268-(t-130)*.4} H{x+w}" stroke="{K}" stroke-width="7"/><path d="M{x+w*.75},98 V{t-10}" stroke="{F}" stroke-width="10"/>'
    s+=g+'</g>'
    s+=f'<path d="M1030,640 C1030,590 1080,570 1120,580 L1160,600 C1180,640 1160,690 1120,700 L1060,704 C1036,696 1030,670 1030,640Z" fill="{F}" stroke="{K}" stroke-width="14"/>'+line('M1062,600 L1070,650 M1100,590 L1110,644 M1136,600 L1142,640',10)
    # shake marks
    s+=line('M1500,760 C1480,800 1440,830 1400,840 M1510,860 C1490,890 1460,910 1430,920',22,F)
    # lettering
    s+=f'<g transform="translate(40,1500) rotate(-3 700 150)"><path d="M-10,20 L1420,-6 L1408,250 L16,262Z" fill="{F}"/><text x="704" y="200" text-anchor="middle" font-family="Impact" font-size="220" textLength="1290" lengthAdjust="spacingAndGlyphs" fill="{K}">GETAR TERUS</text></g>'
    s+=f'</g><rect width="{W}" height="{H}" filter="url(#grit)"/></mask></defs><rect width="{W}" height="{H}" fill="#fff" mask="url(#m)"/></svg>'
    return s
if __name__=='__main__':
    raster([(S+f'rose_{k}.png',tile(k),1024,1024) for k in('krem','hitam','h')]+[(S+'robot.png',robot(),1536,1792)])
    from PIL import Image
    a=Image.new('RGBA',(1536,1792),'#2B2B2B'); a.alpha_composite(Image.open(S+'robot.png').convert('RGBA')); b=Image.open(S+'rose_krem.png').convert('RGBA'); c=Image.open(S+'rose_hitam.png').convert('RGBA'); w=Image.new('RGB',(1536+1024,2048)); w.paste(a,(0,0)); w.paste(b,(1536,0)); w.paste(c,(1536,1024)); w.resize((1280,1024)).save(S+'../../view/topsb_art.png')
