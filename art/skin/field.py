"""Shell as a height field (px units). python field.py A|B  -> A_up.npz, A_down.npz + layout json"""
import numpy as np,json,sys
def box(X,Y,x0,y0,x1,y1,r):
    cx,cy=(x0+x1)/2,(y0+y1)/2; qx=np.abs(X-cx)-(x1-x0)/2+r; qy=np.abs(Y-cy)-(y1-y0)/2+r
    return np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r
circ=lambda X,Y,x,y,r:np.hypot(X-x,Y-y)-r
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
hx=lambda h:np.array([(int(h[i:i+2],16)/255) for i in(1,3,5)])**2.2
def build(skin,down,S=2):
    W,H={'A':(640,820),'B':(390,372)}[skin]; X,Y=np.meshgrid((np.arange(W*S+1))/S,(np.arange(H*S+1))/S); X=X.astype('f8');Y=Y.astype('f8')
    B={}  # layout
    if skin=='A':
        O=box(X,Y,22,40,612,800,74); O=smin(O,circ(X,Y,528,104,98),46); O=smin(O,box(X,Y,16,560,150,806,64),60); O=smin(O,box(X,Y,300,700,622,806,50),40)
        R=40;Hh=40
        lcd=(46,60,414,152,20); win=(150,186,598,634,16); sw=(150,650,598,700,25); orb=(528,102,54)
        cats=[(38,186+i*51.2,136,186+i*51.2+43,20) for i in range(10)]
        tr=[(192+i*73,751,24) for i in range(6)]
        seam=lambda X,Y:Y-(716+14*np.sin((X-60)/95)); spk=(76,746)
    else:
        O=box(X,Y,6,14,384,364,40); O=smin(O,circ(X,Y,338,48,47),26); R=22;Hh=22
        lcd=(20,26,284,76,13); win=(16,96,374,304,11); sw=None; orb=(336,50,29); cats=[]; tr=[(47+i*59.2,335,20) for i in range(6)]
        seam=lambda X,Y:Y-(312+3*np.sin(X/50)); spk=None
    t=np.clip(-O/R,0,1); h=Hh*np.sqrt(np.clip(1-(1-t)**2,0,1))**1.0
    d=np.clip(-O/ (170 if skin=='A' else 90),0,1); h+= (16 if skin=='A' else 8)*(1-(1-d)**2)
    col=np.ones(X.shape+(3,))*hx('#eef0f1'); rough=np.full(X.shape,.30); metal=np.full(X.shape,.22); emit=np.zeros(X.shape+(3,))
    def paint(m,c,r=None,me=None):
        m=np.clip(m,0,1); col[:]=col*(1-m[...,None])+hx(c)*m[...,None]
        if r is not None: rough[:]=rough*(1-m)+r*m
        if me is not None: metal[:]=metal*(1-m)+me*m
    aa=lambda sdf:np.clip(.5-sdf,0,1)
    # two-part body: pearl top, darker aluminium foot, seam groove
    s=seam(X,Y); paint(aa(-s),'#bcc4ca',.32,.7); h-=2.6*np.exp(-(s/1.6)**2)
    def recess(sd,depth,w=5,lip=2.2):
        nonlocal h
        h+=lip*np.exp(-((sd-3)/3)**2); h-=depth*ss(1,-w,sd)
    def chrome_ring(sd,w=4.5,z=6):
        nonlocal h
        k=np.clip(1-(sd/w)**2,0,1); h+=z*np.sqrt(k); paint(aa(np.abs(sd)-w),'#e8edf1',.09,1)
    # LCD
    L=box(X,Y,*lcd); recess(L,12); chrome_ring(L-5,3.6,4); paint(aa(L+1),'#1b2a44',.5,0); B['lcd']=lcd
    Wn=box(X,Y,*win); recess(Wn,14); paint(aa(Wn+1),'#26344a',.5,0); B['win']=win
    if sw: Q=box(X,Y,*sw); recess(Q,9); paint(aa(Q+1),'#8f9aa5',.45,.3); B['sw']=sw
    # orb: chrome collar, deep well, glass button
    ox,oy,r=orb; c=circ(X,Y,ox,oy,r+13); chrome_ring(c,8,9); w=circ(X,Y,ox,oy,r+4); recess(w,14,4,0); paint(aa(w),'#1a2230',.4,.2)
    b=circ(X,Y,ox,oy,r); k=np.clip(1-(np.hypot(X-ox,Y-oy)/r)**2,0,1); h=np.where(b<0,np.maximum(h,h+4-(7 if down else 0)+ (r*.42)*np.sqrt(k)),h); paint(aa(b),'#e8631c' if not down else '#ff8a35',.07,0); B['orb']=orb
    # category keys
    lit=hx('#6fb7ff')
    B['cats']=cats
    for i,cb in enumerate(cats):
        sd=box(X,Y,*cb); recess(sd-3,8,3,1.4); paint(aa(sd-3.5),'#39424c',.5,.2); kk=ss(0,-9,sd); h=np.where(sd<0,h+(9 if not down else 5)*np.sqrt(np.clip(kk,0,1))+1,h); paint(aa(sd),'#f4f6f8' if not down else '#8fc4f7',.16,0)
    B['tr']=tr
    for i,(x,y,r) in enumerate(tr):
        c=circ(X,Y,x,y,r+6); chrome_ring(c,3.4,4); w=circ(X,Y,x,y,r+2); recess(w,8,3,0); paint(aa(w),'#39424c',.5,.2)
        b=circ(X,Y,x,y,r); k=np.clip(1-(np.hypot(X-x,Y-y)/r)**2,0,1); h=np.where(b<0,h+3-(4 if down else 0)+r*.34*np.sqrt(k),h); paint(aa(b),'#cfd8e6' if not down else '#79b4f2',.10,0)
    if spk:   # speaker holes, golden-angle spiral, with thumb dish
        for i in range(1,64):
            a=i*2.39996; rr=4.35*np.sqrt(i); x,y=spk[0]+rr*np.cos(a),spk[1]+rr*np.sin(a); r=1.75-.006*i; m=(np.abs(X-x)<5)&(np.abs(Y-y)<5); e=np.hypot(X[m]-x,Y[m]-y)-r; h[m]-=5*ss(.8,-1,e); c=np.clip(.5-e,0,1); col[m]=col[m]*(1-c[:,None])+hx('#20262e')*c[:,None]
    # screws
    for x,y in ([(40,700),(600,726)] if skin=='A' else []):
        c=circ(X,Y,x,y,5); recess(c,2,2,.6); paint(aa(c),'#c9ced3',.2,1); h-=2*np.exp(-(((X-x)*.8+(Y-y)*.6)/.9)**2)*(c<0)
    np.savez(f'{skin}_{"down" if down else "up"}.npz',h=h.astype('f'),O=O.astype('f'),col=col.astype('f'),rough=rough.astype('f'),metal=metal.astype('f'),S=S,W=W,H=H)
    json.dump({'W':W,'H':H,**B},open(f'{skin}.json','w'))
for k in sys.argv[1:]: build(k,0); build(k,1)
