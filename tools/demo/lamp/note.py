# 便条：手写字用 Long Cang（OFL）
from fontTools.ttLib import TTFont
import glob,io
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
F={}
for d in('long-cang','lxgw-wenkai'):
    F[d]=[]
    for f in sorted(glob.glob(f'f_fontsource-{d}*/package/files/*400-normal.woff')):
        t=TTFont(f); c=set(t.getBestCmap()); F[d].append((c,f))
def font(ch,z):
    for d in F:
        for c,p in F[d]:
            if ord(ch) in c: t=TTFont(p); t.flavor=None; b=io.BytesIO(); t.save(b); b.seek(0); return ImageFont.truetype(b,z if d=='long-cang' else int(z*.88)),d
r=np.random.default_rng(2); W,H=1100,1080; im=Image.new('RGB',(W,H),(250,214,96)); d=ImageDraw.Draw(im)
for i,(s,y,z) in enumerate((('饭给你留了',235,205),('热两分钟再吃',545,172))):
    x=66
    for ch in s: f,k=font(ch,z); d.text((x,y+int(r.integers(-9,9))),ch,font=f,fill=(28,40,84),stroke_width=2,stroke_fill=(28,40,84)); x+=z*.96
d.line([(560,196),(552,78)],fill=(28,40,84),width=12); d.line([(505,130),(552,72),(602,133)],fill=(28,40,84),width=12,joint='curve')
im=im.filter(ImageFilter.GaussianBlur(1.2)); a=np.asarray(im,np.float32)/255; a=a*(np.linspace(.86,1.02,H)[:,None,None]**.6); im.save('note.png'); np.save('note.npy',np.ascontiguousarray(np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).astype(np.float32)))
