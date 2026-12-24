import numpy as np, ctypes, sys, cv2, threading, time, math
from cutlib import bez
L=ctypes.CDLL('./r.so'); fp=np.ctypeslib.ndpointer(np.float32,flags='C'); I=ctypes.c_int; L.settex.argtypes=[I,fp,I,I]; L.scene.argtypes=[fp,fp,I,fp,I,fp,I]; L.light.argtypes=[fp]; L.render.argtypes=[fp,I,I,I,I,I,fp,fp]; L.boatvol.restype=ctypes.c_float; L.boatvol.argtypes=[ctypes.c_float,I]
T=[np.ascontiguousarray(np.load(n+'.npy')) for n in('top','side','end','ls','le')]; [L.settex(i,t,t.shape[1],t.shape[0]) for i,t in enumerate(T)]
f=lambda x:np.ascontiguousarray(x,np.float32)
def b3(P,m=9): P=np.array(P,float); xy=bez(P[:,:2],m); z=bez(np.c_[P[:,2],P[:,2]],m)[:,0]; return np.c_[xy,z]
def tube(P,r): return np.c_[P[:-1],P[1:],np.full(len(P)-1,r)]
def laces(bow=1):
    # 盖子局部坐标，z 从盖顶算
    ex=[-48+24*i for i in range(4)]; o=[]; r=1.55; up=1.4
    o.append(tube(b3([(ex[0],-19,-.5),(ex[0],-14,up),(ex[0],14,up),(ex[0],19,-.5)]),r))
    for i in range(3):
        for s,h in((1,0),(-1,2.6)): o.append(tube(b3([(ex[i]+1,-19*s,-.5),(ex[i]+5,-14*s,up),((ex[i]+ex[i+1])/2,0,up+h),(ex[i+1]-5,14*s,up),(ex[i+1]-1,19*s,-.5)]),r))
    cx=40.
    for s in(1,-1): o.append(tube(b3([(ex[3]+1,19*s,-.5),(ex[3]+4,15*s,up),(cx-6,4*s,up+1),(cx,0,up+2.4)]),r))
    if bow:
        for s in(1,-1):
            o.append(tube(b3([(cx,0,up+2.5),(cx+3,14*s,up+5.5),(cx+13,36*s,up+4),(cx+27,46*s,up+.6),(cx+34,34*s,up+.2),(cx+22,16*s,up+2.4),(cx+2,1*s,up+2.8)]),r)); o.append(tube(b3([(cx,0,up+2.5),(cx+15,7*s,up+2.5),(cx+30,16*s,up),(cx+48,13*s,up-.1),(cx+62,22*s,up-.1)]),r))
        o.append(tube(b3([(cx-2.5,-4,up+3),(cx+1,-4.5,up+5.5),(cx+2.5,0,up+6.2),(cx+1,4.5,up+5.5),(cx-2.5,4,up+3)]),r*1.15))
    return np.vstack(o)
def place(q,LP):
    q=q.copy()
    for j in(0,3): x,y,z=q[:,j],q[:,j+1],q[:,j+2]+22; c,s=math.cos(LP[4]),math.sin(LP[4]); x,z=x*c-z*s,x*s+z*c; c,s=math.cos(LP[3]),math.sin(LP[3]); q[:,j],q[:,j+1],q[:,j+2]=x*c-y*s+LP[0],x*s+y*c+LP[1],z+LP[2]
    return q
