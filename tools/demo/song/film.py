import numpy as np, ctypes, cv2, sys, math
from PIL import Image, ImageDraw, ImageFont
W,H,FPS,DUR=1080,1920,30,20.5; N=901; BASE=985.
L=ctypes.CDLL('./r.so'); fp=np.ctypeslib.ndpointer(np.float32,flags='C')
L.thread.argtypes=[fp]*5+[ctypes.c_int]*3+[ctypes.c_void_p,ctypes.c_float,fp,ctypes.c_float]; L.hair.argtypes=[fp,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_float,fp]
rng=np.random.default_rng(7)
cl=lambda x,a=0,b=1:np.clip(x,a,b)
def sm(a,b,x): x=cl((x-a)/(b-a)); return x*x*(3-2*x)
# —— 时间表 ——
PL=[(1.1,.30,'早会',34),(2.5,.66,'地铁',38),(3.7,.40,'改到第九版',44),(4.7,.72,'还没回的消息',48),(5.5,.34,'明天就要',54),(6.3,.55,'没事',62)]
SNAP=6.95; LAND=9.0; FALL=.62; FACE=13.6
# —— 侧脸（竖直坐标：x 朝前，y 朝上；下巴到发际线为 1）——
UP=[(-.02,-1.42),(-.06,-1.12),(-.185,-.82),(-.27,-.56),(-.255,-.34),(-.17,-.17),(-.03,-.095),(.080,-.058),(.146,.000),(.158,.060),(.126,.122),(.128,.158),(.166,.196),(.163,.226),(.142,.243),(.172,.266),(.196,.300),(.172,.346),(.160,.378),(.196,.392),(.262,.394),(.308,.416),(.306,.456),(.246,.525),(.180,.612),(.134,.675),(.146,.725),(.170,.785),(.172,.88),(.135,.985),(.045,1.10),(-.09,1.205),(-.27,1.285),(-.43,1.335),(-.52,1.42),(-.545,1.6),(-.55,1.9)]
def cat(P,m=24):
    P=np.array(P,float);P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for i in range(1,len(P)-2):
        p0,p1,p2,p3=P[i-1:i+3];t=[0];[t.append(t[-1]+np.linalg.norm(b-a)**.5) for a,b in((p0,p1),(p1,p2),(p2,p3))];t0,t1,t2,t3=t
        u=np.linspace(t1,t2,m,endpoint=False)[:,None];A1=(t1-u)/(t1-t0)*p0+(u-t0)/(t1-t0)*p1;A2=(t2-u)/(t2-t1)*p1+(u-t1)/(t2-t1)*p2;A3=(t3-u)/(t3-t2)*p2+(u-t2)/(t3-t2)*p3
        B1=(t2-u)/(t2-t0)*A1+(u-t0)/(t2-t0)*A2;B2=(t3-u)/(t3-t1)*A2+(u-t1)/(t3-t1)*A3;o.append((t2-u)/(t2-t1)*B1+(u-t1)/(t2-t1)*B2)
    return np.vstack(o+[P[-2]])
SC=420.; OX=480-.38*SC*1.0
def lie(p): p=np.asarray(p,float); return np.stack([OX+p[...,1]*SC, BASE-p[...,0]*SC-12],-1)
F=lie(cat(UP)); F=F[(F[:,0]>-120)&(F[:,0]<1210)]; d=np.r_[0,np.cumsum(np.hypot(*np.diff(F,axis=0).T))]; u=np.linspace(0,d[-1],N); TX,TY=np.interp(u,d,F[:,0]),np.interp(u,d,F[:,1])
X0=np.linspace(F[0,0],F[-1,0],N); XC=float(np.interp(.5,np.linspace(0,1,N),X0)); C=N//2
# 滴落点对着鼻梁附近
ic=int(np.argmin(np.abs(X0-560)))
# —— 线的动态 ——
def string(t):
    y=np.zeros(N);xx=(X0-X0[0])/(X0[-1]-X0[0])
    for k,(t0,xp,_,A) in enumerate(PL):
        q=t-t0
        if q<0: continue
        f=5.2+1.1*k; tau=.42+.05*k; px=(xp*W-X0[0])/(X0[-1]-X0[0])
        for n in range(1,9): y+=A*2.1*math.sin(n*math.pi*px)/(n*n)*np.sin(n*math.pi*xx)*math.cos(2*math.pi*f*n*q+0*n)*math.exp(-q/tau*(1+.28*n))/ (px*(1-px)*4)
    # 绷到极限时的细抖
    tr=3.2*sm(5.4,6.9,t)*(1-sm(LAND-.02,LAND+.05,t)); y+=tr*np.sin(math.pi*xx*3)*math.sin(2*math.pi*13*t)+tr*.6*np.sin(math.pi*xx*5+.4)*math.sin(2*math.pi*17.3*t+1)
    return y
