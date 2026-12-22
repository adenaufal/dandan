"""zip vinyl vest: stand collar, chrome zip with ring puller, princess seams, contrast piping, cropped at the ribs"""
import sys; sys.path.insert(0,'./g')
from _topsb import *
load(); HEM=1.165; hemz=lambda p:HEM+.006*math.cos(p.x*14)
arm=lambda p:abs(p.x)-(.134+.10*max(0,p.z-1.40))
def ed(p):
    x,y,z=p
    if z<1.31:      # hangs straight from the bust
        t=ss(1.31,1.24,z); k=lerp(1,.129/hw(z),t*.92); x*=k; y=-.004+(y+.004)*k
    if y<.03: y-=.013*math.exp(-(x/.040)**2-((z-1.315)/.055)**2)     # bridge over the cleavage
    if z>1.478:     # stand collar leans away from the neck
        t=(z-1.478)/.06; c=Vector((0,.043+(.012 if t>1 else .012*t))); d=Vector((x,y-c.y)); r=d.length or 1; R1=lerp(r,.063+.003*t,min(1,t*1.6)); d*=R1/r; x,y=d.x,d.y+c.y
    return (x,y,z)
col=lambda p:p.z-(1.534-.010*ss(.02,-.02,p.y))
o=cut('vest',[col,lambda p:-(p.z-hemz(p)),arm],off=.010,level=2,edit=ed,panels=[lambda p:p.z-1.482])
sim(o,lambda p:1 if p.z>1.45 else (.25 if p.z>1.40 else 0),frames=24,shrink=-.085,bend=.9,stiff=22,mass=.25,gap=.005,bodygap=.005)
unclip(o,.006); smooth(o,4,.5)
C={'putih':('#d6dbe1','#FF6A2B'),'hitam':('#0c0e12','#7DF9FF'),'merah':('#C00f29','#d8dde2')}
v=vinyl('#d6dbe1','vest'); shade(v,v.node_tree.nodes['Principled BSDF']); pp=vinyl('#FF6A2B','pipe',rough=.2); tp=vinyl('#FF6A2B','tape',rough=.45); ch=chrome()
o.data.materials.append(v); o.data.materials.append(pp)
xs=lambda z:.057+.080*ss(1.31,1.425,z)-.004*ss(1.28,1.18,z)
E=[isoline(o,lambda p:abs(p.x)-xs(p.z),'princess',.0024,pp,lift=.0042,filt=lambda p:p.y<.03 and p.z<1.42),
   isoline(o,lambda p:arm(p)+.002,'armpipe',.0036,pp,lift=.0018),
   isoline(o,lambda p:p.z-hemz(p)-.003,'hempipe',.0036,pp,lift=.0018),
   isoline(o,lambda p:col(p)+.003,'colpipe',.0034,pp,lift=.0018),
   isoline(o,lambda p:p.z-1.482,'colseam',.0018,pp,lift=.0042),
   isoline(o,lambda p:p.z-hemz(p)-.016,'hemst',.0010,pp,dash=(.005,.0025),lift=.0042)]
E+=[isoline(o,lambda p,s=s:abs(p.x)-(.0190),'zst',.0010,pp,dash=(.005,.0025),lift=.0042,filt=lambda p:p.y<.03) for s in (1,)]
Z=zipper(o,lambda p:p.x,lambda p:p.y<.03,ch,tp,pull=.062,lift=.0072,wt=.0125,w=.0080,pitch=.0078)
finish(o,.0032,1); O=[o]+E+Z
def col_(k):
    def f(): recol(v,C[k][0]); setcol(pp,C[k][1]); setcol(tp,{'putih':'#d14a12','hitam':'#15191f','merah':'#1d2026'}[k])
    return f
V={k:col_(k) for k in C}
V["putih"](); bpy.data.objects['Body'].visible_glossy=False
if FINAL: final(O,'t_vest',V)
else: save(O,'t_vest'); P2('t_vest',o,O)
