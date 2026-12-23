#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct{float x,y,z;}v3;
#define V(a,b,c) ((v3){a,b,c})
static inline v3 ad(v3 a,v3 b){return V(a.x+b.x,a.y+b.y,a.z+b.z);} static inline v3 sb(v3 a,v3 b){return V(a.x-b.x,a.y-b.y,a.z-b.z);} static inline v3 mu(v3 a,float s){return V(a.x*s,a.y*s,a.z*s);} static inline float dt(v3 a,v3 b){return a.x*b.x+a.y*b.y+a.z*b.z;} static inline v3 cr(v3 a,v3 b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);} static inline v3 nm(v3 a){return mu(a,1/sqrtf(dt(a,a)+1e-12f));}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;} static inline float sm(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);} static inline float mx(float a,float b,float t){return a+(b-a)*t;}
static inline float hs(int x,int y){unsigned h=(unsigned)x*374761393u+(unsigned)y*668265263u;h=(h^(h>>13))*1274126177u;return ((h^(h>>16))&0xffffff)/16777215.f;}
static float ns(float x,float y){int i=floorf(x),j=floorf(y);float a=x-i,b=y-j;a=a*a*(3-2*a);b=b*b*(3-2*b);return mx(mx(hs(i,j),hs(i+1,j),a),mx(hs(i,j+1),hs(i+1,j+1),a),b);}
static float fb(float x,float y){return .5f*ns(x,y)+.27f*ns(x*2.03f+7,y*2.03f)+.15f*ns(x*4.1f,y*4.1f+3)+.08f*ns(x*8.3f+1,y*8.3f);}
// 锅
#define R 50.f
#define C 15.f
#define TH 5.5f
#define HP 47.f
#define TB -9.f
static float pot(v3 p){float ro=sqrtf(p.x*p.x+p.y*p.y);
  // 内腔（圆角圆柱）
  float qx=ro-(R-C),qz=C-p.z;float in=(qz>0?(sqrtf(fmaxf(qx,0)*fmaxf(qx,0)+qz*qz)-C):fmaxf(ro-R,-p.z));
  float bulge=TH+2.6f*sinf(cl((p.z+4)/(HP+4),0,1)*3.1416f)+.10f*(ns(atan2f(p.y,p.x)*6,p.z*.35f)-.5f);
  float ox=ro-(R-C),oz=C-p.z;float out=(oz>0?(sqrtf(fmaxf(ox,0)*fmaxf(ox,0)+oz*oz)-(C+bulge)):ro-(R+bulge));
  float body=fmaxf(fmaxf(out,-in),p.z-HP+2.2f);
  float rx=ro-(R+TH*.5f+.3f),rz=p.z-(HP-2.0f);float rim=sqrtf(rx*rx+rz*rz)-3.6f;float hh=cl(.5f+.5f*(rim-body)/1.6f,0,1);float d=mx(rim,body,hh)-1.6f*hh*(1-hh);
  // 两只耳
  float ax=fabsf(p.x)-(R+TH+5.f),ay=p.y*.42f,az=p.z-31;float e=sqrtf(ax*ax*.55f+ay*ay)-7.f;float ear=sqrtf(e*e+az*az)-3.0f;hh=cl(.5f+.5f*(ear-d)/3.f,0,1);return mx(ear,d,hh)-3.f*hh*(1-hh);}
