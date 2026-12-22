"""Distro messenger: webbing strap over the right shoulder, canvas body at the left hip, flap with 6 button badges and one sticker."""
import sys; sys.path.insert(0,'./g')
from _acc import *
load(); C={'gelap':('#3a3d42','#a8e05f','#26282c'),'cokelat':('#6b4a35','#f2c94c','#4a3122')}
M={k:dict(can=canvas(a,k),acc=canvas(b,k+'a'),web=webbing(d,k+'w',edge=b,w=.046),pl=plastic('#17181b' if k=='gelap' else '#2a1c14',k+'p',rough=.28)) for k,(a,b,d) in C.items()}; m=M['gelap']; ch=y2k('#dfe5ec','ch',.12); th=cotton('#a8e05f','thr')
W_,H_,D_=.235,.180,.056
b=box('body',W_,H_,D_,.016,m['can'],bulge=.013,taper=.97); 
for v in b.data.vertices:   # soft sag: heavier bottom, a few dents
    z=v.co.z/H_; v.co.y+=.009*math.sin(v.co.x*31+1)*math.sin(z*5+.6)*(1 if v.co.y<0 else 0); v.co.z-=.011*math.cos(v.co.x*pi/W_)*ss(.1,-.5,z)
setrest(b)
fw=W_*1.045; Lf=.128
def flap(u,v):
    r=.018; q=v*(.05+r*pi/2+Lf); y0=D_/2+.006; cr=.030; t0=(q-.05-r*pi/2); wd=1
    if t0>Lf-cr: k=(t0-(Lf-cr))/cr; wd=1-(cr*(1-math.sqrt(max(0,1-k*k))))/(fw/2)
    x=(u-.5)*fw*wd; bl=.013*max(0,1-(2*x/fw)**2)
    if q<.05: y=y0-.010-q/.05*(2*y0-.020-r*.4); z=H_/2+.005+.002*math.sin(pi*q/.05)
    elif t0<0: a=(q-.05)/r; y=-(y0-.010)-r*.4-r*math.sin(a)*.42; z=H_/2+.005-r*(1-math.cos(a))
    else: t=t0/Lf; y=-(y0+.0055)-bl*math.sin(min(1,t*1.15)*pi/2)-.0045*t*math.sin(x*38+.7)-.004*t; z=H_/2+.005-r-t0
    return (x,y,z)
nu,nv=61,54; vs=[flap(i/(nu-1),j/(nv-1)) for j in range(nv) for i in range(nu)]; fc=[(j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i) for j in range(nv-1) for i in range(nu-1)]
fl=mesh('flap',vs,fc,m['can'],restp=[(x,z+.3*y,z-.2*y) for x,y,z in vs]); fixn(fl); T=surf(fl); s=fl.modifiers.new('so','SOLIDIFY'); s.thickness=.0042; s.offset=0
bd=[Vector(flap(0,j/90)) for j in range(28,91)]+[Vector(flap(i/90,1)) for i in range(1,90)]+[Vector(flap(1,j/90)) for j in range(90,27,-1)]
bind=tubes([bd],'bind',.0036,m['acc'],smooth=4)
def on(x,z,lift=.0): l,n=front(T,x,z); return l+n*lift,n
ins=[Vector(on(-fw/2+.012,z,.0030)[0]) for z in np.linspace(.055,-.030,30)]; bot=[Vector(on(x,-.0445,.0030)[0]) for x in np.linspace(-fw/2+.030,fw/2-.030,60)]; ins2=[Vector((-p.x,p.y,p.z)) for p in ins]
st=tubes([ins+[Vector(on(-fw/2+.018,-.040,.003)[0])]+bot+[Vector(on(fw/2-.018,-.040,.003)[0])]+[Vector(on(-p.x,p.z,.003)[0]) for p in ins[::-1]]],'st',.0010,th,dash=(.0058,.003))
O=[b,fl,bind,st]
# pocket piping on the body bottom, visible under the flap
TB=surf(b); O.append(tubes([[front(TB,x,-.070+.004*math.sin(x*9))[0]+Vector((0,-.0014,0)) for x in np.linspace(-W_/2+.012,W_/2-.012,60)]],'pk',.0021,m['acc']))
# two closing straps with side-release buckles
for sx in(-.078,.080):
    P=[];N=[]
    for z in np.linspace(-.012,-.040,24): l,n=on(sx,z,.0042); P.append(l);N.append(n)
    e=P[-1]; 
    for z in np.linspace(-.046,-.112,18): P.append(Vector((sx+.0025*math.sin(z*50),e.y+.004-.03*(max(0,-.095-z)),z))); N.append(Vector((0,-1,.05)))
    O.append(sweep('cs',P,N,.019,.0026,m['web']))
    bk=box('bk',.027,.030,.0085,.0028,m['pl'],bulge=.0012); xf(bk,frame(P[23]+N[23]*.005,N[23])); O.append(bk)
    for dz in(-.0055,.004): q=box('bkr',.019,.0035,.003,.001,m['pl']); xf(q,frame(P[23]+N[23]*.0105+Vector((0,0,dz)),N[23])); O.append(q)
