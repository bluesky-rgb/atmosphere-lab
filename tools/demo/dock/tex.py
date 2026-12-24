# 包装贴图：盒身是夜里的水，盒盖是那只红鞋
from cutlib import *
from PIL import Image,ImageDraw,ImageFont
rg=np.random.default_rng(8); S=6
def F(w,s,serif=1): return ImageFont.truetype('/usr/share/fonts/opentype/noto/Noto%sCJK-%s.ttc'%('Serif' if serif else 'Sans',w),s,index=2)
def fin(s): a=arr(s)[...,:3][...,::-1].astype(np.float32)/255; h,w=a.shape[:2]; n=lambda kx,ky:cv2.resize(rg.random((h//ky+2,w//kx+2)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC); m=np.clip((.6*n(160,3)+.4*n(70,2)-.74)*1.3,0,.2)[...,None]; return Image.fromarray(((a*(1-m)+np.array(PAP,np.float32)*m).clip(0,1)*255+.5).astype(np.uint8))
def sea(W,H,skip=None):
    s,c=surf(W,H,S); c.set_source_rgb(*IND); c.paint(); y=3.; k=0
    while y<H:
        x=rg.uniform(-20,4); p=y/H
        while x<W:
            L=rg.uniform(12,34); q=np.linspace(0,1,14); yy=y+.7*np.sin(q*rg.uniform(3,6)+rg.uniform(0,6)); k+=1
            if not(skip and skip(x,x+L,y)): cut(c,np.c_[x+q*L,yy],(.55+.75*p)*rg.uniform(.7,1.2),YEL if rg.random()<.06 else PAP,jit=.12,sd=k,step=1.6)
            x+=L+rg.uniform(3,12)
        y+=2.7+1.6*p
    return s
Wx,Wy,HB=222,130,66; Lx,Ly,LH=228,136,22
fin(sea(Wx,HB)).save('t_side.png')
# 鞋盒端头那张标签
im=fin(sea(Wy,HB)); d=ImageDraw.Draw(im); u=S; X0,Y0,X1,Y1=[v*u for v in(20,24.5,110,60.5)]; pc=tuple(int(v*255) for v in PAP); ic=tuple(int(v*255) for v in IND); rc=tuple(int(v*255) for v in RED)
d.rectangle([X0,Y0,X1,Y1],fill=pc); f=F('Bold',int(4.7*u),0); g=F('Medium',int(4.7*u),0)
for i,(a,b) in enumerate((('款式','靠岸'),('颜色','海盐白'),('数量','8 双'))): y=Y0+(3.2+i*10.2)*u; d.text((X0+5*u,y),a,font=g,fill=ic); d.text((X0+20*u,y),b,font=f,fill=ic); d.line([X0+5*u,y+8.2*u,X0+46*u,y+8.2*u],fill=ic,width=2) if i<2 else 0
d.rectangle([X0+52*u,Y0,X1,Y1],fill=rc); d.text((X0+57*u,Y0+3.2*u),'尺码',font=g,fill=pc); d.text((X0+57*u,Y0+9*u),'今天',font=F('Black',int(14*u),0),fill=pc); d.text((X0+57*u,Y0+27.5*u),'走到这儿就行',font=F('Medium',int(4.*u),0),fill=pc)
im.save('t_end.png')
# 盖顶
s,c=surf(Lx,Ly,S); c.set_source_rgb(*RED); c.paint()
for sg in(-1,1):
    for k in range(46): x=2+k*5+rg.normal(0,.5); L=rg.uniform(9,17); y=0 if sg<0 else Ly; (sg>0 and x<68) or cut(c,[(x,y),(x+2.5,y-sg*L*.5),(x+5.5,y-sg*L)],1.7,IND,(.02,.2),jit=.12,sd=k,step=1.5)
for sg in(-1,1):
    for k in range(7): cut(c,bez([(130+k*4,Ly/2+sg*(38+k*2.6)),(170,Ly/2+sg*(41+k*2.6)),(212-k*3,Ly/2+sg*(38+k*2.6))]),.95,PAP,jit=.1,sd=k,step=2)
EY=[(66+i*24,Ly/2+sg*19) for i in range(4) for sg in(-1,1)]
c.set_source_rgb(*IND); poly(c,bez([(52,Ly/2),(60,Ly/2-10),(100,Ly/2-11),(152,Ly/2-13),(160,Ly/2),(152,Ly/2+13),(100,Ly/2+11),(60,Ly/2+10),(52,Ly/2)])); c.fill()
for x,y in EY: c.set_source_rgb(*YEL); c.arc(x,y,4.1,0,7); c.fill(); c.set_source_rgb(.05,.07,.12); c.arc(x,y,2.4,0,7); c.fill()
im=fin(s); d=ImageDraw.Draw(im); t=Image.new('L',(60*u,40*u),0); e=ImageDraw.Draw(t); e.text((2*u,0),'解',font=F('Bold',int(25*u)),fill=255); e.text((31*u,17.5*u),'泡脚浴盐',font=F('Bold',int(5.6*u)),fill=255); im.paste(pc,(int(8*u),int((Ly-46)*u)),t); im.save('t_top.png')
# 盖侧：红帮 + 一道黄鞋底
for n,w in(('t_ls',Lx),('t_le',Ly)):
    s,c=surf(w,LH,S); c.set_source_rgb(*RED); c.paint()
    for k in range(int(w/4.6)): x=1+k*4.6+rg.normal(0,.5); cut(c,[(x,LH-5),(x+2,LH-9),(x+4.5,LH-5-rg.uniform(7,13))],1.5,IND,(.02,.2),jit=.12,sd=k,step=1.2)
    c.set_source_rgb(*YEL); c.rectangle(0,LH-5,w,5); c.fill(); cut(c,[(-3,LH-5),(w+3,LH-5)],.9,IND,(0,1),jit=.1,step=3); cut(c,[(-3,LH-2),(w+3,LH-2)],.4,IND,(0,1),jit=.1,step=3); fin(s).save(n+'.png')
W=[Image.open(n+'.png') for n in('t_top','t_side','t_end','t_ls','t_le')]; P=Image.new('RGB',(1400,2100),'#888'); y=0
for i in W: P.paste(i,(10,y+10)); y+=i.height+12
P.crop((0,0,1400,y+20)).resize((900,int((y+20)*900/1400))).save('tp.png')
for i,n in zip(W,('top','side','end','ls','le')): a=np.asarray(i,np.float32)/255; np.save(n+'.npy',np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).astype(np.float32))