static inline v3 dn_(v3 d){return nm(d);}
typedef struct{v3 o,x,y,z;float f;int W,H;int ortho;}cam;
// 溅射椭球到深度缓冲
static void splat(const cam*K,const float*E,int n,float*zb,int*id){int W=K->W,H=K->H;
  for(int i=0;i<n;i++){const float*e=E+i*12;if(e[0]>5e3f)continue;v3 c=V(e[0],e[1],e[2]),u=V(e[3],e[4],e[5]),w=V(e[6],e[7],e[8]);float a=e[9],b=e[10],q=e[11];v3 s=cr(u,w);v3 r=sb(c,K->o);float X=dt(r,K->x),Y=dt(r,K->y),Z=dt(r,K->z);float sc=K->ortho?K->f:K->f/Z;if(!K->ortho&&Z<4)continue;
    // 紧包围盒
    float ux=dt(u,K->x)*a,wx=dt(w,K->x)*b,sx=dt(s,K->x)*q,uy=dt(u,K->y)*a,wy=dt(w,K->y)*b,sy=dt(s,K->y)*q;float bx=sqrtf(ux*ux+wx*wx+sx*sx)*1.08f*sc+1.5f,by=sqrtf(uy*uy+wy*wy+sy*sy)*1.08f*sc+1.5f;float px=W*.5f+X*sc,py=H*.5f-Y*sc;
    int x0=cl(px-bx,0,W),x1=cl(px+bx+1,0,W),y0=cl(py-by,0,H),y1=cl(py+by+1,0,H);if(x0>=x1||y0>=y1)continue;
    v3 U=mu(u,1/a),Wv=mu(w,1/b),S=mu(s,1/q);v3 oo=K->ortho?r:mu(r,-1);
    if(!K->ortho){v3 O=V(dt(oo,U),dt(oo,Wv),dt(oo,S));float cc=dt(O,O)-1;
      for(int y=y0;y<y1;y++)for(int x=x0;x<x1;x++){v3 d=ad(ad(mu(K->x,(x+.5f-W*.5f)),mu(K->y,-(y+.5f-H*.5f))),mu(K->z,K->f));v3 D=V(dt(d,U),dt(d,Wv),dt(d,S));float A=dt(D,D),B=dt(O,D),de=B*B-A*cc;if(de<=0)continue;float t=(-B-sqrtf(de))/A;int p=y*W+x;if(t*K->f<zb[p]){zb[p]=t*K->f;id[p]=i;}}}
    else{v3 D=V(dt(K->z,U),dt(K->z,Wv),dt(K->z,S));float A=dt(D,D);for(int y=y0;y<y1;y++)for(int x=x0;x<x1;x++){v3 ro=ad(ad(K->o,mu(K->x,(x+.5f-W*.5f)/K->f)),mu(K->y,-(y+.5f-H*.5f)/K->f));v3 g=sb(ro,c);v3 O=V(dt(g,U),dt(g,Wv),dt(g,S));float B=dt(O,D),de=B*B-A*(dt(O,O)-1);if(de<=0)continue;float t=(-B-sqrtf(de))/A;int p=y*W+x;if(t<zb[p]){zb[p]=t;if(id)id[p]=i;}}}}}
