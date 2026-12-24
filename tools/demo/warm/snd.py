import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000; D=37.13; N=int(SR*D); t=np.arange(N)/SR; rg=np.random.default_rng(4); X=np.zeros((N,2))
ss=lambda a,b:np.clip((t-a)/(b-a),0,1)**2*(3-2*np.clip((t-a)/(b-a),0,1)); bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x,axis=0); lp=lambda x,a:sosfilt(butter(2,a,fs=SR,output='sos'),x,axis=0)
no=lambda:rg.normal(0,1,(N,2)); st=1-ss(5.6,9.2)
def put(x,at,g=1,pan=0.):
    i=int(at*SR); n=min(len(x),N-i)
    if n>0: X[i:i+n,0]+=x[:n]*g*(1-pan*.6); X[i:i+n,1]+=x[:n]*g*(1+pan*.6)
# 风和浪
w=bp(no(),180,900); w/=w.std(); gu=.5+.3*np.sin(1.3*t)+.2*np.sin(3.1*t+1); X+=w*(st*gu*.085)[:,None]
h=bp(no(),1800,6500); h/=h.std(); X+=h*(st*(.35+.65*np.clip(np.sin(2.6*t+.4),0,1)**2)*.045)[:,None]
r=lp(no(),110); r/=r.std(); X+=r*(st*.10)[:,None]
# 风停以后，水轻轻拍
for a in np.arange(7.4,15.6,1.45):
    a+=rg.uniform(-.2,.2); n=int(1.5*SR); u=np.arange(n)/SR; q=bp(rg.normal(0,1,n),350,1700); q/=q.std(); put(q*np.sin(np.pi*np.clip(u/1.5,0,1))**2*.022,a,1,rg.uniform(-.7,.7))
def drum(f,d,g): n=int(d*4*SR); u=np.arange(n)/SR; return g*np.sin(2*np.pi*(f*u+f*.5*.05*(1-np.exp(-u/.05))))*np.exp(-u/d)*np.minimum(1,u/.004)
def wood(f,g): n=int(.4*SR); u=np.arange(n)/SR; return g*(np.sin(2*np.pi*f*u)+.5*np.sin(2*np.pi*f*2.71*u)*np.exp(-u/.02))*np.exp(-u/.05)*np.minimum(1,u/.0015)
for a in(.5,2.3,4.1): put(drum(58,.35,.34),a); put(wood(410,.13),a)
# 绳子：甩、绕三圈、绷住
n=int(.8*SR); u=np.arange(n)/SR; q=bp(rg.normal(0,1,n),700,3200); q/=q.std(); put(q*np.sin(np.pi*u/.8)**3*.05,11.65,1,.2)
for k in range(4): put(wood(300+k*38,.09),12.45+k*.14,1,-.4)
n=int(1.1*SR); u=np.arange(n)/SR; ph=np.cumsum(38+14*np.sin(2*np.pi*1.1*u)+rg.normal(0,1,n)*3)/SR; cr=np.clip(np.sin(2*np.pi*ph),.93,1)-.93; cr=bp(cr*14,250,1500); put(cr/np.abs(cr).max()*np.sin(np.pi*u/1.1)*.05,12.95,1,-.4); put(drum(74,.4,.2),12.95)
# 暖的几个音
def key(f,g,d=2.6): n=int(d*2.2*SR); u=np.arange(n)/SR; return g*sum(a*np.sin(2*np.pi*f*m*u)*np.exp(-u*(1+.8*i)/d*1.6) for i,(m,a) in enumerate(((1,1),(2,.28),(3,.10),(4.02,.04))))*np.minimum(1,u/.008)
hz=lambda m:440*2**((m-69)/12)
for a,ms,g in((7.8,(50,),.09),(9.2,(57,66),.07),(10.6,(62,69),.07),(13.0,(50,57,66,74),.095),(14.8,(64,71),.07),(16.5,(55,62,71),.08),(18.2,(57,66),.05),(27.7,(62,69),.05),(29.2,(57,64,73),.045),(31.0,(50,57,66,74),.08),(32.5,(55,62,71),.05),(34.0,(50,57,66,69),.075)):
    for i,m in enumerate(ms): put(key(hz(m),g*(.8 if i else 1)),a+i*.07,1,(i-1.5)*.25)
