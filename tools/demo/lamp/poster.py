from film import *
import sys
W,H=1440,1920; F=2950.; at=(20,0,121); y=-190; sp=int(sys.argv[1])
import film; film.AT=at
setS(0,1.75,pathx(y),y,.26,0,round((y-Y0)/STEP),y-3,y0=Y0); o=ren(EYE,at,F,W,H,sp,16)
import lampr
c=shadec(o,5.,W,H,1.9,hz=proj((0,1e6,EYE[2]),EYE,at,F,W,H)[1])+SN.lay(4.2,W,H,F,o[...,8],1.,.75)
g=tone(c,1.22,sc=2.,bl=.15)
def lay2(s,x,y,f,sp=0):
    im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im)
    for ch in s: d.text((x,y),ch,font=f,fill=255); x+=f.getlength(ch)+sp
    return np.asarray(im,np.float32)[...,None]/255
for j,m in enumerate((lay2('给你留了灯。',110,128,FN(150),8),lay2('多晚回来，开门就亮。',118,338,FN(52,'Medium','Sans'),4),lay2('留灯',1090,1756,FN(84),4),lay2('冰箱',1282,1800,FN(40,'Medium','Sans'),4))): g=g*(1-m)+np.array([1.,.93,.80] if j<2 else [.10,.14,.27],np.float32)*m
cv2.imwrite('poster.png',(g*255+.5).clip(0,255).astype(np.uint8)[...,::-1])
