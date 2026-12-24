# 背影：呼一口气，肩膀放下来
import numpy as np,ctypes,cv2,threading,sys,time,subprocess,os,math
import real
L=ctypes.CDLL('/home/claude/warm/p.so'); fp=np.ctypeslib.ndpointer(np.float32,flags='C'); I=ctypes.c_int; L.setb.argtypes=[ctypes.c_float]*2; L.render.argtypes=[fp,I,I,I,I,I,fp]
W,H=720,1280; ss=real.ss
def cam(t): k=t/3.6; return np.array([9-2*k,-186+5*k,113],float),np.array([-3.5,0,90.5]),1830.
def proj(P,t):
    e,a,F=cam(t); f=a-e; f/=np.linalg.norm(f); x=np.cross(f,[0,0,1]); x/=np.linalg.norm(x); y=np.cross(x,f); q=np.asarray(P,float)-e; z=q@f; return W/2+F*(q@x)/z,H/2-F*(q@y)/z,F/z
LAMP=(-46,58,121); R=13.5
rg=np.random.default_rng(5); GR=cv2.resize(rg.random((8,90)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def back(t):
    lx,ly,s=proj(LAMP,t); r=R*s; d=np.hypot(xx-lx,yy-ly)/r
    wall=np.array([.020,.034,.082],np.float32)*(1+.10*(GR-.5))[...,None]; glow=(1/(1+(d/1.9)**2.1))[...,None]*np.array([.62,.40,.20],np.float32)+(1/(1+(d/5.5)**2.6))[...,None]*np.array([.10,.075,.06],np.float32)
    im=wall*.62+glow*.17; _,fy,_=proj((0,120,0),t)
    fl=np.clip((yy-fy)/6,0,1)[...,None]; im=im*(1-fl)+(np.array([.012,.020,.05],np.float32)+glow*.05)*fl
    v=(yy-ly)/r; u=(xx-lx)/r; e=np.sqrt(np.clip(1-u*u-v*v,0,1)); rib=.90+.10*np.cos(np.arcsin(np.clip(v,-1,1))*22); lam=(.62+.55*e)*rib*(1+.10*v); m=np.clip((1-np.hypot(u,v))*r/2,0,1)[...,None]
    im=im*(1-m)+lam[...,None]*np.array([1.55,.80,.27],np.float32)*m; cord=np.clip(1.2-np.abs(xx-lx),0,1)*(yy<ly-r)*.8; im=im*(1-cord[...,None]*.85); return cv2.GaussianBlur(im.astype(np.float32),(0,0),7)
def steam(t):
    # 从身前的盆里升起来，被灯照亮
    s=real.steam; w,h=W//4,H//4; y,x=np.mgrid[0:h,0:w].astype(np.float32); x=x*4/300; y=y*4/300
    def n(i,k,ox,oy): return cv2.remap(real._nz[i],((x*k+ox)%64+4).astype(np.float32),((y*k*.62+oy)%64+4).astype(np.float32),cv2.INTER_CUBIC)
    wx=n(0,1.8,t*.12,t*.5); x=x+(wx-.5)*.9; f=.6*n(2,3.0,t*.1,t*.85)+.3*n(3,5.,-t*.1,t*1.4)+.1*n(1,10,0,t*2); f=np.clip((f-.42)*2.8,0,1)**1.3; X=(np.arange(w)*4-330)/250.; Y=np.arange(h)*4; m=np.exp(-X**2)[None]*np.clip((1180-Y)/500,0,1)[:,None]*np.clip((Y-60)/500,0,1)[:,None]; return cv2.resize(cv2.GaussianBlur((f*m).astype(np.float32),(0,0),1.3),(W,H),interpolation=cv2.INTER_CUBIC)[...,None]
def breath(t): return (1-ss(.30,2.35,t)**.9)+.0*t
def frame(t,spp):
    b=breath(t); L.setb(b+.05*math.sin(t*1.2)*(t>2.4)*0,.50+.075*(1-b)); e,a,F=cam(t); o=np.zeros((H,W,4),np.float32); cm=np.array([*e,*a,F],np.float32); J=list(range(0,H,16))
    def w():
        while J:
            try: y=J.pop(0)
            except IndexError: return
            L.render(cm,W,H,y,min(H,y+16),spp,o)
    th=[threading.Thread(target=w) for _ in(0,1)]; [x.start() for x in th]; [x.join() for x in th]
    bg=back(t); s=steam(t+3); lx,ly,_=proj(LAMP,t); near=1/(1+(np.hypot(xx-lx,yy-ly)/300)**2)[...,None]; bg=bg*(1-s*.25)+s*np.array([.95,.62,.33],np.float32)*(.035+.24*near)
    A=o[...,3:]; im=bg*(1-A)+np.minimum(o[...,:3],5)
    q=cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA); lu=q.mean(2,keepdims=True); gl=cv2.GaussianBlur(q*np.clip((lu-.5)/lu.clip(.01),0,1),(0,0),14); im=im+cv2.resize(gl,(W,H))*.20
    im=im*1.0; im=(im*(2.51*im+.03))/(im*(2.43*im+.59)+.14); im=np.clip(im,0,1)**(1/2.2); r=np.hypot((xx-W/2)/W,(yy-H/2)/H*1.1); return im*(1-.35*np.clip(r-.38,0,1)[...,None])
N=108
if __name__=='__main__':
    if sys.argv[1]=='k':
        im=[]
        for t in map(float,sys.argv[2].split(',')): t0=time.time(); im.append(frame(t,int(sys.argv[3]))); print(time.time()-t0)
        cv2.imwrite('pk.png',(np.hstack(im)*255).clip(0,255).astype(np.uint8)[...,::-1])
    else:
        G=np.random.default_rng(2); p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -c:v libx264 -crf 16 -preset veryfast -pix_fmt yuv420p -vf scale=out_color_matrix=bt709 -colorspace bt709 -color_primaries bt709 -color_trc bt709 tmp_P.mp4'.split(),stdin=subprocess.PIPE)
        for i in range(N): g=frame(i/30,2)+(G.random((H,W,1),np.float32)-.5)*.014; p.stdin.write((g*255+.5).clip(0,255).astype(np.uint8).tobytes()); i%15 or print(i,flush=True)
        p.stdin.close(); assert p.wait()==0; os.rename('tmp_P.mp4','P.mp4')
