import numpy as np,ctypes,cv2,threading,time,sys,math
L=ctypes.CDLL('/home/claude/lamp/s.so'); fp=np.ctypeslib.ndpointer(np.float32,flags='C'); I=ctypes.c_int
L.sets.argtypes=[fp]; L.setnote.argtypes=[fp,I,I]; NOTE=np.load('/home/claude/lamp/note.npy'); L.setnote(NOTE,NOTE.shape[1],NOTE.shape[0]); L.render.argtypes=[fp,I,I,I,I,I,I,fp]
ss=lambda a,b,t:(lambda x:x*x*(3-2*x))(min(1,max(0,(t-a)/(b-a))))
WARM=np.array([1.,.56,.19],np.float32); L.setx.argtypes=[I,I]
def setS(kit=0,door=0,x=0,y=-430,size=.26,w=0,ph=0,foot=-1e4,turn=0,y0=-470,warm=5.): L.sets(np.array([kit,door,x,y,size,w,foot,turn,y0,warm,ph,0,0,0,0,0],np.float32))
def pathx(y): u=min(1,max(0,(y+120)/(-460+120))); return -34*u*u*(3-2*u)+7*math.sin(y*.013)
def ren(eye,at,F,W,H,spp=2,N=8,box=None,base=None):
    cm=np.array([*eye,*at,F],np.float32); o=np.zeros((H,W,10),np.float32) if base is None else base.copy(); xa,ya,xb,yb=box or (0,0,W,H); L.setx(xa,xb); J=list(range(ya,yb,16))
    def w():
        while J:
            try:y=J.pop(0)
            except IndexError:return
            L.render(cm,W,H,y,min(yb,y+16),spp,N,o)
    T=[threading.Thread(target=w) for _ in(0,1)]; [x.start() for x in T]; [x.join() for x in T]; return o
def basis(e,a): e,a=np.array(e,float),np.array(a,float); z=a-e; z/=np.linalg.norm(z); x=np.cross(z,[0,0,1]); x/=np.linalg.norm(x); return e,x,np.cross(x,z),z
def proj(P,e,a,F,W,H): e,x,y,z=basis(e,a); q=np.asarray(P,float)-e; d=q@z; return W/2+F*(q@x)/d,H/2-F*(q@y)/d,d
def edge(E,idm,dep,s):
    # 只抹平照度里的颗粒，不跨物体
    num=np.zeros_like(E); den=np.zeros_like(E); r=int(s*2); k=np.log(dep+1)
    for dy in range(-r,r+1):
        for dx in range(-r,r+1):
            sh=lambda m:np.roll(m,(dy,dx),(0,1)); w=np.exp(-(dx*dx+dy*dy)/(2*s*s))*(sh(idm)==idm)*np.exp(-np.abs(sh(k)-k)*60)*np.exp(-np.abs(sh(E)-E)/(.35*E+1e-4)); num+=sh(E)*w; den+=w
    return num/np.maximum(den,1e-6)
_tr=None
def trees(W,H,hz,sc,seed=4):
    # 远处的林子，只剩一点轮廓
    from PIL import Image,ImageDraw
    r=np.random.default_rng(seed); im=Image.new('L',(W*2,H*2),0); d=ImageDraw.Draw(im); x=-40.
    while x<W+40:
        h=r.uniform(46,118)*sc*(1+.5*math.sin(x/W*5+1)); w=h*r.uniform(.15,.21); b=hz+4*sc; n=9
        for i in range(n): u=i/n; yy=b-h*(1-u); ww=w*(u+.10)*r.uniform(.85,1.15); d.polygon([(2*x,2*(yy-h*.05)),(2*(x-ww),2*(yy+h*.13)),(2*(x+ww),2*(yy+h*.13))],fill=int(r.uniform(150,255)))
        x+=r.uniform(8,34)*sc
    return np.asarray(im.resize((W,H),Image.LANCZOS),np.float32)/255
def shadec(o,warm,W,H,sc=1.,kit=0,vol=1.,hz=None):
    idm=o[...,9]; E=edge(o[...,6],idm,o[...,8],1.1*sc if sc<1.5 else 1.6); c=o[...,:3]+o[...,3:6]*WARM*(E*warm*(7. if not kit else 3.2))[...,None]
    if hz is not None:
        t=trees(W,H,hz,sc); far=(o[...,8]>1500)[...,None]; m=t[...,None]*far; c=c*(1-m*.62)+np.array([.010,.018,.036],np.float32)*m*.62
        st=np.random.default_rng(8); 
    v=cv2.GaussianBlur(o[...,7],(0,0),5*sc); c=c+(v*warm*.00062*vol)[...,None]*WARM
    return c
def tone(c,exp=1.,sc=1.,bl=.22,W=None):
    H,W=c.shape[:2]; q=cv2.resize(np.minimum(c,6),(W//4,H//4),interpolation=cv2.INTER_AREA); lu=q.mean(2,keepdims=True); hi=q*np.clip((lu-.55)/lu.clip(.01),0,1); g=cv2.GaussianBlur(hi,(0,0),5*sc)*.6+cv2.GaussianBlur(hi,(0,0),22*sc)*.5; c=c+cv2.resize(g,(W,H),interpolation=cv2.INTER_CUBIC)*bl
    c=c*exp; c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14); c=np.clip(c,0,1)**(1/2.2); y,x=np.mgrid[0:H,0:W].astype(np.float32); r=np.hypot((x-W/2)/W,(y-H/2)/H*1.05); return c*(1-.34*np.clip(r-.36,0,1)[...,None])
EYE,AT,FF=(44,-690,96),(4,0,116),1330.
def snowshot(door,y,ph,w,foot,W=720,H=1280,spp=2,N=8,eye=EYE,at=AT,F=FF,warm=5.,size=.26):
    setS(0,door,pathx(y),y,size,w,ph,foot,warm=warm); o=ren(eye,at,F,W,H,spp,N); sc=W/720
    hz=proj((0,1e6,eye[2]),eye,at,F,W,H)[1]; return shadec(o,warm,W,H,sc,hz=hz)
