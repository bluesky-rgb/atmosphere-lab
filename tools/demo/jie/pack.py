# 线稿、包装贴图、展开图用的矢量路径
import numpy as np, math, json
from PIL import Image, ImageDraw, ImageFont
from knots import knot
from R import HEX, lin
F='/usr/share/fonts/opentype/noto/NotoSerifCJK-%s.ttc'
def font(w,s): return ImageFont.truetype(F%w,s,index=2)
DAY='一二三四五六日'; NC=[7,6,5,4,3,1,0]; NW='七六五四三一零'
def segs(k,gap=1.75):
    # 返回若干段折线：在下面经过的地方断开
    p,z,r,X,ev,ok=knot(k); n=len(p)
    if not ev: return [np.vstack([p,p[:1]])]
    d=np.hypot(*(np.roll(p,-1,0)-p).T); s=np.r_[0,np.cumsum(d)]; L=s[-1]; g=gap*3.0
    un=[e[0] for i,e in enumerate(ev) if i%2==1]; us=sorted(np.interp(un,np.arange(n+1),s)); out=[]
    for a,b in zip(us,us[1:]+[us[0]+L]):
        q=np.linspace(a+g,b-g,90)%L; out.append(np.c_[np.interp(q,s,np.r_[p[:,0],p[0,0]]),np.interp(q,s,np.r_[p[:,1],p[0,1]])])
    return out
def svg(k,scale=1.,dec=1):
    ds=[]
    for q in segs(k):
        m=np.r_[[True],np.hypot(*np.diff(q,axis=0).T)>1e-6]; q=q[m][::2] if len(q)<=90 else q[::12]; 
        if NC[k]==0: q=np.c_[23*np.cos(np.linspace(0,2*np.pi,60)),23*np.sin(np.linspace(0,2*np.pi,60))]
        ds.append('M'+' L'.join('%.*f %.*f'%(dec,x*scale,dec,-y*scale) for x,y in q)+('Z' if NC[k]==0 else ''))
    return ' '.join(ds)
def cell(k,px,st=2.1,ink=(250,244,236)):
    S=3; im=Image.new('RGB',(px*S,px*S),'#'+HEX[k]); d=ImageDraw.Draw(im); u=px*S/62.; c=px*S/2
    for q in segs(k):
        P=[(c+x*u*.66,c*.90-y*u*.66) for x,y in q]
        for a,b in zip(P,P[1:]): d.line([a,b],fill=ink,width=int(st*u))
        for a in P: d.ellipse([a[0]-st*u/2,a[1]-st*u/2,a[0]+st*u/2,a[1]+st*u/2],fill=ink)
    f=font('SemiBold',int(6.6*u)); d.text((4.6*u,50*u),'周'+DAY[k],font=f,fill=ink if k<4 else '#3E1D10'); t=NW[k]+('结' if k<5 else '结'); 
    return im.resize((px,px),Image.LANCZOS)
def strip(px=620):
    W=Image.new('RGB',(px*8,px),'#E9E4E1'); d=ImageDraw.Draw(W); u=px/62.; ink='#27303F'
    d.text((5*u,7*u),'解',font=font('SemiBold',int(27*u)),fill=ink); d.text((5.2*u,41.5*u),'一周七结',font=font('Medium',int(6.2*u)),fill=ink); d.text((5.2*u,50*u),'泡脚浴盐',font=font('Medium',int(6.2*u)),fill=ink)
    for k in range(7): W.paste(cell(k,px),((k+1)*px,0))
    return W
if __name__=='__main__':
    s=strip(); s.save('strip.png'); a=np.asarray(s,np.float32)/255; a=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).astype(np.float32); np.save('strip.npy',a); json.dump({k:svg(k) for k in range(7)},open('svg.json','w')); print({k:len(svg(k)) for k in range(7)}); s.resize((1984,248)).save('s2.png')
