import numpy as np, ctypes, math, os, cv2
from knots import knot
HERE=os.path.dirname(os.path.abspath(__file__)); L_=ctypes.CDLL(HERE+'/m.so'); f=np.ctypeslib.ndpointer(np.float32,flags='C'); i_=ctypes.c_int; fl=ctypes.c_float
L_.grid.argtypes=[f,i_,f]; L_.render.argtypes=[f,i_,f,f,i_,i_,f,f]+[i_]*4+[fl,fl,f,f]
GSZ=(64,168,168)
def grid(p3): G=np.empty(GSZ,np.float32); L_.grid(np.ascontiguousarray(p3,np.float32),len(p3),G); return G
HEX=['27405C','4D5B78','7D6F88','AE7C80','C97A63','DB8253','E78E49']
lin=lambda h:np.array([((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in(0,2,4)],np.float32)
COL=[lin(h) for h in HEX]
def load():
    fn=HERE+'/grids.npz'
    if os.path.exists(fn): z=np.load(fn); return z['G'],z['r']
    G=[];R=[]
    for k in range(7): p,z,r,X,ev,ok=knot(k); s=slice(None,None,4); G.append(grid(np.c_[p[s],z[s]])); R.append(r)
    np.savez(fn,G=np.stack(G),r=np.array(R)); return np.stack(G),np.array(R)
def K(k,x,y,z,rot,r,col,ero=0,mel=0,gi=None): return [0,x,y,z,rot,r,ero,*col,k if gi is None else gi,0,0,0,0,0,mel,0,0,0]
def B(x,y,z,rot,hx,hy,hz,u0,u1,col,end=0): return [1,x,y,z,rot,0,0,*col,0,hx,hy,hz,u0,u1,0,end,0,0]
def cam(eye,at,F,up=(0,1)): return np.array([*eye,*at,F,*up],np.float32)
JT=[(-.25,-.375),(.375,-.125),(.125,.375),(-.375,.125)]
def shot(O,G,T,c,S,W,H,ns=4):
    O=np.ascontiguousarray(O,np.float32); T=np.ones((2,2,3),np.float32) if T is None else T; A=np.zeros((H,W,3),np.float32); o=np.empty_like(A); z=np.empty((H,W),np.float32); Z=None
    for j in range(ns):
        L_.render(O,len(O),G,T,T.shape[1],T.shape[0],c,S,W,H,0,H,*JT[j%4],o,z); A+=np.minimum(o,5)
        if j==0: Z=z.copy()
    return A/ns,Z
def grade(x,e=1.): x=x*e; x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14); return np.clip(x,0,1)**(1/2.2)
def light(d=(-.55,.45,.80),key=(1.9,1.72,1.52),sky=(.42,.46,.54),gr=(.80,.77,.76),z=0,water=0,fill=(.18,.15,.12),sp=1.6): return np.array([*d,*key,*sky,*gr,z,0,water,0,*fill,sp],np.float32)
