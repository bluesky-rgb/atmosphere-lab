# 《留灯》：雪地里的冰箱是一栋亮着灯的小房子
from lampr import *
from PIL import Image,ImageDraw,ImageFont
import subprocess,os
W,H,FPS=720,1280,30; Z=1.35; RW,RH=972,1728
STEP=12.5; Y0,YA,YB=-470.,-252.,-138.; TW=5.3; TD0,TD1=6.0,8.3; T3,T3b,T4,T5,TE=9.7,11.0,13.4,16.9,21.2
def py_(t): u=min(1,max(0,t/TW)); return YA+(YB-YA)*(u if u<.86 else .86+.14*(1-(1-(u-.86)/.14)**2)) 
def doorang(t): return 1.75*(ss(TD0,TD1,t)**.9)
def walk(t): return 1-ss(TW*.90,TW+.15,t)
FC=(4,0,116)
class Snow:
    def __init__(s): r=np.random.default_rng(12); s.p=np.c_[r.uniform(-420,420,2600),r.uniform(-670,260,2600),r.uniform(0,420,2600)]; s.k=r.uniform(.7,1.4,2600); s.a=r.uniform(0,6.28,2600)
    def lay(s,t,W,H,F,dep,open_,sz=1.,warm=1.):
        z=(s.p[:,2]-t*34*s.k)%420; x=(s.p[:,0]+t*13+9*np.sin(t*.9*s.k+s.a)+420)%840-420; y=s.p[:,1]; e,bx_,by,bz=basis(EYE,AT); q=np.c_[x,y,z]-e; d=q@bz; ok=d>22; u=W/2+F*(q@bx_)/np.maximum(d,1); v=H/2-F*(q@by)/np.maximum(d,1); L_=np.zeros((H,W,3),np.float32); near=np.zeros_like(L_)
        r2=x**2+(y-0)**2+(z-110)**2; w=np.where(y<-2,(-y+6)/np.sqrt(r2+200),0)*9500/(r2+2600)*open_*warm; 
        for i in np.nonzero(ok&(u>-20)&(u<W+20)&(v>-20)&(v<H+20))[0]:
            U,V=int(u[i]),int(v[i])
            if 0<=U<W and 0<=V<H and dep[V,U]<d[i]: continue
            R_=max(.55,F*.62*s.k[i]*sz/d[i]); a=min(1,R_/1.1); c=(np.array([.085,.12,.22])*(.55+.45*min(1,260/d[i]))+WARM*w[i]*.55)*a; T=near if d[i]<150 else L_; cv2.circle(T,(int(u[i]*16),int(v[i]*16)),int(max(1.,R_)*16),c.tolist(),-1,cv2.LINE_AA,4)
        return L_+cv2.GaussianBlur(near,(0,0),W/720*3.4)*.38
class Wide:
    def __init__(s): s.base=None; s.last=None; s.key=None
    def buf(s,t):
        y=py_(t); a=doorang(t); k=(round(y,3),round(a,4))
        if k==s.key: return s.o
        w=walk(t); ph=(y-Y0)/STEP; setS(0,a,pathx(y),y,.26,w,ph,y-3,y0=Y0); F=FF*Z
        if s.base is None or abs(a-s.a)>1e-5: s.o=ren(EYE,AT,F,RW,RH,1,8); s.base=s.o; s.a=a
        else:
            u,v,d=proj((pathx(y),y,22),EYE,AT,F,RW,RH); r=F/d; box=(int(u-22*r),int(v-32*r),int(u+22*r),int(v+34*r)); box=(max(0,box[0]),max(0,box[1]),min(RW,box[2]),min(RH,box[3])); s.o=ren(EYE,AT,F,RW,RH,1,8,box,s.o)
        s.key=k; s.c=None; return s.o
    def img(s,t):
        o=s.buf(t)
        if s.c is None: s.c=shadec(o,5.,RW,RH,Z,hz=proj((0,1e6,EYE[2]),EYE,AT,FF*Z,RW,RH)[1])
        return s.c+SN.lay(t,RW,RH,FF*Z,o[...,8],ss(TD0,TD1,t)**.6,1.1)
SN=Snow(); KI=None
def kitchen(t):
    global KI
    if KI is None:
        p='kit.npy'
        if os.path.exists(p): KI=np.load(p)
        else: setS(1,1.75,33,-112,1.,0,0,-1e4,turn=.16); KI=shadec(ren(EYE,AT,FF*Z,RW,RH,2,16),5.,RW,RH,Z,kit=1,vol=.35); np.save(p,KI)
    return KI
