import numpy as np, ctypes, time, math
L=ctypes.CDLL('./sim.so'); f=np.ctypeslib.ndpointer(np.float32,flags='C'); I=np.ctypeslib.ndpointer(np.int32,flags='C')
L.step.argtypes=[f,f,f,f,I,f,ctypes.c_int]+[ctypes.c_float]*3+[ctypes.c_int]+[ctypes.c_float]*4
sm=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
N=4100; R,C=50.,15.; DUR=23.; rng=np.random.default_rng(8)
first=np.array([.55,1.15,1.42,1.85,2.02,2.16,2.3,2.38,2.46]); u=np.sort(rng.random(N-len(first))); T0=np.r_[first,2.5+2.55*u**.72]
size=rng.normal(1,.055,N).clip(.84,1.14); slim=rng.normal(1,.07,N).clip(.82,1.18); late=rng.uniform(0,1.5,N)
P=np.zeros((N,6),np.float32); V=np.zeros((N,6),np.float32); on=np.zeros(N,np.int32); hit=-np.ones(N,np.float32); ht=np.full(N,-1.)
FP=[(3,-6),(-8,5),(9,8),(-3,-13),(-14,-4),(12,-9),(1,12),(-10,-14),(6,1)]
def dims(t):
    k=sm(8.2+late*.6,11.4+late,t)       # 每粒熟得有先有后
    return (1.0*size/slim**.5*(1+.40*k)).astype(np.float32),(3.3*size*slim*(1+.42*k)).astype(np.float32)
S=4; hz=120; fr=int(DUR*hz); O=np.zeros((fr,N,6),np.float32); a=time.time()
r,l=dims(0)
for i in range(fr):
    t=i/hz
    if t>8 and i%2==0: r,l=dims(t)
    for k in np.where((T0<=t)&(on==0))[0]:
        on[k]=1; th=rng.uniform(0,2*math.pi); z=rng.uniform(-.8,.8); d=np.array([math.cos(th)*(1-z*z)**.5,math.sin(th)*(1-z*z)**.5,z])*l[k]/2
        if k<9: c=np.array([*FP[k],62.])
        else: q=t*2.3; rr=9*rng.random()**.5; an=rng.uniform(0,6.28); c=np.array([13*math.cos(q)+rr*math.cos(an),6+11*math.sin(q*1.3)+rr*math.sin(an),68+rng.uniform(0,8)])
        P[k]=np.r_[c-d,c+d]; V[k]=np.r_[rng.normal(0,9,2),-230,rng.normal(0,9,2),-230]+rng.normal(0,12,6)
    for _ in range(S): L.step(P,V,r,l,on,hit,N,R,C,1/hz/S,4 if t<8 else 5,2000. if t<8 else 2600.,.9995 if t<5.6 else .982,.55 if t<8 else .30,.32 if t<6 else 0.)
    n=(hit>=0)&(ht<0); ht[n]=t; O[i]=P; O[i][on==0]=1e4
    if i%360==0: print(t,int(on.sum()),'z95',round(float(np.percentile(P[on==1][:,2],97)),1) if on.sum() else 0,'v',round(float(np.abs(V[on==1]).mean()),1) if on.sum() else 0,round(time.time()-a),flush=True)
np.save('traj.npy',O); np.savez('meta.npz',ht=ht,hit=hit,size=size,slim=slim,late=late,ref=rng.normal(0,1,(N,3)),rnd=rng.random((N,4)))