#define SM 900
#define SF 7.0f
static float shz[SM*SM]; static cam SC_;
void shadow(const float*E,int n,const float*Ld){v3 l=nm(V(Ld[0],Ld[1],Ld[2]));cam K;K.z=mu(l,-1);K.x=nm(cr(V(0,1,0),l));K.y=cr(l,K.x);K.o=ad(V(0,0,15),mu(l,300));K.f=SF;K.W=K.H=SM;K.ortho=1;for(int i=0;i<SM*SM;i++)shz[i]=1e9f;splat(&K,E,n,shz,0);SC_=K;}
// 从正上方看的高度图，给缝隙里的暗用
#define HM 440
#define HF 4.f
static float hm[3][HM*HM];
static void bl(float*a,int w,int h,int r){float*t=malloc(sizeof(float)*w*h);for(int k=0;k<2;k++){for(int y=0;y<h;y++){float s=0;for(int x=-r;x<=r;x++)s+=a[y*w+(int)cl(x,0,w-1)];for(int x=0;x<w;x++){t[y*w+x]=s/(2*r+1);s+=a[y*w+(int)cl(x+r+1,0,w-1)]-a[y*w+(int)cl(x-r,0,w-1)];}}for(int x=0;x<w;x++){float s=0;for(int y=-r;y<=r;y++)s+=t[(int)cl(y,0,h-1)*w+x];for(int y=0;y<h;y++){a[y*w+x]=s/(2*r+1);s+=t[(int)cl(y+r+1,0,h-1)*w+x]-t[(int)cl(y-r,0,h-1)*w+x];}}}free(t);}
void height(const float*E,int n){cam K;K.z=V(0,0,-1);K.x=V(1,0,0);K.y=V(0,1,0);K.o=V(0,0,200);K.f=HF;K.W=K.H=HM;K.ortho=1;float*z=hm[0];for(int i=0;i<HM*HM;i++)z[i]=200;splat(&K,E,n,z,0);for(int i=0;i<HM*HM;i++){z[i]=200-z[i];if(z[i]>60)z[i]=0;}memcpy(hm[1],z,sizeof hm[0]);memcpy(hm[2],z,sizeof hm[0]);bl(hm[1],HM,HM,4);bl(hm[2],HM,HM,14);}
static float hs_(int k,float x,float y){float a=cl(x*HF+HM*.5f-.5f,0,HM-1.01f),b=cl(HM*.5f-y*HF-.5f,0,HM-1.01f);int i=a,j=b;a-=i;b-=j;float*h=hm[k]+j*HM+i;return mx(mx(h[0],h[1],a),mx(h[HM],h[HM+1],a),b);}
// L: 0-2 主光方向 3-5 主光色 6-8 天光 9-11 炉火底光 12 熟度 13 水面高 14 水波 15 时间 16 盖影位置 17 盖影开关 18 桌面亮 19 湿
static float shadowAt(v3 p,v3 N,float soft){v3 g=sb(ad(p,mu(N,.42f)),SC_.o);float u=dt(g,SC_.x)*SF+SM*.5f,v=SM*.5f-dt(g,SC_.y)*SF,z=dt(g,SC_.z)-.38f;float s=0;static const float P[9][2]={{0,0},{1,.3f},{-.8f,.7f},{.2f,-1},{-.5f,-.6f},{.7f,-.7f},{.3f,1},{-1,-.1f},{.8f,.9f}};for(int k=0;k<9;k++){int x=u+P[k][0]*soft,y=v+P[k][1]*soft;if(x<0||y<0||x>=SM||y>=SM){s+=1;continue;}s+=z<shz[y*SM+x]?1:0;}return s/9;}
static v3 env(v3 d,const float*L){ // 一扇窗 + 暖墙
  v3 l=nm(V(L[0],L[1],L[2]));v3 x=nm(cr(V(0,0,1),l)),y=cr(l,x);float c=dt(d,l);float r=0;if(c>0){float a=dt(d,x)/c,b=dt(d,y)/c;r=(1-sm(.30f,.38f,fabsf(a)))*(1-sm(.40f,.48f,fabsf(b)))*(1-.75f*(1-sm(.012f,.03f,fabsf(a)))) ;}
  float g=.25f+.75f*cl(d.z,0,1);return V(L[3]*r*2.2f+L[6]*g,L[4]*r*2.2f+L[7]*g,L[5]*r*2.2f+L[8]*g);}
