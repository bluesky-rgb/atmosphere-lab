from R import *; import sys,time
from PIL import Image
G,r=load(); T=np.load('strip.npy')
sv=lambda im,fn,e=1.: Image.fromarray((grade(im,e)*255+.5).astype(np.uint8)).save(fn,quality=93)
def box(i,x,y,rot,z=12.,dx=0): # 第 i 格（0 是封面）
    return B(x,y,z,rot,30.75,31,12,i/8+.0004,(i+1)/8-.0004,lin('E9E4E1') if i==0 else COL[i-1])
def lineup(W=2400,H=900):
    O=[K(k,(k-3)*71.5,0,r[k]*1.8,0,r[k],COL[k]) for k in range(7)]; return shot(O,G,None,cam((0,-190,640),(0,-7,0),2950),light(),W,H,4)[0]
def packshot(W=2400,H=1500):
    a=.0; O=[]
    for i in range(8):
        if i==1: continue
        O.append(box(i,(i-3.5)*61.6+(0),40,0))
    O[0]=box(0,-3.5*61.6-5,40-3,.05)
    O.append(box(1,-150,-62,-.30)); O.append(K(0,-62,-72,r[0]*1.8,.35,r[0],COL[0])); return shot(O,G,T,cam((60,-430,560),(-4,-14,0),2700),light(d=(-.62,.38,.72)),W,H,4)[0]
if __name__=='__main__':
    t=time.time(); im=packshot(); sv(im,'pack.jpg',.86); print(time.time()-t)
    a=Image.open('lineup.jpg').resize((1600,600)); b=Image.open('pack.jpg').resize((1600,1000)); s=Image.new('RGB',(1600,1600)); s.paste(a,(0,0)); s.paste(b,(0,600)); s.save('s.png')