# badges: domed prints with a steel rim
bm_=printm('badges',A+'a_badges.png',rough=.14,coat=1.)
def badge(i,x,z,d,spin):
    l,n=on(x,z,.0026); P=ell(d,d,40); cx,cy=(i%3+.5)/3,1-(i//3+.5)/2; q=puff('bdg',P,.0052,bm_,rings=8,p=2.1,back=.05); u=q.data.uv_layers.new(name='cloth')
    for lp in q.data.loops: c=q.data.vertices[lp.vertex_index].co; u.data[lp.index].uv=(cx+c.x/d*.94/3,cy+c.z/d*.94/2)
    F_=frame(l,n,spin); xf(q,F_); r=tubes([[(d/2*math.cos(a),-.0008,d/2*math.sin(a)) for a in np.linspace(0,2*pi,41)]],'rim',.0013,ch,smooth=0); xf(r,F_); O.extend([q,r])
for a in((0,-.090,.049,.038,-12),(1,-.047,.053,.036,10),(3,-.089,.009,.036,14),(2,-.043,.009,.044,-6),(5,-.001,.036,.036,18),(4,.024,-.015,.040,-14)): badge(*a)
# sticker: thin vinyl sheet that follows the flap
sw,sh=.092,.043; sp=[];nu2=25;nv2=13; ang=math.radians(-7)
for j in range(nv2):
    for i in range(nu2): a=(i/(nu2-1)-.5)*sw; c=(.5-j/(nv2-1))*sh; l,n=on(.066+a*math.cos(ang)-c*math.sin(ang),.034+a*math.sin(ang)+c*math.cos(ang),.0029); sp.append(l)
smat,sp_=base('stick',.3,Coat_Weight=.6); N_,K_=nd(smat); ti=image(smat,A+'a_sticker.png',uvmap(smat)); K_(ti.outputs['Color'],sp_.inputs['Base Color']); K_(ti.outputs['Alpha'],sp_.inputs['Alpha'])
O.append(mesh('sticker',sp,[(j*nu2+i,j*nu2+i+1,(j+1)*nu2+i+1,(j+1)*nu2+i) for j in range(nv2-1) for i in range(nu2-1)],smat,uv=[(i/(nu2-1),1-j/(nv2-1)) for j in range(nv2) for i in range(nu2)])); fixn(O[-1])
# side gusset loops
for s in(-1,1):
    q=box('gl',.012,.034,.030,.003,m['web']); xf(q,Matrix.Translation((s*(W_/2+.001),0,H_/2-.016))); O.append(q); 
    if s>0: continue
    r=shape('gr',[rrect(.056,.020,.006),rrect(.046,.010,.003)],.004,.0015,ch); xf(r,pose((s*(W_/2-.004),-.004,H_/2+.010),(0,18,-10*s))); O.append(r)
Mb=pose((.172,-.142,.872),(-3,7,14)); xf(O,Mb)
# strap: plane through the right shoulder and the bag corners, hull of the torso + .035
A0=Vector((-.092,0,1.455)); B0=Mb@Vector((-W_/2-.002,-.004,H_/2+.006)); d=(B0-A0); d.y=0; d.normalize(); nrm=d.cross(Vector((0,1,0)))
P,N=girth(A0,nrm,lambda r:(np.abs(r[:,0])<.185)&(r[:,2]<1.50)&(r[:,2]>.80)&~((np.abs(r[:,0])>.150)&(r[:,2]>1.30)),.035,step=.006,smooth=10)
i0=int(np.argmax(P[:,2])); s=(P-np.array(A0))@np.array(d); 
fr=[i for i in np.roll(np.arange(len(P)),-i0) if P[i][1]<.05 or s[i]<.16]; 
# keep front run from behind the shoulder to the bag
order=np.roll(np.arange(len(P)),-i0); fy=P[order][:,1]; 
if fy[8]>P[i0][1]: order=order[::-1]
LB=(B0-A0).dot(d); front_=[i for i in order[:len(order)//2] if s[i]<LB-.045]; back_=[i for i in order[::-1][:len(order)//2] if s[i]<.20][::-1]
Q=[Vector(P[i]) for i in back_+front_]; NN=[Vector(N[i]) for i in back_+front_]; e=Q[-1]; en=NN[-1]
for t in np.linspace(0,1,14)[1:]: Q.append(e.lerp(B0,t)); NN.append(en.lerp((Mb.to_3x3()@Vector((-.35,-1,0))).normalized(),t).normalized())
QQ=np.array(Q)
for _ in range(8): QQ[1:-1]=(QQ[:-2]+2*QQ[1:-1]+QQ[2:])/4
O.append(sweep('strap',QQ,NN,.046,.0032,m['web']))
def onstrap(z): i=len(back_)+int(np.argmin(np.abs(QQ[len(back_):,2]-z))); t=Vector(QQ[i+2]-QQ[i-2]).normalized(); return Vector(QQ[i]),NN[i],t
# shoulder pad, slider buckle and the loose doubled end
l,n,t=onstrap(1.245); up=-t; F_=frame(l+n*.004,n,0,up=up)
sl=shape('slider',[rrect(.060,.040,.006),rrect(.047,.009,.002)+np.array([0,.009]),rrect(.047,.009,.002)-np.array([0,.009])],.0062,.0018,ch); xf(sl,F_); O.append(sl)
i1=len(back_)+int(np.argmin(np.abs(QQ[len(back_):,2]-1.245))); i2=len(back_)+int(np.argmin(np.abs(QQ[len(back_):,2]-1.135))); O.append(sweep('tail',QQ[i1:i2]+np.array([NN[i] for i in range(i1,i2)])*.0042,NN[i1:i2],.046,.003,m['web']))
l,n,t=onstrap(1.140); q=box('end',.050,.016,.0052,.002,m['pl']); xf(q,frame(l+n*.0050,n,0,up=-t)); O.append(q)
def col(k):
    def f():
        for o in O:
            for i,x in enumerate(o.data.materials):
                for D in M.values():
                    for a,y in D.items():
                        if y==x: o.data.materials[i]=M[k][a]
        setcol(th,C[k][1])
    return f
run(O,'a_msgr',{k:col(k) for k in C},[dict(w=640,h=800,scale=.80,cx=.08,cz=1.12),dict(w=700,h=600,scale=.36,cx=.17,cz=.87),dict(w=500,h=800)])
