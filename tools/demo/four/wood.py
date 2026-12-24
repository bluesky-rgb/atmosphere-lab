import cairocffi as C, numpy as np, math, cv2
from PIL import Image
S=1.5; W,H=1080,1440; rg=np.random.default_rng(5)
IND,RED,YEL,PAP=(.105,.165,.300),(.745,.285,.165),(.945,.690,.375),(.955,.900,.805)
def surf(): s=C.ImageSurface(C.FORMAT_ARGB32,int(W*S),int(H*S)); c=C.Context(s); c.scale(S,S); return s,c
def cut(c,P,w,col,taper=(.25,.75),jit=.9):
    # 刻刀的一刀：两头尖，边缘微抖
    P=np.array(P,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; L=d[-1]; n=max(6,int(L/9)); u=np.linspace(0,L,n); x,y=np.interp(u,d,P[:,0]),np.interp(u,d,P[:,1]); t=u/L; tx,ty=np.gradient(x),np.gradient(y); l=np.hypot(tx,ty)+1e-6; nx,ny=-ty/l,tx/l
    e=np.minimum(1,np.minimum(t/max(taper[0],1e-3),(1-t)/max(1-taper[1],1e-3)))**.75*w/2; j=lambda:rg.normal(0,jit*.33,n)*(e>.6); a,b=e+j(),e+j(); c.set_source_rgb(*col); c.move_to(x[0]+nx[0]*a[0],y[0]+ny[0]*a[0])
    for i in range(1,n): c.line_to(x[i]+nx[i]*a[i],y[i]+ny[i]*a[i])
    for i in range(n-1,-1,-1): c.line_to(x[i]-nx[i]*b[i],y[i]-ny[i]*b[i])
    c.close_path(); c.fill()
def bez(P):
    P=np.array(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(Q)-2):
        t=np.linspace(0,1,14,endpoint=False)[:,None]; a,b,c_,d=Q[i-1:i+3]; o.append(.5*((2*b)+(-a+c_)*t+(2*a-5*b+4*c_-d)*t**2+(-a+3*b-3*c_+d)*t**3))
    return np.vstack(o+[P[-1:]])
def poly(c,P): c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]; c.close_path()
HZ=650
s,c=surf(); c.set_source_rgb(*IND); c.paint()
# 月亮和它周围一圈圈的刀痕
mx,my,mr=715,300,132
for r in np.arange(mr+20,1150,17):
    n=int(5+r/46); a0=rg.uniform(0,6.28)
    for k in range(n):
        a=a0+k*2*math.pi/n+rg.normal(0,.03); sp=2*math.pi/n*rg.uniform(.55,.86); q=np.linspace(a,a+sp,16); P=np.c_[mx+r*np.cos(q),my+r*np.sin(q)]
        if (P[:,0].min()<372 and P[:,1].min()<560) or P[:,1].min()>HZ or rg.random()<min(.62,(r-mr)/900): continue
        P=P[P[:,1]<HZ-6]; 
        if len(P)>4: cut(c,P,max(1.6,6.4-(r-mr)/115),PAP)
c.set_source_rgb(*YEL); c.arc(mx,my,mr,0,7); c.fill()
for k in range(26): y=my-mr+12+k*10; w=math.sqrt(max(0,mr**2-(y-my)**2)); a=mx-w+rg.uniform(4,w*.5+5); cut(c,[(a,y),(a+rg.uniform(20,w*.9+20),y+rg.normal(0,1.5))],2.4,PAP) if k%2 and w>50 else 0
# 水：一刀一刀横着刻
c.rectangle(0,HZ,W,H); c.set_source_rgb(*IND); c.fill()
def water(y0,y1,skip=None,dens=1.):
    y=y0
    while y<y1:
        p=(y-HZ)/(H-HZ); x=rg.uniform(-120,40)
        while x<W:
            L=rg.uniform(60,190)*(1+1.5*p); g=rg.uniform(16,70)*(1+p)/dens; q=np.linspace(0,1,14); am=2+6*p; yy=y+am*np.sin(q*rg.uniform(3,6)+rg.uniform(0,6))
            ref=abs(x+L/2-mx)<(70+150*p)*rg.uniform(.5,1.1); 
            if skip is None or not skip(x+L/2,y): cut(c,np.c_[x+q*L,yy],(2.2+6.5*p)*rg.uniform(.7,1.15),YEL if ref else PAP)
            x+=L+g
        y+=13+17*p