def simulate():
    dt=1/240; T=np.arange(LAND,DUR+1,dt); x=X0.copy(); y=string(LAND); vx=np.zeros(N); vy=np.zeros(N); out=[]
    s=np.abs(np.arange(N)-ic)/N; vy+=np.exp(-((np.arange(N)-ic)/62.)**2)*430
    for j,t in enumerate(T):
        q=t-LAND
        if j%8==0: out.append((x.copy(),y.copy()))
        on=sm(0,2.0,q-.95-s*3.0)          # 从触点往两边松开
        k=on*22.; c=2.9+on*4.6
        ten=9000*(1-sm(.05,1.7,q-s*1.6))+900*(1-.85*sm(2.4,4.6,q))
        lap=np.zeros(N); lap[1:-1]=y[2:]-2*y[1:-1]+y[:-2]; lx=np.zeros(N); lx[1:-1]=(x-X0)[2:]-2*(x-X0)[1:-1]+(x-X0)[:-2]
        sag=np.exp(-((np.arange(N)-ic)/210.)**2)*900*math.exp(-q*.75)*sm(0,.5,q)
        ay=ten*lap+k*(TY-BASE-y)-c*vy+sag*(1-.6*on); ax=ten*lx*.4+k*(TX-x)-c*vx
        vy+=ay*dt; vx+=ax*dt; vy[[0,-1]]*=1; y+=vy*dt; x+=vx*dt
    return np.array(out,np.float32)
SIM=simulate()
def breath(t): 
    q=t-FACE+.4
    return 0 if q<0 else (.5-.5*math.cos(2*math.pi*q/4.4))*sm(0,1,q)
def pose(t):
    if t<LAND: return X0.copy(),BASE+string(t)
    i=(t-LAND)*30; a=int(i); f=i-a; a=min(a,len(SIM)-2); p=SIM[a]*(1-f)+SIM[a+1]*f; x,y=p[0].astype(float),BASE+p[1]
    b=breath(t); y=y-b*20*np.exp(-((x+40)/230)**2)-b*2.5*np.exp(-((x-480)/300)**2); return x,y
hg=lambda t:46*(1-.80*sm(.3,3.6,t-LAND))   # 线离底面的高度
def coat(t,idx):
    q=t-LAND
    if q<0: return np.zeros(N)
    e=1-math.exp(-max(0,q-.12)*.50); sg=23+440*e**1.25; amp=(37*23+2300*e)/sg; c=amp*np.exp(-.5*((idx-ic)/ (sg/1.35))**2)
    return c*(1-.93*sm(3.0,6.2,q))
# —— 细毛 ——
M=230; hs=rng.uniform(.02,.98,M); hside=rng.choice([-1,1],M); hl=rng.uniform(10,34,M); hb=rng.uniform(.5,1.35,M); hw=rng.uniform(.45,.85,M); hth=rng.uniform(0,1,M); hdir=rng.choice([-1,1],M)
def hairs(t,x,y,r):
    up=.06+.90*sm(1,6.9,t); lay=1-sm(.1,2.8,t-LAND-np.abs(hs*N-ic)/N*2.4); i=(hs*(N-1)).astype(int).clip(1,N-2)
    tx,ty=x[i+1]-x[i-1],y[i+1]-y[i-1]; l=np.hypot(tx,ty)+1e-6; tx/=l;ty/=l; nx,ny=-ty*hside,tx*hside; ln=hl*(.45+.75*up)*(hth<.35+.65*up)*(.15+.85*lay); an=hb*(.35+.65*up)*(.2+.8*lay)
    o=[];r=r[i]; px,py=x[i]+nx*r*.8,y[i]+ny*r*.8
    for s in range(4):
        a=an*(1-.16*s); qx=px+(tx*hdir*np.cos(a)+nx*np.sin(a))*ln/4; qy=py+(ty*hdir*np.cos(a)+ny*np.sin(a))*ln/4
        o.append(np.stack([px,py,qx,qy,hw*(1-.17*s),np.full(M,.62)*(ln>.5)],1)); px,py=qx,qy
    return np.concatenate(o)
