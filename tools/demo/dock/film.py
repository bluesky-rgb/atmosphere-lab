# 《靠岸》木刻动画。盐船、鞋、绳子、月亮，全是一刀一刀刻出来的。
from cutlib import *
import sys, subprocess
from PIL import Image,ImageDraw,ImageFont
W,H,FPS,DUR=1080,1920,15,25.0
rg=np.random.default_rng(11); U=lambda a,b:rg.uniform(a,b)
ss=lambda a,b,t:(lambda x:x*x*(3-2*x))(min(1,max(0,(t-a)/(b-a)))); mix=lambda a,b,t:a+(b-a)*t
HZ=930; MX,MY0,MR=700,520,150
storm=lambda t:1-ss(5.6,9.2,t)
def eta(x,t,p,s):
    # 浪：风大时又高又尖，风停了只剩一点起伏
    k=.0105/(.55+.9*p); a=(20+92*p)*s; q=x*k; w=np.sin(q-2.3*T(t))+.45*np.sin(2.1*q-3.3*T(t)+1.3+p*4); pk=np.abs(np.sin(.5*q-1.05*T(t)+p*5.)); calm=(1.6+5*p)*np.sin(q*1.4-1.0*t+p*9)
    return -a*(w*.42+(1-pk)**1.6*.95-.35)+calm
_ts=np.linspace(0,30,3001); _sp=np.array([mix(.34,1.,storm(x)) for x in _ts]); _Ti=np.cumsum(_sp)*.01; T=lambda t:np.interp(t,_ts,_Ti)
_dr=np.cumsum([mix(26,235,storm(x)) for x in _ts])*.01; DR=lambda t:np.interp(t,_ts,_dr)   # 镜头跟着鞋往右走
# 水的分层
LY=[]; y=HZ+4; 
while y<H+140:
    p=(y-HZ)/(H-HZ); st=[]; 
    for r in range(1 if p<.12 else 2):
        x=0.; per=2400
        while x<per: L=U(70,200)*(1+1.2*p); st.append((x,L,r*(9+13*p)+U(-2,2),(2.4+6.*p)*U(.7,1.15),U(0,1),int(U(0,900)))); x+=L+U(16,64)*(1+p)
    LY.append((y,p,st)); y+=(12+20*p)*(1 if p<.12 else 1.75)
MO=[]
for r in np.arange(MR+22,1500,19):
    n=int(5+r/50); a0=U(0,6.28)
    for k in range(n):
        if rg.random()<min(.60,(r-MR)/1000): continue
        MO.append((r,a0+k*2*math.pi/n+rg.normal(0,.03),2*math.pi/n*U(.55,.86),max(1.8,6.8-(r-MR)/130),int(U(0,900))))
RN=[(U(-300,W+500),U(0,1),U(70,170),U(2.2,5.2),U(1500,2100),int(U(0,900))) for _ in range(120)]
CL=[(U(-200,W+1400),70+i*62+U(-14,14),U(260,620),U(5,11),int(U(0,900)),U(.12,.3)) for i in range(13) for _ in range(3)]
def presh(sc):
    s,c=surf(720,340,sc*1.); c.translate(50,285); c.scale(1,-1); shoe(c); return s
SA,SB=presh(1.0),presh(.76)
def put(c,s,x,y,rot,sc):  # 以鞋底中点为支点
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(1/ sc*sc,1); c.translate(-(50+304)*sc,-285*sc); c.set_source_surface(s,0,0); c.get_source().set_filter(C.FILTER_BILINEAR); c.paint(); c.restore()
def eye(x,y,rot,sc): q=((250-304)*sc,-234*sc); return x+q[0]*math.cos(rot)-q[1]*math.sin(rot),y+q[0]*math.sin(rot)+q[1]*math.cos(rot)
REF=[(yy,xx,L,int(U(0,900))) for yy in range(8,150,14) for xx,L in ((U(-300,-200),U(80,170)),(U(-120,-20),U(80,170)),(U(60,140),U(80,160)))]
def refl(c,x,y,sc,a,t):
    for yy,xx,L,sd in REF:
        w=8*(1-yy/210)*a*sc
        if w<.8: continue
        q=np.linspace(0,1,8); X=x+(xx+q*L)*sc+4*np.sin(t*1.5+yy*.08); cut(c,np.c_[X,y+(yy+2.5*np.sin(q*5+sd+t*1.2))*sc],w,RED if sd%5 else YEL,sd=sd)