cut(c,[(-20,HZ),(W+20,HZ)],3,PAP,taper=(0,1)); 
UP=bez([(6,0),(-6,60),(-10,120),(8,196),(64,170),(132,158),(190,190),(226,250),(262,246),(306,186),(372,146),(452,130),(548,118),(604,66),(612,18),(598,0)])
def shoe(ox,oy,sc,rot,front):
    c.save(); c.translate(ox,oy); c.rotate(rot); c.scale(sc,-sc)
    # 倒影
    c.save(); c.scale(1,-1); poly(c,UP*[1,.72]); c.clip()
    for y in range(4,190,13): 
        x=rg.uniform(-30,10)
        while x<620: L=rg.uniform(50,170); cut(c,[(x,y),(x+L/2,y+rg.normal(0,3)),(x+L,y)],8*(1-y/260),RED); x+=L+rg.uniform(8,40)*(1+y/80)
    c.restore()
    # 鞋底
    poly(c,np.array([(-8,-20),(-8,10),(616,12),(614,-14),(560,-22)])); c.set_source_rgb(*YEL); c.fill(); 
    poly(c,UP); c.set_source_rgb(*RED); c.fill()
    # 鞋口里面
    IN=bez([(12,190),(64,166),(132,154),(188,186),(222,240),(196,214),(150,196),(80,204),(12,190)]); poly(c,IN); c.set_source_rgb(*IND); c.fill()
    # 暗面与亮面刀痕
    c.save(); poly(c,UP); c.clip()
    for k in range(9): cut(c,bez([(2+k*13,14),(-2+k*13,70),(4+k*14,150-k*5)]),7.5-k*.55,IND,(.05,.35))
    for k in range(13): x=250+k*27; cut(c,bez([(x,6),(x+18,34),(x+34,64-k*1.2)]),6.2-k*.2,IND,(.02,.2))
    for k in range(7): cut(c,bez([(398+k*7,128-k*13),(470+k*6,118-k*13),(560-k*3,96-k*13)]),4.6-k*.4,PAP)
    c.restore()
    for P,w in ((bez([(430,132),(420,80),(446,4)]),6),(bez([(300,190),(268,130),(236,60),(230,4)]),6),(bez([(196,196),(214,120),(206,4)]),0)):
        if w: cut(c,P,w,IND,(.03,.97))
    cut(c,UP[:8],5,IND,(0,1)); cut(c,UP,5.5,IND,(0,1)); cut(c,[(-8,8),(616,10)],5,IND,(0,1)); cut(c,[(-8,-4),(612,-2)],2.4,IND,(0,1))
    for k in range(4):
        a=np.array([252+k*30,232-k*27.]); b=a+[-34,-32]; cut(c,[a+[4,2],b],9,PAP,(.12,.9)); cut(c,[a+[4,2],b+[26,-24]],7,PAP,(.12,.9)) if k<3 else 0
    c.restore(); q=np.array([250,234])*sc; return ox+q[0]*math.cos(rot)+q[1]*math.sin(rot),oy+q[0]*math.sin(rot)-q[1]*math.cos(rot)
def post(x,y0,y1,w):
    c.set_source_rgb(*IND); c.rectangle(x-w/2-7,y0-7,w+14,y1-y0+14); c.fill(); c.set_source_rgb(*YEL); c.rectangle(x-w/2,y0,w,y1-y0); c.fill()
    for k in range(7): xx=x-w/2+6+k*(w-10)/6; cut(c,[(xx,y0+8),(xx+rg.normal(0,2),(y0+y1)/2),(xx+rg.normal(0,2),y1-4)],2.2+k*1.35,IND,(.1,.95))
def rope(P,w=9): B=bez(P); cut(c,B,w+7,IND,(0,1)); cut(c,B,w,PAP,(0,1)); 
water(HZ+16,1010)
post(152,560,1010,74)
B=shoe(420,872,.80,.030,0); 
water(880,980,lambda x,y:not(400<x<930),1.)
rope([(150,690),(230,800),(360,810),(470,740),B])
A=shoe(300,1088,1.06,-.035,1)
for y,x0,x1 in ((1104,240,1000),(1120,280,960)):
    x=x0
    while x<x1: L=rg.uniform(60,150); cut(c,[(x,y),(x+L/2,y+rg.normal(0,4)),(x+L,y)],7,PAP); x+=L+rg.uniform(20,70)
water(1150,1230,lambda x,y:300<x<950 and rg.random()<.75); water(1230,H+10)
rope([(156,720),(190,850),(300,925),(440,900),A],10)
for k in range(4): y=676+k*17; cut(c,[(108,y+5),(152,y+10),(196,y)],17,IND,(.02,.98)); cut(c,[(110,y+5),(152,y+10),(194,y)],10,PAP,(.02,.98))
a=np.ndarray((s.get_height(),s.get_width(),4),np.uint8,s.get_data())[...,:3][...,::-1].astype(np.float32)/255
# 印刷：木纹、压力不匀、一点点没沾上的地方
h,w=a.shape[:2]; n=lambda kx,ky:cv2.resize(rg.random((h//ky+2,w//kx+2)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC); gr=.6*n(220,3)+.4*n(90,2); fl=n(3,3)*.5+n(130,130)*.5; pap=np.array(PAP); d=np.abs(a-pap).sum(2,keepdims=True); ink=np.clip(d*2,0,1); m=np.clip((gr-.70)*1.7,0,.30)+np.clip((fl-.82)*5,0,.8); a=a*(1-(m[...,None]*ink))+pap*(m[...,None]*ink); a+=(n(2,2)-.5)[...,None]*.025
Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save('wood.jpg',quality=92)
