import os; os.environ['OMP_NUM_THREADS']='1'
from film import *; cv2.setNumThreads(1)
G,rr=load(); W2,H2=1080,1440; pp=11.6; cx,cy=6.2,5.5   # 结放在偏左偏下
ims=[]
FL=list(FL); FL[0]=lin('3A5A79'); FL[1]=lin('7F92AB')
for k in ([int(a) for a in sys.argv[1:]] or range(7)):
    w=k/6; key=(np.array([1.35,1.55,1.80])*(1-w)+np.array([2.05,1.72,1.40])*w)*.92; sky=np.array([.30,.40,.54])*(1-w)+np.array([.55,.46,.42])*w
    S=light(d=(-.45,.50,.86),key=key,sky=sky,gr=FL[k],water=1,fill=np.array([.10,.12,.15])*(1-w)+np.array([.20,.13,.09])*w,sp=1.0); ro=[.12,-.10,.2,.1,-.15,.18,0][k]
    im,Z=shot([K(k,0,0,rr[k]*1.8+.3,ro,rr[k],COL[k],ero=.25,mel=.22)],G,None,cam((cx,cy-50,520),(cx,cy,2),pp*522),S,W2,H2,3)
    m=cv2.resize((Z>0).astype(np.float32),(W2//4,H2//4),interpolation=cv2.INTER_AREA); D=Dye(W2//4,H2//4,seed=k+3)
    for i in range(210): D.step(m,.016,stir=.055,keep=.9955)
    im=apply(im,11+k*7.3,pp,.95,None,ca=.36,dye=.72*(1-np.exp(-D.d*.9)),col=COL[k]*1.05+.02,sheen=(.80,.92,1.) if w<.5 else (1.,.95,.88),sh=.03 if k<2 else .07)
    s8=cv2.resize(np.minimum(im,3).astype(np.float32),(W2//8,H2//8),interpolation=cv2.INTER_AREA); im=im+cv2.resize(cv2.GaussianBlur(s8,(0,0),9),(W2,H2))*.07; im=grade(im,.74+.10*w)
    g=np.random.default_rng(k).random((H2,W2)).astype(np.float32); im=im+(cv2.GaussianBlur(g,(0,0),.7)-.5)[...,None]*.03; o=(np.clip(im,0,1)*255+.5).astype(np.uint8); Image.fromarray(o).save(f'poster{k}.jpg',quality=90); ims.append(cv2.resize(o,(360,480),interpolation=cv2.INTER_AREA)); print(k,flush=True)
Image.fromarray(np.concatenate(ims,1)).save('s.png')
