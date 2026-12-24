# 《湿的那边是我的》
import er; from er import *
import shoulder,subprocess,os
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=720,1280,24
TR0,TR1,TC,TE1,TEND=6.3,7.9,9.5,13.0,18.6
ss=lambda a,b,t:(lambda x:x*x*(3-2*x))(min(1,max(0,(t-a)/(b-a))))
V=66.; STEP=73.33
def st(t): # 两人与檐的状态
    lean=ss(3.1,4.5,t); return dict(rx=23*lean+1.2*math.sin(t*2.1),tilt=.105*lean+.012*math.sin(t*2.6+1),wet=ss(3.6,6.2,t))
def args(t,mode):
    s=st(t)
    if t<TE1: d=t*V; return dict(mode=mode,scroll=d,ph=d/STEP,y=0,post=330-(d-TR0*V),t=t,**s)
    u=t-TE1; d=u*62.; return dict(mode=1,scroll=1240.,ph=d/STEP,y=18+d,post=150,t=t,**s)
r=np.random.default_rng(12); N=2300; RP=np.c_[r.uniform(-250,250,N),r.uniform(-590,520,N),r.uniform(0,430,N)]; RS=r.uniform(.85,1.2,N)
def basis(e,a): e,a=np.array(e,float),np.array(a,float); z=a-e; z/=np.linalg.norm(z); x=np.cross(z,[0,0,1]); x/=np.linalg.norm(x); return e,x,np.cross(x,z),z
def rainlay(im,z,A,mode,eye,at,F,W,H,sc=1.):
    t=A['t']; e,bx,by,bz=basis(eye,at); pr=lambda P:(lambda q:(W/2+F*(q@bx)/(q@bz),H/2-F*(q@by)/(q@bz),q@bz))(np.asarray(P,float)-e)
    p=RP.copy(); p[:,2]=(p[:,2]-t*690*RS)%430; p[:,1]=(p[:,1]-A['scroll']*.0+590)%1110-590; q=p+np.array([1.6,0,27.]); d=(p-e)@bz; ok=(d>130); ca,sa=math.cos(A['tilt']),math.sin(A['tilt']); lx,ly,lz=p[:,0]-A['rx'],p[:,1]-A['y']-15,p[:,2]-122
    X=lx*ca+lz*sa; Z=-lx*sa+lz*ca+122; R=57 if mode==0 else 56; cov=(np.abs(X)<R)&(np.abs(ly)<50)&(Z<215) if mode==0 else (X**2+ly**2<R*R)&(Z<225); ok&=~cov
    u,v,_=pr(p); u2,v2,_=pr(q); lp=np.array([A['rx'],A['y']+19,186.]) if mode==0 else np.array([-128.,A['post'],312.]); r2=((p-lp)**2).sum(1); g=(5200 if mode==0 else 9000)/(r2+(2600 if mode==0 else 6000)); l=np.zeros((H,W,3),np.float32); cb=np.array([.19,.27,.42]); cw=np.array([1.,.6,.28])
    for i in np.nonzero(ok&(u>-20)&(u<W+20)&(v>-40)&(v<H+40))[0]:
        iu,iv=int(u[i]),int(v[i])
        if 0<=iu<W and 0<=iv<H and z[iv,iu,0]<d[i]: continue
        w=F*.13/d[i]; a=min(1,w)*(.55 if d[i]>150 else .30); cv2.line(l,(int(u[i]*16),int(v[i]*16)),(int(u2[i]*16),int(v2[i]*16)),tuple(float(c) for c in (cb*.55+cw*g[i]*.42)*a),max(1,int(round(w))),cv2.LINE_AA,4)
    # 檐口滴下来的水
    un=lambda x,y,zz:(A['rx']+(x*ca-(zz-122)*sa),A['y']+15+y,122+x*sa+(zz-122)*ca)
    E=[(x,y,184+.0045*x*x) for x in np.arange(-52.25,54,9.5) for y in(-51,51)] if mode==0 else [(59*math.cos(k*math.pi/4),59*math.sin(k*math.pi/4),189) for k in range(8)]
    for i,(x,y,zz) in enumerate(E):
        P=un(x,y,zz)
        for k in range(3 if mode==0 else 2):
            per=.62+.25*((i*37)%7)/7; f=((t/per+k/(3 if mode==0 else 2)+(i*.37)%1)%1)*.62; dz=490*f*f; 
            if P[2]-dz<2: continue
            a,b,dd=pr((P[0],P[1],P[2]-dz)); a2,b2,_=pr((P[0],P[1],P[2]-dz+3+16*f)); ia,ib=int(a),int(b)
            if 0<=ia<W and 0<=ib<H and z[ib,ia,0]>dd-6: cv2.line(l,(int(a*16),int(b*16)),(int(a2*16),int(b2*16)),tuple(float(c) for c in (cb*1.1+cw*(.55 if mode==0 else .4))*(.62 if sc<1.5 else .42)),max(1,int(round(F*(.42 if sc<1.5 else .20)/dd))),cv2.LINE_AA,4)
    # 打在瓦上、伞上溅开的碎点
    g2=np.random.default_rng(int(t*24)); 
    for _ in range(90 if mode==0 else 70):
        if mode==0: x,y=g2.uniform(-56,56),g2.uniform(-48,8); uu=abs(y); zz=229-1.02*uu+.0052*uu*uu+.0011*x*x+g2.uniform(3,9)
        else: a0,rr=g2.uniform(0,6.28),56*math.sqrt(g2.uniform(0,1)); x,y=rr*math.cos(a0),rr*math.sin(a0); zz=232-.0118*rr*rr+g2.uniform(1,7)
        a,b,dd=pr(un(x,y,zz)); 
        if 0<=a<W and 0<=b<H and z[int(b),int(a),0]>dd-9: cv2.circle(l,(int(a*16),int(b*16)),int(16*g2.uniform(.5,1.2)*sc),tuple(float(c) for c in (cb*1.3+cw*(.10 if mode==0 else .55*max(0,-x/56+.4)))*g2.uniform(.4,1.2)),-1,cv2.LINE_AA,4)
    return im+l
