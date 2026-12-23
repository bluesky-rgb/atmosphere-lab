import numpy as np, math
from scipy.signal import fftconvolve, butter, sosfilt
from scipy.io import wavfile
import film as F
sr=48000; n=int(F.DUR*sr); T=np.arange(n)/sr; rng=np.random.default_rng(5); D=np.zeros((2,n)); Wt=np.zeros((2,n))
def add(x,t,g=1,pan=0,wet=.3):
    i=int(t*sr); m=min(len(x),n-i); x=x[:m]*g
    for c,a in((0,math.cos((pan+1)*math.pi/4)*1.2),(1,math.sin((pan+1)*math.pi/4)*1.2)): D[c,i:i+m]+=x*a; Wt[c,i:i+m]+=x*a*wet
bp=lambda x,lo,hi,o=2:sosfilt(butter(o,[lo,hi],'band',fs=sr,output='sos'),x); lp=lambda x,f,o=2:sosfilt(butter(o,f,'low',fs=sr,output='sos'),x)
sm=F.sm; q_=lambda d:np.arange(int(d*sr))/sr
def felt(f,d=3.2,b=1.):   # 蒙了毡的钢琴
    q=q_(d); x=sum(np.sin(2*np.pi*f*h*math.sqrt(1+.0004*h*h)*q+h)*b**h/h**1.7*np.exp(-q*(.9+.55*h)) for h in range(1,8)); x*=np.minimum(1,q/.006); k=lp(rng.normal(0,1,len(q)),900)*np.exp(-q*60)*.25; return x+k
def thud(f,d=.4,dec=16): q=q_(d); return np.sin(2*np.pi*np.cumsum(f+f*.9*np.exp(-q*34))/sr)*np.exp(-q*dec)
# 房间
room=lp(rng.normal(0,1,n),260)*.030; D[0]+=room; D[1]+=np.roll(room,1300)
# 手指划过丝绒：声音跟着手的速度走
tt=np.arange(0,F.DUR,1/60); A=np.array([F.anchor(t) for t in tt]); sp=np.r_[0,np.hypot(*np.diff(A,axis=0).T)]*60; sp=np.interp(T,tt,sp)/140
nz=rng.normal(0,1,n); gr=lp(np.abs(rng.normal(0,1,n)),18); gr=gr/gr.mean()
for k,(f,t0) in enumerate(F.TOUCH.items()):
    e=np.interp(T,[t0,t0+.35,F.LAND-.1,F.LAND+.2],[0,1,1,0]); x=bp(np.roll(nz,7919*k),700+260*k,3000+500*k)*e*np.clip(sp,0,1.6)**1.2*np.roll(gr,4001*k)**1.5*.075; p=[-.3,-.05,.15,.4,-.6][k]
    D[0]+=x*(1-p)*.7; D[1]+=x*(1+p)*.7; Wt+=x*.12
    add(thud(74+7*k,.25,24),t0+.02,.26,p*.6,.2)
for (t,f,g) in ((1.55,220.,.10),(2.8,261.6,.095),(3.95,329.6,.09),(4.95,392.,.08),(7.35,493.9,.075)): add(felt(f),t,g,(f-330)/500,.9)
# 低音慢慢往上顶，抬手那一刻全部撤掉
env=np.interp(T,[.8,5,8.2,9.6,F.LIFT-.02,F.LIFT+.06],[0,.05,.11,.13,.13,0]); dr=(np.sin(2*np.pi*55*T)+.5*np.sin(2*np.pi*82.4*T+.4*np.sin(2*np.pi*.23*T))+.25*np.sin(2*np.pi*110.4*T))*env; D+=dr; Wt+=dr*.25
add(thud(48,.8,7),F.LAND+.12,.55,0,.3); add(bp(rng.normal(0,1,int(.7*sr)),300,1800)*np.hanning(int(.7*sr)),F.LAND+.05,.05,0,.2)
add(bp(rng.normal(0,1,int(.35*sr)),900,4200)*np.exp(-q_(.35)*14)*np.minimum(1,q_(.35)/.05),F.LIFT-.03,.07,.1,.4)
# 门
def latch(t,g):
    for d,f,a in((0,1900,1.),(.045,950,.8),(.052,320,1.)): m=q_(.09); add((np.sin(2*np.pi*f*m)*np.exp(-m*75)+bp(rng.normal(0,1,len(m)),f*.7,f*2)*np.exp(-m*130)*.5),t+d,g*a,.45,.7)
latch(F.OPEN-.12,.13)
# 光进来：和弦打开，再随门关上变闷
o=np.interp(T,[F.OPEN,F.OPEN+2.1,15.1,16.6,20.5,21.8],[0,1,1,.16,.13,0])**1.3
for f,g,p in((87.3,.105,0),(130.8,.06,-.3),(220,.05,.3),(329.6,.036,-.5),(392,.030,.5),(523.3,.014,.15),(784,.006,-.2)):
    x=(np.sin(2*np.pi*f*T+.7*np.sin(2*np.pi*.13*T+f))+.18*np.sin(4*np.pi*f*T))*g*1.45*(o if f<300 else o**1.7)*(1+.18*np.sin(2*np.pi*.19*T+f)); D[0]+=x*(1-p*.6);D[1]+=x*(1+p*.6);Wt+=x*.45
# 脚步走远
for k,t in enumerate((12.45,13.05,13.62,14.22,14.8,15.4)): g=.34*.74**k; add(lp(rng.normal(0,1,int(.09*sr)),1500-170*k)*np.exp(-q_(.09)*60),t,g*.9,.2+.1*k,1.2); add(thud(82,.2,30),t,g,.2+.1*k,.8)
latch(16.58,.15); add(thud(60,.5,12),16.62,.22,.45,.6)
add(felt(329.6,4.5),17.0,.115,-.1,1.3); add(felt(261.6,4.),19.45,.11,0,1.2); add(felt(392.,4.),19.62,.07,.2,1.2)
ir=lambda s:(lambda q:lp(np.random.default_rng(s).normal(0,1,len(q)),3600)*np.exp(-q*2.5))(q_(2.8))
X=np.stack([D[c]+fftconvolve(Wt[c],ir(c+1))[:n]*.028 for c in(0,1)],1)*np.interp(T,[0,.3,F.DUR-.6,F.DUR],[0,1,1,0])[:,None]; X=np.tanh(X/np.percentile(np.abs(X),99.95)*.85)
wavfile.write('a.wav',sr,(X*32000).astype(np.int16))
print([round(20*math.log10(np.sqrt((X[a*sr:(a+1)*sr]**2).mean())+1e-9),1) for a in range(22)])
