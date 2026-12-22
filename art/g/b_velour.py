"""Velour lounge pants: gathered casing with drawstring, piped slant pockets, straight leg with a slight flare, rhinestone word on the hip"""
import sys; sys.path.insert(0,'./g')
from _pants import *
FINAL='final' in sys.argv
load(); noarms()
def lounge(p):
    x,y,z=p; s=1 if x>0 else -1; cx=s*.104
    if z<.86:
        e=ss(.86,.68,z)*(1-ss(.56,.40,z))*.017; r=math.hypot(x-cx,y-.045); k=1+e/max(r,1e-3); x=cx+s*e*.5+(x-cx)*k; y=.045+(y-.045)*k
    if z<.54:
        t=(.54-z)/.51; cx2=cx+s*.012*t; r=math.hypot(x-cx,y-.075); a=math.atan2(y-.075,x-cx); R0=lerp(max(r,.062),.117+.007*math.cos(3*a+s*.9)+.004*math.cos(5*a+1+s),t**.85); k=R0/max(r,1e-4)
        x,y=cx2+(x-cx)*k,.075-.012*t+(y-.075)*k; z=.54-(.54-z)*(1.445+(.045 if s>0 else 0)); z-=(x-cx2)*(.075 if s>0 else -.01)*t; z+=.012*math.exp(-((x-cx2)/.05)**2)*t**3
    return (x,y,z)
wl=lambda p:.992-.012*math.cos(p.x*9)
o=cut('velour',[lambda p:p.z-wl(p),lambda p:-(p.z-.03)],off=.008,edit=lounge,level=2); setpat(o,lounge)
blk,shoe=shoeblock()
sim(o,lambda p:1 if p.z>wl(p)-.045 else 0,frames=26,shrink=-.034,bend=1.2,stiff=22,mass=.32,gap=.004,extra=blk); drop(blk)
unclip(o,.004)
C={'pink':'#F58FB8','ungu':'#5B2A6E','tosca':'#7FD1D8'}
M={k:nap(velour(c,k)) for k,c in C.items()}; PI={'pink':satin('#ffe3ee','p1'),'ungu':satin('#c79ad6','p2'),'tosca':satin('#eefcfb','p3')}
TH={'pink':cotton('#c9487f','t1'),'ungu':cotton('#2e1238','t2'),'tosca':cotton('#3a97a3','t3')}
D,P,T=M['pink'],PI['pink'],TH['pink']; o.data.materials.append(D)
# casing: a separate band, gathered by the cord
wb=patch(o,[lambda p:p.z-wl(p)-.001,lambda p:-(p.z-wl(p)+.040)],'wb',D,lift=.0025,thick=.0036)
rn=random.Random(5); G=[(rn.uniform(.0,.17),rn.uniform(.6,1.2)) for _ in range(9)]
def gath(p):
    q=(wl(p)-p.z)/.040; b=math.sin(max(0,min(1,q))*math.pi); x=p.x; fr=1-.45*ss(.08,.17,abs(x))
    return b*.0035+(.0022*math.sin(x*520+3*math.sin(x*70))+.0010*math.sin(x*910))*fr*(.35+.65*b)
wb.modifiers.clear(); displace(wb,gath); finish(wb,.0036,1)
def tuck(p):    # gathers fade into the body below the casing
    q=(wl(p)-.040-p.z)/.05; return 0 if q<0 or q>1 else .0026*math.sin(p.x*520+3*math.sin(p.x*70))*(1-q)**2*(1-.5*ss(.08,.17,abs(p.x)))
