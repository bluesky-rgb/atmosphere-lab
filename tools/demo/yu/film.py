import numpy as np, ctypes, cv2, sys, math, os, time
from PIL import Image, ImageDraw, ImageFont
W,H,FPS,DUR=1080,1920,30,22.0
L=ctypes.CDLL(os.path.dirname(os.path.abspath(__file__))+'/v.so'); fp=np.ctypeslib.ndpointer(np.float32,flags='C')
L.render.argtypes=[fp,ctypes.c_int,ctypes.c_int]+[ctypes.c_float]*3+[fp]*4+[ctypes.c_int]*4+[fp,fp]
cl=lambda x,a=0,b=1:np.clip(x,a,b)
def sm(a,b,x): x=cl((x-a)/(b-a)); return x*x*(3-2*x)
rng=np.random.default_rng(11)
# —— 绒毛噪声 ——
def ntex(sg):
    n=rng.random((1024,1024)).astype(np.float32); n=cv2.GaussianBlur(np.tile(n,(3,3))[904:2168,904:2168],(0,0),sg)[120:1144,120:1144]
    r=np.empty(n.size,np.float32); r[np.argsort(n.ravel())]=np.linspace(0,1,n.size); return np.ascontiguousarray(r.reshape(n.shape),np.float32)
N1,N2=ntex(.95),ntex(.8)
# —— 时间表 ——
LIFT,OPEN,LAND=10.0,11.0,8.35
TOUCH={'index':1.5,'middle':2.75,'ring':3.9,'little':4.9,'thumb':7.3}
S=700.; END=np.array([566.,640.])
TIP={'index':(-.225,.07),'middle':(-.035,0.),'ring':(.150,.055),'little':(.345,.215),'thumb':(-.52,.43)}
R={'index':.047,'middle':.049,'ring':.046,'little':.040,'thumb':.056}
def hand(t):
    # 位移：慢，中间犹豫一次，最后更慢
    k=np.interp(t,[1.4,2.6,3.8,4.55,5.15,6.3,7.4,LAND],[0,.17,.37,.50,.525,.74,.92,1.]); k=k if 1 else k
    y=END[1]-900*(1-k); x=END[0]-118*(1-k)+34*math.sin(k*5.2)*(1-k)**.5; return np.array([x,y])
