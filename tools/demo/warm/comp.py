# 木刻 → 真实热水。前 16.5 秒是木刻，之后墨一点点退掉，露出真的水
import sys,subprocess,os; sys.path.insert(0,'/home/claude/dock'); os.chdir('/home/claude/dock')
import film; film.REAL=1
from real import *
from PIL import Image,ImageDraw,ImageFont
DUR=28.5; FPS=30; TA,TB=16.45,18.1; T0=15.4
GR=cv2.resize(film.GR,(W,H),interpolation=cv2.INTER_AREA); GR=(GR-GR.min())/np.ptp(GR); RR=np.hypot(np.arange(W)-CX,(np.arange(H)-CY)[:,None]).astype(np.float32)/800
def wood(t): return cv2.resize(film.frame(int(t*15+1e-6)/15),(W,H),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)/255
F_=lambda w,s,serif=1: ImageFont.truetype('/usr/share/fonts/opentype/noto/Noto%sCJK-%s.ttc'%('Serif' if serif else 'Sans',w),s,index=2)
def lay(s,x,y,sz): im=Image.new('L',(W,H),0); ImageDraw.Draw(im).text((x,y),s,font=F_('Bold',sz),fill=255); m=np.asarray(im,np.float32)/255; return m,cv2.GaussianBlur(m,(0,0),7)
TXT=[(lay('盐化完之前，',56,905,52),22.3),(lay('哪儿也不去。',56,981,52),23.3),(lay('解',56,1130,70),25.2),(lay('泡脚浴盐',142,1171,26),25.4)]
STAT=(RR*800>288).astype(np.uint8)
class R:
    def __init__(s): s.P=Pool(T0); s.t=T0; s.b0=s.b1=None
    def to(s,t):
        while s.t<t-1e-4: s.t=min(t,s.t+1/30); s.P.step(s.t)
    def img(s,t):
        s.to(t); ph=0 if t<18.75 else 2 if t>21.25 else 1; key='b%d'%(ph//2)
        if ph==1: o=s.P.draw(t,2)
        elif getattr(s,key) is None: o=s.P.draw(t,2); setattr(s,key,o)
        else: o=s.P.draw(t,2,1-STAT,getattr(s,key))
        g=grade(o,t); z=1+.045*ss(17.5,28.5,t); return cv2.warpAffine(g.astype(np.float32),np.float32([[z,0,CX*(1-z)],[0,z,CY*(1-z)]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def compose(r,t,wc):
    if t<TA: return wc
    g=r.img(t).astype(np.float32)
    if t<TB: u=(t-TA)/(TB-TA); m=np.clip((u*2.15-RR*1.05-GR*.75)/.22,0,1); m=m*m*(3-2*m); e=m*(1-m)*4; g=wc*(1-m[...,None])+g*m[...,None]
    for (m,b),a in TXT:
        k=ss(a,a+1.1,t)
        if k>0: g=g*(1-(b*.55*k)[...,None]); g=g*(1-(m*k)[...,None])+np.array(film.PAP,np.float32)*(m*k)[...,None]
    return g*(1-ss(27.9,28.5,t))
if __name__=='__main__':
    r=R(); G=np.random.default_rng(1)
    if sys.argv[1]=='k':
        im=[]
        for x in sys.argv[2].split(','): t=float(x); r.to(t-1/30) if t>T0 else 0; r.b0=r.b1=None; im.append(cv2.resize(compose(r,t,wood(t) if t<TB else None),(405,720),interpolation=cv2.INTER_AREA))
        cv2.imwrite('/home/claude/warm/c.png',(np.hstack(im)*255).clip(0,255).astype(np.uint8)[...,::-1])
    else:
        p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -vf scale=out_color_matrix=bt709 -colorspace bt709 -color_primaries bt709 -color_trc bt709 /home/claude/warm/tmp_v.mp4'.split(),stdin=subprocess.PIPE); wc=None; wk=-1; t0=time.time()
        for i in range(int(DUR*FPS)):
            t=i/FPS; k=int(t*15+1e-6)
            if t<TB and k!=wk: wc=wood(t); wk=k
            f_=compose(r,t,wc); 
            if t>=TA: f_=f_+(G.random((H,W,1),np.float32)-.5)*.012
            p.stdin.write((f_*255+.5).clip(0,255).astype(np.uint8).tobytes())
            if i%60==0: print(i,round(time.time()-t0),flush=True)
        p.stdin.close(); assert p.wait()==0; os.rename('/home/claude/warm/tmp_v.mp4','/home/claude/warm/v.mp4'); print('done',flush=True)
