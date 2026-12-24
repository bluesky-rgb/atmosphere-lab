# 主海报：真实的人，木刻的海。鞋系在凳子腿上
import sys; sys.path.insert(0,'/home/claude/dock')
import person,threading; from person import L,np,cv2
from cutlib import *
from PIL import Image,ImageDraw,ImageFont
W,H,HZ=1440,1920,960; F=2200.; D=230.
def ren(spp):
    L.setb(0.,.575); cm=np.array([6,-D,74,-8,0,74,F],np.float32); o=np.zeros((H,W,4),np.float32); J=list(range(0,H,24))
    def w():
        while J:
            try:y=J.pop(0)
            except IndexError:return
            L.render(cm,W,H,y,min(H,y+24),spp,o)
    T=[threading.Thread(target=w) for _ in(0,1)]; [x.start() for x in T]; [x.join() for x in T]; return o
rg=np.random.default_rng(21); U=lambda a,b:rg.uniform(a,b)
MX,MY,MR=372,520,172
def sheet(): return surf(W,H)
s,c=sheet(); c.set_source_rgb(*IND); c.paint()
for r in np.arange(MR+26,1900,24):
    n=int(6+r/58); a0=U(0,6.28)
    for k in range(n):
        if rg.random()<min(.62,(r-MR)/1150): continue
        a=a0+k*2*math.pi/n+rg.normal(0,.03); q=np.linspace(a,a+2*math.pi/n*U(.55,.86),14); P=np.c_[MX+r*np.cos(q),MY+r*np.sin(q)]; m=P.mean(0)
        if P[:,1].max()>HZ-8 or (m[0]>1105 and 150<m[1]<830): continue
        cut(c,P,max(2.2,8.6-(r-MR)/140),PAP,sd=int(U(0,900)))
c.set_source_rgb(*YEL); c.arc(MX,MY,MR,0,7); c.fill()
for k in range(1,30,2): y=-MR+16+k*11.4; w=math.sqrt(max(0,MR**2-y*y)); w>55 and cut(c,[(MX-w+w*.12*(k%5),MY+y),(MX-w+w*.12*(k%5)+w*(.5+.1*(k%4)),MY+y)],3.2,PAP,sd=k)
cut(c,[(-9,HZ),(W+9,HZ)],3,PAP,(0,1))
SX,SY=292,1600                                   # 近的那只鞋
SH=((SX+112,SY-104,.53),(SX,SY,.70))
LEG=(566,1672)
def water(c,y0,y1,front=0):
    y=y0
    while y<y1:
        p=(y-HZ)/(H-HZ); x=U(-90,0)
        while x<W:
            l=U(55,150)*(1+1.4*p); mid=x+l/2; inM=abs(mid-MX)<(60+150*p)*U(.5,1.1); inR=abs(mid-800)<230*U(.6,1.05) and y>1690; hid=any(abs(mid-a)<285*k+l*.3 and b-6<y<b+80*k for a,b,k in SH); q=np.linspace(0,1,12)
            if not(hid and rg.random()<.8) and not(x+l>1075 and y>1762): cut(c,np.c_[x+q*l,y+(2+7*p)*np.sin(q*U(3,6)+U(0,6))*.6],(2.2+7.*p)*U(.7,1.15),YEL if inM and rg.random()<.8 else RED if inR and rg.random()<.62 else PAP,sd=int(U(0,900)))
            x+=l+U(14,60)*(1+p)
        y+=11+19*p
