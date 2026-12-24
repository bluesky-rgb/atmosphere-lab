# 鞋带自己解开，盖子提走，露出盐船。固定机位，只重画会动的地方
from pack import *
import subprocess, os
L.setmask.argtypes=[ctypes.c_void_p]; W,H,FPS=720,1280,24; ROT=.86
ss=lambda a,b,t:(lambda x:x*x*(3-2*x))(min(1,max(0,(t-a)/(b-a))))
EYE=(-14,-430,760); AT=(0,8,34); F=2.62
def bowlace(u,sl):
    ex=[-48+24*i for i in range(4)]; o=[]; r=1.55; up=1.4; cx=40.
    o.append(tube(b3([(ex[0],-19,-.5),(ex[0],-14,up),(ex[0],14,up),(ex[0],19,-.5)]),r))
    for i in range(3):
        for s,h in((1,0),(-1,2.6)): o.append(tube(b3([(ex[i]+1,-19*s,-.5),(ex[i]+5,-14*s,up),((ex[i]+ex[i+1])/2,0,up+h),(ex[i+1]-5,14*s,up),(ex[i+1]-1,19*s,-.5)]),r))
    sp=sl*13
    for s in(1,-1): o.append(tube(b3([(ex[3]+1,19*s,-.5),(ex[3]+4,15*s,up),(cx-6,4*s+sp*s*.8,up+1),(cx,sp*s,up+2.4*(1-sl))]),r))
    k=max(0,1-u)**.85
    if k>.04:
        for s in(1,-1):
            P=np.array([(0,0,2.5),(3,14*s,5.5),(13,36*s,4),(27,46*s,.6),(34,34*s,.2),(22,16*s,2.4),(2,1*s,2.8)],float); P[:,:2]*=k; P[:,2]=P[:,2]*(.45+.55*k)+up; P[:,0]+=cx; o.append(tube(b3(P.tolist()),r))
    if sl<.25: g=1-sl*3; o.append(tube(b3([(cx-2.5*g,-4*g,up+3),(cx+1,-4.5*g,up+5.5*g),(cx+2.5*g,0,up+6.2*g),(cx+1,4.5*g,up+5.5*g),(cx-2.5*g,4*g,up+3)]),r*1.12))
    # 两根带头：先松松搭着，被拉直，结一散又软下来
    te=ss(0,.22,u)*(1-sl)
    for s in(1,-1):
        A=np.array([(0,0,2.5),(15,7*s,2.5),(30,16*s,0),(48,13*s,-.1),(62,22*s,-.1)],float)
        q=np.array([0,.25,.5,.75,1.])[:,None]; tip=np.array([62+300*u,22*s+34*s*u,-.1+120*u]); T_=np.array([0,0,2.5])+q*(tip-np.array([0,0,2.5])); 
        S=np.array([(0,sp*s,.1),(22,(20)*s,0),(40,15*s,0),(56,30*s,0),(70,44*s,0)],float)
        P=(A*(1-te)+T_*te) if sl==0 else (T_*(1-sl)+S*sl); P[:,2]=np.maximum(P[:,2],-.1); P[:,2]+=up; P[:,0]+=cx; o.append(tube(b3(P.tolist()),r))
    return np.vstack(o)
B0=[0,0,ROT,1]
def boats():
    bs=[]; c,s=math.cos(ROT),math.sin(ROT)
    for r in range(2):
        for i in range(8): x=-94.5+i*27; y=30.5 if r else -30.5; bs.append([x*c-y*s,x*s+y*c,34.6,ROT+math.pi/2+.03*((i*7+r*3)%5-2)])
    return f(bs)
def state(t):
    u=ss(.7,2.35,t); sl=ss(2.35,2.95,t); l=max(0,(t-3.05)/1.45); l=min(1,l); e=l*l*(3-2*l)
    LP=[150*e*e,430*e*e,46.5+250*e,ROT+.22*e,-.10*math.sin(math.pi*min(1,l*1.6))*(l>0),float(l<1),0]
    return u,sl,l,LP
def setup(t):
    u,sl,l,LP=state(t); L.light(f([*(np.array(sunc[:3])/np.linalg.norm(sunc[:3])),*sunc[3:]]+[0]*9)); q=place(bowlace(u,sl),LP) if l<1 else f(np.zeros((1,7))+[0,0,-900,0,0,-900,.1]); b=boats(); op=l>0
    L.scene(f(B0),f(LP),int(op),b,len(b) if op else 0,f(q),len(q)); return l
def draw(spp,mask=None,o=None,g=None):
    cm=f([*EYE,*AT,F*W,0]); o=np.zeros((H,W,3),np.float32) if o is None else o.copy(); g=np.zeros((H,W,6),np.float32) if g is None else g.copy(); m=None if mask is None else np.ascontiguousarray(mask,np.uint8); L.setmask(None if m is None else m.ctypes.data); jobs=list(range(0,H,16))
    def w():
        while jobs: y=jobs.pop(0); L.render(cm,W,H,y,min(H,y+16),spp,o,g)
    th=[threading.Thread(target=w) for _ in(0,1)]; [x.start() for x in th]; [x.join() for x in th]; return o,g
def lacemask():
    G=[];O=[]
    for t in(0,1.0,1.4,1.8,2.35,2.6,2.95): setup(t); o,g=draw(2); G.append(g); O.append(cv2.GaussianBlur(np.minimum(o,3),(0,0),4))
    G=np.stack(G); O=np.stack(O); d=((np.ptp(G,0).max(2)>.12)|(np.ptp(O,0).max(2)>.16)).astype(np.uint8); return cv2.dilate(cv2.morphologyEx(d,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)),np.ones((25,25),np.uint8))
if __name__=='__main__':
    if sys.argv[1]=='k':
        im=[]
        for t in map(float,sys.argv[2].split(',')): t0=time.time(); setup(t); o,g=draw(3); im.append(cv2.resize(tone(den(o,g,3)),(360,640),interpolation=cv2.INTER_AREA)); print(t,round(time.time()-t0,1),flush=True)
        cv2.imwrite('u.png',np.hstack(im)[...,::-1])
    else:
        SP=8; N=int(5.6*FPS); M=lacemask(); print('mask',M.mean(),flush=True); setup(0); o0,g0=draw(SP)
        p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -crf 19 -preset veryfast -pix_fmt yuv420p -movflags +faststart tmp_untie.mp4'.split(),stdin=subprocess.PIPE); last=None; key=None
        for i in range(N):
            t=i/FPS; k=state(t); k=str(k)
            if k!=key:
                setup(t); o,g=draw(SP,M,o0,g0) if t<=3.05 else draw(SP); last=tone(den(o,g,3)); key=k
                if i%12==0: print(i,flush=True)
            p.stdin.write(last.tobytes())
        cv2.imwrite('untie_end.png',last[...,::-1]); p.stdin.close(); assert p.wait()==0; os.rename('tmp_untie.mp4','untie.mp4')
