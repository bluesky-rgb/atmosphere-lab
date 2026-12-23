import numpy as np, math
from scipy.signal import fftconvolve, butter, sosfilt
from scipy.io import wavfile
DUR=17.6; sr=48000; n=int(DUR*sr); T=np.arange(n)/sr; rng=np.random.default_rng(6); D=np.zeros((2,n)); Wt=np.zeros((2,n))
def add(x,t,g=1,pan=0,wet=.3):
    i=int(t*sr); m=min(len(x),n-i); x=x[:m]*g
    for c,a in((0,math.cos((pan+1)*math.pi/4)*1.2),(1,math.sin((pan+1)*math.pi/4)*1.2)): D[c,i:i+m]+=x*a; Wt[c,i:i+m]+=x*a*wet
bp=lambda x,lo,hi,o=2:sosfilt(butter(o,[lo,hi],'band',fs=sr,output='sos'),x); lp=lambda x,f,o=2:sosfilt(butter(o,f,'low',fs=sr,output='sos'),x)
sm=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1)); Q=lambda d:np.arange(int(d*sr))/sr
def felt(f,d=3.2): q=Q(d); x=sum(np.sin(2*np.pi*f*h*math.sqrt(1+.0004*h*h)*q+h)/h**1.7*np.exp(-q*(.8+.55*h)) for h in range(1,8)); return x*np.minimum(1,q/.006)+lp(rng.normal(0,1,len(q)),900)*np.exp(-q*60)*.2
def drop(f,t,g,p): r=Q(.09); add(np.sin(2*np.pi*(f*r+f*3.*r*r))*np.exp(-r*42)*np.minimum(1,r/.003),t,g,p,.6)
wa=bp(rng.normal(0,1,n),160,900); wb=bp(rng.normal(0,1,n),160,900); lf=1+.5*np.sin(2*np.pi*.31*T)+.3*np.sin(2*np.pi*.17*T+1); e=np.interp(T,[0,1,14,17.4],[0,.05,.035,0]); D[0]+=wa*lf*e; D[1]+=wb*lf*e
# 落水
r=Q(1.1); add(bp(rng.normal(0,1,len(r)),350,3800)*np.exp(-r*7)*np.minimum(1,r/.004),1.62,.50,0,.7); add(np.sin(2*np.pi*np.cumsum(70+230*np.exp(-r*16))/sr)*np.exp(-r*6),1.63,.55,0,.4)
for k in range(9): drop(rng.uniform(420,1100),1.72+.09*k+rng.uniform(0,.05),.13*.86**k,rng.uniform(-.5,.5))
r=Q(.4); add(np.sin(2*np.pi*96*r)*np.exp(-r*20)+bp(rng.normal(0,1,len(r)),900,2600)*np.exp(-r*70)*.3,3.25,.22,0,.4)
# 盐一直在化：细密的气泡，松得越开越密，然后停
t=3.6
while t<13:
    p=float(np.interp(t,[3.6,8,10.5,13],[.15,1,.7,.08])); drop(rng.uniform(1500,4200),t,rng.uniform(.010,.030),rng.uniform(-.8,.8)); t+=rng.exponential(.035/p)
fz=bp(rng.normal(0,1,n),3500,9000)*np.interp(T,[3.6,6,9.5,12.5],[0,.012,.012,0]); D+=fz
# 紧的和弦 → 一根一根放开
def tone(f0,f1,t0,t1,g,p,A): f=f0*(f1/f0)**sm(t0,t1,T); ph=2*np.pi*np.cumsum(f)/sr; x=(np.sin(ph+.6*np.sin(2*np.pi*.13*T+f0))+.18*np.sin(2*ph))*g*A*(1+.16*np.sin(2*np.pi*.17*T+f0)); D[0]+=x*(1-p*.6);D[1]+=x*(1+p*.6);Wt[:]+=x*.45
A=np.interp(T,[1.8,4,11,13.5,16.2,17.5],[0,.55,.95,1,.8,0]); tone(98,98,0,1,.12,0,A); tone(155.6,146.8,5.2,6.6,.075,-.35,A); tone(207.7,196,7.0,8.2,.060,.35,A); tone(277.2,293.7,8.6,9.8,.045,-.5,A); tone(466.2,493.9,9.6,10.8,.030,.5,A); tone(740,784,10,11,.010,.1,A*sm(9.5,12,T))
for t,f,g in((6.35,196,.15),(8.0,246.9,.15),(10.7,293.7,.17),(11.5,392,.15)): add(felt(f),t,g,0,1.)
for k,f in enumerate((196,220,246.9,293.7,329.6,392,493.9)): add(felt(f,2.8),13.05+.22*k,.10,(k-3)*.18,1.)
add(felt(392,3.),14.85,.15,0,1.1); add(felt(196,3.),14.86,.12,0,1.1)
ir=lambda s:(lambda q:lp(np.random.default_rng(s).normal(0,1,len(q)),4800)*np.exp(-q*2.8))(Q(2.6))
X=np.stack([D[c]+fftconvolve(Wt[c],ir(c+1))[:n]*.030 for c in(0,1)],1)*np.interp(T,[0,.2,DUR-.5,DUR],[0,1,1,0])[:,None]; X=np.tanh(X/np.percentile(np.abs(X),99.95)*.85); wavfile.write('a.wav',sr,(X*32000).astype(np.int16))
print([round(20*math.log10(np.sqrt((X[a*sr:(a+1)*sr]**2).mean())+1e-9),1) for a in range(17)])