def pos(t):
    s=storm(t); out=[]
    for (bx,by,sc,lag) in((560,1360,1.0,0.),(650,1165,.76,.5)):
        p=(by-HZ)/(H-HZ); tt=t-lag*.12; x=bx+s*(34*math.sin(1.3*tt+lag*3)); 
        # 被缆绳拽住的那一下
        if t>12.9: u=t-12.9-lag*.25; x+=0 if u<0 else 16*math.exp(-1.6*u)*math.sin(5*u)
        xs=np.linspace(x-230*sc,x+230*sc,9); e=eta(xs+DR(t),t,p,s); m=np.polyfit(xs-x,e,1); out.append((x,by+m[1]+8*sc,float(np.arctan(m[0]))*(.95 if s>.02 else 1),sc,p))
    return out
def rope(c,P,w): B=bez(P); cut(c,B,w+7,IND,(0,1),step=12); cut(c,B,w,PAP,(0,1),step=12)
REAL=0; TX={}; HL={}
def text(c,t,s,x,y,size,col,a0,a1,b0=99,b1=100,vert=True,wt='Bold',serif=True,gap=1.1):
    a=ss(a0,a1,t)*(1-ss(b0,b1,t)); 
    if a<=0: return
    k=(s,size,col,vert)
    if k not in TX:
        f=ImageFont.truetype('/usr/share/fonts/opentype/noto/Noto%sCJK-%s.ttc'%('Serif' if serif else 'Sans',wt),size,index=2); g=int(size*gap); im=Image.new('L',(size*2,g*len(s)+size) if vert else (int(f.getlength(s))+size,size*2),0); d=ImageDraw.Draw(im)
        if vert:
            for i,ch in enumerate(s): d.text((size*.62 if ch in '。，' else 0,i*g-(size*.62 if ch in '。，' else 0)),ch,font=f,fill=255)
        else: d.text((0,0),s,font=f,fill=255)
        TX[k]=np.asarray(im,np.float32)/255
    # 墨是一点点压上去的：按颗粒的先后显出来
    m=TX[k]; h,w=m.shape; n=GR[:h,:w]; hl=HL.setdefault(k,cv2.GaussianBlur(cv2.dilate(cv2.copyMakeBorder(TX[k],24,24,24,24,cv2.BORDER_CONSTANT),np.ones((25,25),np.uint8)),(0,0),2)); ha=hl*min(1,a*2.5); hh,hw=ha.shape; B_=np.zeros((hh,hw,4),np.uint8); [B_.__setitem__((Ellipsis,i),ha*IND[ci]*255+.5) for i,ci in enumerate((2,1,0))]; B_[...,3]=ha*255+.5; hq=C.ImageSurface.create_for_data(bytearray(B_.tobytes()),C.FORMAT_ARGB32,hw,hh); c.set_source_surface(hq,x-24,y-24); c.paint(); v=np.clip((a*1.25-n)/.18,0,1)*m if a<1 else m; A=np.zeros((h,w,4),np.uint8); 
    for i,ci in enumerate((2,1,0)): A[...,i]=(v*col[ci]*255+.5)
    A[...,3]=v*255+.5; q=C.ImageSurface.create_for_data(bytearray(A.tobytes()),C.FORMAT_ARGB32,w,h); c.set_source_surface(q,x,y); c.paint()