kk=np.arange(0,LAND+.3,1/240); HP=np.array([hand(t) for t in kk]); g=np.exp(-.5*(np.arange(-60,61)/24)**2); g/=g.sum(); HP=np.stack([np.convolve(np.pad(HP[:,i],60,mode='edge'),g,'valid') for i in(0,1)],1)
def anchor(t): i=min(t,LAND)*240; a=int(min(i,len(HP)-1)); return HP[a]
# —— 世界场 ——
GX,GY,GS=-260.,-560.,2.; GW,GH=800,1160
gy,gx=np.mgrid[0:GH,0:GW].astype(np.float32); PX,PY=GX+gx*GS,GY+gy*GS
def big(k,s): 
    n=rng.normal(0,1,(GH//k+3,GW//k+3)).astype(np.float32); return cv2.resize(n,(GW,GH),interpolation=cv2.INTER_CUBIC)*s
BASE=np.stack([.10+big(150,.10)+big(36,.07)+big(9,.04),-.46+big(170,.12)+big(44,.07)+big(9,.05),np.abs(big(60,.05))],-1).astype(np.float32)
# 早先留下的浅浅几道，不解释
for (x0,y0,a,w,s) in ((900,300,1.9,60,.25),(130,1050,-1.1,70,.22),(980,1250,2.3,46,.2)):
    dd=(PX-x0)*math.sin(a)-(PY-y0)*math.cos(a); ll=(PX-x0)*math.cos(a)+(PY-y0)*math.sin(a); m=np.exp(-(dd/w)**2)*np.exp(-(ll/420)**2)*s; BASE[...,0]+=m*math.cos(a); BASE[...,1]+=m*math.sin(a)
def seg(ax,ay,bx,by,r0,r1):
    dx,dy=bx-ax,by-ay; t=cl(((PX-ax)*dx+(PY-ay)*dy)/(dx*dx+dy*dy)); return np.hypot(PX-ax-t*dx,PY-ay-t*dy)/(r0+(r1-r0)*t)
def ell(cx,cy,rx,ry,a): c,s=math.cos(a),math.sin(a); X,Y=PX-cx,PY-cy; return np.hypot((X*c+Y*s)/rx,(-X*s+Y*c)/ry)
def hprint(A):
    # 手印压力：指腹、指节、掌丘深，关节处浅
    P=lambda x,y:(A[0]+x*S,A[1]+y*S); o=np.zeros((GH,GW),np.float32)
    def add(d,g=1.,soft=.42): np.maximum(o,g*(1-sm(1-soft,1.08,d)).astype(np.float32),out=o)
    for (tip,base,r,j) in (((-.225,.07),(-.150,.47),.056,(.36,.68)),((-.035,0.),(-.022,.45),.058,(.35,.68)),((.150,.055),(.108,.47),.055,(.35,.68)),((.345,.215),(.238,.55),.049,(.36,.68))):
        t=np.array(tip);b=np.array(base); q=lambda k:P(*(t+(b-t)*k))
        add(seg(*q(-.0),*q(j[0]-.10),r*S,r*S*.98)); add(seg(*q(j[0]+.10),*q(j[1]-.09),r*S*.97,r*S*.98),.86); add(seg(*q(j[1]+.09),*q(1.0),r*S*.98,r*S*1.04),.80); add(seg(*q(0),*q(1),r*S*.78,r*S*.85),.42)
    add(seg(*P(-.52,.43),*P(-.452,.525),.063*S,.061*S)); add(seg(*P(-.405,.585),*P(-.30,.70),.060*S,.070*S),.8); add(seg(*P(-.52,.43),*P(-.28,.72),.048*S,.056*S),.4)
    add(ell(*P(-.125,.585),.095*S,.085*S,0),.95,.6); add(ell(*P(.015,.575),.095*S,.085*S,0),.9,.6); add(ell(*P(.135,.60),.09*S,.085*S,0),.9,.6); add(ell(*P(.215,.665),.075*S,.095*S,0),.85,.6); add(ell(*P(-.130,.835),.128*S,.215*S,.36),1.,.6); add(ell(*P(.145,.86),.100*S,.235*S,-.12),.95,.6); add(ell(*P(.015,.78),.17*S,.24*S,0),.5,.7)
    return cv2.GaussianBlur(o,(0,0),3.2)
PR=hprint(anchor(LAND)); gyP,gxP=np.gradient(cv2.GaussianBlur(PR,(0,0),5)); gm=np.hypot(gxP,gyP)+1e-6
SPL=np.stack([-gxP/gm.max()*1.0,-gyP/gm.max()*1.0],-1)
NZ=np.stack([big(7,.10),big(7,.10),big(5,.10)],-1)
class Sim:
    def __init__(s): s.F=BASE.copy(); s.t=0.; s.prev={}
    def step(s,t1):
        dt=1/120
        while s.t<t1-1e-6:
            s.t+=dt; t=s.t
            for f,t0 in TOUCH.items():
                if t<t0 or t>LAND+.05: continue
                A=anchor(t); wob=.010*math.sin(t*2.1+len(f)); x=A[0]+(TIP[f][0]*(1-.10*(1-sm(5,8,t)))+wob)*S; y=A[1]+TIP[f][1]*S; pr=float(sm(t0,t0+.45,t))*(.86+.14*math.sin(t*3.3+len(f)*2)); px,py=s.prev.get(f,(x,y)); s.prev[f]=(x,y); vx,vy=x-px,y-py; sp=math.hypot(vx,vy)+1e-6
                r=R[f]*S*(.78+.22*pr); i0,i1=int((x-r*1.5-GX)/GS),int((x+r*1.5-GX)/GS)+1; j0,j1=int((y-r*1.5-GY)/GS),int((y+r*1.5-GY)/GS)+1; i0,j0=max(i0,0),max(j0,0)
                if i1<=i0 or j1<=j0: continue
                X,Y=PX[j0:j1,i0:i1]-x,PY[j0:j1,i0:i1]-y; d=np.hypot(X,Y)/r; w=(1-sm(.62,1.06,d))*pr; F=s.F[j0:j1,i0:i1]; n=NZ[j0:j1,i0:i1]
                k=1-np.exp(-w*min(1,sp/1.2+.02)*2.2); ex=X/r*.42; tx=vx/sp*.52*min(1,sp*3)+ex+n[...,0]; ty=(vy/sp*.60-.08)*min(1,sp*3)+n[...,1]
                F[...,0]+=(tx-F[...,0])*k; F[...,1]+=(ty-F[...,1])*k; F[...,2]+=(.34*w-F[...,2])*np.maximum(k,.0)*(w>.02)
            if LAND<t<LIFT:
                q=float(sm(LAND,LAND+.75,t)); tg=np.stack([SPL[...,0]*.75+NZ[...,0]+.05,.55+SPL[...,1]*.6+NZ[...,1],np.ones_like(PR)*.95],-1); k=(PR*q)[...,None]*.045; s.F+=(tg-s.F)*k
            if t>LIFT:  # 抬手后只弹回一点，后来从最早的痕迹开始慢慢立起来
                q=.0009*math.exp(-(t-LIFT)*1.4)+(.0058*(1-sm(-330,430,PY))*(1-sm(12.5,14,t))+.0018*sm(15.2,17.5,t)*(1-sm(200,640,PY)))[...,None]; s.F+=(BASE-s.F)*q
    def at(s,t): s.step(t); return s.F
# —— 相机与光 ——
def cam(t):
    A=anchor(max(t-.35,0)); e=float(sm(10.7,13.3,t)); z=2.15-.12*sm(0,8,t); fx=A[0]+20-60*(1-sm(1,6,t)); fy=A[1]+95
    fx=fx+(0)*0; hold=float(sm(LAND-.6,10.4,t)); fy+=150*hold; z-=.32*hold
    x=fx*(1-e)+540*e; y=fy*(1-e)+945*e; z=z*(1-e)+(1.02+.035*sm(13,22,t))*e; return np.array([x+2.2*math.sin(t*.7),y+2.2*math.sin(t*.53+1),z,.56-.10*e,2500.],np.float32)
PHI=.30
def light(t):
    A=anchor(max(t-.8,0)); op=float(sm(OPEN,OPEN+1.9,t)**1.3*(1-sm(15.1,16.62,t)))
    follow=float(sm(1.,8,t)); cx=(A[0]+130*math.sin(t*.62+.4)); cy=A[1]+130
    cx=cx*(1-sm(9.4,OPEN+.4,t))+596*sm(9.4,OPEN+.4,t); cy=cy*(1-sm(9.4,OPEN+.4,t))+930*sm(9.4,OPEN+.4,t)
    half=34+16*math.sin(t*.9)+900*op+22*sm(15.5,17,t); pw=(2.0*sm(.25,1.8,t)+.75*op+.55*sm(16.2,17.6,t))*(1-.012*math.sin(t*9.1)); 
    sh=(t-13.15)/.95; return np.array([cx,cy,math.cos(PHI),math.sin(PHI),half,34+60*op,46,pw,-900+1800*cl(sh,-.2,1.2),210,.80*float(0<sh<1)*math.sin(math.pi*cl(sh))**.5 if 0<sh<1 else 0,.55+.12*op],np.float32)
# —— 浮尘 ——
M=170; dr=np.random.default_rng(4); DP=np.stack([dr.uniform(120,1000,M),dr.uniform(480,1500,M),dr.uniform(20,330,M)],1); DV=np.stack([dr.normal(0,9,M),dr.normal(-8,8,M),dr.uniform(2,16,M)],1); DS=dr.uniform(.25,1.0,M); DH=dr.uniform(0,6.28,M)
def dust(im,t,c,l):
    q=t-LIFT
    if q<0: return
    ct,st=math.cos(c[3]),math.sin(c[3]); D=c[4]/c[2]; k=1-math.exp(-q*.9)
    lay=np.zeros((H//2,W//2),np.float32)
    for i in range(M):
        p=DP[i]+DV[i]*q+np.array([18*math.sin(q*.8+DH[i]),12*math.sin(q*.6+DH[i]*2),70*k*(i%3==0)]); s=(p[0]-l[0])*l[2]+(p[1]-l[1])*l[3]; li=float((1-sm(l[4]-20,l[4]+60,abs(s))))*l[7]
        if li<.05: continue
        X,Y,Z=p[0]-c[0],p[1]-c[1]-D*st,p[2]-D*ct; dep=-(Y*st*1+Z*ct); yy=Y*ct-Z*st
        if dep<200: continue
        u,v=W/2+c[4]*X/dep,H/2+c[4]*yy/dep
        r=DS[i]*c[2]*(1+abs(dep/D-1)*9); 
        if 4<u<W-4 and 4<v<H-4: cv2.circle(lay,(int(u*8),int(v*8)),int(max(r*.5,.55)*16),float(.24*li*(.6+.4*math.sin(t*2.2+DH[i]))/(1+r*r*.35)),-1,cv2.LINE_AA,4)
    lay=cv2.resize(cv2.GaussianBlur(lay,(0,0),.8),(W,H)); im+=lay[...,None]*np.array([1.,.82,.58],np.float32)*float(sm(0,.8,q))
SE='/usr/share/fonts/opentype/noto/NotoSerifCJK-%s.ttc'
def font(w,sz):
    for k in(w,'Regular','Bold'):
        if os.path.exists(SE%k): return ImageFont.truetype(SE%k,sz,index=2)
def text(s,sz,w='Regular',tr=0):
    f=font(w,sz); ws=[f.getlength(c)+tr for c in s]; im=Image.new('L',(int(sum(ws)-tr)+20,int(sz*1.5)),0); d=ImageDraw.Draw(im); x=10
    for c,k in zip(s,ws): d.text((x,sz*.1),c,font=f,fill=255); x+=k
    return np.asarray(im,np.float32)/255
T1,T2,T3,T4=text('人走了。',74,'Medium',16),text('香还在。',74,'Medium',16),text('余',196,'SemiBold'),text('香水',46,'Medium',30)
INK=np.array([.98,.91,.80],np.float32)
def put(im,m,cx,cy,a):
    if a<=.004: return
    h,w=m.shape; x,y=int(cx-w/2),int(cy-h/2); im[y:y+h,x:x+w]=im[y:y+h,x:x+w]*(1-m[...,None]*a)+INK*m[...,None]*a
def frame(t,F):
    c,l=cam(t),light(t); im=np.empty((H,W,3),np.float32); zb=np.empty((H,W),np.float32)
    L.render(np.ascontiguousarray(F),GW,GH,GX,GY,GS,N1,N2,c,l,W,H,0,H,im,zb)
    # 景深：近远都虚
    e=float(sm(10.7,13.3,t)); coc=np.abs(zb-1.0)*(26-10*e)*(c[2]/1.0)**.4; b1=cv2.GaussianBlur(im,(0,0),2.2); s4=cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA); b2=cv2.resize(cv2.GaussianBlur(s4,(0,0),2.0),(W,H),interpolation=cv2.INTER_LINEAR)
    k1=sm(.35,2.2,coc)[...,None].astype(np.float32); k2=sm(2.2,6.5,coc)[...,None].astype(np.float32); im=(im*(1-k1)+b1*k1)*(1-k2)+b2*k2
    dust(im,t,c,l)
    s8=cv2.resize(im,(W//8,H//8),interpolation=cv2.INTER_AREA); gl=cv2.GaussianBlur(s8,(0,0),9); im+=cv2.resize(gl,(W,H),interpolation=cv2.INTER_LINEAR)*.16
    x=im*EXPO; x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14); im=cl(x)**(1/2.2)
    yy=np.linspace(-1,1,H,dtype=np.float32)[:,None]; xx=np.linspace(-1,1,W,dtype=np.float32)[None]; im=im*(1-.34*cl((yy*yy*.8+xx*xx*.5)-.25))[...,None]
    TY=1580
    put(im,T1,540,TY,float(sm(13.95,14.6,t)*(1-sm(15.7,16.2,t)))); put(im,T2,540,TY,float(sm(16.95,17.7,t)*(1-sm(18.8,19.3,t)))); put(im,T3,540,TY-35,float(sm(19.4,20.2,t))); put(im,T4,552,TY+130,float(sm(19.8,20.6,t)))
    g=np.random.default_rng(int(t*FPS)).random((H//2,W//2)).astype(np.float32); im=im+(cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)-.5)[...,None]*.020
    im*=float(sm(0,.7,t)*(1-sm(DUR-.55,DUR-.04,t))); return (cl(im)*255+.5).astype(np.uint8)
EXPO=4.2
if __name__=='__main__':
    ts=sorted(float(a) for a in sys.argv[1:]); S_=Sim(); O=[]; a=time.time()
    for t in ts:
        F=S_.at(t); b=time.time(); O.append(frame(t,F)); print(t,'sim',round(b-a,1),'draw',round(time.time()-b,2),flush=True); a=time.time()
    np.save('last.npy',np.stack(O)); Image.fromarray(np.concatenate([cv2.resize(o,(432,768),interpolation=cv2.INTER_AREA) for o in O],1)).save('s.png')