water(c,HZ+12,1640)
def finish(s,alpha=None):
    a=arr(s)[...,:3].astype(np.float32); n=lambda kx,ky,sd:cv2.resize(np.random.default_rng(sd).random((H//ky+2,W//kx+2)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
    g=.6*n(300,3,5)+.4*n(120,2,6); f=n(3,3,1)*.55+n(70,70,2)*.45; pb=np.array(PAP[::-1],np.float32)*255; m=np.clip((g-.70)*1.6,0,.26)+np.clip((f-.80)*6,0,.8); d=np.clip(np.abs(a-pb).sum(2)/200,0,1); qy,qx=np.mgrid[0:H,0:W]; k=np.clip(np.maximum(np.maximum(1140-qx,qx-1390)/50,np.maximum(150-qy,qy-800)/50),.12,1); m=(np.clip(m,0,1)*d*k)[...,None]; return a*(1-m)+pb*m
s.flush(); im=finish(s)
# 人
o=ren(int(sys.argv[1])); A=o[...,3]; col=np.minimum(o[...,:3],5); col=col/np.maximum(A,1e-3)[...,None]; x=col*1.08; x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14); x=np.clip(x,0,1)**(1/2.2)*255
y=np.arange(H,dtype=np.float32); fade=1-np.clip((y-1600)/75,0,1)*.0
# 月光漫到人身后
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); gl=np.exp(-(np.hypot(xx-MX,yy-MY)/430)**2)[...,None]; im=im+gl*np.array([18,42,66],np.float32)*.45*(im<200)
A3=A[...,None]; im=im*(1-A3)+x[...,::-1]*A3
# 前面的水、鞋、缆绳
s2,c=surf(W,H); 
for lx,ly in((610,1690),(978,1698)): # 凳子腿没进水里，外面一圈圈水纹
    c.save(); c.translate(lx,ly+20); c.scale(2.2,1); c.set_source_rgb(*IND); c.arc(0,0,19,0,7); c.fill(); c.restore()
    for r in(24,46,72): 
        for a in(.25,2.0,3.6,5.2): q=np.linspace(a,a+.95,12); cut(c,np.c_[lx+r*1.6*np.cos(q),ly+2+r*.36*np.sin(q)],5.8-r*.035,PAP,sd=int(r+a*9))
water(c,1700,H+30)
E_=[]
for a,b,k in SH:
    c.save(); c.translate(a-304*k,b); c.scale(k,-k); shoe(c); c.restore(); E_.append((a+(256-304)*k,b-214*k))
    for i,(yy_,x0,l) in enumerate([(14,-290,150),(14,-90,190),(16,150,130),(36,-240,230),(37,60,190),(62,-200,170),(63,30,200),(90,-150,240)]): q=np.linspace(0,1,9); cut(c,np.c_[a+(x0+q*l)*k,b+(yy_+3*np.sin(q*5+i))*k],(9-yy_*.055)*k,RED if i%4 else YEL,sd=i)
px,py=626,1480
def rope(P,w): Q=bez(P); cut(c,Q,w+8,IND,(0,1),step=12); cut(c,Q,w,PAP,(0,1),step=12)
for (ex,ey),h,w in zip(E_,(0,22),(9,11)): rope([(px,py+h),(px+(ex-px)*.35,py+h+34),(px+(ex-px)*.7,ey+44),(ex,ey)],w)
for k in range(4): yk=py-8+k*17; cut(c,[(px-27,yk+4),(px,yk+10),(px+27,yk)],17,IND,(.02,.98)); cut(c,[(px-26,yk+4),(px,yk+10),(px+26,yk)],11,PAP,(.02,.98))
s2.flush(); r=arr(s2).astype(np.float32); al=r[...,3:]/255; im=im*(1-al)+r[...,:3]
out=Image.fromarray(im.clip(0,255).astype(np.uint8)[...,::-1]); d=ImageDraw.Draw(out); f=lambda z:ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc',z,index=2); pc=tuple(int(v*255) for v in PAP)
def vert(t,x,y,z,g):
    for i,ch in enumerate(t): d.text((x+(z*.62 if ch in '，。' else 0),y+i*g-(z*.62 if ch in '，。' else 0)),ch,font=f(z),fill=pc)
vert('盐化完之前，',1276,170,84,100); vert('哪儿也不去。',1160,170,84,100)
d.text((1122,1764),'解',font=f(92),fill=pc); d.text((1228,1816),'泡脚浴盐',font=f(36),fill=pc)
out.save('key.png')
