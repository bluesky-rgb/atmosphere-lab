import film; from film import *
W,H=1440,1920; F=4050.; at=(6,0,168); eye=(-34,-600,120); film.W,film.H=W,H
A=dict(mode=0,scroll=205.,ph=3.12,rx=25,tilt=.12,y=0,walk=1,post=0,t=2.31,wet=1); setS(**A); o,z=ren(eye,at,F,W,H,2); c=den(o,z,2.)
c=rainlay(c,z,A,0,eye,at,F,W,H,1.8); film.XX=None
g=er.tone(c,2.1,2.)
lay2=lambda s,x,y,f,sp=0: film.lay(s,x,y,f,sp,W,H)
for m in(lay2('湿的那边是我的。',112,120,FN(142),6),lay2('半边',1090,1752,FN(86),4),lay2('雨伞',1282,1798,FN(40,'Medium','Sans'),4)): g=g*(1-m)+np.array([1.,.94,.83],np.float32)*m
cv2.imwrite('poster.png',(g*255+.5).clip(0,255).astype(np.uint8)[...,::-1])
