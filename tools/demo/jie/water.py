import numpy as np, cv2, math
from scipy.fft import rfft2,irfft2
rg=np.random.default_rng(3); NW=14; A0=(np.arange(NW)*2.399963)%6.283; LAM=np.linspace(13,46,NW)[rg.permutation(NW)]; PH=rg.uniform(0,6.283,NW)
def ripple(X,Y,t,amp=1.,ring=None):
    gx=np.zeros_like(X); gy=gx.copy(); xx=gx.copy(); xy=gx.copy(); yy=gx.copy()
    for a,l,p in zip(A0,LAM,PH):
        k=2*math.pi/l; c,s=math.cos(a),math.sin(a); w=math.sqrt(9.8*k*1000)*.10; q=k*(c*X+s*Y)+p-w*t; h=.0098*l*amp; S,C=np.sin(q),np.cos(q); g=h*k*C; e=-h*k*k*S; gx+=c*g; gy+=s*g; xx+=c*c*e; xy+=c*s*e; yy+=s*s*e
    if ring:
        x0,y0,t0,am=ring; T=t-t0
        if T>0:
            R=np.hypot(X-x0,Y-y0)+1e-3; k=2*math.pi/11.; env=am*np.exp(-((R-60*T)/16.)**2)*math.exp(-T*1.1); q=k*(R-60*T); g=env*np.cos(q); e=-env*k*np.sin(q); ux,uy=(X-x0)/R,(Y-y0)/R; gx+=g*ux; gy+=g*uy; xx+=e*ux*ux; xy+=e*ux*uy; yy+=e*uy*uy
    return gx,gy,xx,xy,yy
def caustic(r,d):
    gx,gy,xx,xy,yy=r; J=np.abs((1+d*xx)*(1+d*yy)-(d*xy)**2); return np.clip(1/(J+.16),0,4.5)
def coords(W,H,ppm,cx=0,cy=0,q=2):
    x=(np.arange(W//q,dtype=np.float32)*q+q/2-W/2)/ppm+cx; y=-(np.arange(H//q,dtype=np.float32)*q+q/2-H/2)/ppm+cy; return np.meshgrid(x,y)
def apply(im,t,ppm,amp=1.,ring=None,dep=26.,ca=.34,sheen=(1.,.97,.92),sh=.07,dye=None,col=None,refr=1.0):
    H,W=im.shape[:2]; X,Y=coords(W,H,ppm); r=ripple(X,Y,t,amp,ring); up=lambda a:cv2.resize(a.astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
    c=caustic(r,dep); c=c/c.mean(); c=cv2.GaussianBlur(c.astype(np.float32),(0,0),1.1); im=im*(1+ca*(up(c)-1))[...,None]
    if dye is not None: a=np.clip(up(dye),0,1)[...,None]; im=im*(1-a)+im*col*a*.55+col*a*.36
    gx,gy=up(r[0]),up(r[1]); xx,yy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); im=cv2.remap(im.astype(np.float32),xx+gx*13*refr*ppm/10,yy-gy*13*refr*ppm/10,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    s=np.clip((gx*.55+gy*.83-.10)/.16,0,1); s=s*s*(3-2*s)*np.clip(1-(gx*.83-gy*.55)**2/.03,0,1); return im+s[...,None]*sh*np.array(sheen,np.float32)
class Dye:
    # 颜色在水里慢慢散开
    def __init__(s,w,h,seed=2):
        s.w,s.h=w,h; s.u=np.zeros((h,w),np.float32); s.v=s.u.copy(); s.d=s.u.copy(); s.r=np.random.default_rng(seed); s.nz=[cv2.GaussianBlur(s.r.normal(0,1,(h//10+3,w//10+3)).astype(np.float32),(0,0),.8) for _ in range(48)]; kx=np.fft.rfftfreq(w)*2*np.pi; ky=np.fft.fftfreq(h)*2*np.pi; s.kx,s.ky=kx[None],ky[:,None]; s.k2=s.kx**2+s.ky**2; s.k2[0,0]=1; s.X,s.Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); s.n=0
    def step(s,mask,rate,stir=.05,out=.012,keep=.997):
        s.n+=1; a=s.n/9.; i=int(a); f=a-i; n=lambda o:cv2.resize(s.nz[(i+o)%48]*(1-f)+s.nz[(i+o+1)%48]*f,(s.w,s.h),interpolation=cv2.INTER_CUBIC); g=cv2.GaussianBlur(s.d,(0,0),3); gy,gx=np.gradient(g)
        s.u+=n(0)*stir*(.25+g)-gx*out*20; s.v+=n(20)*stir*(.25+g)-gy*out*20; fu,fv=rfft2(s.u),rfft2(s.v); dv=(s.kx*fu+s.ky*fv)/s.k2*.75; s.u=irfft2(fu-s.kx*dv,(s.h,s.w)).astype(np.float32)*.972; s.v=irfft2(fv-s.ky*dv,(s.h,s.w)).astype(np.float32)*.972
        A=lambda q:cv2.remap(q,s.X-s.u,s.Y-s.v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); s.d=(cv2.GaussianBlur(A(s.d),(0,0),.55)+mask*rate)*keep; s.u,s.v=A(s.u),A(s.v)
