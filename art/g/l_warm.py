import sys; sys.path.insert(0,'./g')
from _shoes import *
FINAL='final' in sys.argv; load()
kn=ribknit('#b4f060','kn',.42); kd=ribknit('#8fdc4c','kd',.60)
RIB=26
def warmer(s,seed):
    low=-.105 if s=='l' else -.085; c,ax,nx,a0,a1=frame(s); ns=[snoise(seed+i,(1,2,3)) for i in range(9)]
    # uneven bunches: (z, reach, half height, lean)
    B=[(.300,.0060,.016),(.252,.0100,.019),(.196,.0080,.016),(.150,.0150,.021),(.094,.0195,.024),(.040,.0170,.021),(-.014,.0165,.022)]
    if s=='r': B=[(.312,.0050,.016),(.262,.0070,.016),(.222,.0115,.020),(.166,.0100,.018),(.118,.0185,.024),(.060,.0160,.021),(.004,.0175,.022)]
    def f(th,v):
        z=lerp(.408,-.095,v); T=1-v
        if v<.085: t=v/.085; return z+.005*math.cos(th),.0062+.0030*math.sin(t*math.pi)+.0017*math.cos(RIB*2*th)
        e=ss(.085,.16,v); w=ss(.45,1,v); off=.0065+.0085*e+.020*w; dz=0
        for i,(zc,R_,h) in enumerate(B):
            zz=(z-zc-.016*ns[i](th)-.008*math.cos(th+i*1.3))/h; g=max(0,1-abs(zz)**1.5*.62) if abs(zz)<1.38 else 0; k=g*(.68+.50*ns[(i*3+1)%9](th+i)); off+=1.25*R_*k; dz-=R_*.22*max(0,k)*max(0,1-abs(zz-.1))
        if v>.90:                                                              # ribbed foot opening, turned out over the shoe
            t=(v-.90)/.10; off=lerp(off,.047+.0045*math.sin(t*math.pi)+.004*ns[8](th),ss(0,.45,t)); return z+dz*(1-t),off+.0019*math.cos(RIB*2*th)
        return z+dz*e,off+.0030*(max(-.55,math.cos(RIB*th)))*(e)+.0004*math.cos(th*RIB*4+z*900)
    o=sleeve('lw'+s,s,f,RIB*12,330,{'calf_'+s:1}); M=bonemat('calf_'+s).inverted()
    for v in o.data.vertices:
        z=(M@v.co).z; k=ss(.10,-.09,z); v.co.x-=ax[0]*.030*k; v.co.y-=ax[1]*.030*k
        lim=low-.012*((v.co-Vector((c[0],c[1],0))).to_2d().dot(Vector(-ax)))/.05
        if v.co.z<lim+.015: v.co.z=lim+.015-.015*(1-math.exp(-(lim+.015-v.co.z)/.015))
    A=np.array([v.co for v in o.data.vertices]).reshape(330,RIB*12,3)          # smooth along the leg only: ribs stay, folds get round
    for _ in range(26): A[1:-1]=(A[:-2]+2*A[1:-1]+A[2:])/4
    A=(A*3+np.roll(A,1,1)+np.roll(A,-1,1))/5; o.data.vertices.foreach_set('co',A.astype('f').ravel())
    o.data.update(); o.data.materials.append(kn); o.data.materials.append(kd); nu=RIB*12
    for p in o.data.polygons:
        j=min(p.vertices)//nu/329
        if j<.082 or j>.902: p.material_index=1
    finish(o,.0032,0); return o
O=[warmer('l',7),warmer('r',31)]
VS=swap(O,{'lime':{},'koral':{'kn':ribknit('#e84955','k1',.55),'kd':ribknit('#c22f45','k2',.58)},'biru':{'kn':ribknit('#46d7ff','b1',.55),'kd':ribknit('#1fa6dd','b2',.58)}})
run('l_warm',O,VS,FINAL,h=900,w=620,scale=.80,cz=.09)
