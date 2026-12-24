# 15 秒短版
import cv2,subprocess,re,os
s=open('snd.py').read()
def r(a,b):
    global s
    assert s.count(a)==1,a[:60]; s=s.replace(a,b)
r("D=37.13","D=15."); r("st=1-ss(5.6,9.2)","st=1-ss(1.35,2.3)"); r("np.arange(7.4,15.6,1.45)","np.arange(2.2,4.8,1.2)"); r("for a in(.5,2.3,4.1): put","for a in(.05,): put")
r("bp(rg.normal(0,1,n),700,3200); q/=q.std(); put(q*np.sin(np.pi*u/.8)**3*.05,11.65,1,.2)","bp(rg.normal(0,1,n),700,3200); q/=q.std()"); r("for k in range(4): put(wood(300+k*38,.09),12.45+k*.14,1,-.4)","")
s=s.replace(",12.95,1,-.4)",",1.62,1,-.4)").replace("put(drum(74,.4,.2),12.95)","put(drum(74,.4,.2),1.62)")
a=s.index("for a,ms,g in((7.8"); b=s.index(":",s.index("ss" if 0 else "in((7.8")); b=s.index("):\n",a)+3
s=s[:a]+"for a,ms,g in((1.7,(50,57,66,74),.095),(3.1,(64,71),.07),(4.5,(55,62,71),.08),(10.4,(62,69),.05),(11.65,(50,57,66,74),.085),(13.,(50,57,66,69),.06)):\n"+s[b:]
r("ss(16.4,18.)*(1-ss(36.,37.))","ss(4.4,5.6)*(1-ss(14.,14.8))"); r("splash(19.72,","splash(6.02,"); r("splash(20.42,","splash(6.72,"); r("breath(20.05","breath(6.35"); r("breath(21.75","breath(7.85"); r(".0045,22.25)",".0045,8.2)")
r("rg.uniform(18.2,21.5,90),rg.uniform(25.1,35.1,240),rg.uniform(27.7,30.7,420)","rg.uniform(5.2,7.6,60),rg.uniform(10.4,14.,110),rg.uniform(10.4,11.6,170)"); r("(25.6,26.8,29.8,32.9,34.7)","(10.7,12.5)"); r("ss(35.8,37.1)","ss(14.1,15.)"); r("'a.wav'","'a15.wav'")
open('snd15.py','w').write(s); subprocess.run(['python3','snd15.py'],check=True)
def fr(f,a,n,k=1.):
    c=cv2.VideoCapture(f); L={}; i=0; end=int(a+n*k)+1
    while i<=end:
        ok,x=c.read()
        if not ok: break
        if i>=a: L[i]=x
        i+=1
    return [L[min(max(L),int(a+j*k+.001))] for j in range(n)]
V=fr('v.mp4',122,48)+fr('v.mp4',387,120,1.25)+fr('v.mp4',579,60)+fr('P.mp4',4,84)+fr('B.mp4',27,36)+fr('v.mp4',726,102)
p=subprocess.Popen('ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr24 -s 720x1280 -r 30 -i - -i a15.wav -map 0:v -map 1:a -c:v libx264 -crf 23 -preset veryfast -pix_fmt yuv420p -vf scale=out_color_matrix=bt709 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 160k -t 15 -movflags +faststart s15.mp4'.split(),stdin=subprocess.PIPE)
N=len(V)
for i,x in enumerate(V): p.stdin.write(x.tobytes())
p.stdin.close(); assert p.wait()==0; print(N)