# 断掉的那根，最后落成闭着的眼
EYE=lie(cat([(.074,.672),(.056,.634),(.010,.610),(-.045,.612),(-.085,.632)],10))[::-1]; 
def fibre(t):
    if t<SNAP: return None
    q=t-SNAP; n=len(EYE); s=np.linspace(0,1,n); ax=.545*W
    # 弹起后挂在线上
    px_,py_=pose(min(t,LAND+1.5)); ry_=float(np.interp(ax,px_,py_)); ex=np.array([ax+70*s**1.0, ry_-6-(118*s**.8+10*np.sin(s*5))]).T
    k=math.exp(-q*5); wob=np.sin(q*26)*24*k; ex[:,0]+=wob*s**2+6*np.sin(q*3.1)*s**2*(1 if t<LAND+1 else 1); ex[:,1]+=(1-sm(0,.07,q))*70*s
    f=t-LAND-1.5
    if f<=0: return ex
    e=sm(0,FACE-LAND-1.5,f); m=ex+(EYE-ex)*(e**.9); m[:,0]+=math.sin(f*2.7)*62*(1-e)*sm(0,.5,f); m[:,1]+=-60*math.sin(math.pi*e)+math.sin(f*2.1+s.mean())*8*(1-e); 
    a=math.sin(f*2.7+.8)*.55*(1-e)*sm(0,.4,f); c=m.mean(0); R=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]]); return (m-c)@R.T+c
