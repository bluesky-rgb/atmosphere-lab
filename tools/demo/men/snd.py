import numpy as np, math
from scipy.signal import fftconvolve, butter, sosfilt
from scipy.io import wavfile
DUR=23.; sr=48000; n=int(DUR*sr); T=np.arange(n)/sr; rng=np.random.default_rng(6); D=np.zeros((2,n)); Wt=np.zeros((2,n)); M=np.load('meta.npz')
def add(x,t,g=1,pan=0,wet=.3):
    i=int(t*sr); m=min(len(x),n-i)
    if m<=0: return
    x=x[:m]*g
    for c,a in((0,math.cos((pan+1)*math.pi/4)*1.2),(1,math.sin((pan+1)*math.pi/4)*1.2)): D[c,i:i+m]+=x*a; Wt[c,i:i+m]+=x*a*wet
bp=lambda x,lo,hi,o=2:sosfilt(butter(o,[lo,hi],'band',fs=sr,output='sos'),x); lp=lambda x,f,o=2:sosfilt(butter(o,f,'low',fs=sr,output='sos'),x); hp=lambda x,f:sosfilt(butter(2,f,'high',fs=sr,output='sos'),x)
sm=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1)); Q=lambda d:np.arange(int(d*sr))/sr
def felt(f,d=3.2,b=1.): q=Q(d); x=sum(np.sin(2*np.pi*f*h*math.sqrt(1+.0004*h*h)*q+h)*b**h/h**1.7*np.exp(-q*(.8+.55*h)) for h in range(1,8)); return x*np.minimum(1,q/.006)+lp(rng.normal(0,1,len(q)),900)*np.exp(-q*60)*.2
D+=lp(rng.normal(0,1,n),300)*.022
# 米落锅：时间和力度都来自模拟
o=np.argsort(M['ht']); q=Q(.05); 
for k,i in enumerate(o):
    t=float(M['ht'][i]); 
    if t<0 or t>7: continue
    v=min(float(M['hit'][i])/500,1.2); f=rng.uniform(2300,5600)*(1-.25*min(k/900,1)); x=np.sin(2*np.pi*f*q+rng.uniform(0,6))*np.exp(-q*rng.uniform(170,330))
    if k<60: r=Q(.35); add(sum(np.sin(2*np.pi*g*r)*a for g,a in((1180,1),(1935,.6),(3010,.35)))*np.exp(-r*22)*.5,t,.20*v*(1-k/70),rng.uniform(-.5,.5),.8); g=.30
    else: g=.56/(1+k/260)**.58
    add(x,t,g*v,rng.uniform(-.7,.7),.25)
# 水
e=sm(5.45,5.75,T)*(1-sm(6.6,7.0,T)); w=bp(rng.normal(0,1,n),420,2600)*e*.12*(1+.5*np.sin(2*np.pi*7*T)*np.sin(2*np.pi*3.1*T)); D+=w; Wt+=w*.3
for _ in range(90): t=rng.uniform(5.5,7.0); f=rng.uniform(500,1500); r=Q(.07); add(np.sin(2*np.pi*(f*r+f*2.2*r*r))*np.exp(-r*50)*np.minimum(1,r/.004),t,.07,rng.uniform(-.6,.6),.4)
def clay(t,g,b=1.):  # 陶盖
    r=Q(.9); add(sum(np.sin(2*np.pi*f*b*r+f)*a*np.exp(-r*d) for f,a,d in((412,1,13),(987,.55,18),(1630,.35,26),(2510,.2,40))),t,g,0,.8); add(lp(rng.normal(0,1,int(.05*sr)),2500)*np.exp(-Q(.05)*90),t,g,0,.4)
clay(7.98,.26); clay(8.05,.10,1.03)
for t,g in((8.18,.10),(8.29,.12)): add(hp(rng.normal(0,1,int(.02*sr)),2500)*np.exp(-Q(.02)*280),t,g,.2,.3)
r=Q(.5); add(lp(rng.normal(0,1,len(r)),420)*np.exp(-r*8)*np.minimum(1,r/.02),8.33,.9,0,.3)
fire=lp(rng.normal(0,1,n),150)*np.interp(T,[8.3,8.8,12.8,13.4],[0,.10,.13,0]); D+=fire
# 咕嘟
t=8.9
while t<13.1:
    p=(t-8.9)/4.2; f=rng.uniform(140,330)*(1+.4*p); r=Q(.12); add(np.sin(2*np.pi*np.cumsum(f*(1+2.2*r/.12))/sr)*np.exp(-r*30)*np.minimum(1,r/.008),t,.17+.13*p,rng.uniform(-.5,.5),.35); t+=rng.exponential(.16-.10*p)+.02
# 火起来以后，低低的和弦先垫着；掀盖时完全打开
A=np.interp(T,[8.4,12.8,13.2,14.6,21.0,22.9],[0,.30,.34,1,.85,0])**1.2
for f,g,p,hi in((98,.10,0,0),(146.8,.075,-.3,0),(196,.05,.2,0),(246.9,.050,.35,1),(293.7,.040,-.45,1),(440,.020,.5,1),(587.3,.011,-.1,1)):
    x=(np.sin(2*np.pi*f*T+.7*np.sin(2*np.pi*.11*T+f))+.16*np.sin(4*np.pi*f*T))*g*(A**2.2 if hi else A)*(1+.16*np.sin(2*np.pi*.17*T+f)); D[0]+=x*(1-p*.6);D[1]+=x*(1+p*.6);Wt+=x*.45
# 掀盖：一声陶响，热气扑出来
clay(13.17,.22,1.06); r=Q(2.6); s=rng.normal(0,1,len(r)); s=(bp(s,500,3200)*.7+bp(s,2500,8000)*.35)*np.minimum(1,r/.10)*np.exp(-r*1.9); add(s,13.18,.135,-.15,.6); add(np.roll(s,2100),13.18,.10,.4,.6)
for t,f,g in((14.5,392,.13),(15.05,493.9,.12),(15.6,587.3,.12),(16.7,440,.12),(17.25,493.9,.10),(17.9,392,.12)): add(felt(f,3.6),t,g,(f-480)/400,1.)
for t,f,g in((19.22,293.7,.12),(19.62,392,.12),(20.42,493.9,.17),(20.44,196,.12)): add(felt(f,3.),t,g,0,1.)
ir=lambda s:(lambda q:lp(np.random.default_rng(s).normal(0,1,len(q)),4600)*np.exp(-q*3.0))(Q(2.4))
X=np.stack([D[c]+fftconvolve(Wt[c],ir(c+1))[:n]*.030 for c in(0,1)],1)*np.interp(T,[0,.2,DUR-.5,DUR],[0,1,1,0])[:,None]; X=np.tanh(X/np.percentile(np.abs(X),99.95)*.85); wavfile.write('a.wav',sr,(X*32000).astype(np.int16))
print([round(20*math.log10(np.sqrt((X[a*sr:(a+1)*sr]**2).mean())+1e-9),1) for a in range(23)])
