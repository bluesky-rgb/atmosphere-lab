import numpy as np, cv2, math, os, sys, time
from PIL import Image, ImageDraw, ImageFont
import film as F
from film import sm,cl,W,H,FPS,DUR,OPEN
SE='/usr/share/fonts/opentype/noto/NotoSerifCJK-%s.ttc'
def font(w,sz):
    for k in(w,'Regular','Bold'):
        if os.path.exists(SE%k): return ImageFont.truetype(SE%k,sz,index=2)
def text(s,sz,w='Medium',tr=0):
    f=font(w,sz); ws=[f.getlength(c)+tr for c in s]; im=Image.new('L',(int(sum(ws)-tr)+20,int(sz*1.5)),0); d=ImageDraw.Draw(im); x=10
    for c,k in zip(s,ws): d.text((x,sz*.1),c,font=f,fill=255); x+=k
    return np.asarray(im,np.float32)/255
T1,T2,T3,T5=text('很晚了。',74,tr=14),text('再等一下。',74,tr=14),text('回家了，有口热的。',70,tr=10),text('砂锅',48,tr=30)
g=text('焖',250,'SemiBold'); n,lab,st,ce=cv2.connectedComponentsWithStats((g>.12).astype(np.uint8),connectivity=8); print('部件',st[1:].tolist())
LIGHT,INK=np.array([1.,.95,.88],np.float32),np.array([.26,.085,.06],np.float32)
# 火 / 门 / 心：按位置把笔画分开
B={'火':np.zeros_like(g),'门':np.zeros_like(g),'心':np.zeros_like(g)}
def split():
    f=font('SemiBold',250); w0=min(s[0] for s in st[1:]); w1=max(s[0]+s[2] for s in st[1:]); h0=min(s[1] for s in st[1:]); h1=max(s[1]+s[3] for s in st[1:]); X=(np.arange(g.shape[1])-w0)/(w1-w0); return X
def put(im,m,cx,cy,a,col,sh=0):
    if a<=.004: return
    h,w=m.shape; x,y=int(round(cx-w/2)),int(round(cy-h/2)); 
    if sh:
        p=60; M=cv2.GaussianBlur(np.pad(m,p),(0,0),22); r=im[y-p:y+h+p,x-p:x+w+p]; r*=(1-sh*a*np.minimum(M*1.6,1))[...,None]
    im[y:y+h,x:x+w]=im[y:y+h,x:x+w]*(1-m[...,None]*a)+col*m[...,None]*a
