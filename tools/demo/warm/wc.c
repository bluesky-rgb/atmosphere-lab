#include <math.h>
#include <string.h>
typedef struct{float x,y,z;}v3;
#define V(a,b,c) ((v3){a,b,c})
#define SI static inline
SI v3 ad(v3 a,v3 b){return V(a.x+b.x,a.y+b.y,a.z+b.z);} SI v3 sb(v3 a,v3 b){return V(a.x-b.x,a.y-b.y,a.z-b.z);} SI v3 mu(v3 a,float s){return V(a.x*s,a.y*s,a.z*s);} SI v3 ml(v3 a,v3 b){return V(a.x*b.x,a.y*b.y,a.z*b.z);} SI float dt(v3 a,v3 b){return a.x*b.x+a.y*b.y+a.z*b.z;} SI float ln(v3 a){return sqrtf(dt(a,a));} SI v3 nm(v3 a){return mu(a,1/sqrtf(dt(a,a)+1e-12f));}
SI float cl(float x,float a,float b){return x<a?a:x>b?b:x;} SI float mx(float a,float b,float t){return a+(b-a)*t;} SI v3 mv(v3 a,v3 b,float t){return ad(mu(a,1-t),mu(b,t));} SI float sm(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);} SI float smin(float a,float b,float k){float h=fmaxf(k-fabsf(a-b),0)/k;return fminf(a,b)-h*h*k*.25f;}
SI unsigned hu(int x,int y,int z){unsigned h=(unsigned)x*374761393u+(unsigned)y*668265263u+(unsigned)z*2147483647u;h=(h^(h>>13))*1274126177u;h^=h>>16;h*=2654435761u;return h^(h>>15);} SI float hf(int x,int y,int z){return (hu(x,y,z)&0xffffff)/16777215.f;}
static float ns(v3 p){int i=floorf(p.x),j=floorf(p.y),k=floorf(p.z);float a=p.x-i,b=p.y-j,c=p.z-k;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);float r=0;for(int q=0;q<8;q++)r+=hf(i+(q&1),j+((q>>1)&1),k+(q>>2))*((q&1)?a:1-a)*(((q>>1)&1)?b:1-b)*((q>>2)?c:1-c);return r;}
SI float cap(v3 p,v3 a,v3 b,float r0,float r1){v3 pa=sb(p,a),ba=sb(b,a);float h=cl(dt(pa,ba)/dt(ba,ba),0,1);return ln(sb(pa,mu(ba,h)))-mx(r0,r1,h);}
SI float ell(v3 p,v3 c,v3 r){v3 q=sb(p,c);v3 k=V(q.x/r.x,q.y/r.y,q.z/r.z);float a=ln(k),b=ln(V(k.x/r.x,k.y/r.y,k.z/r.z));return a<1e-4f?-r.x:a*(a-1)/b;}
// 参数 P: 每条腿 8 个数：dx dy dz 脚尖抬 脚趾动 分开 _ _ ；[16..] 盐：x y z 转角 侵蚀 ×2
static float P[40];void setp(const float*p){memcpy(P,p,sizeof P);}
#define WZ 10.5f
// 脚：局部坐标，脚跟在 y=-9 附近，脚趾朝 +y，内侧是 +x
static float foot(v3 q,int L,int fine,int*part){const float*k=P+L*8;float s=L?-1.f:1.f;v3 p=V((q.x-k[0])*s,q.y-k[1],q.z-k[2]);
 float a=k[5]*.5f;{float c=cosf(a),d=sinf(a);p=V(p.x*c+p.y*d,-p.x*d+p.y*c,p.z);} // 略外八
 if(p.y>20||fabsf(p.x)>12)return fmaxf(p.y-15,fabsf(p.x)-7)+.5f;
 float sh; // 小腿和裤子
 v3 A=V(-.2f,-6.4f,6.2f),K=V(1.2f-0.f,-40.f,45.f);
 float leg=cap(p,A,V(.2f,-17.5f,20.f),3.15f,4.3f);leg=smin(leg,cap(p,V(.3f,-19,18.5f),V(1.f,-36,41),4.6f,5.6f),2.f);
 float shin=cap(p,V(.2f,-5.f,9.5f),V(1.1f,-33,45),1.5f,2.2f);leg=smin(leg,shin,1.6f);
 if(p.z<22||p.y>-18){ // 脚
  float t=k[3];v3 f=p;{float c=cosf(t),d=sinf(t);float y=f.y+6,z=f.z-2;f.y=y*c+z*d-6;f.z=-y*d+z*c+2;}
  float d=ell(f,V(-.2f,-7.6f,2.9f),V(3.2f,4.1f,3.2f));d=smin(d,cap(f,V(0,-6,4.6f),V(.7f,3.4f,2.7f),3.f,2.15f),2.2f);d=smin(d,ell(f,V(.1f,5.6f,1.9f),V(4.7f,4.4f,1.75f)),2.f);d=smin(d,cap(f,V(-1.7f,-3,2.2f),V(-2.9f,4.6f,1.5f),2.f,1.35f),1.6f);
  // 踝骨、跟腱、脚背的筋
  d=smin(d,ln(sb(f,V(2.7f,-6.2f,6.6f)))-1.25f,1.5f);d=smin(d,ln(sb(f,V(-2.9f,-6.9f,5.8f)))-1.2f,1.5f);
  for(int i=0;i<4;i++){float x=1.9f-i*1.45f;d=smin(d,cap(f,V(.2f-i*.25f,-3.2f,6.3f-i*.35f),V(x,6.8f-i*.45f,2.65f-i*.16f),.35f,.34f),.95f);}
  static const float tx[5]={3.05f,1.05f,-.55f,-1.95f,-3.2f},ty[5]={9.1f,9.8f,9.2f,8.1f,6.7f},tr[5]={1.28f,.86f,.80f,.76f,.72f},tl[5]={3.4f,3.1f,2.7f,2.3f,1.9f};
  float w=k[4];for(int i=0;i<5;i++){float wv=w*sinf(P[36]*3.2f-i*.75f);float sp=.12f*fabsf(w)*(i-2.f)*-1.f;v3 b=V(tx[i],ty[i]-.9f,1.75f),m=V(tx[i]+sp*.5f,ty[i]+tl[i]*.45f,2.0f+wv*.45f-(i>0?.0f:.15f)),e=V(tx[i]+sp-(i==0?.25f:0),ty[i]+tl[i],1.25f+wv*1.0f);float T=smin(cap(f,b,m,tr[i]*.92f,tr[i]*.86f),cap(f,m,e,tr[i]*.86f,tr[i]*.98f),.35f);d=smin(d,T,.42f);if(part&&T<.25f&&f.y>ty[i]+tl[i]-.35f&&f.z>e.z+tr[i]*.45f&&fabsf(f.x-e.x)<tr[i]*.62f&&f.y<e.y+tr[i]*.80f)*part=2;}
  leg=smin(leg,d,2.4f);
 }
 sh=leg;if(fine&&sh<.5f)sh+=(ns(mu(p,2.2f))-.5f)*.05f+(ns(mu(p,9.f))-.5f)*.014f;
 // 裤腿
 v3 u=nm(sb(K,A));float h=dt(sb(p,A),u);if(h>9){v3 c0=ad(A,mu(u,17.f)),c1=ad(A,mu(u,62.f));float fo=ns(V(p.x*.32f+7,h*.30f,p.y*.18f+L*9))+.5f*ns(V(p.x*.7f,h*.75f+p.x*.25f,L*5+3));float c=cap(p,c0,c1,6.0f,8.2f)-(fo-.75f)*1.15f;c=fmaxf(c,15.8f-h);float cf=fmaxf(cap(p,c0,c1,6.45f,8.8f)-(ns(V(p.x*.4f,L*3,p.z*.4f))-.5f)*.5f,fmaxf(15.4f-h,h-20.2f))-.18f;c=smin(c,cf,.25f)*.8f;if(h>17.4f||c<sh){if(part)*part=3;sh=h>17.4f?c:fminf(c,sh);}}
 return sh;}
