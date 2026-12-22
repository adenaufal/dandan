"""Decora clip cluster: 17 clips on both sides of the hair, sitting on the measured hair surface."""
import sys; sys.path.insert(0,'./g')
from _acc import *
load(); PC={'pelangi':['#ff2f78','#ffc81e','#2fc04f','#1f9dff','#ff6a14','#9a4dff','#ffffff','#e8182c'],'pastel':['#ff9fc6','#ffe88a','#a2ecb6','#97d4ff','#ffc194','#c9a8ff','#ffffff','#ff86a6']}
S={k:[plastic(c,f'{k}{i}',rough=.10) for i,c in enumerate(v)]+[satin(v[i],f'{k}s{i}') for i in(0,3,5)]+[candy(v[i],f'{k}c{i}') for i in(0,1,3,2)]+[pearl('#fbf3ec','pl'+k),y2k('#dfe5ec','mt'+k,.12),gem(v[3],'g'+k)] for k,v in PC.items()}; s=S['pelangi']; PL,MT,GM=s[15],s[16],s[17]; O=[]
C0=Vector((0,.02,1.78))
def snap(w,m,m2):   # sprung steel clip with enamel, slot and tongue
    P=catmull([(-.50,0),(-.36,.115),(.0,.165),(.36,.150),(.50,.0),(.36,-.150),(.0,-.165),(-.36,-.115)],8)*w; H=catmull([(-.22,0),(-.10,.060),(.20,.088),(.33,0),(.20,-.088),(-.10,-.060)],7)*w; T_=catmull([(-.18,0),(.0,.030),(.24,.040),(.29,0),(.24,-.040),(.0,-.030)],6)*w
    a=shape('snap',[P,H],.0030,.0009,m); b=shape('tng',[T_],.0022,.0007,MT)
    for o in(a,b):
        for v in o.data.vertices: v.co.y+=1.6*v.co.x**2/w*.6
    return [a,b,balls('dot',[((-.36*w,-.0008,0),.0034,0)],[m2])]
def bobble(r,m,m2): return [balls('bob',[((-r*.95,-r*.55,r*.15),r,0),((r*.95,-r*.60,-r*.10),r*.96,1)],[m,m2],24,16),tubes([[(r*1.1*math.cos(a),r*.15,r*.62*math.sin(a)) for a in np.linspace(0,2*pi,30)]],'el',.0021,PL,smooth=0)]
def hrt(w,m,rim=True): o=[puff('heart',heart(w),w*.21,m,(0,w*.03),rings=9)]; return o+([gems('hg',[((-w*.17,-w*.205,w*.17),(-.3,-1,.3))],w*.06,GM)] if rim else [])
def st(w,m,k=5): return [puff('star',star(w,k,.50),w*.20,m,rings=8,p=1.7)]
def flw(w,m,m2): return [puff('flow',flower(w,5,.34),w*.13,m,rings=8,p=2.6),puff('fc',ell(w*.34,w*.34,24),w*.12,m2,rings=6)]+[]
def bar(w,m): b=shape('bar',[rrect(w,w*.17,w*.06)],.0034,.0010,m); return [b,balls('bp',[((x*w,-.0040,0),w*(.066+.012*(i%2)),0) for i,x in enumerate(np.linspace(-.41,.41,7))],[PL],12,8)]
for o in[1]:
  L=[ # (az, el, spin, lift, model)
   (33,55,-28,.000,lambda:snap(.062,s[3],s[6])),(47,43,18,.006,lambda:hrt(.047,s[0])),(66,50,-50,.002,lambda:bow(.066,s[9],s[8])),(37,33,64,.004,lambda:bar(.060,s[1])),(58,27,-8,.012,lambda:st(.052,s[1])),(76,30,20,.004,lambda:bobble(.0150,s[11],s[12])),(50,12,28,.006,lambda:flw(.042,s[6],s[4])),(69,9,-72,.002,lambda:snap(.058,s[2],s[6])),(83,8,12,.010,lambda:hrt(.040,s[7])),
   (-36,54,34,.000,lambda:snap(.060,s[4],s[6])),(-52,48,-14,.008,lambda:bow(.076,s[8],s[10])),(-70,44,40,.003,lambda:st(.044,s[3])),(-41,31,-62,.002,lambda:snap(.056,s[5],s[1])),(-58,26,10,.010,lambda:hrt(.050,s[4])),(-76,24,-24,.005,lambda:flw(.044,s[5],s[1])),(-53,8,-34,.004,lambda:bar(.056,s[7])),(-70,5,16,.010,lambda:bobble(.0145,s[13],s[14])),(-84,4,-10,.004,lambda:st(.040,s[0]))]
  for az,el,spin,lift,f in L:
    az=az*.73+(3 if az>0 else 0); az*=.90 if el<20 else 1; el=el*.92+2; a,e=math.radians(az),math.radians(el); d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))); r=min(hairsurf(d),headray(d,C0)[0]+.036); n=(d+Vector((0,-.75,0))).normalized(); M_=frame(C0+d*(r+.010+lift),n,spin,1.10); g=f(); xf(g,HEAD()@M_); O+=g
run(O,'a_clips',{k:swapper(S,k,O) for k in S},[dict(w=760,h=700,scale=.52,cx=.03,cz=1.80),dict(w=500,h=800)],wearing=() if FINAL else ('t_hair',))
