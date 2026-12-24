import cairocffi as C, numpy as np, math, cv2
IND,RED,YEL,PAP=(.105,.165,.300),(.745,.285,.165),(.945,.690,.375),(.955,.900,.805)
def surf(W,H,S=1.,alpha=0): s=C.ImageSurface(C.FORMAT_ARGB32,int(W*S),int(H*S)); c=C.Context(s); c.scale(S,S); return s,c
def arr(s): return np.ndarray((s.get_height(),s.get_stride()//4,4),np.uint8,s.get_data())[:,:s.get_width()]
_J=np.random.default_rng(3).normal(0,1,4096)
def cut(c,P,w,col,taper=(.25,.75),jit=.9,sd=0,step=9):
    P=np.asarray(P,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; L=d[-1]
    if L<2: return
    n=min(60,max(6,int(L/step))); u=np.linspace(0,L,n); x,y=np.interp(u,d,P[:,0]),np.interp(u,d,P[:,1]); t=u/L; tx,ty=np.gradient(x),np.gradient(y); l=np.hypot(tx,ty)+1e-6; nx,ny=-ty/l,tx/l
    e=np.minimum(1,np.minimum(t/max(taper[0],1e-3),(1-t)/max(1-taper[1],1e-3)))**.75*w/2; k=(sd*61)%3900; m=(e>.6)*jit*.33; a=e+_J[k:k+n]*m; b=e+_J[k+90:k+90+n]*m
    X=np.r_[x+nx*a,(x-nx*b)[::-1]].tolist(); Y=np.r_[y+ny*a,(y-ny*b)[::-1]].tolist(); c.set_source_rgb(*col); c.move_to(X[0],Y[0])
    for p,q in zip(X[1:],Y[1:]): c.line_to(p,q)
    c.close_path(); c.fill()
def bez(P,m=14):
    P=np.array(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]; t=np.linspace(0,1,m,endpoint=False)[:,None]
    for i in range(1,len(Q)-2): a,b,c_,d=Q[i-1:i+3]; o.append(.5*((2*b)+(-a+c_)*t+(2*a-5*b+4*c_-d)*t**2+(-a+3*b-3*c_+d)*t**3))
    return np.vstack(o+[P[-1:]])
def poly(c,P): c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]; c.close_path()
UP=bez([(6,0),(-6,60),(-10,120),(8,196),(64,170),(132,158),(190,190),(226,250),(262,246),(306,186),(372,146),(452,130),(548,118),(604,66),(612,18),(598,0)])
def shoe(c):
    # 局部坐标 y 向上
    poly(c,np.array([(-8,-20),(-8,10),(616,12),(614,-14),(560,-22)])); c.set_source_rgb(*YEL); c.fill(); poly(c,UP); c.set_source_rgb(*RED); c.fill()
    poly(c,bez([(12,190),(64,166),(132,154),(188,186),(222,240),(196,214),(150,196),(80,204),(12,190)])); c.set_source_rgb(*IND); c.fill()
    c.save(); poly(c,UP); c.clip()
    for k in range(9): cut(c,bez([(2+k*13,14),(-2+k*13,70),(4+k*14,150-k*5)]),7.5-k*.55,IND,(.05,.35),sd=k)
    for k in range(13): x=250+k*27; cut(c,bez([(x,6),(x+18,34),(x+34,64-k*1.2)]),6.2-k*.2,IND,(.02,.2),sd=20+k)
    for k in range(7): cut(c,bez([(398+k*7,128-k*13),(470+k*6,118-k*13),(560-k*3,96-k*13)]),4.6-k*.4,PAP,sd=40+k)
    c.restore()
    cut(c,bez([(430,132),(420,80),(446,4)]),6,IND,(.03,.97)); cut(c,bez([(300,190),(268,130),(236,60),(230,4)]),6,IND,(.03,.97))
    cut(c,UP[:8],5,IND,(0,1)); cut(c,UP,5.5,IND,(0,1),step=5); cut(c,[(-8,8),(616,10)],5,IND,(0,1)); cut(c,[(-8,-4),(612,-2)],2.4,IND,(0,1))
    for k in range(4):
        a=np.array([252+k*30,232-k*27.]); b=a+[-34,-32]; cut(c,[a+[4,2],b],9,PAP,(.12,.9),sd=50+k)
        if k<3: cut(c,[a+[4,2],b+[26,-24]],7,PAP,(.12,.9),sd=60+k)
