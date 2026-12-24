import numpy as np, ctypes, math, cv2, threading, sys, time
L=ctypes.CDLL('/home/claude/warm/w.so'); fp=np.ctypeslib.ndpointer(np.float32,flags='C'); I=ctypes.c_int; fl=ctypes.c_float
L.setp.argtypes=[fp]; L.setmask.argtypes=[ctypes.c_void_p]; L.setlap.argtypes=[fp]; L.setw.argtypes=[fp,fp,I]; L.render.argtypes=[I,I,I,I,I,fl,fl,fl,fl,fp]
W,H=720,1280; CX,CY,F,D=360.,760/1.5,1757.,130.; GN=256
ss=lambda a,b,t:(lambda x:x*x*(3-2*x))(min(1,max(0,(t-a)/(b-a)))); mix=lambda a,b,u:a+(b-a)*u
yy,xx=np.mgrid[0:GN,0:GN].astype(np.float32); X=(xx+.5)/GN*44-22; Y=(yy+.5)/GN*44-22; IN=(np.hypot(X,Y)<19.3).astype(np.float32)
SALT=[(-1.75,11.3,1.35,1.66),(1.95,11.0,1.35,1.44)]
def noise(sd,k):
    r=np.pad(np.random.default_rng(sd).random((k,k)).astype(np.float32),2,mode='wrap'); m=np.arange(GN,dtype=np.float32)*k/GN+2; mx,my=np.meshgrid(m,m); return cv2.remap(r,mx,my,cv2.INTER_CUBIC)
class Pool:
    # 时间从 T0 开始；脚入水 t1,t2
    def __init__(s,t0): s.t=t0; s.h=np.zeros((GN,GN),np.float32); s.v=np.zeros_like(s.h); s.d=np.zeros_like(s.h)+.10; s.a=[noise(i,8) for i in range(4)]; s.rg=np.random.default_rng(3)
    def leg(s,i,t):
        a=(18.75,19.45)[i]; u=min(1,max(0,(t-a)/1.75)); e=u*u*(3-2*u); y=mix(-78,-3.3 if i==0 else -2.7,1-(1-u)**2.3); z=mix(27,.75,ss(.46,1.,u))+3*math.sin(math.pi*min(1,u*1.3))*(1-u)
        return u,[(-1 if i==0 else 1)*7.4,y,z,mix(-.32,.0,ss(.55,1,u)),(.55*math.exp(-((t-22.4-i*.25)/.55)**2)+.3*math.exp(-((t-25.6)/.5)**2)),.16,0,0]
    def step(s,t):
        n=7; dt=(t-s.t)/n; dx=44/GN; c2=30.**2
        for k in range(n):
            tt=s.t+dt
            for i in(0,1):
                u,p=s.leg(i,tt); _,q=s.leg(i,s.t); sp=(q[2]-p[2])/max(dt,1e-6)
                if u>.5 and p[2]<11.5 and sp>.2:
                    for oy,r in((8,3.2),(2,3.6),(-6,3.4)): s.v+=dt*sp*9.*(np.exp(-(((X-p[0])**2+(Y-p[1]-oy)**2)/r**2))-.35*np.exp(-(((X-p[0])**2+(Y-p[1]-oy)**2)/(r*1.9)**2)))*min(1,(11.5-p[2])/3)*(p[2]>1.0)
                w=p[4]
                if w>.02: s.v+=dt*w*60*math.sin(tt*3.2*2)*np.exp(-(((X-p[0])**2+(Y-p[1]-11)**2)/5.))
            if s.rg.random()<.03: x,y=s.rg.uniform(-12,12,2); s.v-=2.2*np.exp(-(((X-x)**2+(Y-y)**2)/1.2))
            hp=cv2.copyMakeBorder(s.h,1,1,1,1,cv2.BORDER_REPLICATE); lap=(hp[1:-1,2:]+hp[1:-1,:-2]+hp[2:,1:-1]+hp[:-2,1:-1]-4*s.h)/dx**2; s.v+=dt*(c2*lap*.55-s.h*3.); s.v*=math.exp(-1.15*dt); s.v+=.012*cv2.Laplacian(s.v,cv2.CV_32F); s.h+=dt*s.v; s.h*=IN*.02+.98; s.h-=s.h.mean(); s.h=np.clip(s.h,-.8,.8); s.t=tt
        # 盐化出来的浑
        T=t*.35; a=[np.roll(q,(int(T*(9+3*i)),int(-T*(7+4*i))),(0,1)) for i,q in enumerate(s.a)]; psi=(a[0]+a[1]*.7+a[2]*.5)*16; gy,gx=np.gradient(psi); vx,vy=gy*(1.1),-gx*1.1
        for i in(0,1):
            u,p=s.leg(i,t); 
            if .5<u<1: g=np.exp(-(((X-p[0])**2+(Y-p[1]-3)**2)/60.)); vx+=(X-p[0])*g*.55; vy+=(Y-p[1])*g*.40
        s.d=cv2.remap(s.d,xx-vx.astype(np.float32),yy-vy.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); er=s.er(t)
        for (x,y,_,_),e in zip(SALT,er):
            if e<.98: s.d+=.105*(.35+1.3*e)*np.exp(-(((X-x)**2+(Y-y)**2)/4.5))*(noise(int(t*9),40)*1.4)
        s.d=np.minimum(cv2.GaussianBlur(s.d,(0,0),.45),1.3)
    def er(s,t): return [ss(18.2,26.4,t)*1.0,ss(18.5,26.9,t)*1.0]
    def draw(s,t,spp=2,mask=None,base=None):
        p=np.zeros(40,np.float32)
        for i in(0,1): p[i*8:i*8+8]=s.leg(i,t)[1]
        for i,(q,e) in enumerate(zip(SALT,s.er(t))): p[16+i*5:21+i*5]=[*q,e]
        p[36]=t; L.setp(p); h=np.ascontiguousarray(s.h,np.float32); d=np.ascontiguousarray(s.d,np.float32); L.setw(h,d,GN); hb=cv2.GaussianBlur(s.h,(0,0),1.6); s.lap=np.ascontiguousarray(cv2.GaussianBlur(cv2.Laplacian(hb,cv2.CV_32F),(0,0),1.0)/(44/GN)**2,np.float32); L.setlap(s.lap); m=None if mask is None else np.ascontiguousarray(mask,np.uint8); L.setmask(None if m is None else m.ctypes.data); o=np.zeros((H,W,3),np.float32) if base is None else base.copy(); jobs=list(range(0,H,16))
        def w():
            while jobs:
                try: y=jobs.pop(0)
                except IndexError: return
                L.render(W,H,y,min(H,y+16),spp,CX,CY,F,D,o)
        th=[threading.Thread(target=w) for _ in(0,1)]; [x.start() for x in th]; [x.join() for x in th]; return o