static float salt(v3 q,int i,int fine){const float*k=P+16+i*5;v3 p=V(q.x-k[0],q.y-k[1],q.z-k[2]);float b=ln(V(p.x,p.y,p.z-1))-4;if(k[4]>.98f)return b+20;if(b>2)return b;float c=cosf(k[3]),s=sinf(k[3]);p=V(p.x*c+p.y*s,-p.x*s+p.y*c,p.z);p=mu(p,10/1.12f);
 float u=cl(p.x/30,-1,1);float w=13.3f*powf(fmaxf(1-powf(fabsf(u+.02f),2.6f),0),.55f)*(.90f+.10f*sinf(u*2.2f+.5f));w=fmaxf(w,1.2f);float zb=u>.2f?7.5f*powf((u-.2f)/.8f,2.f):u<-.5f?3.f*powf((-u-.5f)/.5f,2):0;float zt=u<0?mx(15.5f,17.5f,sm(-.2f,-1,u)):mx(15.5f,13.5f,u);zt+=3.2f*expf(-powf((u-.06f)/.22f,2));float zc=(zb+zt)*.5f,hz=(zt-zb)*.5f;float g=powf(powf(fabsf(p.y/(w+.01f)),2.6f)+powf(fabsf((p.z-zc)/hz),2.6f),1/2.6f);float d=(g-1)*fminf(w+.5f,hz)*.8f;float ox=fabsf(p.x)-30;if(ox>0)d=fmaxf(d,ox);v3 h=V((p.x+11)/14.8f,p.y/9.2f,(p.z-17.5f)/12.8f);float cc=(ln(h)-1)*8.5f;d=fmaxf(d,-cc);
 float e=k[4];d+=e*e*8.f+e*(ns(mu(p,.16f))*7-2.2f)+(fine?(ns(mu(p,.9f))-.5f)*(.5f+1.6f*e):0);return d*.112f*.7f;}