displace(o,tuck)
S=Surf(o); SW=Surf(wb); st=[]; O=[o,wb]
st+=[isoline(wb,lambda p,q=q:p.z-(wl(p)-q),'st',.0009,T,dash=(.0062,.003),lift=.0044) for q in(.005,.036)]
# centre front seam, slant pockets with satin piping, piped outseam, hem
cf=isoline(o,lambda p:p.x,'cf',.0012,D,lift=.0036,filt=lambda p:p.y<.03 and .862<p.z<wl(p)-.040)
slant=lambda p:(abs(p.x)-.100)-(wl(p)-.040-p.z)*.62
sf=lambda p:p.y<.04 and .868<p.z<wl(p)-.040
pip=[isoline(o,slant,'pip',.0026,P,lift=.0040,filt=sf)]; st.append(isoline(o,lambda p:slant(p)+.009,'st',.0009,T,dash=(.0062,.003),lift=.0038,filt=sf))
side=lambda p:p.y-(ay(p.z)-.022); out=lambda p:abs(p.x)>.112 and p.z<.874 and abs(p.x)<.3
pip.append(isoline(o,side,'pips',.0026,P,lift=.0040,filt=out))
st+=[isoline(o,lambda p,q=q:p.z-q,'st',.0010,T,dash=(.0062,.003),lift=.0042,filt=fronthem) for q in(.052,.058)]
# rhinestone word, set on a shallow arc across her left hip
FT={'K':'10001100101010011000101001001010001','I':'11111001000010000100001000010011111','N':'10001110011100110101100111001110001','C':'01110100011000010000100001000101110','L':'10000100001000010000100001000011111','O':'01110100011000110001100011000101110','G':'01110100011000010111100011000101110'}
pts=[]; pit=.0042
def word(txt,x0,z0,sl,pit):
    x=x0
    for ch in txt:
        for i,b in enumerate(FT[ch]):
            if b=='1':
                c,r_=i%5,i//5
                if ch=='I':
                    if c in(0,4): continue
                    c-=1
                xx=x+c*pit; zz=z0+(xx-x0)*sl-r_*pit*1.1; p,n=S.pt(xx,zz); pts.append((p+n*.0036,n))
        x+=(4.6 if ch=='I' else 6.2)*pit*.95
    return x
word('KIN',.046,.848,.10,.0041); xe=word('CLONG',.036,.806,.10,.0041); print('word ends',xe)
gm=[glow(gem('#ffffff','g1'),.55),glow(gem('#ffffff','g2'),.12),glow(gem('#9fdcff','g3'),.3)]; dia=dots('dia',pts,.0025,gm)
# drawstring: eyelets, bow, two tails with metal tips
ch=chrome('#dfe4ea','tip',.12); zz=wl(Vector((0,0,0)))-.020; ey=[]
for x in(-.017,.019):
    p,n=SW.pt(x,zz); ey.append(lathe('eye',p+n*.0036,n,[(.0062,0),(.0062,.0012),(.0052,.0024),(.0036,.0020),(.0032,.0004),(.0001,.0003)],ch,24))
def cord(xz,l=.006): return [p for p,_ in overlay(S,xz,l)]
co=[cord([(-.017,zz,.0),(-.010,zz-.006,.004),(0,zz-.012,.006)]),cord([(.019,zz,0),(.011,zz-.007,.004),(.001,zz-.012,.006)]),
    cord([(0,zz-.012,.006),(-.018,zz-.004,.009),(-.042,zz-.012,.007),(-.046,zz-.026,.004),(-.028,zz-.027,.007),(0,zz-.013,.009)]),
    cord([(0,zz-.012,.006),(.020,zz-.001,.009),(.045,zz-.006,.007),(.050,zz-.021,.004),(.030,zz-.025,.007),(0,zz-.013,.009)])]
K0=S.pt(0,zz-.013)[0]+Vector((0,-.012,0))
def tail(P): return [K0+Vector((x,-y,-z)) for x,y,z in P]     # the tails hang free in front of the body
T1=tail([(0,0,0),(-.006,.004,.016),(-.013,.004,.040),(-.012,.006,.066),(-.017,.008,.092),(-.021,.008,.112)]); T2=tail([(0,0,0),(.008,.004,.014),(.015,.004,.036),(.014,.006,.058),(.020,.008,.080),(.020,.008,.094)])
cords=tubes(co+[T1,T2],'cord',.0029,P,smooth=2,res=5)
tips=[tubes([[L[-3],L[-1],L[-1]+(L[-1]-L[-3]).normalized()*.019]],'tip',.0036,ch,smooth=0,res=5) for L in(T1,T2)]
p,n=S.pt(0,zz-.0125); knot=lathe('knot',p+n*.007,n,[(.0052,0),(.0066,.0025),(.0058,.0055),(.0030,.0075),(.0001,.0080)],P,20)
openback(o); finish(o,.0034,1); O+=[cf,cords,knot]+pip+st+dia+ey+tips
bd=[(q,0,M) for q in(o,wb,cf)]; pp=[(q,0,PI) for q in pip+[cords,knot]]; tt=[(q,0,TH) for q in st]
V={k:colour([(q,i,X[k]) for q,i,X in bd+pp+tt]) for k in C}
shots(O,'b_velour',FINAL,V,extra=shoe,views=[(.55,0,.80),(.62,.03,-.02)])