static float lid(v3 p,const float*L){return L[17]<.5f?1:sm(-9,9,p.x*.94f+p.y*.34f-L[16]);}
void render(const float*E,const float*id4,int n,const float*cm,const float*L,int W,int H,float jx,float jy,float*out,float*zo){
  cam K;K.o=V(cm[0],cm[1],cm[2]);K.z=nm(V(cm[3],cm[4],cm[5]));K.x=nm(cr(K.z,V(0,1,0)));if(K.x.x<0)K.x=mu(K.x,-1);K.y=cr(K.x,K.z);if(K.y.y<0)K.y=mu(K.y,-1);K.f=cm[6];K.W=W;K.H=H;K.ortho=0;
  // 抖动抗锯齿：平移视轴
  K.z=nm(ad(K.z,ad(mu(K.x,jx/K.f),mu(K.y,jy/K.f))));K.x=nm(sb(K.x,mu(K.z,dt(K.x,K.z))));K.y=nm(sb(sb(K.y,mu(K.z,dt(K.y,K.z))),mu(K.x,dt(K.y,K.x))));
  float*zb=malloc(sizeof(float)*W*H);int*id=malloc(sizeof(int)*W*H);for(int i=0;i<W*H;i++){zb[i]=1e9f;id[i]=-1;}
  splat(&K,E,n,zb,id); v3 l=nm(V(L[0],L[1],L[2]));v3 kc=V(L[3],L[4],L[5]),sk=V(L[6],L[7],L[8]),fire=V(L[9],L[10],L[11]);float ck=L[12];
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){int p=y*W+x;v3 d=ad(ad(mu(K.x,(x+.5f-W*.5f)/K.f),mu(K.y,-(y+.5f-H*.5f)/K.f)),K.z);v3 dn=nm(d);float tg=zb[p];int g=id[p];
    // 背景：锅与桌（先看是否被米挡住）
    float tt=(TB-K.o.z)/d.z;v3 col;float tb=tt;int isp=0;{float t0=(HP+3-K.o.z)/d.z;float lim=fminf(tt,tg);float t=t0,ln=sqrtf(dt(d,d));if(t0<lim){v3 q=ad(K.o,mu(d,t0));float ro=sqrtf(q.x*q.x+q.y*q.y);if(g>=0&&ro<R-6&&1){} else for(int s=0;s<110&&t<lim;s++){float h=pot(ad(K.o,mu(d,t)));if(h<.004f){isp=1;tb=t;break;}t+=h/ln*.92f;}}}
    float tz=(isp||g<0||tb<tg)?tb:tg;
    if(isp&&tb<tg)g=-1; v3 P=ad(K.o,mu(d,g>=0?tg:tb)),N;
    if(g>=0){const float*e=E+g*12,*r4=id4+(g>>1)*4;v3 c=V(e[0],e[1],e[2]),u=V(e[3],e[4],e[5]),w=V(e[6],e[7],e[8]),s=cr(u,w);v3 q=sb(P,c);float a=dt(q,u)/e[9],b=dt(q,w)/e[10],cc=dt(q,s)/e[11];N=ad(ad(mu(u,a/e[9]),mu(w,b/e[10])),mu(s,cc/e[11]));{ // 每粒由两节拼成，接缝处把法线揉顺
        const float*e2=E+(g^1)*12;v3 u2=V(e2[3],e2[4],e2[5]),w2=V(e2[6],e2[7],e2[8]),s2=cr(u2,w2),q2=sb(P,V(e2[0],e2[1],e2[2]));float a2=dt(q2,u2)/e2[9],b2=dt(q2,w2)/e2[10],c2=dt(q2,s2)/e2[11];float F2=a2*a2+b2*b2+c2*c2;float k2=expf(-7.f*(F2-1));N=ad(N,mu(ad(ad(mu(u2,a2/e2[9]),mu(w2,b2/e2[10])),mu(s2,c2/e2[11])),k2>1?1:k2));N=nm(N);
        float sg=(g&1)?1.f:-1.f;a=cl((a*e[9]+sg*e[9]*.19f)/(e[9]*1.19f),-1,1);}
      float ph=atan2f(cc,b);float gv=sinf(ph*5+r4[0]*6)*.5f+sinf(ph*9+r4[1]*6)*.3f;v3 tn=nm(cr(u,N));float bump=(gv*.055f*(1-.2f*ck)+(ns(a*6+r4[2]*90,ph*2.2f+r4[3]*50)-.5f)*(.10f+.42f*ck))*(1-a*a*.6f);N=nm(ad(N,ad(mu(tn,bump),mu(u,(ns(a*5+r4[1]*70,ph*1.7f)-.5f)*.36f*ck))));
      float nt=sm(.62f,.95f,a)*sm(.1f,.9f,b); // 胚芽缺口
      float belly=sm(.55f,.0f,fabsf(a+.1f-(r4[2]-.5f)*.5f))*sm(-.4f,.7f,b)*r4[3];
      float edge=1-cl(-dt(dn,N),0,1);v3 raw=V(.58f+.24f*belly,.59f+.23f*belly,.54f+.24f*belly),ckd=V(.86f,.845f,.805f);float cr_=sm(.16f,.02f,fabsf(sinf(ph*.5f+r4[0]*3.1f)))*(1-a*a);ckd=mu(ckd,1-.16f*cr_-.14f*edge*edge);raw=mu(raw,1-.22f*edge);raw=mu(raw,1-.30f*nt);ckd=mu(ckd,1-.10f*nt*(1-ck));float vr=.93f+.14f*r4[0];v3 al=V(mx(raw.x,ckd.x,ck)*vr,mx(raw.y,ckd.y,ck)*vr,mx(raw.z,ckd.z,ck)*vr);
      // 遮挡
      float h1=hs_(1,P.x,P.y)-P.z,h2=hs_(2,P.x,P.y)-P.z;float ao=expf(-fmaxf(0,h1+.4f)*.42f)*expf(-fmaxf(0,h2+.6f)*.16f);ao*=.55f+.45f*cl(N.z*.7f+.5f,0,1);float ro=sqrtf(P.x*P.x+P.y*P.y);float wall=1-.55f*sm(R-13,R-1,ro)*cl((HP-P.z)/40,0,1);ao*=wall;
      float sh=shadowAt(P,N,3.2f);{ // 锅沿投影
        float t=(HP-P.z)/l.z;float ex=P.x+l.x*t,ey=P.y+l.y*t;sh*=1-sm(R-7,R+3,sqrtf(ex*ex+ey*ey));}
      float li=lid(P,L);float nl=dt(N,l);float wr=mx(.38f,.55f,ck);float df=cl((nl+wr)/(1+wr),0,1);df*=df*.4f+.6f; float ds=df*mx(sh,1,.10f+.10f*ck)*li; // 透一点
      float thr=cl(.5f-nl*.5f,0,1)*(.16f+.10f*ck)*mx(sh,1,.4f)*li;
      v3 aoC=V(powf(ao,.84f),powf(ao,.98f),powf(ao,1.13f));if(ck<.5f){float m=ck*2;aoC=V(mx(ao,aoC.x,m),mx(ao,aoC.y,m),mx(ao,aoC.z,m));}
      float up=.45f+.55f*N.z;float inl=mx(.45f,1,li)*.0f+li*.85f+.15f;
      col=V(al.x*(kc.x*(ds+thr)*mx(1,aoC.x,.45f)+sk.x*up*aoC.x*inl),al.y*(kc.y*(ds+thr*.86f)*mx(1,aoC.y,.45f)+sk.y*up*aoC.y*inl),al.z*(kc.z*(ds+thr*.68f)*mx(1,aoC.z,.45f)+sk.z*up*aoC.z*inl));
      float fg=(.55f+.45f*cl(.5f-N.z*.5f,0,1))*(.20f+.80f*ao);col=ad(col,V(al.x*fire.x*fg,al.y*fire.y*fg,al.z*fire.z*fg));
      v3 rf=sb(dn,mu(N,2*dt(dn,N)));float fr=.04f+.96f*powf(1-cl(-dt(dn,N),0,1),5);v3 ev=env(rf,L);float wet=L[19];v3 hh=nm(sb(l,dn));float sp=powf(cl(dt(N,hh),0,1),mx(38,90,wet))*mx(.18f,.70f,wet);float gl=mx(.30f,1.f,wet)*fr*mx(ao,1,.2f)*(.3f+.7f*sh)*li;col=ad(col,V(ev.x*gl+kc.x*sp*sh*li,ev.y*gl+kc.y*sp*sh*li,ev.z*gl+kc.z*sp*sh*li));
    } else if(isp){float e=.12f;N=nm(V(pot(V(P.x+e,P.y,P.z))-pot(V(P.x-e,P.y,P.z)),pot(V(P.x,P.y+e,P.z))-pot(V(P.x,P.y-e,P.z)),pot(V(P.x,P.y,P.z+e))-pot(V(P.x,P.y,P.z-e))));
      float ro=sqrtf(P.x*P.x+P.y*P.y);int in=ro<R+1.5f;float an=atan2f(P.y,P.x);float sp1=fb(P.x*.5f+40,P.y*.5f+P.z*.4f);float spk=sm(.80f,.92f,ns(P.x*2.1f+P.z,P.y*2.1f+P.z*1.3f));
      v3 al=in?V(.050f,.046f,.046f):V(.30f,.135f,.075f);al=mu(al,.75f+.5f*sp1);if(!in)al=mx(0,1,spk)>.5f?mu(al,.62f):al;float rm=sm(3.5f,.5f,fabsf(P.z-HP-1.0f))*.6f;al=V(mx(al.x,.40f,rm*.45f),mx(al.y,.20f,rm*.45f),mx(al.z,.12f,rm*.45f));
      float sh=1;if(in){float t=(HP-P.z)/l.z;float ex=P.x+l.x*t,ey=P.y+l.y*t;sh=1-sm(R-7,R+3,sqrtf(ex*ex+ey*ey));sh*=shadowAt(P,N,3.2f);} float li=lid(P,L);
      float hd=hs_(2,P.x,P.y)-P.z;float ao=in?expf(-fmaxf(0,hd+.2f)*.10f)*(.30f+.70f*cl(P.z/HP,0,1)*.6f+.25f):mx(.35f,1,sm(TB-2,18,P.z));if(in)ao=cl(ao,0,1);
      float df=cl(dt(N,l),0,1)*sh*li;col=V(al.x*(kc.x*df+sk.x*(.5f+.5f*N.z)*ao*(in?li*.85f+.15f:1)),al.y*(kc.y*df+sk.y*(.5f+.5f*N.z)*ao*(in?li*.85f+.15f:1)),al.z*(kc.z*df+sk.z*(.5f+.5f*N.z)*ao*(in?li*.85f+.15f:1)));
      float bn=in?0.f:.05f;v3 Nb=nm(ad(N,V((ns(P.x*1.3f,P.y*1.3f+P.z)-.5f)*bn,(ns(P.x*1.3f+9,P.y*1.3f+P.z)-.5f)*bn,0)));v3 rf=sb(dn,mu(Nb,2*dt(dn,Nb)));float fr=.045f+.95f*powf(1-cl(-dt(dn,Nb),0,1),5);v3 ev=env(rf,L);fr*=(in?1.f:.55f)*mx(.25f,1,sh)*(in?li:1);if(in)fr*=.3f+.7f*sm(-.1f,.35f,rf.z);col=ad(col,V(ev.x*fr,ev.y*fr,ev.z*fr));
      if(in){float gg=expf(-fmaxf(P.z,0)*.05f)*.5f;col=ad(col,V(al.x*fire.x*3*gg,al.y*fire.y*3*gg,al.z*fire.z*3*gg));}
    } else { // 桌布
      N=V(0,0,1);float wx=P.x*2.6f+1.2f*ns(P.x*.12f,P.y*.12f),wy=P.y*2.6f+1.2f*ns(P.y*.12f+30,P.x*.12f);float wv=.5f+.25f*sinf(wx*3.1416f)*sinf(wy*3.1416f)+.25f*(ns(wx*.5f,wy*4)+ns(wx*4,wy*.5f)-1);float fold=fb(P.x*.013f+3,P.y*.013f);
      v3 al=V(.76f,.455f,.335f);al=mu(al,(.86f+.20f*wv)*(.80f+.40f*fold));
      // 锅影（柔）
      float ro=sqrtf(P.x*P.x+P.y*P.y);float t0=(18-P.z)/l.z,ex=P.x+l.x*t0,ey=P.y+l.y*t0;float d1=sqrtf(ex*ex+ey*ey);float t1=(HP-P.z)/l.z,ex1=P.x+l.x*t1,ey1=P.y+l.y*t1,d2=sqrtf(ex1*ex1+ey1*ey1);float sh=sm(R-2,R+16,d1)*sm(R-14,R+26,d2);sh*=1-.0f;float ao=1-.72f*expf(-fmaxf(0,ro-R-2)/13.f);
      float df=l.z*sh;col=V(al.x*(kc.x*df+sk.x*ao),al.y*(kc.y*df+sk.y*ao*.96f),al.z*(kc.z*df+sk.z*ao*.92f));col=mu(col,L[18]);
    }
    out[p*3]=col.x;out[p*3+1]=col.y;out[p*3+2]=col.z;zo[p]=tz;}
  // 水
  if(L[13]>.05f){float hw=L[13],T=L[15],am=L[14];float*cp=malloc(sizeof(float)*3*W*H);memcpy(cp,out,sizeof(float)*3*W*H);
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){int p=y*W+x;v3 d=ad(ad(mu(K.x,(x+.5f-W*.5f)/K.f),mu(K.y,-(y+.5f-H*.5f)/K.f)),K.z);float tw=(hw-K.o.z)/d.z;if(tw>zo[p])continue;v3 P=ad(K.o,mu(d,tw));float ro=sqrtf(P.x*P.x+P.y*P.y);if(ro>R)continue;
      float gx=0,gy=0;for(int k=0;k<6;k++){float an=k*1.13f+.4f,fq=.22f+.13f*k,ph=(P.x*cosf(an)+P.y*sinf(an))*fq+T*(2.2f+k*1.1f)+k;float s=cosf(ph)*.050f/(1+.35f*k);gx+=cosf(an)*s;gy+=sinf(an)*s;}
      {float r2=sqrtf((P.x-12)*(P.x-12)+(P.y-9)*(P.y-9))+.5f;float s=cosf(r2*.75f-T*11)*.17f*expf(-r2*.045f)*L[20];gx+=(P.x-12)/r2*s;gy+=(P.y-9)/r2*s;}
      gx*=am;gy*=am;v3 N=nm(V(-gx,-gy,1));float dep=cl((zo[p]-tw)*(-d.z),0,20);float ofs=fminf(dep,3.5f)*.30f*K.f/tw;int sx=cl(x-gx*ofs*2.2f,0,W-1),sy=cl(y+gy*ofs*2.2f,0,H-1);float*c=cp+(sy*W+sx)*3;
      float fr=.03f+.97f*powf(1-cl(-dt(dn_(d),N),0,1),5);v3 rf=sb(dn_(d),mu(N,2*dt(dn_(d),N)));v3 ev=env(rf,L);float li=lid(P,L);float ab=expf(-dep*.045f);float ca=1+.9f*(ns(P.x*.55f+gx*9+T*.7f,P.y*.55f+gy*9)-.45f)*cl(dep*.25f,0,1)*am;
      float e=sm(R,R-.8f,ro);out[p*3]=mx(out[p*3],c[0]*ab*ca*.93f+ev.x*fr*li,e);out[p*3+1]=mx(out[p*3+1],c[1]*(.3f+.7f*ab)*ca*.96f+ev.y*fr*li,e);out[p*3+2]=mx(out[p*3+2],c[2]*(.4f+.6f*ab)*ca+ev.z*fr*li,e);}
    free(cp);}
  free(zb);free(id);}
