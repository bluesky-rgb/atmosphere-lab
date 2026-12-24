import numpy as np,ctypes,cv2,threading,time,sys
L=ctypes.CDLL('/home/claude/lamp/pt.so'); fp=np.ctypeslib.ndpointer(np.float32,flags='C'); I=ctypes.c_int; f_=ctypes.c_float
L.setnote.argtypes=[fp,I,I]; L.render.argtypes=[fp,I,I,I,I,I,I,f_,f_,fp,fp]; NOTE=np.load('note.npy'); L.setnote(NOTE,NOTE.shape[1],NOTE.shape[0])
EYE=(6,-46,131.5); AT=(-1.6,18,123.2)
def run(W,H,F,spp,passes,ap=.55,save=None):
    cm=np.array([*EYE,*AT,F*W/720],np.float32); o=np.zeros((H,W,3),np.float32); g=np.zeros((H,W,6),np.float32); t0=time.time()
    for k in range(passes):
        J=list(range(0,H,16))
        def w():
            while J:
                try:y=J.pop(0)
                except IndexError:return
                L.render(cm,W,H,y,min(H,y+16),spp,k+11,53.,ap,o,g)
        T=[threading.Thread(target=w) for _ in(0,1)]; [x.start() for x in T]; [x.join() for x in T]
        if save: np.savez(save,o=o/(k+1),g=g/(k+1)); print(k,round(time.time()-t0),flush=True)
    return o/passes,g/passes
def den(o,g,r=4,st=1.):
    # 只抹光，不碰花纹和字
    a=np.maximum(g[...,:3],.03); l=np.log(np.maximum(o/a,1e-3)); n=g[...,3:]; lb=cv2.GaussianBlur(l,(0,0),1.5); S=np.zeros_like(l); Wt=np.zeros(l.shape[:2],np.float32); al=g[...,:3]
    for dy in range(-r,r+1):
        for dx in range(-r,r+1):
            sh=lambda m:np.roll(m,(dy,dx),(0,1)); w=np.exp(-((sh(n)-n)**2).sum(2)*30-((sh(al)-al)**2).sum(2)*25-((sh(lb)-lb)**2).sum(2)*5/st-(dx*dx+dy*dy)/(r*r*.55)); S+=sh(l)*w[...,None]; Wt+=w
    return np.exp(S/Wt[...,None])*a
def grade(c,e=1.):
    H,W=c.shape[:2]; q=cv2.resize(np.minimum(c,6),(W//4,H//4),interpolation=cv2.INTER_AREA); lu=q.mean(2,keepdims=True); hi=q*np.clip((lu-.9)/lu.clip(.01),0,1); c=c+cv2.resize(cv2.GaussianBlur(hi,(0,0),9*W/720),(W,H))*.25; c=c*e; c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14); return np.clip(c,0,1)**(1/2.2)
if __name__=='__main__':
    if sys.argv[1]=='k': t0=time.time(); o,g=run(450,800,1330.,8,1); print(time.time()-t0,o.mean()); cv2.imwrite('p.png',(np.hstack([grade(den(o,g),float(sys.argv[2])),grade(o,float(sys.argv[2]))])*255).astype(np.uint8)[...,::-1])
    else: run(864,1536,1330.,8,int(sys.argv[2]),save='pt.npz')
