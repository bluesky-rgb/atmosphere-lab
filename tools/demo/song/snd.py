import numpy as np, math
from scipy.signal import fftconvolve, butter, sosfilt
from scipy.io import wavfile
import film as F
sr=48000; n=int(F.DUR*sr); T=np.arange(n)/sr; rng=np.random.default_rng(3); L=np.zeros(n);R=np.zeros(n);WL=np.zeros(n);WR=np.zeros(n)
def add(x,t,g=1,pan=0,wet=.3):
    i=int(t*sr); m=min(len(x),n-i); x=x[:m]*g; a=math.cos((pan+1)*math.pi/4)*1.2; b=math.sin((pan+1)*math.pi/4)*1.2
    L[i:i+m]+=x*a;R[i:i+m]+=x*b;WL[i:i+m]+=x*a*wet;WR[i:i+m]+=x*b*wet
bp=lambda x,lo,hi,o=2:sosfilt(butter(o,[lo,hi],'band',fs=sr,output='sos'),x)
lp=lambda x,f,o=2:sosfilt(butter(o,f,'low',fs=sr,output='sos'),x)
def ks(f,d,br=.5,dec=.996):
    m=int(d*sr);N=int(sr/f);b=lp(rng.uniform(-1,1,N),1500+5200*br);o=np.empty(m);b=b/np.abs(b).max()
    k=0
    while k<m:
        e=min(N,m-k);o[k:k+e]=b[:e];b=dec*(.5*b+.5*np.roll(b,1));k+=N
    return o
f0=[92.5,103.8,116.5,138.6,155.6,185.0]
for k,(t,x,_,A) in enumerate(F.PL):
    p=x*1.4-.7; add(ks(f0[k],1.9-.12*k,.35+.10*k,.994),t,.34+.035*k,p*.7,.35)
    m=int(.12*sr);q=np.arange(m)/sr; add(np.sin(2*math.pi*(70*q-120*q*q))*np.exp(-q*38),t,.35,p*.4,.1)
    add(bp(rng.normal(0,1,int(.03*sr)),2200,7000)*np.exp(-np.arange(int(.03*sr))/sr*160),t,.10,p,.2)
# 越拧越紧
f=92.5*2**(np.interp(T,[.5,F.SNAP,F.LAND,F.LAND+2.6],[0,1.05,1.12,-.55])); ph=2*np.pi*np.cumsum(f)/sr; vib=1+.25*np.sin(2*np.pi*11*T)*np.interp(T,[5,7],[0,1])
dr=sum(np.sin(ph*h+h)*(1/h**1.15) for h in range(1,12)); env=np.interp(T,[0,.6,5.2,F.SNAP-.02,F.SNAP+.12,F.LAND-.05,F.LAND+.05,F.LAND+2.6],[0,.012,.055,.095,.018,.022,.060,0]); d=dr*env*vib; L+=d;R+=np.roll(d,190);WL+=d*.3;WR+=d*.3
hi=np.sin(2*np.pi*1244*T+.6*np.sin(2*np.pi*13*T))*np.interp(T,[5.6,F.SNAP,F.LAND-.1,F.LAND],[0,.006,.009,0]); L+=hi;R+=hi;WL+=hi;WR+=hi
# 断
m=int(.05*sr); add(bp(rng.normal(0,1,m),1800,9000)*np.exp(-np.arange(m)/sr*230),F.SNAP,.55,.1,.5); add(ks(1480,.7,.9,.985),F.SNAP+.004,.20,.1,.6)
# 落
m=int(.5*sr);q=np.arange(m)/sr; add(np.sin(2*np.pi*np.cumsum(95+190*np.exp(-q*26))/sr)*np.exp(-q*13),F.LAND,.62,0,.45); add(lp(rng.normal(0,1,m),700)*np.exp(-q*30),F.LAND,.35,0,.3)
# 暖起来
w=np.interp(T,[F.LAND+.8,FA:=F.FACE,F.DUR-1.6,F.DUR-.1],[0,1,1,0])**1.5
for fr,g,p in((73.4,.06,0),(146.8,.05,-.3),(220,.036,.3),(277.2,.017,-.5),(329.6,.020,.5),(440,.009,.2)):
    s=np.sin(2*np.pi*fr*T+.8*np.sin(2*np.pi*.11*T+fr))*g*w*(1+.2*np.sin(2*np.pi*.17*T+fr)); L+=s*(1-p*.6);R+=s*(1+p*.6);WL+=s*.5;WR+=s*.5
# 呼吸：和画面起伏同一条曲线
b=np.array([F.breath(t) for t in T[::480]]);b=np.interp(T,T[::480],b);v=np.gradient(b)*sr; i=np.clip(v,0,None);e=np.clip(-v,0,None)
nz=rng.normal(0,1,n); br=bp(nz,900,2600)*i*.085+bp(nz,380,1300)*e*.13; br*=np.interp(T,[F.FACE,F.FACE+1,F.DUR-1.2,F.DUR-.2],[0,1,1,0]); L+=br;R+=br;WL+=br*.3;WR+=br*.3
# 收
for fr,g in((146.8,.26),(220,.13),(440,.05)):
    q=np.arange(int(3*sr))/sr; add((np.sin(2*np.pi*fr*q)+.25*np.sin(4*np.pi*fr*q)*np.exp(-q*3))*np.exp(-q*1.5)*np.minimum(1,q/.012),17.55,g,0,.7)
rm=lp(rng.normal(0,1,n),500)*.012; L+=rm;R+=np.roll(rm,900)
ir=lambda s:(lambda q:lp(np.random.default_rng(s).normal(0,1,len(q)),5200)*np.exp(-q*3.1))(np.arange(int(2.4*sr))/sr)
WL,WR=[fftconvolve(a,ir(s))[:n]*.035 for a,s in((WL,1),(WR,2))]; X=np.stack([L+WL,R+WR],1)*np.interp(T,[0,.05,F.DUR-.4,F.DUR],[0,1,1,0])[:,None]; X=np.tanh(X*1.15/np.percentile(np.abs(X),99.95)*.8)
wavfile.write('a.wav',sr,(X*32000).astype(np.int16)); 
for a in range(0,20,2): print(a,round(20*math.log10(np.sqrt((X[a*sr:(a+2)*sr]**2).mean())+1e-9),1),end=' | ')
