"""Frayed denim mini: 5-pocket front, split centre with a pale godet, bleached lap, thick raw fray."""
import sys; sys.path.insert(0,'./g')
from _rok import *
FINAL='final' in sys.argv
load(); rng=random.Random(5)
WT=lambda th:.986-.014*math.cos(th); ZH=lambda th:.690-.006*math.cos(2*th)+.004*math.sin(3*th+1)
wbf=lambda p:p.z-WT(ang(p))+.040
god=lambda p:max(abs(p.x)-.004-.036*max(0,(.812-p.z)/.122),p.z-.812) if p.y<.02 else 1.
gx=lambda p:abs(p.x+.0)-.004-.036*(.812-p.z)/.122
def rf(th,t,z):
    s=max(0,.90-z); r=max(R0(th,z),R0(th,.89) if z<.89 else 0)+.010+s*(.15+.05*math.cos(2*th))
    k=ss(.92,.74,z); r+=k*.0045*math.sin(5*th+.6)*(.6+.4*math.sin(2*th)); return r
o=tube_skirt('mini',WT,ZH,rf,nu=300,nv=84,panels=[wbf,god])
noarms(lambda:sim(o,lambda p:1 if p.z>.934 else 0,frames=14,shrink=-.006,bend=7,stiff=60,mass=.35,gap=.004)); unclip(o,.005)
# hip creases (whiskers) as real shallow folds
r=rest(o); N=[v.normal.copy() for v in o.data.vertices]
WH=[(s,z0,sl,L) for s in(-1,1) for z0,sl,L in((.905,.55,.085),(.880,.42,.10),(.853,.26,.105),(.826,.10,.095))]
def whisk(p):
    v=0
    if p[1]<.03:
        for s,z0,sl,L in WH:
            u=(p[0]*s-.018)/L
            if 0<u<1: v=max(v,math.exp(-((p[2]-z0-sl*(p[0]*s-.018)*.8)/.0042)**2)*math.sin(math.pi*u)**.7)
    return v
for i,p in enumerate(r): o.data.vertices[i].co+=N[i]*(.0020*whisk(p) if god(Vector(p))>0 else -.0030)
def wash(p):
    if p.y>.06: return .25
    a=abs(p.x); lap=math.exp(-(((a-.075)/.060)**2+((p.z-.775)/.075)**2)); side=.35*math.exp(-((a-.165)/.02)**2); h=.8*math.exp(-((p.z-ZH(ang(p)))/.012)**2)
    return min(1,.95*lap+.55*whisk(p)+side+h+.5*math.exp(-(max(0,god(p))/.006)**2)*(1 if p.z<.82 else 0))
vattr(o,'wash',wash); vattr(o,'wash0',lambda p:.25)
def den(c,lt,name,k=1.,twa=.30):
    m,p=base(name,.86,Sheen_Weight=.18); r=restco(m); col=srgb(c); l=srgb(lt); u=nd(m)[0].new('ShaderNodeUVMap'); u.uv_map='cloth'; uv=u.outputs[0]
    tw=waves(m,scaled(m,uv,(1,.62,1)),190,'DIAGONAL'); slub=noise(m,1,3,vec=scaled(m,uv,(900,26,1))); w=noise(m,26,5,rough=.6); f=op(m,'MULTIPLY',op(m,'MULTIPLY',attr(m,'wash'),k),ramp(m,w,[(.25,.55),(.62,1.0)]))
    c0=mixc(m,f,col,l); c1=mixc(m,ramp(m,tw,[(.3,0.0),(.7,twa)]),c0,tuple(min(1,x*1.7+.06) for x in col)); c2=mixc(m,ramp(m,slub,[(.42,0.0),(.72,.45)]),c1,tuple(min(1,x*1.35+.10) for x in col)); c3=mixc(m,ramp(m,w,[(.2,.30),(.5,0.0)]),c2,tuple(x*.62 for x in col)); nd(m)[1](c3,p.inputs['Base Color']); bump(m,p,tw,.35,.0010); return m