// 搪瓷盆：剖面
SI float wall(float z){float u=cl((z-1.2f)/12.8f,0,1);return 14.2f+6.4f*powf(u,.62f);}
static float basin(v3 p){float r=sqrtf(p.x*p.x+p.y*p.y);float d=1e9;if(p.z<16){float w=(fabsf(r-wall(p.z))-.22f)*.86f;d=fmaxf(w,fmaxf(p.z-14.f,1.f-p.z));float b=fmaxf(r-14.4f,fabsf(p.z-1.1f)-.2f);d=fminf(d,b);}float x=r-20.95f,z=p.z-14.05f;float t=sqrtf(x*x*.55f+z*z)-.52f;return fminf(d,t);}
static __thread int salton=1;
static float map(v3 p,int*id,int fine){float m=p.z,d;int k=0,pt=1;d=basin(p);if(d<m){m=d;k=1;}for(int L=0;L<2;L++){int q=1;if(p.z<13.5f&&p.x*p.x+p.y*p.y>wall(p.z)*wall(p.z)*.985f)continue;d=foot(p,L,fine,id?&q:0)*.82f;if(d<m){m=d;k=10+q;}}if(salton&&p.z<9)for(int i=0;i<2;i++){d=salt(p,i,fine);if(d<m){m=d;k=5;}}(void)pt;if(id)*id=k;return m;}
static __thread unsigned sd;SI float rn(){sd^=sd<<13;sd^=sd>>17;sd^=sd<<5;return (sd&0xffffff)/16777216.f;}
static float shad(v3 p,v3 l,float tm,float k){float j=.7f+.6f*rn(),r=1,t=.18f*j;for(int i=0;i<90&&t<tm;i++){float h=map(ad(p,mu(l,t)),0,0);r=fminf(r,k*h/t);if(r<.01f)return 0;t+=(cl(h*.42f,.05f,2.2f)+t*.012f)*j;if(p.z+l.z*t>70)break;}return sm(0,1,r);}
static v3 nor(v3 p,float e){return nm(V(map(V(p.x+e,p.y,p.z),0,1)-map(V(p.x-e,p.y,p.z),0,1),map(V(p.x,p.y+e,p.z),0,1)-map(V(p.x,p.y-e,p.z),0,1),map(V(p.x,p.y,p.z+e),0,1)-map(V(p.x,p.y,p.z-e),0,1)));}
static float ao(v3 p,v3 n){float a=0,w=1;for(int i=1;i<=4;i++){float h=.5f*i*i*.6f;a+=w*fmaxf(0,h-map(ad(p,mu(n,h)),0,0))/h;w*=.7f;}return cl(1-a*.40f,0,1);}
// 水面高度、浑浊度（-22..22 cm）
static const float*HF,*DY,*LA;static const unsigned char*MK;void setmask(const unsigned char*m){MK=m;}void setlap(const float*l){LA=l;}static int GN;void setw(const float*h,const float*d,int n){HF=h;DY=d;GN=n;}
SI float sam(const float*g,float x,float y){float a=cl((x+22)/44*GN-.5f,0,GN-1.01f),b=cl((y+22)/44*GN-.5f,0,GN-1.01f);int i=a,j=b;a-=i;b-=j;const float*q=g+j*GN+i;return mx(mx(q[0],q[1],a),mx(q[GN],q[GN+1],a),b);}
static const v3 LP={-85,62,150};static const v3 LC={2.05f,1.42f,.88f},SKC={.16f,.19f,.27f},WRM={.20f,.13f,.075f};
static v3 shade(v3 p,v3 d,int id,int under,float cau){v3 n=nor(p,id>=10?.05f:.03f);v3 l=nm(sb(LP,p));float A=ao(p,n);float sh=shad(ad(p,mu(n,.12f)),l,90,under?5:9);float nl=dt(n,l);v3 al,c;float sp=0,gl=30;float r=sqrtf(p.x*p.x+p.y*p.y);
 if(id==0){float by=p.x*.105f+3;int bi=floorf(by);float e=fabsf(by-bi-.5f);float g=ns(V(p.x*3.2f,p.y*.10f+bi*7,bi))*.6f+ns(V(p.x*9,p.y*.35f,bi*3))*.4f;al=mu(V(.0135f,.0235f,.062f),.65f+.7f*g+.25f*hf(bi,3,1));if(e>.485f)al=mu(al,.25f);sp=.10f;gl=22;}
 else if(id==1){int out=r>wall(p.z)+.05f&&p.z<13.4f;int rim=p.z>13.25f&&r>19.9f;if(rim){al=r>21.28f?V(.030f,.050f,.120f):V(.87f,.78f,.60f);float ch=ns(V(p.x*1.1f,p.y*1.1f,2));if(r>21.05f&&ch>.93f)al=V(.03f,.04f,.07f);}else al=out?V(.030f,.05f,.12f):V(.86f,.43f,.13f);sp=.55f;gl=240;}
 else if(id==11||id==12){float t=ns(mu(p,.33f)),u=ns(mu(p,3.1f));al=V(.62f,.36f,.235f);al=ml(al,mv(V(1,.90f,.86f),V(1.02f,1.05f,1.06f),t));al=mu(al,.94f+.10f*u);
  // 血色：脚趾、脚踝、热水线以下偏红
  float red=under?.5f:.12f*sm(16,10,p.z);if(id==12){al=V(.70f,.46f,.36f);red*=.5f;}al=ml(al,mv(V(1,1,1),V(1.06f,.80f,.74f),red));sp=under?.05f:(p.z<13?.55f:.20f);gl=p.z<13?70:24;}
 else if(id==13){v3 A0=V(0,-6.4f,6.2f);(void)A0;float wv=.86f+.28f*(sinf(p.x*26)*sinf((p.y-p.z)*19)*.5f+.5f)*.5f;al=mu(V(.024f,.038f,.088f),wv*(.8f+.5f*ns(mu(p,.8f))));sp=.02f;gl=6;}
 else{al=mu(V(.92f,.90f,.86f),.9f+.14f*ns(mu(p,9)));sp=.04f;gl=12;}
 float w=id==11||id==12?.32f:id==5?.3f:0;float df=cl((nl+w)/(1+w),0,1)*(w>0?mx(sh,1,.05f):sh);
 v3 k=mu(LC,df*cau);if(id==11||id==12){float tm=cl(1-fabsf(nl)*2.4f,0,1)*mx(.3f,1,sh);k=ad(k,V(.30f*tm,.055f*tm,.02f*tm));}
 k=ad(k,mu(SKC,A*(.6f+.4f*n.z)));k=ad(k,mu(WRM,A*(1.15f-.35f*n.z)));
 // 热水把暖光往上托
 if(!under&&p.z>9&&r<26){float up=cl(.55f-n.z*.6f,0,1)*sm(26,12,r)*sm(34,10,p.z);k=ad(k,mu(V(.75f,.40f,.16f),up));}
 c=ml(al,k);v3 h=nm(sb(l,d));float nh=cl(dt(n,h),0,1);float s=powf(nh,gl)*sp*sh*(gl>100?2.2f:.6f);c=ad(c,mu(LC,s));float fr=powf(1-cl(-dt(n,d),0,1),4);c=ad(c,mu(SKC,fr*sp*1.6f*A));return c;}
