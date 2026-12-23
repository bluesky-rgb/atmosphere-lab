import numpy as np, math, os
from knots import knot, crossings, resample
P0,Z0,R0,X0,EV,_=knot(0); n=len(P0); th=np.linspace(0,2*np.pi,n,endpoint=False)
def norm(p,s): p=p-(p.max(0)+p.min(0))/2; return p*s/np.ptp(p,0).max()
def key(k): p,z,r,*_=knot(k); return p,z,r
def cc(p): return len(crossings(resample(p,360)))
def align(A,B,BZ):
    best=None
    for dr in(1,-1):
        Q=B[::dr]; QZ=BZ[::dr]
        for sh in range(0,n,n//24):
            q=np.roll(Q,-sh,0)
            for a in np.linspace(0,2*np.pi,12,endpoint=False):
                c,s=math.cos(a),math.sin(a); b=q@np.array([[c,s],[-s,c]]); cost=((A-b)**2).sum(1).mean()
                if best is None or cost<best[0]: best=(cost,b,np.roll(QZ,-sh))
    return best
def chain():
    fn='chain.npz'
    if os.path.exists(fn): z=np.load(fn); return z['P'],z['Z']
    P=[P0];Z=[Z0]
    for k in(4,5,6):
        p,z,r=key(k); c,b,bz=align(P[-1],p,z); P.append(b);Z.append(bz); print(k,round(c,1),[cc(P[-2]*(1-a)+b*a) for a in np.linspace(0,1,9)])
    np.savez(fn,P=np.stack(P),Z=np.stack(Z)); return np.stack(P),np.stack(Z)
if __name__=='__main__':
    import cv2
    P,Z=chain(); I=np.full((300,300*13,3),255,np.uint8)
    for j,x in enumerate(np.linspace(0,3,13)):
        i=min(int(x),2);f=x-i;p=norm(P[i]*(1-f)+P[i+1]*f,52); cv2.polylines(I,[(p*[4,-4]+[300*j+150,150]).astype(np.int32)],True,(120,80,60),14,cv2.LINE_AA)
    cv2.imwrite('k.png',I)