# —— 底面 ——
def noise(sz,k): return cv2.resize(rng.random((max(2,H//k),max(2,W//k))).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
tex=(noise(0,2)-.5)*.018+(noise(0,7)-.5)*.014+(noise(0,60)-.5)*.010+(noise(0,340)-.5)*.026
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); pool=np.exp(-(((xx-330)/820)**2+((yy-640)/980)**2)); 
cold0,cold1=np.array([.80,.815,.845]),np.array([.545,.565,.615]); warm0,warm1=np.array([.985,.855,.775]),np.array([.885,.640,.545])
def mk(a,b): g=pool[...,None]; return ((b*(1-g)+a*g)+tex[...,None]).astype(np.float32)
BC,BW=mk(cold0,cold1),mk(warm0,warm1)
fr=np.hypot(xx-560,(yy-BASE)*.8)
def ground(t):
    q=t-LAND
    if q<=0: return BC
    if q>5.5: return BW
    m=sm(0,1,(q*330-fr)/900+.0)[...,None].astype(np.float32); return BC*(1-m)+BW*m
SE='/usr/share/fonts/opentype/noto/NotoSerifCJK-%s.ttc'
import os
def font(w,sz):
    for k in(w,'Regular','Bold'):
        if os.path.exists(SE%k): return ImageFont.truetype(SE%k,sz,index=2)
def text(s,sz,w='Regular',tr=0):
    f=font(w,sz); ws=[f.getlength(c)+tr for c in s]; im=Image.new('L',(int(sum(ws)-tr)+20,int(sz*1.5)),0); d=ImageDraw.Draw(im); x=10
    for c,k in zip(s,ws): d.text((x,sz*.1),c,font=f,fill=255); x+=k
    return np.asarray(im,np.float32)/255
WD=[text(p[2],92,'Medium',10) for p in PL]; T1=text('松下来的，才是你。',72,'Medium',12); T2=text('松',190,'SemiBold'); T3=text('夜间面霜',46,'Medium',18)
INK=np.array([.235,.075,.085],np.float32)
def put(im,m,cx,cy,a,col=INK):
    if a<=.004: return
    h,w=m.shape; x,y=cx-w/2,cy-h/2; ix,iy=int(math.floor(x)),int(math.floor(y)); m=cv2.warpAffine(m,np.float32([[1,0,x-ix],[0,1,y-iy]]),(w+1,h+1)); h,w=m.shape
    x0,y0,x1,y1=max(ix,0),max(iy,0),min(ix+w,W),min(iy+h,H); k=(m[y0-iy:y1-iy,x0-ix:x1-ix]*a)[...,None]; im[y0:y1,x0:x1]=im[y0:y1,x0:x1]*(1-k)+col*k
idx=np.arange(N,dtype=float); f32=lambda a:np.ascontiguousarray(a,np.float32)
def frame(t):
    acc=np.zeros((H,W,4),np.float32); ns=(16 if t>5.2 and t<7.6 or min(abs(t-p[0]-.25) for p in PL)<.32 else 8) if t<LAND+.5 else 1; wet=float(sm(.2,2.5,t-LAND))
    r=np.full(N,7.2-1.5*sm(1,6.9,t)*(1-sm(.0,1.4,t-LAND))+1.0*sm(.5,3.5,t-LAND))+.45*np.sin(idx*.21)+.3*np.sin(idx*.077+1)
    for j in range(ns):
        ts=t+(j/ns)*(1/FPS)*.62; x,y=pose(ts); s=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(y)))]
        hh=hairs(ts,x,y,r); fb=fibre(ts)
        a2=acc if ns==1 else np.zeros_like(acc); w=1.
        L.thread(f32(x),f32(y),f32(s),f32(r),f32(coat(ts,idx)),N,W,H,None,w,a2,wet)
        q=ts-(LAND-FALL)
        if 0<=q<FALL:   # 落下的面霜
            yd=-80+(BASE-26+80)*(q/FALL)**2; v=q/FALL; n=60; z=np.linspace(-1,1,n); ry=np.sqrt(np.clip(1-z*z,0,1))*39*(1-.10*v); yy2=yd+z*46*(1+.30*v); ry=ry*(1+.22*z)
            L.thread(f32(np.full(n,560.)),f32(yy2),f32(yy2),f32(np.full(n,.01)),f32(ry+.02),n,W,H,None,w,a2,1.)
        L.hair(f32(hh),len(hh),W,H,w,a2)
        if fb is not None:
            e=sm(LAND+1.5,FACE,ts); wd=1.5+1.9*e; n=len(fb)-1; tp=.35+.65*np.sin(np.linspace(.25,math.pi-.12,n))**.8; L.hair(f32(np.c_[fb[:-1],fb[1:],wd*tp,np.full(n,.95)]),n,W,H,w,a2)
        if ns>1: acc+=a2/ns
    im=ground(t).copy(); h=float(hg(t)); A=cl(acc[...,3])
    q4=cv2.resize(A,(W//4,H//4),interpolation=cv2.INTER_AREA); 
    for (hh,sg,al) in ((h,2.0+h*.16,.42),(h*.35,1.1+h*.05,.20)):
        S=cv2.GaussianBlur(q4,(0,0),sg); S=cv2.warpAffine(S,np.float32([[1,0,hh*.42/4],[0,1,(hh*.95+5)/4]]),(W//4,H//4),borderMode=cv2.BORDER_REPLICATE); S=cv2.resize(S,(W,H),interpolation=cv2.INTER_LINEAR); im*=(1-cl(S*al*(1+h*.012)))[...,None]*np.array([1,1,1],np.float32)
    im=im*(1-A[...,None])+acc[...,:3]
    for k,(t0,xp,_,_) in enumerate(PL):
        nx=PL[k+1][0] if k+1<len(PL) else LAND-.62; a=sm(t0-.02,t0+.07,t)*(1-sm(nx-(.22 if k<5 else .7),nx-.02,t))
        if a>0: 
            m=WD[k]; hw=m.shape[1]/2+70; cx=min(max(xp*W,hw),W-hw); jy=float(np.interp(xp*W,X0,string(t)))*.10; put(im,m,cx+(1.6*math.sin(t*83) if t>5.4 else 0),BASE-255+jy,a)
    put(im,T1,540,1370+10*(1-sm(14.4,15.6,t)),float(sm(14.4,15.6,t)*(1-sm(16.9,17.5,t))))
    e=float(sm(17.5,18.5,t)); put(im,T2,540,1395,e); put(im,T3,549,1560,float(sm(17.9,18.9,t)))
    g=np.random.default_rng(int(t*FPS)).random((H//2,W//2)).astype(np.float32); im+=(cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)-.5)[...,None]*.022
    fo=float(sm(0,.5,t)*(1-sm(DUR-.45,DUR-.03,t))); im=im*fo+(1-fo)*(BC if t<5 else BW)*(1 if t<5 else 1)
    return (cl(im)*255+.5).astype(np.uint8)
if __name__=='__main__':
    ts=[float(a) for a in sys.argv[1:]]; O=[]
    import time
    for t in ts: a=time.time(); O.append(frame(t)); print(t,round(time.time()-a,2))
    crop=[o if len(ts)>3 else o for o in O]; S=np.concatenate([cv2.resize(o,(432,768),interpolation=cv2.INTER_AREA) for o in O],1); Image.fromarray(S).save('s.png')
    np.save('last.npy',np.stack(O))