OR=[.80,.385,.108]
sunc=[-.52,-.42,.72, 2.05,1.86,1.62, .62,.66,.74, *OR, .84,.40,.11]
def scene(k):
    L.light(f(sunc+[0]*9)); l=np.array(sunc[:3]); L.light(f([*(l/np.linalg.norm(l)),*sunc[3:]]+[0]*9))
    if k=='closed': B=[0,0,-.78,1]; LP=[0,0,46.5,-.78,0,1,0]; L.scene(f(B),f(LP),0,f(np.zeros((1,4))),0,f(place(laces(),LP)),len(laces())); return dict(at=(6,0,24),eye=(6,-600,350),F=1.95)
    B=[-46,40,-.30,1]; LP=[128,-92,0,.42,0,1,0]; bs=[]; c,s=math.cos(B[2]),math.sin(B[2])
    for r in range(2):
        for i in range(8):
            if r==0 and i in(4,5): continue
            x=-94.5+i*27; y=30.5 if r else -30.5; bs.append([x*c-y*s+B[0],x*s+y*c+B[1],34.6,B[2]+math.pi/2+ .03*((i*7+r*3)%5-2)])
    bs+=[[-86,-118,0,-.22],[-80,-150,0,-.12]]
    q=place(laces(0),LP); w=lambda x,y,z:(x*math.cos(LP[3])-y*math.sin(LP[3])+LP[0],x*math.sin(LP[3])+y*math.cos(LP[3])+LP[1],z)
    pts=[w(40,0,25.8),w(34,-14,24.2),w(12,-34,23.7),w(4,-58,23.7),w(-2,-70.5,20),w(-8,-74,8),w(-18,-79,1.8),w(-44,-84,1.6),(28,-176,1.6),(-2,-160,1.6),(-22,-128,1.6),(-44,-134,1.6)]
    p2=[w(40,0,25.8),w(54,-10,23.9),w(66,-34,23.7),w(82,-52,23.7),w(88,-70.5,20),w(90,-74,8),w(92,-82,1.8),w(104,-98,1.6),w(96,-116,1.6),w(74,-112,1.6)]
    q=np.vstack([q,tube(b3(pts),1.55),tube(b3(p2),1.55)]); L.scene(f(B),f(LP),1,f(bs),len(bs),f(q),len(q)); return dict(at=(40,-40,14),eye=(4,-620,560),F=1.5)
def shot(k,W,H,spp):
    v=scene(k); cm=f([*v['eye'],*v['at'],v['F']*W,0]); o=np.zeros((H,W,3),np.float32); g=np.zeros((H,W,6),np.float32); jobs=list(range(0,H,24))
    def w():
        while jobs: y=jobs.pop(0); L.render(cm,W,H,y,min(H,y+24),spp,o,g)
    th=[threading.Thread(target=w) for _ in(0,1)]; [t.start() for t in th]; [t.join() for t in th]; return o,g
def tone(x): x=x*.53; x=np.where(x>.7,.7+.3*np.tanh((x-.7)/.3),x); return (np.clip(np.where(x<.0031308,12.92*x,1.055*np.maximum(x,1e-6)**(1/2.4)-.055),0,1)*255+.5).astype(np.uint8)
def den(o,g,r=5):
    # 只对光照去噪，不碰印刷纹理
    a=np.maximum(g[...,:3],.02); l=np.log(np.maximum(o/a,1e-3)); gd=np.concatenate([g[...,3:]],2).astype(np.float32); S=np.zeros_like(l); Wt=np.zeros(l.shape[:2],np.float32); lb=cv2.GaussianBlur(l,(0,0),1.6)
    for dy in range(-r,r+1):
        for dx in range(-r,r+1):
            sh=lambda m:np.roll(m,(dy,dx),(0,1)); w=np.exp(-((sh(gd)-gd)**2).sum(2)*18-((sh(lb)-lb)**2).sum(2)*7-(dx*dx+dy*dy)/18.); S+=sh(l)*w[...,None]; Wt+=w
    return np.exp(S/Wt[...,None])*a
if __name__=='__main__':
    k,W,H,s=sys.argv[1],*map(int,sys.argv[2:5]); t=time.time(); print('盐',round(L.boatvol(22,0),1),'排水',[round(L.boatvol(z,1),1) for z in(12,14,16)]); o,g=shot(k,W,H,s); print(time.time()-t); np.savez(k+'.npz',o=o,g=g); cv2.imwrite(k+'.png',tone(den(o,g))[...,::-1])
