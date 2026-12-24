import numpy as np,ctypes,cv2,threading,time,sys,math
L=ctypes.CDLL('/home/claude/eave/e.so'); fp=np.ctypeslib.ndpointer(np.float32,flags='C'); I=ctypes.c_int; L.sets.argtypes=[fp]; L.render.argtypes=[fp,I,I,I,I,I,fp,fp]
def setS(mode=0,scroll=0,ph=0,rx=0,tilt=0,y=0,walk=1,t=0,lamp=1,post=240,wet=1): L.sets(np.array([mode,scroll,ph,rx,tilt,y,walk,t,lamp,post,wet,0,0,0,0,0],np.float32))
def ren(eye,at,F,W,H,spp):
    cm=np.array([*eye,*at,F],np.float32); o=np.zeros((H,W,3),np.float32); z=np.zeros((H,W,2),np.float32); J=list(range(0,H,16))
    def w():
        while J:
            try:y=J.pop(0)
            except IndexError:return
            L.render(cm,W,H,y,min(H,y+16),spp,o,z)
    T=[threading.Thread(target=w) for _ in(0,1)]; [x.start() for x in T]; [x.join() for x in T]; return o,z
def den(o,z,sc=1.):
    # 只抹湿地上的反光颗粒，竖着抹多一点
    g=(z[...,1]==1).astype(np.float32); m=cv2.GaussianBlur(g,(0,0),1.2)[...,None]*g[...,None]; w=cv2.GaussianBlur(g,(0,0),sigmaX=1.0*sc,sigmaY=2.6*sc)[...,None]+1e-3; b=cv2.GaussianBlur(np.minimum(o,2.5)*g[...,None],(0,0),sigmaX=1.0*sc,sigmaY=2.6*sc)/w; return o*(1-m*.85)+b*m*.85
def tone(c,e=2.0,sc=1.):
    H,W=c.shape[:2]; q=cv2.resize(np.minimum(c,5),(W//4,H//4),interpolation=cv2.INTER_AREA); lu=q.mean(2,keepdims=True); hi=q*np.clip((lu-.32)/lu.clip(.01),0,1); c=c+cv2.resize(cv2.GaussianBlur(hi,(0,0),4*sc)*.35+cv2.GaussianBlur(hi,(0,0),20*sc)*.45,(W,H),interpolation=cv2.INTER_CUBIC)*.5
    c=c*e; c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14); c=np.clip(c,0,1)**(1/2.2); y,x=np.mgrid[0:H,0:W].astype(np.float32); return c*(1-.36*np.clip(np.hypot((x-W/2)/W,(y-H/2)/H)-.34,0,1)[...,None])
EYE,AT,FF=(-34,-600,120),(4,0,150),1800.
if __name__=='__main__':
    im=[]
    for kw in(dict(mode=0,ph=.3,rx=0),dict(mode=0,ph=.0,walk=0,rx=22,tilt=.10),dict(mode=1,ph=0,walk=0,rx=22,tilt=.10)):
        t0=time.time(); setS(**kw,t=1.3,scroll=60); o,z=ren(EYE,AT,FF,720,1280,1); print(time.time()-t0); im.append(tone(den(o,z)))
    cv2.imwrite('a.png',(np.hstack(im)*255).clip(0,255).astype(np.uint8)[...,::-1])