# 脚进水，盐细细地化
# 从这里开始是真的水：房间底噪、脚入水、吸一口气、长长呼出来
rm=bp(no(),90,420); rm/=rm.std(); X+=rm*(ss(16.4,18.)*(1-ss(36.,37.))*.006)[:,None]
def splash(at,g,pan):
    n=int(1.5*SR); u=np.arange(n)/SR; q=bp(rg.normal(0,1,n),260,1300); q/=q.std(); put(q*np.minimum(1,u/.16)*np.exp(-np.maximum(u-.16,0)/.30)*.055*g,at,1,pan)
    for k in range(46): d=abs(rg.normal(0,.42)); f=rg.uniform(380,1500); m=int(.09*SR); v=np.arange(m)/SR; put(np.sin(2*np.pi*(f*v+f*rg.uniform(1.2,3.5)*v*v))*np.exp(-v/rg.uniform(.012,.03))*np.minimum(1,v/.002),at+.05+d,g*rg.uniform(.012,.05)*np.exp(-d*1.6),pan+rg.uniform(-.3,.3))
splash(19.72,1.6,-.25); splash(20.42,1.35,.25)
def breath(at,d,pk,f0,f1,g):
    n=int(d*SR); u=np.arange(n)/n; w=rg.normal(0,1,n); o=np.zeros(n)
    for c,bw,a in((f0,.35,1.),(f1,.25,.6),(f1*2.1,.3,.25)): q=bp(w,c*(1-bw),c*(1+bw)); o+=a*q/q.std()
    e=np.where(u<pk,(u/pk)**1.4,np.maximum(0,1-(u-pk)/(1-pk))**1.7); put(o*e*g,at)
n=int(1.5*SR); u=np.arange(n)/SR; q=bp(rg.normal(0,1,n),900,5200); q/=q.std(); put(q*np.sin(np.pi*u/1.5)**2*(.6+.4*np.sin(u*23)*np.sin(u*9))*.0045,22.25)   # 毛衣窸窣
breath(20.05,.50,.72,1500,3300,.024); breath(21.75,2.3,.17,620,1450,.055)
for a in np.sort(np.r_[rg.uniform(18.2,21.5,90),rg.uniform(25.1,35.1,240),rg.uniform(27.7,30.7,420)]): f=rg.uniform(1800,5200); n=int(.03*SR); u=np.arange(n)/SR; put(np.sin(2*np.pi*(f*u+f*4*u*u))*np.exp(-u/.005),a,rg.uniform(.003,.011),rg.uniform(-.5,.5))
for a in(25.6,26.8,29.8,32.9,34.7): f=rg.uniform(500,800); n=int(.12*SR); u=np.arange(n)/SR; put(np.sin(2*np.pi*(f*u+f*2.4*u*u))*np.exp(-u/.03)*np.minimum(1,u/.002),a,.05,rg.uniform(-.4,.4))
n=int(2.4*SR); u=np.arange(n)/SR; ir=rg.normal(0,1,(n,2))*np.exp(-u/.6)[:,None]; ir=lp(ir,3800); ir/=np.sqrt((ir**2).sum(0)); wet=np.stack([fftconvolve(X[:,i],ir[:,i])[:N] for i in(0,1)],1); X=X+.22*wet
X*=np.minimum(1,t/.25)[:,None]*(1-ss(35.8,37.1))[:,None]; X=np.tanh(X*1.5); X*=.82/np.abs(X).max(); wavfile.write('a.wav',SR,(X*32767).astype(np.int16))
