# 用新近景换掉 13.4–16.9 秒，其余画面不动
import cv2,subprocess,numpy as np,sys
from film import *
import ptr as pt
z=np.load('pt.npz'); im=pt.grade(pt.den(z['o'],z['g'],5,2.2),1.0).astype(np.float32); im=im+.55*(im*im*(3-2*im)-im); h,w=im.shape[:2]
nz=[cv2.resize(np.pad(np.random.default_rng(70+i).random((32,32)).astype(np.float32),2,mode='wrap'),None,fx=16,fy=16,interpolation=cv2.INTER_CUBIC) for i in range(3)]
yy,xx=np.mgrid[0:H//2,0:W//2].astype(np.float32)
def mist(t):
    # 冷气是往下沉的，顺着搁板前沿滑下来
    f=lambda i,s,ox,oy:cv2.remap(nz[i],((xx*s+ox)%512+32).astype(np.float32),((yy*s*.6+oy)%512+32).astype(np.float32),cv2.INTER_LINEAR)
    a=.6*f(0,.55,t*7,-t*26)+.4*f(1,1.2,-t*9,-t*44); a=np.clip((a-.50)*2.6,0,1); y=yy/(H//2); m=np.clip((y-.50)/.10,0,1)*np.clip((1.02-y)/.45,0,1)+.35*np.clip((y-.18)/.1,0,1)*np.clip((.52-y)/.1,0,1); return cv2.resize(cv2.GaussianBlur((a*m).astype(np.float32),(0,0),5),(W,H))[...,None]
def close2(t):
    u=(t-T4)/(T5-T4); u=u*u*(3-2*u)*.4+u*.6; k=W/w*(1.0+.13*u); cx,cy=w*.42,h*.50; M=np.float32([[k,0,W*.42+u*6-cx*k],[0,k,H*.50-u*10-cy*k]]); M[0,2]=min(0,max(W-w*k,M[0,2])); M[1,2]=min(0,max(H-h*k,M[1,2])); g=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_AREA if k<1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    m=mist(t)*.17; g=g*(1-m)+np.array([.93,.90,.84],np.float32)*m; y,x=np.mgrid[0:H,0:W].astype(np.float32); return g*(1-.30*np.clip(np.hypot((x-W/2)/W,(y-H/2)/H)-.36,0,1)[...,None])
if __name__=='__main__':
    if len(sys.argv)>1: cv2.imwrite('p.png',(np.hstack([close2(13.5),close2(16.8)])*255).clip(0,255).astype(np.uint8)[...,::-1]); sys.exit()
    p=subprocess.Popen('ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 720x1280 -r 30 -i - -i a.wav -map 0:v -map 1:a -c:v libx264 -crf 22 -preset veryfast -pix_fmt yuv420p -vf scale=out_color_matrix=bt709 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 160k -t 21.2 -movflags +faststart f2.mp4'.split(),stdin=subprocess.PIPE)
    c=cv2.VideoCapture('v.mp4'); G=np.random.default_rng(2)
    for i in range(int(TE*FPS)):
        ok,x=c.read(); x=x[...,::-1]; t=i/FPS
        if t>=T4: x=(((close2(t) if t<T5 else frame(t))+(G.random((H,W,1),np.float32)-.5)*.014)*255+.5).clip(0,255).astype(np.uint8)
        p.stdin.write(x.tobytes())
    p.stdin.close(); assert p.wait()==0
