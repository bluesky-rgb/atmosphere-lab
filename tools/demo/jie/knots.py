import numpy as np, math
M=1200; TT=np.linspace(0,2*np.pi,M,endpoint=False)
def resample(p,m=M):
    q=np.vstack([p,p[:1]]); d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; u=np.linspace(0,d[-1],m,endpoint=False); return np.c_[np.interp(u,d,q[:,0]),np.interp(u,d,q[:,1])]
def smooth(p,s):
    f=np.fft.fft(p[:,0]+1j*p[:,1]); k=np.fft.fftfreq(len(p))*len(p); z=np.fft.ifft(f*np.exp(-(k*s)**2/2)); return np.c_[z.real,z.imag]
def rad(p,q,a,ph=0): r=1+a*np.cos(q*TT+ph); return np.c_[r*np.cos(p*TT),r*np.sin(p*TT)]
def rot(p,a): c,s=math.cos(a),math.sin(a); return p@np.array([[c,s],[-s,c]])
def six():
    # 上面两只钩子扣在一起，下面拧四下
    P=[]; n=4; xs=np.linspace(-1.0,1.0,200); w=.27; y0=-.62
    a=y0+w*np.cos((xs+1)/2*np.pi*n); b=y0-w*np.cos((xs+1)/2*np.pi*n)
    # 绳1: 拧段 a 从左到右；左上/左下两端各接钩子
    def arc(pts): return np.array(pts,float)
    # 右端：n 为偶数，a 在右端仍在上
    R_in=arc([(1.10,y0+w*1.02),(1.22,-.12),(1.05,.16),(.55,.20),(.05,.22),(-.30,.46),(.05,.72),(.62,.76)])   # a 右上 → 内侧进钩子，尖朝左
    R_out=arc([(1.10,.74),(1.52,.40),(1.62,-.25),(1.42,-.82),(1.14,y0-w*1.02)])                              # 钩子上沿 → 外侧绕下去，接 b 右下
    L_in=R_in*[-1,1]; L_out=R_out*[-1,1]
    # 走一圈：a(左→右), R_in, R_out, b(右→左), 反向 L_out, 反向 L_in
    return np.vstack([np.c_[xs,a],R_in,R_out,np.c_[xs,b][::-1],L_out[::-1],L_in[::-1]])
def raw(k):
    if k==0: return np.c_[1.9*np.cos(3*TT+0.0+np.pi/2*0+.0)*0+1.0*np.cos(2*TT+.0),1.0*np.cos(3*TT+np.pi/4+.02)]
    if k==1: p=six()*[1.0,1.32]; return smooth(resample(p),.050)
    if k==2: return rot(rad(2,5,.42),np.pi/2)
    if k==3: return rot(rad(3,2,.50),0)
    if k==4: return rot(rad(2,3,.48),np.pi/2)
    if k==5: return np.c_[np.sin(TT+.013),.62*np.sin(2*TT+.026)]
    if k==6: return np.c_[np.cos(TT),np.sin(TT)]
def crossings(p):
    q=np.roll(p,-1,0); n=len(p); out=[]
    d=q-p
    for i in range(n):
        j=np.arange(i+2,n if i>0 else n-1)
        if len(j)==0: continue
        r=p[j]-p[i]; den=d[i,0]*d[j,1]-d[i,1]*d[j,0]; den=np.where(np.abs(den)<1e-12,1e-12,den); t=(r[:,0]*d[j,1]-r[:,1]*d[j,0])/den; u=(r[:,0]*d[i,1]-r[:,1]*d[i,0])/den
        for m in np.where((t>=0)&(t<1)&(u>=0)&(u<1))[0]: out.append((i+t[m],j[m]+u[m]))
    return out
VOL=20000.; SIZE=[60,64,61,61,58,62,54]
def knot(k,m=M):
    p=resample(raw(k)); 
    if k==0: p=rot(p,np.pi/4) if False else p*[1.0,1.0]
    p-= (p.max(0)+p.min(0))/2; 
    L0=np.hypot(*(np.roll(p,-1,0)-p).T).sum(); sc=1.
    lo,hi=1e-3,1e3     # 总长、粗细、外径互相约束：每颗同样重
    for _ in range(60):
        sc=math.sqrt(lo*hi); r=math.sqrt(VOL/(math.pi*L0*sc)); g=np.ptp(p,0).max()*sc+2*r
        if g<SIZE[k] and np.ptp(p,0).max()*sc>r: lo=sc
        elif np.ptp(p,0).max()*sc<=r: lo=sc
        else: hi=sc
    p=p*sc; r=math.sqrt(VOL/(math.pi*L0*sc)); X=crossings(p); z=np.zeros(len(p)); ev=sorted([(a,n) for n,(a,b) in enumerate(X)]+[(b,n) for n,(a,b) in enumerate(X)]); ok=True
    if ev:
        s=[1 if i%2==0 else -1 for i in range(len(ev))]; seen={}
        for (a,n),g in zip(ev,s): ok&=seen.get(n,-g)==-g; seen[n]=g
        # 在相邻交叉之间平滑过渡
        pos=np.array([e[0] for e in ev]); pos=np.r_[pos-len(p),pos,pos+len(p)]; h=np.r_[s,s,s].astype(float); i=np.arange(len(p)); j=np.searchsorted(pos,i,side='right'); u=(i-pos[j-1])/(pos[j]-pos[j-1]); w=.5-.5*np.cos(np.pi*u); z=h[j-1]*(1-w)+h[j]*w
    return p,z*r*.80,r,X,ev,ok
if __name__=='__main__':
    import cv2
    S=np.full((420,420*7,3),255,np.uint8)
    for k in range(7):
        p,z,r,X,ev,ok=knot(k); L=np.hypot(*(np.roll(p,-1,0)-p).T).sum(); print(k,'交叉',len(X),'上下交替',ok,'半径%.1f 长%.0f 厚%.1f 外径%s'%(r,L,2*r+2*abs(z).max(),(np.ptp(p,0)+2*r).round())); o=np.argsort(z)
        P=((p*[1,-1])*6+[420*k+210,210]).astype(np.int32)
        for i in o: a=P[i];b=P[(i+4)%len(P)]; cv2.line(S,a,b,(255,255,255),int(r*12*1.0)+8,cv2.LINE_AA)if z[i]>r*.3 else None; cv2.line(S,a,b,(90,80,60),int(r*12*.8),cv2.LINE_AA)
    cv2.imwrite('k.png',S)
