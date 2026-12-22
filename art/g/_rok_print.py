"""giant circle screen print for the jersey tunic (rest-space area x -.42..42, z .66..1.50)"""
import sys,random; sys.path.insert(0,'bl')
from face import raster
def circ(c,c2,base):
    # px: 2048 over .84 m -> 2438 px per metre ; origin top-left = (-.42,1.50)
    P=lambda x,z:((x+.42)*2438,(1.50-z)*2438); o=''
    r=random.Random(7)
    def disc(x,z,R,kind):
        a,b=P(x,z); R*=2438; s=''
        if kind=='solid': s=f'<circle cx="{a}" cy="{b}" r="{R}" fill="{c}"/><circle cx="{a}" cy="{b}" r="{R*.60}" fill="{base}"/><circle cx="{a}" cy="{b}" r="{R*.36}" fill="{c2}"/>'
        if kind=='ring': s=f'<circle cx="{a}" cy="{b}" r="{R*.89}" fill="none" stroke="{c}" stroke-width="{R*.22}"/><circle cx="{a}" cy="{b}" r="{R*.52}" fill="{c}"/>'
        if kind=='multi': s=''.join(f'<circle cx="{a}" cy="{b}" r="{R*k}" fill="none" stroke="{c}" stroke-width="{R*.085}"/>' for k in(.95,.74,.53,.32))+f'<circle cx="{a}" cy="{b}" r="{R*.15}" fill="{c}"/>'
        if kind=='half':
            s=f'<circle cx="{a}" cy="{b}" r="{R*.94}" fill="none" stroke="{c}" stroke-width="{R*.10}"/>'
            n=13
            for i in range(-n,n+1):
                for j in range(-n,n+1):
                    x_,y_=i*R/n+(j%2)*R/n/2,j*R/n; q=(x_*x_+y_*y_)**.5
                    if q<R*.80: s+=f'<circle cx="{a+x_}" cy="{b+y_}" r="{R/n*(.12+.44*(y_+R)/(2*R)):.1f}" fill="{c}"/>'
        if kind=='flat': s=f'<circle cx="{a}" cy="{b}" r="{R}" fill="{c}"/>'
        return s
    for x,z,R,k in((-.060,.835,.098,'solid'),(.118,.945,.074,'ring'),(.145,.755,.052,'flat'),(.040,1.300,.088,'solid'),(-.125,1.345,.062,'multi'),(.040,.705,.050,'half'),(-.165,.985,.050,'flat'),(-.150,.735,.040,'ring'),(.265,1.420,.066,'half'),(-.285,1.405,.070,'ring'),(.165,1.255,.034,'flat'),(-.055,1.190,.034,'ring'),(.020,.985,.040,'multi'),(.215,.880,.045,'half'),(.385,1.40,.040,'flat'),(-.055,1.440,.022,'flat')): o+=disc(x,z,R,k)
    # worn plastisol: tiny chips
    for _ in range(420): o+=f'<circle cx="{r.uniform(0,2048):.0f}" cy="{r.uniform(0,2048):.0f}" r="{r.uniform(.8,2.6):.1f}" fill="{base}"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="2048" height="2048"><rect width="2048" height="2048" fill="{base}"/>{o}</svg>'
def lace(fg):
    """scalloped floral lace tile, 1024 x 512, on transparent"""
    import math
    o=''
    for ox in(0,512,1024):
        cx,cy=ox,250
        for k in range(8):
            a=k*math.pi/4; o+=f'<ellipse cx="{cx+62*math.cos(a):.0f}" cy="{cy+62*math.sin(a):.0f}" rx="46" ry="25" transform="rotate({k*45} {cx+62*math.cos(a):.0f} {cy+62*math.sin(a):.0f})" fill="{fg}" fill-opacity=".9" stroke="{fg}" stroke-width="7"/>'
        o+=f'<circle cx="{cx}" cy="{cy}" r="20" fill="none" stroke="{fg}" stroke-width="11"/>'
        for s in(-1,1):
            o+=f'<path d="M{cx+s*110} {cy} C{cx+s*150} {cy-120} {cx+s*220} {cy-120} {cx+s*256} {cy-40} C{cx+s*220} {cy+60} {cx+s*160} {cy+90} {cx+s*120} {cy+30}" fill="none" stroke="{fg}" stroke-width="12"/>'
            for t in range(4): o+=f'<ellipse cx="{cx+s*(140+t*32)}" cy="{cy-60+t*22}" rx="22" ry="10" transform="rotate({s*(40-t*20)} {cx+s*(140+t*32)} {cy-60+t*22})" fill="{fg}"/>'
    for ox in range(0,1024,128):
        o+=f'<path d="M{ox} 440 Q{ox+64} 540 {ox+128} 440" fill="none" stroke="{fg}" stroke-width="14"/><circle cx="{ox+64}" cy="462" r="13" fill="{fg}"/><path d="M{ox} 60 Q{ox+64} -36 {ox+128} 60" fill="none" stroke="{fg}" stroke-width="14"/>'
    net=''.join(f'<path d="M{i} 40 L{i+440} 460 M{i} 460 L{i+440} 40" stroke="{fg}" stroke-width="3.2" stroke-opacity=".85"/>' for i in range(-440,1024,32))
    o+=f'<path d="M0 436H1024M0 64H1024" stroke="{fg}" stroke-width="8"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="2048" height="1024" viewBox="0 0 1024 512">{net}{o}</svg>'
raster([('g/art/rok_circ_tosca.png',circ('#F2F7E1','#0f6f86','#35B5C9')),('g/art/rok_circ_oranye.png',circ('#5A3524','#fff0cf','#F58A3C')),('g/art/rok_circ_hijau.png',circ('#FFFFFF','#2f7a3a','#8DC63F')),('g/art/rok_lace.png',lace('#ffffff'))])
from PIL import Image
i=Image.open('g/art/rok_lace.png').crop((0,0,2048,1024)); i.save('g/art/rok_lace.png')
