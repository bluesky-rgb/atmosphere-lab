# 两个近景：水没过脚踝；盐船在水里化开
import refs,real,sys,subprocess,os; from refs import *
def shotA(t):
    k=ss(21.2,24.4,t); return (-31+1.6*k,20-1.2*k,31-1.2*k),(-4.3,-1.6,8.6),1390+90*k
def shotB(t):
    k=(t-21.)/3.4; return (.6*k,2-1.5*k,58-3*k),(.1,10.6+.3*k,1.5),3450+700*k
def tilt(o,c,w,s):
    # 焦点外慢慢虚掉
    d=np.clip((np.abs(np.arange(H)-c)-w)/(H*.42),0,1)[:,None,None]; a=cv2.GaussianBlur(o,(0,0),s*.45); b=cv2.GaussianBlur(o,(0,0),s); e=np.clip(d*2,0,1); f=np.clip(d*2-1,0,1); return (o*(1-e)+a*e)*(1-f)+b*f
class B_(Pool):
    def er(s,t): k=min(1,max(0,(t-20.6)/4.2)); return [.16+.46*k,.10+.44*k]
def frame(P,n,t,spp):
    e,a,f_=(shotA if n=='A' else shotB)(t); cam(e,a,f_); o=P.draw(t,spp); o=np.minimum(o,4); o=tilt(o,590 if n=='A' else 640,150 if n=='A' else 260,5.5 if n=='A' else 4); real.CX,real.CY=(330,520) if n=='A' else (380,560); g=grade(o,t+(3 if n=='A' else 9)); return g
CUT={'A':(21.35,78,2,Pool),'B':(21.3,91,2,B_)}
if __name__=='__main__':
    m,n=sys.argv[1:3]; T1,N,spp,K=CUT[n]; P=K(17.6 if n=='A' else 19.2); 
    if n=='B': P.leg=lambda i,t,g=P.leg:g(i,max(t,21.3))   # 脚已经放稳
    while P.t<T1-1e-4: P.step(min(T1,P.t+1/30))
    if m=='k':
        im=[]
        for i in range(N):
            P.step(T1+(i+1)/30)
            if i in(2,N//2,N-2): t0=time.time(); im.append(cv2.resize(frame(P,n,P.t,1),(450,800),interpolation=cv2.INTER_AREA)); print(time.time()-t0)
        cv2.imwrite(f'k{n}.png',(np.hstack(im)*255).clip(0,255).astype(np.uint8)[...,::-1])
    else:
        p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -c:v libx264 -crf 16 -preset veryfast -pix_fmt yuv420p -vf scale=out_color_matrix=bt709 -colorspace bt709 -color_primaries bt709 -color_trc bt709 tmp_{n}.mp4'.split(),stdin=subprocess.PIPE); G=np.random.default_rng(2)
        out=lambda g:p.stdin.write(((g+(G.random((H,W,1),np.float32)-.5)*.012)*255+.5).clip(0,255).astype(np.uint8).tobytes()); last=None
        for i in range(N):
            P.step(T1+(i+1)/30); i%15 or print(n,i,flush=True)
            if n=='A': out(frame(P,n,P.t,spp)); continue
            if i%2 and i<N-1: continue        # 盐化得慢，隔一张画一张，中间补
            g=frame(P,n,P.t,1)
            if last is not None and i%2==0: out((g+last)/2)
            out(g); last=g
        p.stdin.close(); assert p.wait()==0; os.rename(f'tmp_{n}.mp4',f'{n}.mp4')
