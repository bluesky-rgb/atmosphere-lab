# 分镜 5 的草图：背影，肩膀放下来（只是构图示意）
import sys; sys.path.insert(0,'/home/claude/dock')
from cutlib import *
s,c=surf(720,1280); c.set_source_rgb(*IND); c.paint(); r=np.random.default_rng(6)
LX,LY=165,330
for q in range(130,1150,26):
    n=int(5+q/55); a0=r.uniform(0,6)
    for k in range(n):
        if r.random()<min(.7,q/1100): continue
        a=np.linspace(0,1,12)*(6.28/n*.7)+a0+k*6.28/n; P=np.c_[LX+q*np.cos(a),LY+q*np.sin(a)]; cut(c,P,max(1.6,5-q/210),YEL if q<330 else PAP,sd=int(q+k))
c.set_source_rgb(*YEL); c.arc(LX,LY,92,0,7); c.fill()
bg=(.075,.12,.225)
# 凳子、身体、头
B=bez([(218,1010),(196,860),(200,720),(226,640),(300,592),(356,560),(362,500),(440,500),(448,560),(506,594),(584,644),(612,724),(616,862),(596,1010),(410,1036),(218,1010)])
poly(c,B); c.set_source_rgb(*bg); c.fill(); 
H_=bez([(330,430),(324,370),(346,312),(404,290),(462,312),(484,372),(476,436),(452,500),(404,524),(356,500),(330,430)]); poly(c,H_); c.set_source_rgb(*bg); c.fill()
c.save(); poly(c,B); c.clip()
for k in range(16): y=640+k*24; cut(c,bez([(196,y+20),(226+k%3*6,y+4),(270-abs(k-6)*5,y+6)]),8.5-k*.3,YEL if k<9 else PAP,(.02,.25),sd=k)
for k in range(9): cut(c,bez([(300+k*16,650+k*36),(330+k*12,700+k*34),(326+k*12,770+k*28)]),4.4-k*.25,PAP,sd=30+k)
c.restore(); c.save(); poly(c,H_); c.clip()
for k in range(12): cut(c,bez([(326+k*4,420-k*3),(336+k*7,350-k*2),(370+k*8,300)]),4.2-k*.22,YEL if k<5 else PAP,sd=60+k)
c.restore(); cut(c,B[14:58],6,YEL,(.2,.8)); cut(c,H_[2:46],5,YEL,(.2,.8))
c.set_source_rgb(.06,.10,.19); c.rectangle(230,1010,350,34); c.fill(); cut(c,[(230,1010),(580,1010)],6,PAP,(.1,.6))
for x in(262,540): cut(c,[(x,1044),(x-4,1180)],20,(.06,.10,.19),(0,1)); cut(c,[(x-9,1046),(x-13,1178)],3.5,PAP)
for k in range(11): y=1090+k*17; cut(c,[(-10+r.uniform(0,90),y),(r.uniform(260,440),y+2),(r.uniform(520,740),y)],3.2,PAP,sd=90+k)
s.flush(); cv2.imwrite('back.png',arr(s)[...,:3])