M={'biru':(den('#5a83b0','#d6e4f0','mb'),den('#547ca8','#b9cfe2','mbw',.35),den('#a3bfd8','#d3e2ee','mbg',.6)),'putih':(den('#c6c6bd','#e4e3dc','mp',1,.2),den('#c0c0b6','#dcdbd3','mpw',.35,.2),den('#d9cfb4','#e9e2cf','mpg',.6,.2))}
for m in M['biru']: o.data.materials.append(m)
region(o,lambda p:wbf(p)>0,1,.0026); region(o,lambda p:god(p)<0,2,0)
th=cotton('#d99437','thread'); wh=cotton('#f7f5ee','fray'); br=chrome('#c98f4a','brass',.22); cu=chrome('#b86a3c','copper',.28)
D=(.0052,.0022); f=lambda p:p.y<.01; S=[]
S+= [isoline(o,lambda p,q=q:p.z-WT(ang(p))+q,'w',.0011,th,dash=D,lift=.0030) for q in(.006,.034)]
S.append(isoline(o,lambda p:wbf(p)+.0005,'wj',.0014,M['biru'][1],lift=.0012))
# scoop pockets: opening, lining, double stitch, rivets, coin pocket
pk=lambda p:((abs(p.x)-.150)/.066)**2+((p.z-.952)/.066)**2-1
fp=lambda p:p.y<.03 and wbf(p)<-.001 and abs(p.x)<.150
S.append(isoline(o,pk,'pe',.0021,M['biru'][0],lift=.0012,filt=fp))
for q in(.10,.27): S.append(isoline(o,lambda p,q=q:pk(p)-q,'ps',.0010,th,dash=D,lift=.0028,filt=fp))
S.append(isoline(o,lambda p:p.z-.918+.12*(p.x-.13),'cp',.0010,th,dash=D,lift=.0026,filt=lambda p:p.y<.03 and p.x>.09 and p.x<.150 and pk(p)<0))
rv=[at(o,s*x,z) for s in(-1,1) for x,z in((.0885,.936),(.137,.884))]
S.append(discs('rv',[(p+n*.0010,n,.0046) for p,n in rv],cu,dome=.0022))
# fly
S.append(isoline(o,lambda p:p.x-.002,'fl0',.0016,M['biru'][0],lift=.0012,filt=lambda p:f(p) and .812<p.z and wbf(p)<0))
S.append(isoline(o,lambda p:p.x-.0075,'fl1',.0010,th,dash=D,lift=.0026,filt=lambda p:f(p) and .815<p.z and wbf(p)<0))
J=lambda p:(p.x-.034 if p.z>.862 else math.hypot(p.x-.004,p.z-.862)-.030)
for q in(0,.0055): S.append(isoline(o,lambda p,q=q:J(p)+q,'fl2',.0010,th,dash=D,lift=.0026,filt=lambda p:f(p) and p.x>.004 and .82<p.z and wbf(p)<0))
S.append(tubes([[at(o,.026,.846)[0]+Vector((0,-.003,0)),at(o,.034,.852)[0]+Vector((0,-.003,0))]],'bt',.0018,th,smooth=0))
# side seams and split edges
for a in(-1.42,1.42): S.append(isoline(o,lambda p,a=a:ang(p)-a,'sd',.0015,M['biru'][0],lift=.0010,filt=lambda p:p.y<.09 and wbf(p)<0))
gf=lambda p:f(p) and .69<p.z<.808
for q in(.0045,.0100): S.append(isoline(o,lambda p,q=q:gx(p)-q,'g',.0010,th,dash=D,lift=.0026,filt=gf))
ge=linepts(o,gx,gf,.0012,longest=False)[:2]
S.append(tubes([[p for p,_ in L] for L in ge],'ged',.0018,wh))
for L in ge: 
    sx=1 if L[len(L)//2][0].x>-.005 else -1; Q=even(L,.004); dn=(Q[-1][0]-Q[0][0]); sg=1 if (dn.normalized().cross(Q[0][1])).x*(-sx)>0 else -1; S.append(threads('gfr',L,wh,dens=2,lo=.006,hi=.014,down=.5,side=sg*.8,rng=rng,rad=.00045))
# belt loops, button
for x in(-.118,-.052,.060,.122):
    L=even(linepts(o,lambda p,x=x:p.x-x,lambda p:p.y<.03 and p.z>.937,0),.008,2); q0=[(p+n*(.0045 if 0<i<len(L)-1 else .0015),n) for i,(p,n) in enumerate(L)]; S.append(ribbon('loop',q0,.0115,M['biru'][1],.0024,smooth=2)); S.append(tubes([[p+Vector((c*.0034,0,0))+n*.0032 for p,n in even(q0,.004,2)] for c in(-1,1)],'ls',.0008,th,dash=D))
p,n=at(o,.004,.952); S.append(discs('btn',[(p+n*.002,n,.0088)],br,dome=.0018)); S.append(rings('btr',[(p+n*.0036,n,.0066)],.0009,br))
# raw hem
he=linepts(o,lambda p:p.z-ZH(ang(p))-.0025,None,.0006); he.append(he[0]); S.append(threads('fray',he,wh,dens=5,lo=.018,hi=.034,rng=rng,rad=.00050)); S.append(isoline(o,lambda p:p.z-ZH(ang(p))-.012,'hs',.0010,wh,dash=(.003,.003),lift=.0024))
finish(o,.0026,1); O=[o]+S; swap=[q for q in S if q.type=='CURVE' or q.type=='MESH']
idx=[(q,i,M['biru'].index(mm)) for q in S for i,mm in enumerate(q.data.materials) if mm in M['biru']]
def col(k,t):
    def f_():
        for i in range(3): o.data.materials[i]=M[k][i]
        for q,i,j in idx: q.data.materials[i]=M[k][j]
        setcol(th,t)
    return f_
V={'biru':col('biru','#d99437'),'putih':col('putih','#c9a15c')}; pix(o,'b_mini'); ENV=R+'g/art/rok_env_foil.png'
if FINAL: produce(O,'b_mini',V,ENV,.8)
else:
    save(O,'b_mini'); studio(ENV,.8)
    for k in V: V[k](); look(O,R+f'bl/o/b_mini_{k}.png',w=900,h=800,slot='bottom',scale=.62,cx=0,cz=.84)
