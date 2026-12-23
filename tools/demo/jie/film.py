import sys,time,os
from R import *; from water import *; import morph as MO; from pack import segs, DAY; from PIL import Image, ImageDraw, ImageFont
W,H,FPS,DUR=1080,1920,30,17.6; PPM=10.
sm=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
SE='/usr/share/fonts/opentype/noto/NotoSerifCJK-%s.ttc'
def text(s,sz,w='Medium',tr=0):
    f=ImageFont.truetype(SE%w,sz,index=2); ws=[f.getlength(c)+tr for c in s]; im=Image.new('L',(int(sum(ws)-tr)+20,int(sz*1.5)),0); d=ImageDraw.Draw(im); x=10
    for c,k in zip(s,ws): d.text((x,sz*.1),c,font=f,fill=255); x+=k
    return np.asarray(im,np.float32)/255
T0,T1,T2=text('周一晚上。',72,tr=14),text('白天打的结，',72,tr=14),text('晚上泡开。',72,tr=14); T3,T4=text('解',210,'SemiBold'),text('一周七结 泡脚浴盐',46,tr=10)
PALE=np.array([1.,.965,.92],np.float32); INK=np.array([.24,.12,.10],np.float32)
def put(im,m,cx,cy,a,col):
    if a<=.004: return
    h,w=m.shape; x,y=int(round(cx-w/2)),int(round(cy-h/2)); im[y:y+h,x:x+w]=im[y:y+h,x:x+w]*(1-m[...,None]*a)+col*m[...,None]*a
CP,CZ=MO.chain(); S0,S1=4.2,11.0
def stage(t):
    u=float(np.clip((t-S0)/(S1-S0),0,1)); a=u*u*(3-2*u); return a
def curve(t):
    a=stage(t); x=a*3; i=min(int(x),2); f=x-i; f=f*f*(3-2*f); p=CP[i]*(1-f)+CP[i+1]*f; p=MO.norm(p,(60-2*MO.R0)*(1-a)+45*a); p=p+np.c_[np.sin(3*MO.th+t*.8),np.cos(2*MO.th-t*.7)]*.9*math.sin(math.pi*a)
    L=np.hypot(*(np.roll(p,-1,0)-p).T).sum(); vol=20000*(1-.50*float(sm(S0-.6,S1+1.5,t))); r=min(math.sqrt(vol/(math.pi*L)),5.0+.6*a); z=(CZ[i]*(1-f)+CZ[i+1]*f)*(1-.35*a)*r/5.; return np.c_[p,z],r
def ramp(cs,a): x=a*(len(cs)-1); i=min(int(x),len(cs)-2); f=x-i; return cs[i]*(1-f)+cs[i+1]*f
FL=[lin(h) for h in('58758F','7788A0','A394A4','CB9F9B','E3AC93','EDB48A','F0B98C')]
def icons():
    o=[]
    for k in range(7):
        S=4; im=Image.new('L',(132*S,132*S),0); d=ImageDraw.Draw(im); 
        for q in segs(k):
            P=[(66*S+x*1.75*S,66*S-y*1.75*S) for x,y in q]
            for a,b in zip(P,P[1:]): d.line([a,b],fill=255,width=int(5.6*S))
            for a in P: d.ellipse([a[0]-2.8*S,a[1]-2.8*S,a[0]+2.8*S,a[1]+2.8*S],fill=255)
        o.append(np.asarray(im.resize((132,132),Image.LANCZOS),np.float32)/255)
    return o
IC=icons(); DROP=1.35; HITW=1.62; DW,DH=W//4,H//4
def pos(t):
    z0=7.4; 
    if t<HITW: return 60+110*(HITW-t)/(HITW-DROP)*1.0,.25
    u=float(np.clip((t-HITW)/1.7,0,1)); e=1-(1-u)**2.4; return 60*(1-e)+z0*e,.25*(1-e)
def mask(t,P,r,rot,zz):
    m=np.zeros((DH,DW),np.uint8); c,s=math.cos(rot),math.sin(rot); x=P[:,0]*c-P[:,1]*s; y=P[:,0]*s+P[:,1]*c; k=PPM/4; cv2.polylines(m,[np.c_[DW/2+x*k,DH/2-y*k].astype(np.int32)],True,255,max(1,int(2*r*k)),cv2.LINE_AA); return m.astype(np.float32)/255