# —— 热气：二维流体，自己卷 ——
from scipy.fft import rfft2,irfft2
SW,SH=216,384
class Steam:
    def __init__(s,seed=1):
        s.u=np.zeros((SH,SW),np.float32); s.v=s.u.copy(); s.d=s.u.copy(); s.t=0; s.r=np.random.default_rng(seed); ky=np.fft.fftfreq(SH)*2*np.pi; kx=np.fft.rfftfreq(SW)*2*np.pi; s.kx,s.ky=kx[None],ky[:,None]; s.k2=s.kx**2+s.ky**2; s.k2[0,0]=1; s.X,s.Y=np.meshgrid(np.arange(SW,dtype=np.float32),np.arange(SH,dtype=np.float32)); s.nz=[s.r.normal(0,1,(SH//12+3,SW//12+3)).astype(np.float32) for _ in range(64)]
    def adv(s,q,dt): return cv2.remap(q,s.X-s.u*dt,s.Y-s.v*dt,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
    def step(s,t):
        dt=1.; q=t-OPEN; e=float(sm(OPEN,OPEN+3.0,t)); cy,cx=(SH*.52,SW*.5) if q<0 else (SH*(.55-.17*e),SW*.5); rx,ry=SW*(.55-.30*e),SH*(.30-.235*e)
        m=np.exp(-(((s.X-cx)/rx)**2+((s.Y-cy)/ry)**2)**1.5).astype(np.float32)
        i=int(t*5); a=t*5-i; nn=cv2.resize(s.nz[i%64]*(1-a)+s.nz[(i+1)%64]*a,(SW,SH),interpolation=cv2.INTER_CUBIC)
        amt=.006*float(sm(9,12,t)) if q<0 else .42*math.exp(-(q/.55)**2)+.050*float(sm(.3,1.6,q)*(1-.45*sm(5,9,q)))
        s.d+=m*amt*np.clip(.5+.9*nn,0,2); s.v-=s.d*.16*dt+m*(1.5*math.exp(-(q/.5)**2) if q>0 else 0); s.u+=nn*m*(.10 if q<0 else .22+.5*math.exp(-q*1.2)); s.u+=.012*math.sin(t*.7)*s.d
        w=(np.roll(s.v,-1,1)-np.roll(s.v,1,1)-np.roll(s.u,-1,0)+np.roll(s.u,1,0))*.5; aw=np.abs(w); gx=(np.roll(aw,-1,1)-np.roll(aw,1,1)); gy=(np.roll(aw,-1,0)-np.roll(aw,1,0)); l=np.hypot(gx,gy)+1e-4; s.u+=.30*gy/l*w; s.v-=.30*gx/l*w
        fu,fv=rfft2(s.u),rfft2(s.v); dv=(s.kx*fu+s.ky*fv)/s.k2; s.u=irfft2(fu-s.kx*dv,(SH,SW)).astype(np.float32); s.v=irfft2(fv-s.ky*dv,(SH,SW)).astype(np.float32)
        u,v=s.adv(s.u,dt),s.adv(s.v,dt); s.d=s.adv(s.d,dt)*(.985 if q<1.2 else .978); s.u,s.v=u*.992,v*.992
    def at(s,t):
        while s.t<t-1e-6: s.t+=1/FPS; s.step(s.t) if s.t>8.8 else None
        return s.d
def boost(im,a):   # “再等一下。”压在米上，底下再加深一层
    if a<=.004: return
    m=T2; h,w=m.shape; p=110; M=np.minimum(cv2.GaussianBlur(np.pad(m,p),(0,0),38)*2.6,1); f=np.pad(m,p); x,y=int(round(540-w/2))-p,int(round(1480-h/2))-p; q=im[y:y+h+2*p,x:x+w+2*p]; q*=(1-.50*a*M*(1-f))[...,None]; q[:]=q*(1-f[...,None]*a*.8)+LIGHT*f[...,None]*a*.8
X=split()
def parts():
    hh=g.shape[0]; 
    for k in range(1,n):
        x,y,w,h,a=st[k]; m=np.where(lab==k,g,0); c=(x+w/2)/g.shape[1]; B['part%d'%k]=m
    return B
def frame(t,S,ns=None):
    ns=ns or (8 if t<5.7 else 3); im,z,D=F.raw(t,ns)
    # 景深
    e=float(sm(OPEN,OPEN+3,t)); foc=np.interp(t,[0,2.4,5.2],[D,D,D]); coc=np.abs(z/D-1)*(34-24*e); s4=cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA); b1=cv2.GaussianBlur(im,(0,0),2.4); b2=cv2.resize(cv2.GaussianBlur(s4,(0,0),2.1),(W,H),interpolation=cv2.INTER_LINEAR); b3=cv2.resize(cv2.GaussianBlur(s4,(0,0),4.4),(W,H),interpolation=cv2.INTER_LINEAR)
    for b,lo,hi in((b1,.8,3.),(b2,3.,8.),(b3,8.,18.)): k=sm(lo,hi,coc)[...,None].astype(np.float32); im=im*(1-k)+b*k
    s8=cv2.resize(np.minimum(im,3),(W//8,H//8),interpolation=cv2.INTER_AREA); im+=cv2.resize(cv2.GaussianBlur(s8,(0,0),10),(W,H),interpolation=cv2.INTER_LINEAR)*.10
    if t>8.8:
        d=cv2.GaussianBlur(cv2.resize(S.at(t),(W//2,H//2),interpolation=cv2.INTER_CUBIC),(0,0),2.0); d=np.clip(cv2.resize(d,(W,H),interpolation=cv2.INTER_LINEAR),0,None); k=float(sm(OPEN-.1,OPEN+.8,t)); a=(1-np.exp(-d*1.15))[...,None]*(.93*k+.5*(1-k)); col=(np.array([1.45,1.25,1.05])*k+np.array([.42,.28,.17])*(1-k)).astype(np.float32); im=im*(1-a)+col*a
    im=F.grade(im)
    yy=np.linspace(-1,1,H,dtype=np.float32)[:,None]; xx=np.linspace(-1,1,W,dtype=np.float32)[None]; im*=(1-(.34-.24*e)*cl((yy*yy*.8+xx*xx*.5)-.2))[...,None]
    put(im,T1,540,1480,float(sm(1.0,1.6,t)*(1-sm(2.7,3.1,t))),LIGHT,.5); put(im,T2,540,1480,float(sm(9.4,10.1,t)*(1-sm(11.7,12.3,t))),LIGHT,.62); boost(im,float(sm(9.4,10.1,t)*(1-sm(11.7,12.3,t)))); put(im,T3,540,1440,float(sm(16.0,16.8,t)*(1-sm(18.6,19.0,t))),INK)
    if t>19:
        for m,t0 in PARTS: q=float(sm(t0,t0+.34,t)); put(im,m,540,1400+14*(1-q),q,INK)
        put(im,T5,555,1592,float(sm(21.0,21.6,t)),INK)
    gr=np.random.default_rng(int(t*FPS)).random((H//2,W//2)).astype(np.float32); im+=(cv2.resize(gr,(W,H),interpolation=cv2.INTER_LINEAR)-.5)[...,None]*.018
    return (cl(im)*255+.5).astype(np.uint8)
PARTS=[]
def setup():
    # 用坐标分：左边是火；中间下方的三点一钩是心；其余是门
    hh,ww=g.shape; xs=[s[0] for s in st[1:]]; x0=min(xs); x1=max(s[0]+s[2] for s in st[1:]); w=x1-x0; yy,xx=np.mgrid[0:hh,0:ww]; y0=min(s[1] for s in st[1:]); y1=max(s[1]+s[3] for s in st[1:]); u=(xx-x0)/w; v=(yy-y0)/(y1-y0)
    huo=xx<104; men=~huo&((xx<125.3)|((yy<149)&(xx<156))|((xx>=156)&(yy<131.5))|(xx>=220.5)|((xx>=180)&(yy>=304))); xin=~huo&~men
    PARTS[:]=[(g*huo,19.2),(g*men,19.6),(g*xin,20.4)]
CUT,XIN=.435,(.535,.875,.34,.90)
setup()
if __name__=='__main__':
    if sys.argv[1]=='g':
        o=np.ones((g.shape[0],g.shape[1],3),np.float32)
        for (m,_),c in zip(PARTS,((1,0,0),(0,0,1),(0,.6,0))): o=o*(1-m[...,None])+np.array(c)*m[...,None]
        Image.fromarray((np.repeat(np.repeat(o,2,0),2,1)*255).astype(np.uint8)).save('g.png'); sys.exit()
    S=Steam(); O=[]
    for t in sorted(float(a) for a in sys.argv[1:]): a=time.time(); O.append(frame(t,S,2)); print(t,round(time.time()-a,1),flush=True)
    np.save('last.npy',np.stack(O)); Image.fromarray(np.concatenate([cv2.resize(o,(432,768),interpolation=cv2.INTER_AREA) for o in O],1)).save('s.png')
