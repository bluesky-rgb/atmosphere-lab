import numpy as np, cv2, math
from PIL import Image
S=1.5; W,H=int(1080*S),int(1440*S); rg=np.random.default_rng(12); Y,X=np.mgrid[0:H,0:W].astype(np.float32); 
def n2(kx,ky=None): ky=ky or kx; return cv2.resize(rg.random((int(H//ky)+3,int(W//kx)+3)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
def fbm1(n,rough=.55,base=3):
    x=np.linspace(0,1,n); y=np.zeros(n); a=1.; f=base
    for o in range(8): p=rg.random(int(f)+3); y+=a*(np.interp(x*f,np.arange(len(p)),p)-.5) if o>3 else a*(np.interp(x*f+0,np.arange(len(p)),p)-.5); a*=rough; f*=2.05
    return y
ink=np.zeros((H,W),np.float32); wash=n2(260)*.5+n2(90)*.3+n2(24)*.2; wash=(wash-.5)
# 热气：从盆口往上，绕成一条 S，山从它两边让开
def path(y): u=np.clip((1130*S-y)/(1130*S),0,1); return (540+150*np.sin(u*5.2+.2)*u**.7+60*np.sin(u*11)*u)*S
u=np.clip((1140*S-Y)/(1140*S),0,1); wd=(34+190*u**1.1)*S; steam=np.exp(-((X-path(Y)+wash*150*S*u)/wd)**2)*(Y<1150*S); steam=np.clip(steam*(1.05-.25*u),0,1)
# 每层几座山：位置、高、宽都不一样；近处压得重，远处只剩影子
def ridge(pk,rough,seed):
    r=np.random.default_rng(seed); x=np.arange(W)/S; h=np.zeros(W)
    for (c,hh,wl,wr) in pk: d=(x-c)/np.where(x<c,wl,wr); h=np.maximum(h,hh*np.exp(-np.abs(d)**1.25))
    n=np.zeros(W); f,a=5.,1.
    for o in range(9): p=r.random(int(f)+4); n+=a*(np.interp(np.arange(W)/W*f,np.arange(len(p)),p)-.5); f*=2.1; a*=.60
    return h+n*rough*(.25+h/260.)
LY=[(430,[(800,300,150,230),(1010,210,120,200),(180,120,200,160)],52,.20),(560,[(905,330,95,150),(700,190,90,120),(80,170,150,120)],62,.36),(740,[(985,330,130,200),(230,250,130,110),(60,190,120,90)],66,.52),(930,[(120,330,170,140),(1040,250,170,120),(330,120,90,90)],62,.82)]
for i,(b,pk,ro,dk) in enumerate(LY):
    top=(b-ridge(pk,ro,30+i))*S; d=(Y-top[None])/S; m=np.clip(d*1.0,0,1)
    wx=(n2(70)-.5)*46*S; wy=(n2(110)-.5)*30*S; t=cv2.remap(n2(4.5,30),X+wx,Y+wy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); t2=cv2.remap(n2(15,64),X+wx,Y+wy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    # 披麻皴：一笔一笔顺着山势往下披
    cm=np.zeros((H,W),np.float32); r=np.random.default_rng(70+i); hh=(b*S-top)/S; g=np.gradient(cv2.GaussianBlur(top[None].astype(np.float32),(0,0),7)[0])
    for _ in range(int(2600-250*i)):
        x0=r.uniform(0,W-1); k=int(x0); hz=hh[k]
        if r.random()>.10+hz/230.: continue
        y0=top[k]+abs(r.normal(0,1))*(16+hz*.42)*S; ln=r.uniform(16,52)*S*(.7+hz/330); sg=np.clip(g[k],-1.6,1.6); ang=math.atan2(1.,sg*.42 if False else -0.0)+0.; dx=np.clip(sg,-1.3,1.3)*.38; q=np.linspace(0,1,9); cv=r.normal(0,.10)
        xs=x0+ln*(dx*q+cv*q*q); ys=y0+ln*q; al=r.uniform(.25,.95); wv=r.uniform(1.3,3.6)*S*np.sin(np.pi*np.clip(q*.92+.06,0,1))**.6
        for a in range(8): cv2.line(cm,(int(xs[a]*8),int(ys[a]*8)),(int(xs[a+1]*8),int(ys[a+1]*8)),float(al),max(1,int(round(wv[a]*.62))),cv2.LINE_AA,3)
    cm=cv2.GaussianBlur(cm,(0,0),.9)*np.clip(1.25-1.1*np.clip((n2(3,14)-.45)*2,0,1),0,1)
    dp=np.clip(d,0,None); reach=(58+20*i)*(.55+1.1*n2(170)); fall=np.exp(-(dp/reach)**1.15); cun=cm
    edge=np.exp(-dp/(4+1.6*i))*(.25+.9*np.clip((n2(34)-.25)*1.7,0,1)); body=fall*(.36+.7*wash)+.78*cun*np.clip(fall*1.5+.12,0,1)*(dp<330-0*i)+.42*edge
    dots=np.clip((n2(5.5,4)-.80)*8,0,1)*np.exp(-((dp-8)/13)**2)*(n2(60)>.5)*.6   # 山头的苔点
    lay=m*np.clip(dk*(body+dots),0,1)*(1-.95*steam**.7); ink=ink*(1-m*(.80*fall+.12))*(1)+lay
# 远处几只鸟、近处的岸不画，留白
def stroke(P,w,dk,dry=.25,sd=0):
    P=np.array(P,float)*S; q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(q)-2):
        t=np.linspace(0,1,40,endpoint=False)[:,None]; a,b,c,d=q[i-1:i+3]; o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t**2+(-a+3*b-3*c+d)*t**3))
    o=np.vstack(o+[P[-1:]]); k=np.linspace(0,1,len(o)); wv=np.interp(k,np.linspace(0,1,len(w)),w)*S; m=np.zeros((H,W),np.float32); 
    for (x,y),r in zip(o,wv): cv2.circle(m,(int(x*8),int(y*8)),max(1,int(r*4*(1+rg.normal(0,.05)))),1.,-1,cv2.LINE_AA,3)
    m=cv2.GaussianBlur(m,(0,0),.7*S); tex=np.clip(1-dry*np.clip((n2(3,22)-.45)*4,0,1),0,1); return m*dk*tex
# 盆：两笔，一笔口沿一笔底
cx,cy=540,1165
a=np.linspace(.25,6.28+.05,26); 
for add in (stroke([(cx+118*math.cos(t),cy+27*math.sin(t)) for t in a],[2,6,7,4,3,6,8,5,2],.92),stroke([(cx-117,cy+4),(cx-104,cy+48),(cx-78,cy+66),(cx,cy+73),(cx+78,cy+66),(cx+104,cy+48),(cx+117,cy+4)],[4,9,11,10,12,8,3],.95,.35),stroke([(cx-96,cy+34),(cx,cy+48),(cx+98,cy+32)],[1,3.4,1],.55)): ink=np.maximum(ink,add)
# 盆里也有山：倒影淡淡一层
# 人：坐在盆边，只用几笔
bx,by=cx+168,cy-4
fig=[stroke([(bx+12,by-168),(bx+14,by-166)],[31,31],.90,.12),   # 头
 stroke([(bx+14,by-146),(bx+40,by-112),(bx+52,by-60),(bx+40,by-14)],[20,46,50,40],.80,.35), # 背
 stroke([(bx+36,by-20),(bx-10,by-34),(bx-52,by-32)],[36,30,22],.86,.3),  # 大腿
 stroke([(bx-54,by-34),(bx-62,by-8),(bx-72,by+10)],[18,13,10],.80,.2), # 小腿伸进盆
 stroke([(bx+22,by-116),(bx-6,by-78),(bx-30,by-50)],[15,13,9],.95,.2), # 手臂搭在膝上
 stroke([(bx+2,by+8),(bx+66,by+6)],[8,9],.9,.4), stroke([(bx+10,by+8),(bx+4,by+66)],[6,5],.85), stroke([(bx+60,by+8),(bx+66,by+68)],[6,5],.85), # 凳
 stroke([(bx+112,by+66),(bx+136,by+63),(bx+158,by+69)],[15,14,8],.92,.10), stroke([(bx+142,by+84),(bx+166,by+81),(bx+190,by+87)],[15,14,8],.92,.10), stroke([(bx+110,by+58),(bx+114,by+66)],[9,9],.92,.1), stroke([(bx+140,by+76),(bx+144,by+84)],[9,9],.92,.1)] # 脱下的鞋
for f in fig: ink=np.maximum(ink,f)
ink=np.maximum(ink,stroke([(cx-250,cy+92),(cx-90,cy+98),(cx+120,cy+94),(cx+400,cy+99)],[2,9,7,1],.20,.7))
for (x,y,k) in ((250,300,1.),(290,282,.8),(322,306,.7)): ink=np.maximum(ink,stroke([(x-15*k,y-7*k),(x-6*k,y-9*k),(x,y),(x+7*k,y-10*k),(x+16*k,y-8*k)],[1,3.4*k,3,3.4*k,1],.75))
# 一路走来的脚印：远处小而淡，近处大而深
tr=np.array([(905,262),(850,330),(820,420),(760,505),(640,560),(500,612),(430,690),(500,762),(640,800),(760,862),(868,948),(930,1040),(945,1130),(900,1200)],float); q=np.vstack([2*tr[0]-tr[1],tr,2*tr[-1]-tr[-2]]); C=[]
for i in range(1,len(q)-2):
    t=np.linspace(0,1,40,endpoint=False)[:,None]; a_,b_,c_,d_=q[i-1:i+3]; C.append(.5*((2*b_)+(-a_+c_)*t+(2*a_-5*b_+4*c_-d_)*t**2+(-a_+3*b_-3*c_+d_)*t**3))
C=np.vstack(C); sL=np.r_[0,np.cumsum(np.hypot(*np.diff(C,axis=0).T))]; pos=0.; k=0; ft=np.zeros((H,W),np.float32)
while pos<sL[-1]-6:
    x,y=np.interp(pos,sL,C[:,0]),np.interp(pos,sL,C[:,1]); x2,y2=np.interp(pos+4,sL,C[:,0]),np.interp(pos+4,sL,C[:,1]); f=np.clip((y-240)/960,0,1); r=1.3+5.2*f**1.5; an=math.atan2(y2-y,x2-x); sd=(1 if k%2 else -1)*r*1.05; cv2.ellipse(ft,(int((x-math.sin(an)*sd)*S*8),int((y+math.cos(an)*sd)*S*8)),(int(r*1.55*S*8),int(r*.72*S*8)),math.degrees(an),0,360,float(.30+.55*f),-1,cv2.LINE_AA,3); pos+=r*3.3+2.5; k+=1
ink=np.maximum(ink,ft*np.clip(1.15-.6*n2(5,9),0,1))
ink=np.clip(ink,0,1); ink=cv2.GaussianBlur(ink,(0,0),.8); pap=np.array([.945,.925,.880]); fib=(n2(2)*.5+n2(60,4)*.3+n2(4,60)*.2-.5); base=pap*(1+fib[...,None]*.055); col=np.array([.085,.10,.125]); T=np.clip(ink*(1+.25*fib),0,1)[...,None]; im=base*(1-T)+col*T
# 水面一点暖：全画唯一的颜色
m=np.zeros((H,W),np.float32); cv2.ellipse(m,(int(cx*S),int(cy*S)),(int(108*S),int(21*S)),0,0,360,1.,-1,cv2.LINE_AA); m=cv2.GaussianBlur(m,(0,0),3)*(.75+.5*(wash+.0)); im=im*(1-.86*m[...,None])+np.array([.90,.50,.24])*.86*m[...,None]
g=cv2.GaussianBlur(m,(0,0),60)*.55*(Y<cy*S); im=im*(1-g[...,None])+np.array([.96,.70,.46])*g[...,None]
Image.fromarray((np.clip(im,0,1)*255+.5).astype(np.uint8)).save('ink.jpg',quality=92)
