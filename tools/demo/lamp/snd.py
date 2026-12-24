import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000;D=21.2;N=int(SR*D);t=np.arange(N)/SR;rg=np.random.default_rng(6);X=np.zeros((N,2))
S=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)); ss=lambda a,b:S((t-a)/(b-a)); bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x,axis=0)
def put(x,at,g=1,pan=0.):
    i=int(at*SR); n=min(len(x),N-i)
    if n>0: X[i:i+n,0]+=x[:n]*g*(1-pan*.6); X[i:i+n,1]+=x[:n]*g*(1+pan*.6)
nz=lambda a,b:(lambda q:q/q.std())(bp(rg.normal(0,1,(N,2)),a,b))
out=(1-ss(9.9,10.9))+ss(16.8,17.4)*.8      # 在雪地里
g=.55+.3*np.sin(.7*t+1)+.15*np.sin(1.9*t); X+=nz(160,620)*(out*g*.040)[:,None]+nz(700,1900)*(out*np.clip(g-.35,0,1)*.020)[:,None]
X+=nz(120,400)*((1-out)*.0035)[:,None]
# 脚踩雪：咯吱
Y0,YA,YB,TW,ST=-470.,-252.,-138.,5.3,12.5
u=np.linspace(0,1,5301); y=YA+(YB-YA)*np.where(u<.86,u,.86+.14*(1-(1-(u-.86)/.14)**2)); k0=int(np.ceil((YA-Y0)/ST))
for k in range(k0,int((YB-Y0)/ST)+1):
    a=np.interp(Y0+k*ST,y,u*TW); n=int(.30*SR); v=np.arange(n)/SR; e=np.minimum(1,v/.02)*np.exp(-np.maximum(v-.07,0)/.055); q=bp(rg.normal(0,1,n),900,4200); q/=q.std(); cr=np.zeros(n); idx=rg.integers(0,int(.17*SR),70); cr[idx]=rg.normal(0,1,70); cr=bp(cr,1400,6500); cr/=np.abs(cr).max(); far=.55+.45*(1-a/TW); put((q*.022+cr*.12)*e,max(0,a-.05),far,-.12 if k%2 else .12)
# 门：胶条松开，瓶子轻碰，压缩机
def pop():
    n=int(.35*SR); v=np.arange(n)/SR; q=bp(rg.normal(0,1,n),200,1500); q/=q.std(); return .5*np.sin(2*np.pi*(95*v+60*.03*(1-np.exp(-v/.03))))*np.exp(-v/.05)+q*.07*np.exp(-v/.09)*np.minimum(1,v/.006)
put(pop(),6.05,.40)
for a,f in((6.55,2350),(6.68,3120),(7.35,2710),(8.2,2480),(8.27,3300)): n=int(.7*SR); v=np.arange(n)/SR; put(sum(m*np.sin(2*np.pi*f*r*v)*np.exp(-v/d) for r,m,d in((1,1,.12),(2.32,.5,.07),(4.1,.25,.04)))*np.minimum(1,v/.001),a,.020,-.2)
h=sum(m*np.sin(2*np.pi*f*t+p) for f,m,p in((50,1,0),(100,.7,1),(150,.35,2),(200,.2,.5),(300,.10,1.7)))*(1+.08*np.sin(2*np.pi*.9*t)); X+=(h*(ss(6.05,8.)*.010+ss(9.9,11.)*.010-ss(16.7,17.3)*.012))[:,None]
# 几个暖音
def key(f,g,d=2.8): n=int(d*2.2*SR); v=np.arange(n)/SR; return g*sum(a*np.sin(2*np.pi*f*m*v)*np.exp(-v*(1+.8*i)/d*1.6) for i,(m,a) in enumerate(((1,1),(2,.28),(3,.10),(4.02,.04))))*np.minimum(1,v/.012)
hz=lambda m:440*2**((m-69)/12)
for a,ms,g in((6.35,(53,60),.07),(7.2,(65,69),.065),(8.5,(72,),.05),(10.3,(50,57,65),.07),(13.45,(55,62,71),.065),(14.9,(74,),.045),(17.3,(53,60,69,72),.085),(18.9,(67,),.045),(19.5,(65,),.05)):
    for i,m in enumerate(ms): put(key(hz(m),g*(.8 if i else 1)),a+i*.08,1,(i-1.2)*.25)
n=int(2.4*SR); v=np.arange(n)/SR; ir=rg.normal(0,1,(n,2))*np.exp(-v/.6)[:,None]; ir=sosfilt(butter(2,3600,fs=SR,output='sos'),ir,axis=0); ir/=np.sqrt((ir**2).sum(0)); X=X+.2*np.stack([fftconvolve(X[:,i],ir[:,i])[:N] for i in(0,1)],1)
X*=np.minimum(1,t/.5)[:,None]*(1-ss(20.3,21.2))[:,None]; X=np.tanh(X*2.6); X*=.80/np.abs(X).max(); wavfile.write('a.wav',SR,(X*32767).astype(np.int16)); print([round(20*np.log10(np.sqrt((X[int(k*SR):int((k+1)*SR)]**2).mean())+1e-9),1) for k in range(21)])
