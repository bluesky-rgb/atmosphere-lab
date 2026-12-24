import real, ctypes; from real import *
Lc=ctypes.CDLL('/home/claude/warm/wc.so')
for n in('setp','setw','render','setmask','setlap'): getattr(Lc,n).argtypes=getattr(L,n).argtypes
Lc.setcam.argtypes=[fp,I]; real.L=Lc
def cam(eye,at,f):
    if eye is None: Lc.setcam(np.zeros(12,np.float32),0); return
    e,a=np.array(eye,float),np.array(at,float); z=a-e; z/=np.linalg.norm(z); up=np.array([0,0,1.]) if abs(z[2])<.95 else np.array([0,1.,0]); x=np.cross(z,up); x/=np.linalg.norm(x); y=np.cross(x,z); Lc.setcam(np.array([*e,*x,*y,*z],np.float32),1); real.F=f; real.CX,real.CY=W/2,H/2
SH=[('a',22.6,(-38,-12,31),(-4.5,-2.5,8.5),1750),('b',22.6,(-31,20,30),(-3.5,-3.5,9),1500),('c',22.6,(-20,-30,40),(-3,0,8),1900)]
if __name__=='__main__':
    import sys; spp=int(sys.argv[1]); P=Pool(18.0); t=18.0; out=[]
    for n,tt,e,a,f_ in SH:
        while t<tt-1e-4: t+=1/30; P.step(t)
        cam(e,a,f_); o=P.draw(t,spp); q=cv2.GaussianBlur(np.maximum(o-1,0),(0,0),20)*.2+o; q=q*.86; q=(q*(2.51*q+.03))/(q*(2.43*q+.59)+.14); q=np.clip(q,0,1)**(1/2.2); out.append(q); cv2.imwrite(f'ref_{n}.png',(q*255).astype(np.uint8)[...,::-1])
    cv2.imwrite('refs.png',(np.hstack([cv2.resize(i,(450,800),interpolation=cv2.INTER_AREA) for i in out])*255).astype(np.uint8)[...,::-1])
