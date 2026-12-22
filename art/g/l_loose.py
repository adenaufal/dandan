import sys; sys.path.insert(0,'./g')
from _shoes import *
FINAL='final' in sys.argv; load()
kn=ribknit('#e9eaed','kn',.45)
RIB=38; NV=300
def sock(s,seed):
    sg=1 if s=='l' else -1; low=-.088 if s=='l' else -.070; c,ax,nx,a0,a1=frame(s)
    # folds: (centre z, half height, reach); each is a rolled lobe that hangs over the next one
    F0=[(.158,.024,.017),(.112,.027,.027),(.060,.031,.036),(.004,.034,.043),(-.052,.032,.047)]
    if s=='r': F0=[(.172,.022,.014),(.128,.026,.025),(.078,.029,.033),(.024,.033,.042),(-.034,.036,.048)]
    ns=[snoise(seed+i,(1,2,3)) for i in range(6)]; nr=[snoise(seed+20+i,(1,2,3,5)) for i in range(6)]
    V0=.40    # share of v used by the straight upper tube
    def f(th,v):
        rib=.0014*math.cos(RIB*th); 
        if v<V0:
            t=v/V0; z=lerp(.432,F0[0][0]+F0[0][1],t)+.004*math.cos(th)*(1-t); off=.0042+.0075*ss(.10,.75,t)
            if t<.13: off+=.0014; rib*=1.15                                  # snug band at the knee
            off+=.0020*ns[0](th+z*9)*ss(.2,.6,t)*math.sin(z*70+2*ns[1](th))   # soft pulls before the stack
            zz=z+.010*ns[1](th)*t; return zz,off+rib
        q=(v-V0)/(1-V0)*len(F0); i=min(len(F0)-1,int(q)); a=q-i; zc,h,R_=F0[i]; ph=math.pi*(.5-a*1.0)-.0
        dz=.012*ns[i+1](th)*(1 if i<len(F0)-1 else .5)+.010*ns[1](th)*(1-i/4); Rk=R_*(1+.26*nr[i](th))
        # valley depth follows the neighbours, lobes sag: lowest point is outside the middle
        cs,sn=math.cos(ph),math.sin(ph); val=.0115+.0052*i; off=val+(Rk-.004)*max(0,cs)**.62; z=zc+dz*(1)+h*sn-.45*R_*max(0,cs)**1.2*.55
        prev=ns[i](th)*.012+.010*ns[1](th)*(1-(i-1)/4) if i else .010*ns[1](th)
        nxt=ns[min(i+2,5)](th)*.012*(1 if i+1<len(F0)-1 else .5)+.010*ns[1](th)*(1-(i+1)/4)
        if a<.25 : z+=(prev-dz)*(1-a/.25)*.5
        if a>.75 and i<len(F0)-1: z+=(nxt-dz)*((a-.75)/.25)*.5
        k=.5+.5*max(0,cs); return z,off+rib*(1+.35*i*.3)*k
    o=sleeve('ls'+s,s,f,RIB*8,NV,{'calf_'+s:1})
    # the pile leans over the shoe
    M=bonemat('calf_'+s).inverted(); 
    for v in o.data.vertices:
        z=rest_z=(M@v.co).z; k=ss(.12,-.09,z); v.co.x-=ax[0]*.030*k; v.co.y-=ax[1]*.030*k
        # sit on the shoe: squash everything that would hang below the instep line
        lim=low-.012*((v.co-Vector((c[0],c[1],0))).to_2d().dot(Vector(-ax)))/.05
        if v.co.z<lim+.02: v.co.z=lim+.02-(.02)*(1-math.exp(-(lim+.02-v.co.z)/.02))
    o.data.update(); o.data.materials.append(kn); finish(o,.0024,0); return o
O=[sock('l',11),sock('r',52)]
VS=swap(O,{'putih':{},'pink':{'kn':ribknit('#fbc3d8','knp',.55)}})
run('l_loose',O,VS,FINAL,h=900,w=620,scale=.80,cz=.09)