static int march(v3 o,v3 d,float t0,float t1,float*T,int*id){float t=t0;for(int i=0;i<110&&t<t1;i++){v3 p=ad(o,mu(d,t));float h=map(p,id,0);if(h<.012f){*T=t;return 1;}t+=h*.9f;}return 0;}
static float CM[12];static int CU;void setcam(const float*c,int u){memcpy(CM,c,48);CU=u;}
void render(int W,int H,int y0,int y1,int spp,float cx,float cy,float F,float D,float*out){v3 ro=CU?V(CM[0],CM[1],CM[2]):V(0,0,D);if(CU)D=CM[2];
 for(int v=y0;v<y1;v++)for(int u=0;u<W;u++){if(MK&&!MK[v*W+u])continue;sd=hu(u,v,5)|1;v3 S=V(0,0,0);for(int s=0;s<spp;s++){float jx=spp==1?.5f:(s%2)*.5f+.25f,jy=spp==1?.5f:spp==2?(s?.75f:.25f):(s/2)*.5f+.25f;float qx=(u+jx-cx)/F,qy=-(v+jy-cy)/F;v3 d=CU?nm(ad(ad(mu(V(CM[3],CM[4],CM[5]),qx),mu(V(CM[6],CM[7],CM[8]),qy)),V(CM[9],CM[10],CM[11]))):nm(V(qx,qy,-1));float t;int id;
  salton=0;float tw=(WZ-D)/d.z;v3 pw=ad(ro,mu(d,tw));float rw=sqrtf(pw.x*pw.x+pw.y*pw.y);int inw=rw<wall(WZ)-.1f;
  float hh=inw?sam(HF,pw.x,pw.y):0;tw=(WZ+hh-D)/d.z;pw=ad(ro,mu(d,tw));v3 c;
  if(march(ro,d,CU?1:60,inw?tw:420,&t,&id)){v3 p=ad(ro,mu(d,t));c=shade(p,d,id,0,1);}
  else if(!inw)c=V(0,0,0);
  else{float e=44.f/GN;float gx=(sam(HF,pw.x+e,pw.y)-sam(HF,pw.x-e,pw.y))/(2*e),gy=(sam(HF,pw.x,pw.y+e)-sam(HF,pw.x,pw.y-e))/(2*e);
   // 水贴着皮肤和盆边微微翘起
   float md=map(pw,0,0);float mw=expf(-md*3.2f)*.55f;if(md<1.2f){float q=.08f;float ax=map(V(pw.x+q,pw.y,pw.z),0,0)-map(V(pw.x-q,pw.y,pw.z),0,0),ay=map(V(pw.x,pw.y+q,pw.z),0,0)-map(V(pw.x,pw.y-q,pw.z),0,0);float l=sqrtf(ax*ax+ay*ay)+1e-5f;gx-=ax/l*mw;gy-=ay/l*mw;}
   v3 n=nm(V(-gx,-gy,1));float ci=cl(-dt(n,d),.02f,1);float fr=.02f+.98f*powf(1-ci,5);v3 rf=ad(d,mu(n,2*ci));
   v3 R=V(.05f,.07f,.13f);{v3 L=V(-25.5f,33.5f,200);float tl=(L.z-pw.z)/fmaxf(rf.z,.05f);float dx=pw.x+rf.x*tl-L.x,dy=pw.y+rf.y*tl-L.y;float q=sqrtf(dx*dx+dy*dy);float k=sm(9.6f,7.6f,q);R=ad(R,mu(V(30,20.5f,10.f),k));R=ad(R,mu(V(2.6f,1.5f,.6f),expf(-q/16)));v3 L2=nm(sb(LP,pw));float g=powf(cl(dt(rf,L2),0,1),900);R=ad(R,mu(V(60,42,24),g));}
   float et=1/1.33f,kk=1-et*et*(1-ci*ci);v3 T=nm(ad(mu(d,et),mu(n,et*ci-sqrtf(fmaxf(kk,0)))));salton=1;v3 b;float tu=14;if(march(ad(pw,mu(T,.02f)),T,0,26,&t,&id)){tu=t;v3 p=ad(pw,mu(T,t));float lx=p.x-(WZ-p.z)*.42f,ly=p.y+(WZ-p.z)*.30f;float lap=sam(LA,lx,ly);float cau=cl(1-lap*(WZ-p.z)*.62f,.35f,4.5f);cau=1+(cau-1)*.85f;b=shade(p,T,id,1,cau);}else b=V(.3f,.15f,.05f);
   v3 ab=V(expf(-tu*.010f),expf(-tu*.022f),expf(-tu*.045f));b=ml(b,ab);
   v3 mid=ad(pw,mu(T,tu*.5f));float dy=sam(DY,mid.x,mid.y);float fg=1-expf(-dy*tu*.16f);float sh=1;{v3 l=nm(sb(LP,pw));sh=shad(ad(pw,V(0,0,.05f)),l,80,6);}v3 mk=ml(V(.93f,.80f,.62f),ad(mu(LC,.52f*(.25f+.75f*sh)),V(.14f,.12f,.11f)));b=mv(b,mk,fg);
   c=ad(mu(b,1-fr),mu(R,fr));salton=0;}
  c=V(fminf(c.x,6),fminf(c.y,6),fminf(c.z,6));S=ad(S,c);}
  float*o=out+(v*W+u)*3;o[0]=S.x/spp;o[1]=S.y/spp;o[2]=S.z/spp;}}
