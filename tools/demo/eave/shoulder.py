import numpy as np,ctypes,cv2,threading,time,math
L=ctypes.CDLL('/home/claude/eave/q.so'); fp=np.ctypeslib.ndpointer(np.float32,flags='C'); I=ctypes.c_int; L.setb.argtypes=[ctypes.c_float]*2; L.sett.argtypes=[ctypes.c_float]; L.render.argtypes=[fp,I,I,I,I,I,fp]
W,H=720,1280; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); ss=lambda a,b,t:(lambda x:x*x*(3-2*x))(min(1,max(0,(t-a)/(b-a))))
r=np.random.default_rng(4); BK=[(r.uniform(-60,W+60),r.uniform(120,1150),r.uniform(26,62),r.choice(4,p=[.62,.14,.12,.12]),r.uniform(.25,1)) for _ in range(26)]; COL=np.array([[1.,.52,.18],[.35,.55,.60],[.9,.12,.06],[.25,.62,.30]],np.float32)
def bg():
    c=np.ones((H,W,1),np.float32)*np.array([.012,.020,.040],np.float32)*(1.5-(yy/H)[...,None]); 
    for x,y,s,k,a in BK: d=np.hypot(xx-x,yy-y)/s; m=np.clip((1-d)*s/3,0,1)*(.72+.35*np.clip(d,0,1)**4); c+=m[...,None]*COL[k]*a*.20
    return cv2.GaussianBlur(c,(0,0),3)
BG=None
def frame(t,spp=2):
    # t 0..3.5
    global BG
    if BG is None: BG=bg()
    k=t/3.5; e=np.array([-9-1.5*k,-78+4*k,103+1*k]); a=np.array([-11.5,2,91.5]); cm=np.array([*e,*a,1720.],np.float32); L.setb(.12*math.sin(t*1.7),.5); L.sett(t); o=np.zeros((H,W,4),np.float32); J=list(range(0,H,16))
    def w():
        while J:
            try:y=J.pop(0)
            except IndexError:return
            L.render(cm,W,H,y,min(H,y+16),spp,o)
    T=[threading.Thread(target=w) for _ in(0,1)]; [x.start() for x in T]; [x.join() for x in T]
    A=o[...,3:]; im=BG*(1-A)+np.minimum(o[...,:3],4)
    # 右上角虚掉的伞沿
    m=np.zeros((H,W),np.float32); p=np.array([(300+6*k,-40),(352+4*k,120),(470,176),(600,196),(760,190),(760,-60)],np.float32); cv2.fillPoly(m,[p.astype(np.int32)],1.); m=cv2.GaussianBlur(m,(0,0),11)[...,None]; im=im*(1-m)+m*np.array([.10,.010,.007],np.float32)*(1.1-.5*(xx/W)[...,None]+.5*np.clip(1-yy/200,0,1)[...,None])
    return im
R0=[(r.uniform(-40,W*1.0),r.uniform(0,1),r.uniform(1.2,2.4),r.uniform(70,170),r.uniform(.8,2.8)) for _ in range(95)]
def rain(im,t):
    l=np.zeros((H,W,3),np.float32)
    for x,ph,v,ln,w in R0:
        y=((ph+t*v)%1)*(H+300)-200; X=x-y*.05
        if X>330 and y>150 or X>300 and y<150: continue
        near=w>2.2; cv2.line(l,(int(X*16),int(y*16)),(int((X-ln*.05)*16),int((y+ln)*16)),tuple(float(v) for v in np.array([.34,.42,.56])*(.12 if near else .22)*(1.+.9*(X<200))),int(round(w*(1.6 if near else .7)+.3)),cv2.LINE_AA,4)
    im=im+cv2.GaussianBlur(l,(0,0),sigmaX=.9,sigmaY=7)*.95
    # 雨打在肩上溅起来的碎点
    g=np.random.default_rng(int(t*24)+7); 
    for _ in range(16):
        x=g.uniform(70,330); y=436+(330-x)*.42+g.uniform(-34,4); cv2.circle(im,(int(x*16),int(y*16)),int(g.uniform(.8,2.2)*16),tuple(float(v) for v in np.array([.8,.62,.42])*g.uniform(.3,1.)),-1,cv2.LINE_AA,4)
    return im
def tone(im,e=1.5):
    q=cv2.resize(np.minimum(im,4),(W//4,H//4),interpolation=cv2.INTER_AREA); lu=q.mean(2,keepdims=True); im=im+cv2.resize(cv2.GaussianBlur(q*np.clip((lu-.4)/lu.clip(.01),0,1),(0,0),10),(W,H))*.25; im=im*e; im=(im*(2.51*im+.03))/(im*(2.43*im+.59)+.14); return np.clip(im,0,1)**(1/2.2)*(1-.30*np.clip(np.hypot((xx-W/2)/W,(yy-H/2)/H)-.36,0,1)[...,None])
if __name__=='__main__':
    t0=time.time(); f=[tone(rain(frame(t),t)) for t in(.2,3.2)]; print((time.time()-t0)/2); cv2.imwrite('b.png',(np.hstack(f)*255).clip(0,255).astype(np.uint8)[...,::-1])