class Film:
    def __init__(s): s.dye=Dye(DW,DH); s.i=0
    def adv(s,i):
        while s.i<i:
            s.i+=1; t=s.i/FPS
            if t>HITW: P,r=curve(t); zz,ro=pos(t); a=stage(t); s.dye.step(mask(t,P[::12],r,ro,zz),.006+.045*float(sm(S0-1,S0+2,t))*(1-float(sm(S1-.5,S1+2.5,t))),stir=.05,keep=.9955)
    def frame(s,i,ns=3):
        s.adv(i); t=i/FPS; a=stage(t); w=float(sm(S0+.5,S1+.4,t)); on=float(sm(0,.9,t))
        fl=ramp(FL,w); key=np.array([1.35,1.55,1.80])*(1-w)+np.array([2.05,1.72,1.40])*w; sky=np.array([.30,.40,.54])*(1-w)+np.array([.55,.46,.42])*w
        S=light(d=(-.45,.50,.86),key=key*.92,sky=sky,gr=fl,water=1,fill=np.array([.10,.12,.15])*(1-w)+np.array([.20,.13,.09])*w,sp=.9); O=[]; G=np.zeros((1,)+GSZ,np.float32)
        if t>DROP:
            P,r=curve(t); zz,ro=pos(t); G=grid(P[::7])[None]; S[15]=zz+30 if zz>14 else 0; me=0.30*float(sm(S0-1,S0+3,t)); col=ramp(COL,w); yo=max(0.,(HITW-t)/(HITW-DROP))*190; O=[K(0,yo*.12,yo,zz if t<S0 else 7.4*(1-a)+(r+.6)*a,ro,r,col,mel=me,gi=0)]
        else: O=[K(0,9e3,0,0,0,1,COL[0],gi=0)]
        im,Z=shot(O,G,None,cam((0,-50,520),(0,0,2),PPM*522),S,W,H,ns)
        if t<HITW+.02 and t>DROP: q=max(0.,(HITW-t)/(HITW-DROP)); n=int(18+110*q)|1; kr=np.zeros((n,n),np.float32); cv2.line(kr,(n//2-int(n*.06),0),(n//2+int(n*.06),n-1),1.,1,cv2.LINE_AA); im=cv2.filter2D(im.astype(np.float32),-1,kr/kr.sum()); im=cv2.GaussianBlur(im,(0,0),.6+5*q)
        ring=(0,0,HITW,.42); amp=1.0-.35*float(sm(11,13.5,t))
        d=.80*(1-np.exp(-s.dye.d*1.0)); im=apply(im,t+3,PPM,amp,ring,ca=.36,dye=d,col=ramp(COL,w)*1.05+.02,sheen=(.80,.92,1.) if w<.5 else (1.,.95,.88),sh=.10)
        s8=cv2.resize(np.minimum(im,3).astype(np.float32),(W//8,H//8),interpolation=cv2.INTER_AREA); im=im+cv2.resize(cv2.GaussianBlur(s8,(0,0),9),(W,H),interpolation=cv2.INTER_LINEAR)*.07
        im=grade(im,.74+.10*w); yy=np.linspace(-1,1,H,dtype=np.float32)[:,None]; xx=np.linspace(-1,1,W,dtype=np.float32)[None]; im=im*(1-(.42-.30*w)*np.clip((yy*yy*.8+xx*xx*.6)-.15,0,1))[...,None]; im=im.astype(np.float32)
        put(im,T0,540,1500,float(sm(.5,1.0,t)*(1-sm(2.3,2.8,t))),PALE); put(im,T1,540,1500,float(sm(3.3,3.9,t)*(1-sm(5.6,6.1,t))),PALE); put(im,T2,540,1500,float(sm(8.7,9.4,t)*(1-sm(12.0,12.5,t))),PALE*(1-w)+INK*w if w<.99 else INK)
        for k in range(7): q=float(sm(13.0+.22*k,13.35+.22*k,t)); put(im,IC[k],540+(k-3)*138,430+8*(1-q),q*.92,INK)
        put(im,T3,540,1440,float(sm(14.7,15.4,t)),INK); put(im,T4,545,1610,float(sm(15.2,15.9,t)),INK)
        g=np.random.default_rng(i).random((H//2,W//2)).astype(np.float32); im+=(cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)-.5)[...,None]*.016
        k=float(sm(DUR-.45,DUR-.03,t)); im=im*on; im=im*(1-k)+np.array([.95,.83,.72],np.float32)*k; return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    F=Film(); O=[]
    for t in [float(x) for x in sys.argv[1:]]: a=time.time(); O.append(F.frame(int(t*30),2)); print(t,round(time.time()-a,1),flush=True)
    Image.fromarray(np.concatenate([cv2.resize(o,(360,640),interpolation=cv2.INTER_AREA) for o in O],1)).save('s.png'); np.save('last.npy',np.stack(O))
