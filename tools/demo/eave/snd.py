import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000;D=18.6;N=int(SR*D);t=np.arange(N)/SR;rg=np.random.default_rng(6);X=np.zeros((N,2))
S=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)); ss=lambda a,b:S((t-a)/(b-a)); bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x,axis=0)
def put(x,at,g=1,pan=0.):
    i=int(at*SR); n=min(len(x),N-i)
    if n>0 and i>=0: X[i:i+n,0]+=x[:n]*g*(1-pan*.6); X[i:i+n,1]+=x[:n]*g*(1+pan*.6)
nz=lambda a,b:(lambda q:q/q.std())(bp(rg.normal(0,1,(N,2)),a,b))
cu=ss(9.42,9.55)*(1-ss(12.95,13.1)); um=ss(6.6,7.7)
# 满街的雨
X+=nz(900,7000)*(.017*(1-.35*cu))[:,None]+nz(250,900)*(.010)
# 头顶：瓦上是脆的，伞上是闷的
def hits(f0,f1,d,rate,env,g):
    n=int(D*rate); at=np.sort(rg.uniform(0,D-.1,n)); e=np.interp(at,t,env)
    for a,k in zip(at,e):
        if k<.02: continue
        m=int(d*5*SR); v=np.arange(m)/SR; f=rg.uniform(f0,f1); put(np.sin(2*np.pi*f*v*(1-.25*v/d*.2))*np.exp(-v/d)*np.minimum(1,v/.0008),a,g*k*rg.uniform(.2,1)**2,rg.uniform(-.7,.7))
hits(1500,4200,.007,95,1-um,.060); hits(180,520,.016,80,um*(1-ss(13.,17.)*.75),.095)
X+=nz(200,700)*(um*(1-.6*ss(13,17))*.010)[:,None]
# 檐口成串的水滴
for a in np.arange(.2,7,.21): v=np.arange(int(.08*SR))/SR; f=rg.uniform(650,1300); put(np.sin(2*np.pi*(f*v+f*3*v*v))*np.exp(-v/.014)*np.minimum(1,v/.001),a+rg.uniform(-.07,.07),.020*(1-np.interp(a,t,um)),rg.uniform(-.6,.6))
# 踩水
def step(a,g,p):
    n=int(.28*SR); v=np.arange(n)/SR; q=bp(rg.normal(0,1,n),350,2600); q/=q.std(); put(q*np.minimum(1,v/.012)*np.exp(-v/.05)*.040+np.sin(2*np.pi*85*v)*np.exp(-v/.03)*.06,a,g,p)
    for _ in range(4): m=int(.05*SR); w=np.arange(m)/SR; f=rg.uniform(500,1500); put(np.sin(2*np.pi*(f*w+f*4*w*w))*np.exp(-w/.010),a+rg.uniform(.02,.12),.016*g,p)
for k in range(1,60):
    for w,off in((0,0.),(1,-.55/np.pi)):
        a=(k+.5+off)*52/66.
        if a<9.4: step(a,.8 if w==0 else .6,-.15 if w==0 else .15)
        a2=13+(k-1+.5+off)*52/62.
        if 13.05<a2<18.4: step(a2,(.8 if w==0 else .6)*max(.15,1-(a2-13)/6.5),-.1 if w==0 else .1)
# 近景：雨打在呢子上，闷闷的；水顺着往下走
n=int(3.5*SR)
for a in np.sort(rg.uniform(9.5,12.9,150)): v=np.arange(int(.05*SR))/SR; put(np.sin(2*np.pi*rg.uniform(110,260)*v)*np.exp(-v/.010),a,.075*rg.uniform(.2,1)**2,-.35)
for a in(10.3,11.2,12.1,12.6): v=np.arange(int(.12*SR))/SR; f=rg.uniform(480,760); put(np.sin(2*np.pi*(f*v+f*2.4*v*v))*np.exp(-v/.03)*np.minimum(1,v/.002),a,.045,-.2)
def key(f,g,d=2.8): n=int(d*2.2*SR); v=np.arange(n)/SR; return g*sum(a*np.sin(2*np.pi*f*m*v)*np.exp(-v*(1+.8*i)/d*1.6) for i,(m,a) in enumerate(((1,1),(2,.28),(3,.10),(4.02,.04))))*np.minimum(1,v/.012)
hz=lambda m:440*2**((m-69)/12)
for a,ms,g in((3.3,(62,69),.06),(4.6,(66,),.05),(6.5,(50,57,64),.065),(7.9,(69,),.05),(9.6,(55,62),.06),(11.3,(71,),.04),(13.2,(50,57,66),.07),(14.4,(69,74),.055),(15.4,(55,62,71),.065),(16.7,(50,57,66,69),.06)):
    for i,m in enumerate(ms): put(key(hz(m),g*(.8 if i else 1)),a+i*.08,1,(i-1.2)*.25)
n=int(2.2*SR); v=np.arange(n)/SR; ir=rg.normal(0,1,(n,2))*np.exp(-v/.5)[:,None]; ir=sosfilt(butter(2,3600,fs=SR,output='sos'),ir,axis=0); ir/=np.sqrt((ir**2).sum(0)); X=X+.16*np.stack([fftconvolve(X[:,i],ir[:,i])[:N] for i in(0,1)],1)
X*=np.minimum(1,t/.6)[:,None]*(1-ss(17.6,18.6))[:,None]; X=np.tanh(X*2.4); X*=.80/np.abs(X).max(); wavfile.write('a.wav',SR,(X*32767).astype(np.int16)); print([float(round(20*np.log10(np.sqrt((X[int(k*SR):int((k+1)*SR)]**2).mean())+1e-9),1)) for k in range(18)])