# 热气
_nz=[np.pad(np.random.default_rng(40+i).random((64,64)).astype(np.float32),4,mode='wrap') for i in range(4)]
def steam(t):
    w,h=W//4,H//4; y,x=np.mgrid[0:h,0:w].astype(np.float32); x=(x*4-CX)/300; y=(y*4-CY)/300
    def n(i,s,ox,oy): return cv2.remap(_nz[i],((x*s+ox)%64+4).astype(np.float32),((y*s+oy)%64+4).astype(np.float32),cv2.INTER_CUBIC)
    wx=n(0,2.2,t*.16,t*.34)-.5; wy=n(1,2.2,9-t*.12,t*.30)-.5; xs,ys=x.copy(),y.copy()
    x+=wx*.9; y+=wy*.9; f=.55*n(2,2.6,t*.10,t*.62)+.30*n(3,5.6,-t*.14,t*1.05)+.15*n(0,11,t*.2,t*1.6); f=np.clip((f-.44)*3.1,0,1)**1.3; r=np.hypot(xs,ys+.28); m=np.clip(1.32-r,0,1)**.8; return cv2.resize(cv2.GaussianBlur(f*m,(0,0),1.6),(W,H),interpolation=cv2.INTER_CUBIC)
def grade(o,t):
    q=cv2.resize(o,(W//4,H//4),interpolation=cv2.INTER_AREA); lu=q.mean(2,keepdims=True); gl=cv2.GaussianBlur(q*np.clip((lu-1.0)/lu.clip(.01),0,1),(0,0),6); o=o+cv2.resize(gl,(W,H))*.35
    s=(steam(t)*.40)[...,None]; o=o*(1-s*.55)+s*np.array([.95,.76,.56],np.float32)
    o=o*.86; o=(o*(2.51*o+.03))/(o*(2.43*o+.59)+.14); o=np.clip(o,0,1)**(1/2.2); r=np.hypot((np.arange(W)-CX)/W,((np.arange(H)-CY)/H)[:,None]*1.2); return o*(1-.28*np.clip(r-.42,0,1)[...,None])
if __name__=='__main__':
    ts=[float(x) for x in sys.argv[1].split(',')]; P=Pool(15.5); out=[]; t=15.5
    while ts:
        t+=1/30; P.step(t)
        if t>=ts[0]-1e-3: t0=time.time(); o=P.draw(t,1); out.append(grade(o,t)); print(round(t,2),round(time.time()-t0,2),float(np.abs(P.h).max()),float(P.d.mean())); ts.pop(0)
    im=(np.hstack([cv2.resize(i,(540,960),interpolation=cv2.INTER_AREA) for i in out])*255).clip(0,255).astype(np.uint8); cv2.imwrite('r.png',im[...,::-1])