def aa(o):
    g=o.mean(2); lap=np.abs(cv2.Laplacian(np.minimum(g,1)**.45,cv2.CV_32F)); m=np.clip((lap-.05)*7,0,1)[...,None]*.6; return o*(1-m)+cv2.GaussianBlur(np.minimum(o,3),(0,0),.75)*m
def wide(t,mode):
    A=args(t,mode); setS(**A); o,z=ren(EYE,AT,FF,W,H,1); return rainlay(aa(den(o,z)),z,A,mode,EYE,AT,FF,W,H)
FN=lambda z,b='Bold',f='Serif':ImageFont.truetype(f'/usr/share/fonts/opentype/noto/Noto{f}CJK-{b}.ttc',z,index=2)
def lay(s,x,y,f,sp=0,W=W,H=H):
    im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im)
    for ch in s: d.text((x,y),ch,font=f,fill=255); x+=f.getlength(ch)+sp
    return np.asarray(im,np.float32)[...,None]/255
TX=[(lay('湿的那边',96,112,FN(80),5),14.3),(lay('是我的。',96,220,FN(80),5),15.1),(lay('半边',500,1160,FN(48),2),16.4),(lay('雨伞',606,1184,FN(24,'Medium','Sans'),2),16.4)]
XX=np.arange(W,dtype=np.float32)/W; YY=(np.arange(H,dtype=np.float32)/H)[:,None]; NZ=cv2.resize(np.random.default_rng(5).random((5,60)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
def frame(t):
    if t<TR0: c=wide(t,0)
    elif t<TR1: k=(t-TR0)/(TR1-TR0); m=np.clip((k*2.0-YY*.75-NZ*.25)/.45,0,1)[...,None]; m=m*m*(3-2*m); c=wide(t,0)*(1-m)+wide(t,1)*m
    elif t<TC: c=wide(t,1)
    elif t<TE1: u=t-TC; g=shoulder.tone(shoulder.rain(shoulder.frame(u,1),u)); g=g*(1-.45*np.clip((YY-.66)/.34,0,1)[...,None]); return g
    else: c=wide(t,1)
    g=tone(c,2.0)*ss(-.1,.8,t)
    for m,a in TX:
        k=ss(a,a+1.0,t)
        if k>0: g=g*(1-m*k)+np.array([1.,.94,.83],np.float32)*m*k
    return g*(1-ss(TEND-.6,TEND,t))
if __name__=='__main__':
    if sys.argv[1]=='k':
        im=[]; t0=time.time(); ts=[float(x) for x in sys.argv[2].split(',')]
        for t in ts: im.append(cv2.resize(frame(t),(405,720),interpolation=cv2.INTER_AREA))
        print((time.time()-t0)/len(ts)); im+=[im[0]*0]*(-len(im)%6); cv2.imwrite('a.png',(np.vstack([np.hstack(im[i:i+6]) for i in range(0,len(im),6)])*255).clip(0,255).astype(np.uint8)[...,::-1])
    else:
        G=np.random.default_rng(2); p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -crf 17 -preset veryfast -pix_fmt yuv420p -vf scale=out_color_matrix=bt709 -colorspace bt709 -color_primaries bt709 -color_trc bt709 tmp_v.mp4'.split(),stdin=subprocess.PIPE); t0=time.time()
        for i in range(int(TEND*FPS)): g=frame(i/FPS)+(G.random((H,W,1),np.float32)-.5)*.014; p.stdin.write((g*255+.5).clip(0,255).astype(np.uint8).tobytes()); i%24 or print(i,round(time.time()-t0),flush=True)
        p.stdin.close(); assert p.wait()==0; os.rename('tmp_v.mp4','v.mp4'); print('done')