_n=lambda kx,ky,sd:cv2.resize(np.random.default_rng(sd).random((H//ky+2,W//kx+2)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
GR=np.clip(_n(3,3,1)*.55+_n(60,60,2)*.45,0,1); GR=(GR-GR.min())/(GR.max()-GR.min())
FOOT=bez([(-68,250),(-74,180),(-82,120),(-80,86),(-84,62),(-72,48),(-60,50),(-58,32),(-40,26),(-32,38),(-28,16),(-8,10),(0,28),(6,6),(28,4),(32,26),(44,6),(66,14),(72,52),(70,130),(64,200),(64,250),(62,470),(-66,470),(-68,250)],8)
def foot(c,x,y,sc,m):
    c.save(); c.translate(x,y); c.scale(sc*m,sc); poly(c,FOOT); c.set_source_rgb(*PAP); c.fill_preserve(); c.set_source_rgb(*IND); c.set_line_width(7); c.stroke()
    for k,(a,b) in enumerate((((-30,120),(-22,236)),((2,112),(2,232)),((34,118),(26,222)))): cut(c,[a,((a[0]+b[0])/2-2,170),b],7,IND,(.05,.5),sd=k)
    for k in range(6): cut(c,[(-66,240+k*22),(-46+k*2,246+k*22),(-22,244+k*22)],6-k*.3,IND,(.02,.1),sd=9+k)
    for xx,yy in ((48,34),(16,28),(-16,34),(-44,48),(-68,68)): cut(c,[(xx-10,yy),(xx,yy-5),(xx+10,yy)],5,IND,(.3,.7))
    P=[(-84,352),(82,352)]+bez([(92,470),(94,560),(78,618),(0,640),(-80,618),(-98,560),(-96,470)],8).tolist(); poly(c,P); c.set_source_rgb(*IND); c.fill_preserve(); c.set_source_rgb(*PAP); c.set_line_width(5); c.stroke(); cut(c,[(-82,384),(0,392),(80,384)],6,PAP,(.05,.95))
    for k in range(7): cut(c,[(-66+k*21,410),(-69+k*22,480),(-70+k*22.5,570-abs(k-3)*8)],5,PAP,(.02,.3),sd=30+k)
    c.restore()
HU=bez([(0,-62),(17,-36),(24,0),(21,34),(12,56),(0,60),(-12,56),(-21,34),(-24,0),(-17,-36),(0,-62)],8)
def sboat(c,x,y,r,sc,d,sd):
    # d 0..1 化开的程度
    if d>=1: return
    w=int(170*sc); s,k=surf(w,w); k.translate(w/2,w/2); k.rotate(r); k.scale(sc*(1-.25*d),sc*(1-.25*d)); poly(k,HU); k.set_source_rgb(*PAP); k.fill_preserve(); k.set_source_rgb(*IND); k.set_line_width(5); k.stroke(); poly(k,HU*[.62,.44]+[0,22]); k.set_source_rgb(*IND); k.fill(); poly(k,HU*[.44,.32]+[0,25]); k.set_source_rgb(*RED); k.fill(); cut(k,[(0,-54),(-1,-34),(0,-10)],4,IND); [cut(k,[(q*6,-40+abs(q)*10),(q*9,-22+abs(q)*8),(q*8,-10+abs(q)*6)],3.4,IND) for q in(-1,1)]
    for j in range(3): cut(k,[(-17+j*3,-6+j*9),(-20+j*2,12+j*9),(-15+j*2,30+j*8)],3.4,IND,sd=j)
    s.flush(); a=arr(s); n=GR[sd:sd+w,sd:sd+w]; a[:]=(a*np.clip((n-(d*.95-.1))/.07,0,1)[...,None]).astype(np.uint8); s.mark_dirty(); c.set_source_surface(s,x-w/2,y-w/2); c.paint()
SHT=bez([(0,-128),(34,-116),(50,-70),(46,-14),(38,40),(42,86),(30,122),(0,130),(-30,122),(-42,86),(-38,40),(-48,-14),(-46,-70),(-28,-118),(0,-128)],8)
def topshoe(c,x,y,r,m):
    c.save(); c.translate(x,y); c.rotate(r); c.scale(m*1.12,1.12); poly(c,SHT*1.09); c.set_source_rgb(*YEL); c.fill(); poly(c,SHT); c.set_source_rgb(*RED); c.fill(); poly(c,bez([(0,8),(24,20),(28,70),(20,108),(0,114),(-20,108),(-28,70),(-24,20),(0,8)])); c.set_source_rgb(*IND); c.fill()
    for k in range(5): cut(c,[(30-k*2,-104+k*13),(39-k,-86+k*13),(43-k,-60+k*13)],5,IND,(.05,.4),sd=k)
    for k in range(3): cut(c,[(-22,-34+k*15),(0,-40+k*15),(20,-33+k*15)],7,PAP,sd=k)
    cut(c,bez([(18,-30),(46,-44),(70,-26),(84,-46),(104,-40)]),6,PAP,(.05,.9)); cut(c,bez([(-18,-28),(-50,-20),(-62,-46),(-86,-50)]),6,PAP,(.05,.9)); c.restore()
def basin(c,t):
    # 月亮就是那盆水
    X,Y,R=W/2,760,462; k=ss(15.6,16.8,t); g=ss(15.2,16.1,t); cy=Y
    c.set_source_rgb(*PAP); c.arc(X,Y,R*mix(1,1.0,g)+30*g,0,7); c.fill(); c.set_source_rgb(*IND); c.arc(X,Y,R+2*g,0,7); c.fill(); c.set_source_rgb(*YEL); c.arc(X,Y,R-7*g,0,7); c.fill()
    c.save(); c.arc(X,Y,R-8,0,7); c.clip(); 
    for i in range(9):
        u=((t*.16+i/9)%1); r=60+u*(R-70); al=math.sin(math.pi*u)*k
        for j in range(5):
            a=j*1.2566+i*.7+.15*math.sin(t*.4+i); q=np.linspace(a,a+.62+.3*((i*j)%3)/3,16); w=7*al
            if w>1: cut(c,np.c_[X+r*np.cos(q),Y+r*np.sin(q)],w,PAP if (i+j)%4 else RED,sd=i*7+j)
    dv=(1-ss(15.9,17.8,t))*1420+3*math.sin(t*1.1); d=ss(18.2,23.6,t)
    if not REAL: e=.4+.6*k; sboat(c,X-318*e+10*math.sin(t*.5),Y-120*e+10*math.sin(t*.7+1),.55+.14*math.sin(t*.6),1.75*min(1,k*1.2)+.01,d,40); sboat(c,X+92*e+14*math.sin(t*.47+2),Y-300*e+8*math.sin(t*.63+3),1.25+.14*math.sin(t*.52+1),1.75*min(1,k*1.2)+.01,min(1,d*1.08),300)
    c.restore(); c.save(); REAL or foot(c,X-128,Y-128+dv,1.18,1); REAL or foot(c,X+128,Y-128+dv+6*math.sin(t*1.3),1.18,-1); c.restore()
    if g>.5:
        for sg in(-1,1): pass
def sky(c,t,my,show):
    s=storm(t); 
    for r,a,sp,w,sd in MO:
        g=ss(0,1,(show*1650-r)/160); 
        if g<=0: continue
        a=a+.012*t*(1 if int(r)%2 else -1); q=np.linspace(a,a+sp*g,14); P=np.c_[MX+r*np.cos(q),my+r*np.sin(q)]; P=P[P[:,1]<HZ-6] if t<14.9 else P
        if t>16.6 and not REAL: ym=760+(P[:,1].mean()-my)*455/MR; w=w*(1-ss(1290,1400,ym)*ss(16.8,18.3,t))
        if w*g>.8 and len(P)>4 and P[:,0].max()>-20 and P[:,0].min()<W+20: cut(c,P,w*g,PAP,sd=sd,step=12)
def frame(t):
    s=storm(t); sf,c=surf(W,H); c.set_source_rgb(*IND); c.paint(); z=ss(14.3,16.4,t); z=z*z*(3-2*z)*.5+z*.5; Z=mix(1,455/MR,z); mr=ss(7.6,10.6,t); my=mix(HZ+MR+40,MY0,mr); cx,cy=mix(MX,W/2,z),mix(my,760,z)
    c.save(); c.translate(cx,cy); c.scale(Z,Z); c.translate(-MX,-my)
    if s<.98 and mr>0: sky(c,t,my,ss(9.2,12.2,t)*1.)
    if s>0: 
        for x,y,L,w,sd,v in CL:
            X=(x-DR(t)*v)%(W+1500)-600; q=np.linspace(0,1,10); ww=w*min(1,s*1.4)
            if ww>1 and X<W: cut(c,np.c_[X+q*L,y+10*np.sin(q*4+sd)],ww,PAP if sd%7 else RED,sd=sd,step=16)
        for i,(x,ph,L,w,v,sd) in enumerate(RN):
            if i/120>s*1.15: continue
            u=(ph+t*v/2100)%1; Y=-200+u*(HZ+500); X=(x-DR(t)*.25)%(W+800)-200-u*330; cut(c,[(X,Y),(X-L*.16,Y+L*.5),(X-L*.32,Y+L)],w*min(1,s*1.5),PAP,sd=sd,step=20)
    if mr>0:
        c.set_source_rgb(*YEL); c.arc(MX,my,MR,0,7); c.fill()
        for k in range(1,28,2):
            y=-MR+14+k*10; w=math.sqrt(max(0,MR**2-y*y)); 
            if w>50 and z<.5: cut(c,[(MX-w+w*.12*(k%5),my+y),(MX-w+w*.12*(k%5)+w*(.5+.1*(k%4)),my+y)],2.6*(1-2*z),PAP,sd=k)
    if z<1:
        P=pos(t); A,B=P; px=mix(1700,150,ss(8.6,12.3,t)**.9) ; thr=ss(11.7,12.5,t); done_post=done_b=done_a=0; pb=HZ+34
        def post():
            if px>W+80: return
            y0,y1=790,1260; w=84; c.set_source_rgb(*IND); c.rectangle(px-w/2-8,y0-8,w+16,y1-y0+8); c.fill(); c.set_source_rgb(*YEL); c.rectangle(px-w/2,y0,w,y1-y0); c.fill()
            for k in range(7): xx=px-w/2+7+k*(w-12)/6; cut(c,[(xx,y0+8),(xx+1.5,(y0+y1)/2),(xx-1,y1+8)],2.4+k*1.5,IND,(.1,.95),sd=k,step=16)
        def lace(Q,k,hy):
            if t<11.6: return
            e=eye(*Q[:4][:2],Q[2],Q[3]); th=ss(11.6+k*.12,12.45+k*.12,t); tip=(mix(e[0],px,th),mix(e[1],hy,th)-math.sin(math.pi*th)*170); sag=mix(20,120,ss(12.3,12.8,t))*(1-.72*ss(12.85,13.05,t)*(1-ss(13.1,14.4,t)))
            if th<.02: return
            m=lambda u,h:(mix(tip[0],e[0],u),mix(tip[1],e[1],u)+h); rope(c,[tip,m(.3,sag*.8),m(.62,sag),m(.88,sag*.42),e],10*Q[3]**.5)
        for y,p,st in LY:
            if not done_post and y>1130: post(); done_post=1
            if not done_b and y>B[1]-10-(eta(np.array([B[0]+DR(t)]),t,B[4],s)[0]): lace(B,1,880); put(c,SB,B[0],B[1],B[2],.76); done_b=1; (refl(c,B[0],B[1]+16,.76,1-s,t) if s<.9 else 0)
            if not done_a and y>1360+6: put(c,SA,A[0],A[1],A[2],1.); done_a=1; (refl(c,A[0],A[1]+20,1.,1-s,t) if s<.9 else 0)
            xs=np.linspace(-20,W+20,60); e=y+eta(xs+DR(t),t,p,s)
            if s>.03:
                c.move_to(-20,H+300); [c.line_to(a,b) for a,b in zip(xs.tolist(),e.tolist())]; c.line_to(W+20,H+300); c.close_path(); c.set_source_rgb(*IND); c.fill()
                cut(c,np.c_[xs,e],(3+13*p)*min(1,s*1.25),PAP,(0,1),sd=int(p*99),step=20)
            for x,L,dy,w,v,sd in st:
                X=(x-DR(t))%2400-400
                if X>W or X+L<0: continue
                if s<.5 and ((B[0]-250<X+L/2<B[0]+240 and B[1]+4<y<B[1]+95) or (A[0]-330<X+L/2<A[0]+320 and A[1]+4<y<A[1]+120)) and v<(1-2*s)*.75: continue
                q=np.linspace(X,X+L,9); Yy=y+dy+eta(q+DR(t),t,p,s)+(8*p+3)*np.sin((q-X)/L*4+sd)*.6; ref=mr>.3 and abs(X+L/2-MX)<(70+170*p)*(.5+.6*v); cut(c,np.c_[q,Yy],w*mix(1,.75,s),YEL if ref else PAP,sd=sd,step=14)
        lace(A,0,930)
        if t>12.4:
            for k in range(4):
                g=ss(12.4+k*.14,12.6+k*.14,t); y=872+k*20
                if g>.05: cut(c,[(px-50,y+5),(px,y+11),(px+50,y)][:3],19*g,IND,(.02,.98)); cut(c,[(px-48,y+5),(px,y+11),(px+48,y)],11*g,PAP,(.02,.98))
    c.restore()
    if z>.55: 
        if t>15.2: basin(c,t)
        k=0 if REAL else ss(17.4,18.4,t)
        if k>0: topshoe(c,850+(1-k)*330,1530,.16,1); topshoe(c,966+(1-k)*330,1500,.30,-1)
    for w_,a,b in(('第一个会',.5,2.1),('饭凉了',2.3,3.9),('再改一版',4.1,5.9)): text(c,t,w_,110,150,118,PAP,a,a+.18,b-.25,b)
    text(c,t,'靠岸了。',110,170,132,PAP,12.95,13.7,14.3,14.9)
    REAL or text(c,t,'盐化完之前，',84,1420,74,PAP,18.6,19.5,vert=False); REAL or text(c,t,'哪儿也不去。',84,1524,74,PAP,19.5,20.4,vert=False)
    REAL or text(c,t,'解',84,1716,104,PAP,21.2,22.,vert=False); REAL or text(c,t,'泡脚浴盐',212,1778,38,PAP,21.5,22.3,vert=False)
    sf.flush(); a=arr(sf)[...,:3].astype(np.uint8); return finish(a,t)
_gr=.6*_n(240,3,5)+.4*_n(100,2,6); _fl=GR; M=np.clip((_gr-.70)*1.6,0,.28)+np.clip((_fl-.86)*6,0,.8); M8=(np.clip(M,0,1)*256).astype(np.int32)
PB=np.array([PAP[2],PAP[1],PAP[0]])*255
def finish(a,t):
    d=cv2.absdiff(a,np.full_like(a,PB.astype(np.uint8))).sum(2,dtype=np.int32); m=(M8*np.minimum(d*2,255)>>8)[...,None]; return ((a.astype(np.int32)*(256-m)+PB.astype(np.int32)*m)>>8).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='k':
        import time; t0=time.time(); im=[frame(float(x)) for x in sys.argv[2].split(',')]; print((time.time()-t0)/len(im)); im=[cv2.resize(i,(432,768),interpolation=cv2.INTER_AREA) for i in im]; n=5; im+=[im[0]*0]*(-len(im)%n); cv2.imwrite('kf.png',np.vstack([np.hstack(im[i:i+n]) for i in range(0,len(im),n)]))
    else:
        a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -crf 21 -preset medium -g 30 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 -r 30 tmp_{o}'.split(),stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i/FPS)[...,::-1].tobytes())
        p.stdin.close(); assert p.wait()==0; import os; os.rename('tmp_'+o,o)