CU=None
def close(t):
    global CU
    if CU is None:
        if os.path.exists('close.npy'): CU=np.load('close.npy')
        else: setS(1,1.75,0,-400,0.,0,0,-1e4); CU=shadec(ren((5,-60,130),(-1.5,20,121.),1700.*1.35,RW,RH,2,16),5.,RW,RH,Z,kit=1,vol=0); np.save('close.npy',CU)
    return CU
def crop(c,z,cx,cy):
    # z：1=全景（缩到 720），1.35=原大
    w,h=RW/z,RH/z; x0=min(max(0,cx-w*(cx/RW)),RW-w); y0=min(max(0,cy-h*(cy/RH)),RH-h); k=W/w; M=np.float32([[k,0,-x0*k],[0,k,-y0*k]]); s=c if k>.98 else cv2.GaussianBlur(c,(0,0),.42/k*.9); return cv2.warpAffine(s,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
FN=lambda z,b='Bold',f='Serif':ImageFont.truetype(f'/usr/share/fonts/opentype/noto/Noto{f}CJK-{b}.ttc',z,index=2)
def lay(s,x,y,f,sp=0):
    im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im)
    for ch in s: d.text((x,y),ch,font=f,fill=255); x+=f.getlength(ch)+sp
    return np.asarray(im,np.float32)/255
TX=[(lay('给你留了灯。',64,150,FN(74),4),T5+.5),(lay('多晚回来，开门就亮。',68,262,FN(29,'Medium','Sans'),2),T5+1.5),(lay('留灯',500,1160,FN(50),2),T5+2.3),(lay('冰箱',614,1186,FN(24,'Medium','Sans'),2),T5+2.3)]
WD=Wide()
def frame(t):
    cx,cy,_=proj(FC,EYE,AT,FF*Z,RW,RH); z=1+.35*ss(0,T4,t)
    if t<T4:
        c=None
        if t<T3b: c=WD.img(min(t,99))
        if t>T3: k=ss(T3,T3b,t); q=kitchen(t); 
        if t>T3:
            if t<T3b:
                m=np.clip((k*2.1-(1-YYn)*.95-NZ*.15)/1.,0,1)[...,None]; m=m*m*(3-2*m); c=c*(1-m)+q*m
            else: c=q
        c=crop(c,z,cx,cy)
        if t>T3: # 窗外还在下雪
            pass
    elif t<T5: u=(t-T4)/(T5-T4); c=crop(close(t),1.02+.16*u,RW*.44,RH*.52)
    else: c=crop(WD.img(t),1.0+.05*(t-T5)/(TE-T5),cx,cy)
    g=tone(c,1.18)
    if t>=T5:
        for m,a in TX:
            k=ss(a,a+1.2,t)
            if k>0: g=g*(1-(m*k)[...,None])+np.array([1.,.93,.80],np.float32)*(m*k)[...,None]
    return g*ss(0,.7,t)*(1-ss(TE-.6,TE,t))
r=np.random.default_rng(3); NZ=cv2.resize(r.random((9,6)).astype(np.float32),(RW,RH),interpolation=cv2.INTER_CUBIC).clip(0,1); YYn=np.linspace(0,1,RH,dtype=np.float32)[:,None]
if __name__=='__main__':
    if sys.argv[1]=='k':
        im=[]
        for t in map(float,sys.argv[2].split(',')): t0=time.time(); im.append(cv2.resize(frame(t),(405,720),interpolation=cv2.INTER_AREA)); print(t,round(time.time()-t0,1),flush=True)
        n=7; im+=[im[0]*0]*(-len(im)%n); cv2.imwrite('a.png',(np.vstack([np.hstack(im[i:i+n]) for i in range(0,len(im),n)])*255).clip(0,255).astype(np.uint8)[...,::-1])
    else:
        G=np.random.default_rng(2); p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -vf scale=out_color_matrix=bt709 -colorspace bt709 -color_primaries bt709 -color_trc bt709 tmp_v.mp4'.split(),stdin=subprocess.PIPE); t0=time.time()
        for i in range(int(TE*FPS)): g=frame(i/FPS)+(G.random((H,W,1),np.float32)-.5)*.014; p.stdin.write((g*255+.5).clip(0,255).astype(np.uint8).tobytes()); i%30 or print(i,round(time.time()-t0),flush=True)
        p.stdin.close(); assert p.wait()==0; os.rename('tmp_v.mp4','v.mp4'); print('done')
