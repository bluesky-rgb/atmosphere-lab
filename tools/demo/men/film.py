import numpy as np, ctypes, cv2, sys, math, os, time
from PIL import Image
W,H,FPS,DUR=1080,1920,30,23.0
HERE=os.path.dirname(os.path.abspath(__file__)); L_=ctypes.CDLL(HERE+'/r.so'); f=np.ctypeslib.ndpointer(np.float32,flags='C'); i_=ctypes.c_int; fl=ctypes.c_float
L_.render.argtypes=[f,f,i_,f,f,i_,i_,fl,fl,f,f]; L_.shadow.argtypes=[f,i_,f]; L_.height.argtypes=[f,i_]
cl=lambda x,a=0,b=1:np.clip(x,a,b)
def sm(a,b,x): x=cl((x-a)/(b-a)); return x*x*(3-2*x)
TR=np.load(HERE+'/traj.npy',mmap_mode='r'); M=np.load(HERE+'/meta.npz'); N=TR.shape[1]; RF=M['ref']; RN=np.ascontiguousarray(M['rnd'],np.float32); size,slim,late=M['size'],M['slim'],M['late']; BEND=RN[:,1]-.3
WATER0,LIDC,FIRE,OPEN=5.5,7.3,8.25,13.2
def dims(t): k=sm(8.2+late*.6,11.4+late,t); return 1.0*size/slim**.5*(1+.40*k),3.3*size*slim*(1+.42*k)
def ells(t):
    x=min(t*120,len(TR)-2); a=int(x); q=x-a; P=TR[a]*(1-q)+TR[a+1]*q if TR[a,0,0]<5e3 or 1 else TR[a]; P=np.where((TR[a]>5e3)|(TR[a+1]>5e3),1e4,P).astype(np.float64)
    c=(P[:,:3]+P[:,3:])/2; u=P[:,3:]-P[:,:3]; u=np.where(np.abs(u).sum(1,keepdims=True)<1e-6,[1,0,0],u); u/=np.linalg.norm(u,axis=1,keepdims=True); w=RF-(RF*u).sum(1,keepdims=True)*u; w/=np.linalg.norm(w,axis=1,keepdims=True); r,l=dims(t)
    A=(l/2+r)*1.02; k=sm(8.2+late*.6,11.4+late,t); b=r*(1.10+.10*k); q3=r*(.99+.07*k); be=(.03+.10*BEND)*(1+.3*k); o=np.empty((len(c)*2,12),np.float32)
    for h,sg in enumerate((-1.,1.)):
        ca,sa=np.cos(be*sg)[:,None],np.sin(be*sg)[:,None]; u2=u*ca+w*sa; w2=w*ca-u*sa; o[h::2]=np.c_[c+u*(A*.16*sg)[:,None]+w*(A*be*.10)[:,None],u2,w2,A*.84,b,q3]
    return np.ascontiguousarray(o)
def warm(t): return float(sm(FIRE,12.5,t)*.35+.65*sm(OPEN-.1,OPEN+1.4,t))
def cam(t):
    # 贴着锅底开始，跟着米面慢慢抬高，掀盖后退到能看见整口锅
    top=np.interp(t,[0,2.4,5.2,9,12.5,23],[0,0,12,12,34,35]); wmm=np.interp(t,[0,2.4,5.2,7.5,13,23],[38,41,54,56,54,54]); e=float(sm(OPEN-.05,OPEN+3.0,t)); wmm=wmm*(1-e)+(150+4*sm(16,23,t))*e
    tx=0*(1-e); ty=(3+0*t)*(1-e)+(-38)*e; tz=top*(1-e)+20*e; th=.42*(1-e)+.62*e-.05*math.sin(t*.2); fo=2600.; D=fo*wmm/W
    c=np.array([tx+.5*math.sin(t*.5),ty-D*math.sin(th),tz+D*math.cos(th)]); d=np.array([tx,ty,tz])-c; return np.r_[c,d/np.linalg.norm(d),fo].astype(np.float32),D
def lights(t):
    k=float(sm(OPEN-.1,OPEN+1.3,t)); fk=1+.07*math.sin(t*13)+.05*math.sin(t*21.7+1); on=float(sm(0,.8,t))
    cold=np.array([.62,.80,1.12])*1.25; wm=np.array([1.27,1.04,.82])*1.28; em=float(sm(FIRE+.2,FIRE+2,t)); cold=cold*(1-em)*float(t<FIRE)+np.array([1.0,.69,.44])*(.26+.95*float(sm(9,12.8,t)))*(1+.05*math.sin(t*13)+.03*math.sin(t*21.7))*em; key=(cold*(1-k)+wm*k)*on; sk=(np.array([.075,.105,.16])*(1-k)*(1-em)*(1. if t<FIRE else .06)+np.array([.37,.295,.245])*k)*on
    g=float(sm(FIRE,FIRE+1.6,t)); cook=float(sm(FIRE+.3,12.6,t)); fi=np.array([1.0,.40,.13])*(.16*g*(.45+.75*cook))*(1-k)*fk+np.array([.10,.05,.02])*k
    sk=sk+np.array([.16,.07,.028])*g*(.4+.6*cook)*(1-k)*fk
    e2=float(sm(FIRE-.1,FIRE+.1,t)); ld=np.array([-.62,.55,.72])*(1-e2)+np.array([.58,.62,.66])*e2
    lp,lo=-80+165*float(sm(LIDC,LIDC+.75,t)),float(LIDC<t<FIRE)
    hw=17.2*float(sm(WATER0,WATER0+1.35,t))*(1-sm(8.8,11.3,t)); amp=1+1.6*float(sm(WATER0,WATER0+.3,t)*(1-sm(6.8,7.6,t)))+.7*float(sm(8.6,9.4,t))
    ck=float(sm(8.6,12.3,t)); wet=float(sm(WATER0+.2,WATER0+1,t)); return np.r_[ld,key,sk,fi,ck,hw,amp,t,lp,lo,1.,wet,float(sm(WATER0,WATER0+.2,t)*(1-sm(6.8,7.5,t)))].astype(np.float32)
J=[(-.25,-.375),(.375,-.125),(.125,.375),(-.375,.125),(.06,-.19),(-.06,.19),(.31,.31),(-.31,.06)]
def raw(t,ns=4):
    A=np.zeros((H,W,3),np.float32); Z=None; o=np.empty((H,W,3),np.float32); z=np.empty((H,W),np.float32); sub=ns if t<5.7 else 1; E=None
    for j in range(ns):
        ts=t+(j/ns/FPS*.42 if sub>1 else 0)
        if E is None or sub>1: E=ells(ts); Lg=lights(t); L_.shadow(E,2*N,Lg); L_.height(E,2*N)
        c,D=cam(t); L_.render(E,RN,2*N,c,Lg,W,H,J[j][0],J[j][1],o,z); np.minimum(o,6,out=o); A+=o
        if j==0: Z=z.copy()
    return A/ns,Z,D
EXPO=1.0
def grade(im):
    x=im*EXPO; x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14); return cl(x)**(1/2.2)
if __name__=='__main__':
    O=[]
    for t in [float(a) for a in sys.argv[1:]]: a=time.time(); im,z,D=raw(t,2); O.append((grade(im)*255).astype(np.uint8)); print(t,round(time.time()-a,2),flush=True)
    np.save('last.npy',np.stack(O)); Image.fromarray(np.concatenate([cv2.resize(o,(432,768),interpolation=cv2.INTER_AREA) for o in O],1)).save('s.png')
