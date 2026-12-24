// 雨夜老街：一小段会走路的屋檐 / 一把伞，底下两个人
#include <math.h>
#include <string.h>
typedef struct{float x,y,z;}v3;
#define V(a,b,c) ((v3){a,b,c})
#define SI static inline
SI v3 ad(v3 a,v3 b){return V(a.x+b.x,a.y+b.y,a.z+b.z);} SI v3 sb(v3 a,v3 b){return V(a.x-b.x,a.y-b.y,a.z-b.z);} SI v3 mu(v3 a,float s){return V(a.x*s,a.y*s,a.z*s);} SI v3 ml(v3 a,v3 b){return V(a.x*b.x,a.y*b.y,a.z*b.z);} SI float dt(v3 a,v3 b){return a.x*b.x+a.y*b.y+a.z*b.z;} SI float ln(v3 a){return sqrtf(dt(a,a));} SI v3 nm(v3 a){return mu(a,1/sqrtf(dt(a,a)+1e-12f));} SI v3 cr(v3 a,v3 b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
SI float cl(float x,float a,float b){return x<a?a:x>b?b:x;} SI float mx(float a,float b,float t){return a+(b-a)*t;} SI v3 mv(v3 a,v3 b,float t){return ad(mu(a,1-t),mu(b,t));} SI float sm(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);} SI float smin(float a,float b,float k){float h=fmaxf(k-fabsf(a-b),0)/k;return fminf(a,b)-h*h*k*.25f;}
SI unsigned hu(int x,int y,int z){unsigned h=(unsigned)x*374761393u+(unsigned)y*668265263u+(unsigned)z*2147483647u;h=(h^(h>>13))*1274126177u;h^=h>>16;h*=2654435761u;return h^(h>>15);} SI float hf(int x,int y,int z){return (hu(x,y,z)&0xffffff)/16777215.f;}
static float n2(float x,float y,int s){int i=floorf(x),j=floorf(y);float a=x-i,b=y-j;a=a*a*(3-2*a);b=b*b*(3-2*b);return mx(mx(hf(i,j,s),hf(i+1,j,s),a),mx(hf(i,j+1,s),hf(i+1,j+1,s),a),b);}
SI float bx(v3 q,v3 h,float r){v3 e=V(fabsf(q.x)-h.x+r,fabsf(q.y)-h.y+r,fabsf(q.z)-h.z+r);float x=fmaxf(e.x,0),y=fmaxf(e.y,0),z=fmaxf(e.z,0);return sqrtf(x*x+y*y+z*z)+fminf(fmaxf(e.x,fmaxf(e.y,e.z)),0)-r;}
SI float cap(v3 p,v3 a,v3 b,float r0,float r1){v3 pa=sb(p,a),ba=sb(b,a);float h=cl(dt(pa,ba)/dt(ba,ba),0,1);return ln(sb(pa,mu(ba,h)))-mx(r0,r1,h);}
// S:0 模式(0檐 1伞) 1 街道滚动 2 步相 3 檐的x 4 檐的倾 5 两人y 6 走(0..1) 7 雨点时间 8 灯强
static float S[16];
// 每帧先算好两个人的步态：脚踩住地面不滑，膝盖按两段骨头解出来
typedef struct{v3 hip,kn,an,he,to;}Leg;static Leg LG[2][2];static float SW[2],SX[2],SY_[2],BO[2];
static void gait(int w){float s=w?.945f:1.02f,wk=S[6];float c=S[2]+(w?.13f:0);BO[w]=wk*(1.1f*cosf(4*3.14159f*(c-.05f))-1.6f);SX[w]=-wk*1.7f*sinf(2*3.14159f*(c+.05f));SW[w]=wk*sinf(2*3.14159f*(c+.25f));SY_[w]=wk*sinf(2*3.14159f*(c+.12f));
 for(int i=0;i<2;i++){float sd=i?1:-1,f=c+(i?.5f:0);f-=floorf(f);float R=22.f/s,y,z=8.6f,pt=0;if(f<.6f){float u=f/.6f;y=R*(1-2*u);pt=u<.14f?.32f*(1-u/.14f):0;if(u>.62f){float q=(u-.62f)/.38f;pt=-.75f*q*q;z+=9.f*q*q;y+=2.5f*q*q;}}else{float u=(f-.6f)/.4f,e=u*u*(3-2*u);y=-R+2.5f*(1-u)+2*R*e;pt=mx(-.75f,.32f,sm(0,.75f,u));z+=9.f*(1-u)*(1-u)+9.5f*sinf(3.14159f*u)*(1-.35f*u);}
  y*=wk;z=8.6f+(z-8.6f)*wk;pt*=wk;v3 h=V(sd*7.3f,SW[w]*sd*-1.6f,85.5f),a=V(sd*(6.4f+.5f*sd*0),y,z-BO[w]);a.x-=SX[w];v3 d=sb(a,h);float L=ln(d),l1=40.2f,l2=39.4f;if(L>l1+l2-.3f){float k=(l1+l2-.3f)/L;a=ad(h,mu(d,k));d=sb(a,h);L=ln(d);}float ca=(l1*l1+L*L-l2*l2)/(2*l1*L),sa=sqrtf(fmaxf(0,1-ca*ca));v3 u=mu(d,1/L);v3 fw=nm(V(0,-u.z,u.y));if(fw.y<0)fw=mu(fw,-1);LG[w][i].hip=h;LG[w][i].kn=ad(h,ad(mu(u,l1*ca),mu(fw,l1*sa)));LG[w][i].an=a;float cp=cosf(pt),sp=sinf(pt);LG[w][i].he=ad(a,V(0,-3.5f*cp+3.8f*sp,-3.8f*cp-3.5f*sp));LG[w][i].to=ad(a,V(sd*1.6f,14.f*cp+4.6f*sp,-4.6f*cp+14.f*sp));}}
void sets(const float*s){memcpy(S,s,sizeof S);gait(0);gait(1);}
#define UM (S[0]>.5f)
static const float HX=-9.f,HY=15.f,HZ_=122.f; // 握着柄的手
static float person(v3 p,int w,int*id){ // w:0 高个，拿着檐；1 矮一点
 float s=w?.945f:1.02f;p=V((p.x-(w?25.f:-25.f))/s,(p.y-S[5]-(w?3:0))/s,p.z/s);float rr=p.x*p.x+p.y*p.y;if(rr>52*52||p.z>192)return fmaxf(sqrtf(rr)-44,p.z-184)*s*.95f;
 p.z-=BO[w];p.x-=SX[w];float d=1e9;int k=20;
 for(int i=0;i<2;i++){Leg*l=&LG[w][i];float t=smin(cap(p,l->hip,l->kn,8.9f,6.5f),cap(p,l->kn,l->an,6.5f,5.1f),2.2f);t-=.5f*(n2(p.z*.16f+i*3,p.x*.2f+w,7)-.5f);float b=smin(cap(p,l->he,l->to,4.3f,3.9f),cap(p,l->an,ad(l->an,mu(nm(sb(l->kn,l->an)),6)),5.f,5.5f),2.6f);if(b<d){d=b;k=22;}if(t<d){d=t;k=21;}}
 {float yw=SW[w]*(.085f*sm(120,85,p.z)-.050f*sm(100,132,p.z)*sm(152,142,p.z));p=V(p.x+p.y*yw,p.y-p.x*yw,p.z);}
 {float z=p.z,zb=w?60:78;float u=cl((z-zb)/(144-zb),0,1);float rx=mx(w?20.5f:19.6f,w?17.f:19.8f,sm(0,.5f,u))+1.8f*sm(.45f,.8f,u);float ry=mx(14.5f,11.2f,sm(0,.6f,u));float oy=p.y-1.5f*u*u-SY_[w]*1.6f*(1-u)*(1-u)*(p.x>0?1.f:-1.f)*sm(0,8,fabsf(p.x));float ox=p.x;float fo=1+.030f*sinf(atan2f(oy,ox)*6+z*.04f)*(1-u)+.022f*(n2(ox*.16f+3,z*.10f+ox*.05f,8)-.5f)*2;float r=sqrtf(ox*ox/(rx*rx)+oy*oy/(ry*ry))/fo;float c0=(r-1)*ry*.8f,top=z-(146.2f-(w?.034f:.029f)*ox*ox-.02f*oy*oy);float co=-smin(-c0,-top,9);for(int i=0;i<2;i++){Leg*l=&LG[w][i];co=smin(co,cap(p,l->hip,l->kn,11.2f,9.2f)*1.2f,7);}co=fmaxf(co,zb-z);co+=1.1f*(n2(ox*.12f+z*.06f,z*.085f-ox*.05f,w+11)-.5f);co*=.8f;if(co<d){d=co;k=20;}}
 for(int i=0;i<2;i++){float sd=i?1:-1,a=(i?1.f:-1.f)*SY_[w]*.85f;v3 sh=V(sd*(w?15.2f:17.6f),1.5f,w?129.f:129.8f),el=V(sd*(w?21:24.5f),-3+a*10,109),ha=V(sd*(w?20:23.5f),5+a*20,86);
  if(!w&&i){el=V(26.5f,6,112);ha=V((HX+25)/1.02f,HY,HZ_/1.02f);} // 高个右手握柄
  if(w&&!i){el=V(-22,2,110);ha=V(-24.5f,14,112);} // 矮个挽着
  float t=smin(cap(p,sh,el,w?6.6f:7.3f,6.1f),cap(p,el,ha,6.1f,5.f),2)*.9f;t+=.5f*(n2(p.x*.3f+p.z*.1f,p.z*.22f,w+3)-.5f);d=smin(d,t,4.2f);if(t<d+.3f&&k!=20)k=20;v3 e=nm(sb(ha,el));float g=cap(p,ad(ha,mu(e,2)),ad(ha,mu(e,6.5f)),3.9f,3.3f);if(g<d){d=g;k=24;}}
 {float n=cap(p,V(0,1.5f,142),V(0,3,152),5.6f,5.4f);if(n<d){d=n;k=24;}v3 h=sb(p,V(0,3.4f,160.5f));float hd=(ln(V(h.x/7.5f,h.y/9.2f,h.z/10.8f))-1)*7.2f;if(hd<d){d=hd;k=24;}
  float a=atan2f(h.x,-h.y),lk=n2(a*5,h.z*.16f,w+5)-.5f+.5f*(n2(a*15,h.z*.3f,w+6)-.5f);
  if(!w){float hr=(ln(V(h.x/8.5f,(h.y+.5f)/10.2f,(h.z-1.8f)/11.4f))-1)*8.f-lk*.9f;hr=fmaxf(hr,(154.6f-p.z+.035f*h.x*h.x)*.7f);hr=fmaxf(hr,(h.y-4.5f-h.z*.5f)*.7f);hr=fmaxf(hr,3.f-ln(V((fabsf(h.x)-8.4f)*.8f,h.y-1.2f,(h.z+2)*.8f)));if(hr<d){d=hr;k=25;}float er=(ln(V((fabsf(h.x)-7.9f)/1.1f,(h.y-1.2f)/2.3f,(h.z+1.6f)/3.3f))-1)*1.f;if(er<d){d=er;k=24;}float co=sqrtf(p.x*p.x*.8f+(p.y-1.5f)*(p.y-1.5f))-7.2f;co=fmaxf(fabsf(co)-.7f,fabsf(p.z-145.5f+p.y*.15f)-3.4f)*.8f;if(co<d){d=co;k=20;}}
  else{float hr=(ln(V(h.x/9.f,(h.y+.8f)/10.4f,(h.z-1.6f)/11.6f))-1)*8.f;float bob=sqrtf(h.x*h.x/(9.6f*9.6f)+(h.y+1.5f)*(h.y+1.5f)/(9.2f*9.2f));bob=fmaxf((bob-1)*8.5f,fabsf(h.z+6.5f)-9.f);hr=smin(hr,bob,3)-lk*.9f;hr=fmaxf(hr,(h.y-3.5f-h.z*.35f)*.7f);if(hr<d){d=hr;k=25;}float q=sqrtf(p.x*p.x*.75f+(p.y-2)*(p.y-2))-7.4f,zz=p.z-146+p.y*.12f;float t=sqrtf(q*q+zz*zz*.45f)-4.1f+.4f*sinf(atan2f(p.x,p.y-2)*5+p.z*.6f);t*=.7f;if(t<d){d=t;k=23;}}}
 if(id)*id=k+w*10;return d*s*.84f;}
SI v3 rl(v3 p){p=V(p.x-S[3],p.y-S[5]-HY,p.z);float a=S[4],c=cosf(a),s=sinf(a);float z=p.z-HZ_;return V(p.x*c+z*s,p.y,-p.x*s+z*c+HZ_);} // 檐/伞的局部
static const float RX=57,RY=50;
static float roofh(float x,float y){float u=fabsf(y);return 247-1.02f*u+.0052f*u*u+.0011f*x*x*sm(0,RY,u)+.0000035f*x*x*x*x*.25f;}
static float cover(v3 p0,int*id){v3 p=rl(p0);float d,t;int k=4;p.z+=20*sm(150,175,p.z);if(p.z<HZ_-30||p.z>300){return fmaxf(fmaxf(HZ_-22-p.z,p.z-290),2);}
 if(!UM){float u=fabsf(p.y);float o=fmaxf(fabsf(p.x)-RX-3,u-RY-4);float ro=fmaxf(o,fmaxf(p.z-275,190-p.z));if(ro>9)d=ro-5;else{float h=roofh(p.x,p.y);float dz=(p.z-h)*.66f;
   // 筒瓦：竖着一垄一垄，每隔一截一道接口
   float w=9.5f,fx=p.x/w-floorf(p.x/w)-.5f;float tl=2.7f*sqrtf(fmaxf(0,1-fx*fx*7.5f))-.8f*fabsf(fx);float sl=u*1.32f,seg=sl/13.f-floorf(sl/13.f);tl+=.75f*seg*(fabsf(fx)<.36f?1:1.3f);float top=dz-tl*.62f;float bot=-(dz+2.6f);d=fmaxf(fmaxf(top,bot),fmaxf(fabsf(p.x)-RX,u-RY)*.8f)*.86f;if(-dz>1.0f)k=5;
   // 瓦当
   float ex=(fx)*w;float dsc=fmaxf(sqrtf(ex*ex+(p.z-roofh(p.x,RY)-1.0f)*(p.z-roofh(p.x,RY)-1.0f))-3.5f,fabsf(u-RY-.4f)-.8f)*.8f;if(dsc<d&&fabsf(p.x)<RX-1){d=dsc;k=4;}
   // 屋脊
   float rg=bx(V(p.x,p.y,p.z-(251.5f+.0016f*p.x*p.x)),V(RX+1.5f,3.1f,4.2f),1.6f)*.85f;rg=fminf(rg,(ln(V(fabsf(p.x)-RX,p.y,(p.z-262)*.62f))-3.6f)*.62f);if(rg<d){d=rg;k=4;}
   // 椽子
   if(p.z<h-1e5f){float rx_=p.x/14-floorf(p.x/14)-.5f;float rf=fmaxf(fmaxf(fabsf(rx_*14)-1.7f,fabsf((p.z-h)*.72f+4.4f)-1.9f),fmaxf(u-RY+3,fabsf(p.x)-RX+2));if(rf*.8f<d){d=rf*.8f;k=5;}t=bx(V(p.x,p.y,p.z-236.5f),V(RX-2,2.6f,2.6f),.6f);if(t<d){d=t;k=5;}}
  }
  t=cap(p,V(0,0,HZ_-13),V(0,0,238),1.75f,1.95f);if(t<d){d=t;k=6;}
  // 檐下的灯笼
  {v3 q=sb(p,V(0,4,208));float r=ln(V(q.x,q.y,q.z*1.18f))-9.2f+.35f*cosf(atan2f(q.y,q.x)*12);if(r<d){d=r*.85f;k=7;}t=cap(q,V(0,0,9),V(0,0,26),.35f,.35f);if(t<d){d=t;k=6;}t=fmaxf(sqrtf(q.x*q.x+q.y*q.y)-4.6f,fabsf(fabsf(q.z)-8.6f)-1.f);if(t<d){d=t;k=6;}}
 }else{ // 伞：八根骨，伞面在骨之间微微凹
  float r=sqrtf(p.x*p.x+p.y*p.y),a=atan2f(p.y,p.x)*8/6.28318f;float f=a-floorf(a)-.5f;float R=58.5f-4.6f*(1-4*f*f)*1.f;float ro=fmaxf(r-64,fmaxf(p.z-262,196-p.z));if(ro>6)d=ro-3;else{float h=251-.0118f*r*r-.0000006f*r*r*r*r*1.0f;h-=(1-4*f*f)*(r/58)*(r/58)*2.6f;float sh=fabsf((p.z-h)*.60f)-.28f;d=fmaxf(sh,(r-R)*.8f)*.8f;k=8;float an=(floorf(a)+ (f>0?1.f:0.f))*6.28318f/8;v3 dr=V(cosf(an),sinf(an),0);float al=p.x*dr.x+p.y*dr.y,ac=-p.x*dr.y+p.y*dr.x;if(al>0){float hh=251-.0118f*al*al-.0000006f*al*al*al*al-.9f;float rb=sqrtf(ac*ac+(p.z-hh)*(p.z-hh)*.5f)-.32f;rb=fmaxf(rb,al-59.5f)*.75f;if(rb<d){d=rb;k=9;}}}
  t=cap(p,V(0,0,HZ_-14),V(0,0,257),.75f,.7f);if(t<d){d=t;k=9;}t=cap(p,V(0,0,HZ_-15),V(0,0,HZ_-3),1.7f,1.6f);if(t<d){d=t;k=6;}}
 if(id)*id=k;return d;}
// 街两边的老房子
static float walls(v3 p,int*id){float x=fabsf(p.x);int sd=p.x>0;float wx=212;float yy=p.y+S[1]+(sd?70:0);float c=yy/170;int ci=floorf(c);float f=(c-ci-.5f)*170;float set=8*hf(ci,sd,5);float d=wx+set-x;int k=2;
 if(d<60){
  // 一楼的檐
  float ez=246+4*hf(ci,sd,9);float e=fmaxf(fabsf(p.z-ez+(wx-x)*-.55f*-1)-3.5f,wx-46-x)*.8f;e=fmaxf(e,x-wx-20);if(e<d){d=e;k=4;}}
 d=fmaxf(d,p.z-(470+60*hf(ci,sd,2)));if(id)*id=k;return d*.8f;}
static float map(v3 p,int*id){int a,b=0;float d=cover(p,&a),t=person(p,0,&b);if(t<d){d=t;a=b;}t=person(p,1,&b);if(t<d){d=t;a=b;}t=walls(p,&b);if(t<d){d=t;a=b;}
 if(UM){t=cap(p,V(-150,S[9],0),V(-150,S[9],318),3.4f,2.6f);if(t<d){d=t;a=12;}t=bx(sb(p,V(-138,S[9],320)),V(19,6,3),2);if(t<d){d=t;a=13;}}
 if(id)*id=a;return d;}
static __thread unsigned sd;SI float rn(){sd^=sd<<13;sd^=sd>>17;sd^=sd<<5;return (sd&0xffffff)/16777216.f;}
static float gh(float x,float y){float a=x/46,b=y/30;int j=floorf(b);a+=.5f*(j&1);float fx=fabsf(a-floorf(a)-.5f),fy=fabsf(b-j-.5f);float e=fmaxf(sm(.455f,.5f,fx),sm(.44f,.5f,fy));return -1.5f*e+.9f*n2(x/21,y/19,3)+.35f*n2(x/5,y/5,4);}
static float puddle(float x,float y){return sm(.50f,.60f,.62f*n2(x/88+4,y/120,7)+.38f*n2(x/31,y/37,8));}
static int hit(v3 o,v3 d,float tm,float*T,int*id){float t=.05f,tg=d.z<0?-o.z/d.z:1e9;float m=tm<tg?tm:tg;for(int i=0;i<150&&t<m;i++){v3 p=ad(o,mu(d,t));float h=map(p,id);if(h<.03f+t*2.2e-4f){*T=t;return 1;}t+=h;}if(tg<tm){*T=tg;*id=1;return 1;}return 0;}
static float shd(v3 p,v3 l,float tm){float r=1,t=.8f+rn()*.6f;for(int i=0;i<46&&t<tm;i++){int id;v3 q=ad(p,mu(l,t));float h=map(q,&id);if(id==7)h=fmaxf(h,2);r=fminf(r,9*h/t);if(r<.02f)return 0;t+=cl(h,.5f,22);}return r;}
static v3 nrm(v3 p,float e){return nm(V(map(V(p.x+e,p.y,p.z),0)-map(V(p.x-e,p.y,p.z),0),map(V(p.x,p.y+e,p.z),0)-map(V(p.x,p.y-e,p.z),0),map(V(p.x,p.y,p.z+e),0)-map(V(p.x,p.y,p.z-e),0)));}
static float ao(v3 p,v3 n){float a=0,w=1;for(int i=1;i<=4;i++){float h=1.6f*i*i*.6f;a+=w*fmaxf(0,h-map(ad(p,mu(n,h)),0))/h;w*=.7f;}return cl(1-a*.38f,0,1);}
static v3 fogc(v3 d){float g=expf(-powf((d.x-.0f)/.30f,2)-powf((d.z-.02f)/.22f,2));return ad(V(.0085f,.0150f,.031f),mu(UM?V(.075f,.046f,.026f):V(.026f,.034f,.052f),g));}
static v3 lampp(void){if(UM)return V(-128,S[9]-2,312);float a=S[4];return V(S[3]+sinf(a)*(188-HZ_)*-1.f*-1.f*(-1.f),S[5]+HY+4,HZ_+cosf(a)*(188-HZ_));}
static v3 emi(int id,v3 p){if(id==7){v3 q=rl(p);float z=(q.z-188)/9;return mu(V(1.f,.50f,.15f),2.5f*(1-.35f*z*z)*S[8]);}if(id==13)return p.z<319?V(5.f,3.4f,1.7f):V(.02f,.02f,.02f);
 if(id==3){int s=p.x>0;float c=(p.y+S[1]+(s?70:0))/170;int ci=floorf(c);float on=hf(ci,s,31);if(on>.56f)return V(.004f,.006f,.012f);float f=(c-ci-.5f)*2;float fl=.75f+.35f*n2(p.y*.03f,p.z*.02f,ci)-.25f*fabsf(f);v3 k=on<.12f?V(.30f,.42f,.40f):V(1.f,.55f,.20f);return mu(k,(.30f+.75f*hf(ci,s,32))*fl*(UM?1.15f:.85f));}return V(0,0,0);}
static v3 shade(v3 p,v3 d,int id,float dist,int lite){if(id==2){int sd_=p.x>0;float c=(p.y+S[1]+(sd_?70:0))/170;int ci=floorf(c);float f=(c-ci-.5f)*170;for(int u=0;u<2;u++){float z0=u?285:(ci%2==0?4:78),z1=u?372:206,hw=u?34:48;if(fabsf(f)<hw&&p.z>z0&&p.z<z1){float g1=fabsf(f/12.f-floorf(f/12.f)-.5f)*12,g2=fabsf((p.z-z0)/17-floorf((p.z-z0)/17)-.5f)*17;int bar=g1>5.1f||g2>7.4f||fabsf(f)>hw-4||p.z>z1-5||p.z<z0+5||fabsf(f)<1.6f;if(!u&&ci%2==0&&p.z<62)bar=1;float on=hf(ci,sd_*2+u,31);v3 k=on>.50f?V(.006f,.009f,.018f):on<.08f?V(.20f,.30f,.30f):V(1.f,.52f,.17f);float b_=on>.50f?1:(.55f+.9f*hf(ci,sd_*2+u,32))*(.8f+.35f*n2(f*.05f,p.z*.03f,ci))*(UM?1.f:.85f);if(!bar)return mu(k,b_);v3 w=ml(V(.075f,.040f,.026f),V(.05f,.06f,.09f));return ad(w,mu(k,on>.5f?0:b_*.05f));}}}
 if(id==7||id==13||id==3)return emi(id,p);v3 n;v3 al=V(.1f,.1f,.1f);float gl=0,sh=30;v3 Lp=lampp();float LI=UM?120000:150000;LI*=S[8];
 if(id==1){float yy=p.y+S[1];float e=1.2f+dist*.002f;n=nm(V((gh(p.x-e,yy)-gh(p.x+e,yy))*.5f,(gh(p.x,yy-e)-gh(p.x,yy+e))*.5f,2*e*.5f));float pu=puddle(p.x,yy);n=nm(mv(n,V(0,0,1),pu*.95f));al=mu(V(.050f,.054f,.062f),.7f+.6f*n2(floorf(p.x/46+.5f*((int)floorf(yy/30)&1)),floorf(yy/30),2));al=mu(al,1-.6f*pu);gl=.35f;sh=40;}
 else{n=nrm(p,id>=20?.4f:.3f);
  if(id==2){float g=n2(p.y*.02f+S[1]*.02f,p.z*.11f,4);al=mv(V(.070f,.058f,.050f),V(.115f,.105f,.10f),g);if(p.z>222)al=mu(al,.8f);gl=.1f;}
  else if(id==4){float g=n2(p.x*.22f+S[1]*.0f,p.z*.4f+p.y*.2f,6);al=mu(V(.050f,.062f,.078f),.7f+.7f*g);gl=.9f;sh=60;}
  else if(id==5){float g=n2(p.x*.5f,p.y*.06f,2);al=mu(V(.22f,.105f,.045f),.7f+.5f*g);gl=.05f;}
  else if(id==6){al=V(.17f,.075f,.032f);gl=.2f;}
  else if(id==8){al=V(.40f,.045f,.032f);gl=.5f;sh=50;}else if(id==9){al=V(.30f,.30f,.32f);gl=.8f;sh=60;}else if(id==12){al=V(.05f,.055f,.06f);gl=.4f;}
  else{int w=id>=30;int m=id-(w?10:0);al=m==20?(w?V(.36f,.255f,.135f):V(.060f,.082f,.100f)):m==21?(w?V(.050f,.050f,.062f):V(.030f,.032f,.040f)):m==22?V(.025f,.020f,.018f):m==23?V(.50f,.11f,.05f):m==24?V(.46f,.27f,.18f):V(.020f,.014f,.012f);if(m==25)gl=.35f,sh=22;
   // 露在外面的那一侧淋湿了：颜色变深，会反光
   if(!w&&m==20){v3 q=rl(p);float ed=UM?-55:-57;float wt=sm(3,-5,q.x-ed+5*(n2(p.z*.16f,p.y*.2f,4)-.5f));wt*=S[10];al=mu(al,1-.55f*wt);gl=.05f+1.1f*wt;sh=26;}
   al=mu(al,.88f+.24f*n2(p.x*.9f+p.y*.6f,p.z*.9f,3));}}
 float A=lite?.85f:ao(p,n);v3 l=sb(Lp,p);float r=ln(l);l=mu(l,1/r);float nl=dt(n,l);float s=nl>-.15f?shd(ad(p,mu(n,.6f)),l,r-(UM?14:11)):0;float w=id>=20?.18f:.05f;float df=cl((nl+w)/(1+w),0,1)*s*LI/(r*r+(UM?5000:600))*.085f;v3 LC=V(1.f,.62f,.28f);
 v3 am=mu(V(.034f,.054f,.098f),(.55f+.45f*n.z)*A);am=ad(am,mu(V(.030f,.038f,.055f),A*cl(-n.y*.6f+.4f,0,1)));if(!UM)am=ad(am,mu(V(.030f,.017f,.007f),A*sm(260,30,r)));else am=ad(am,mu(V(.030f,.022f,.014f),A));
 v3 c=ml(al,ad(mu(LC,df),mu(am,1.6f)));if(gl>0&&!lite){v3 h=nm(sb(l,d));float sp=powf(cl(dt(n,h),0,1),sh)*gl*s*LI/(r*r+2000)*.05f;c=ad(c,mu(LC,sp));float fr=powf(1-cl(-dt(n,d),0,1),4);c=ad(c,mu(V(.10f,.15f,.24f),fr*gl*A*.9f));}
 if(id>=20&&!lite){float nv=1-cl(-dt(n,d),0,1);v3 bl=nm(sb(p,Lp));(void)bl;float rim=powf(nv,3)*cl(dt(d,l)*.7f+.45f,0,1)*s*LI/(r*r+1500)*.05f;c=ad(c,mu(LC,rim*.55f));}
 return c;}
SI v3 fog(v3 c,v3 d,float t,float k){float f=1-expf(-powf(fmaxf(t-380,0)/k,1.25f));return mv(c,fogc(d),f);}
void render(const float*cm,int W,int H,int y0,int y1,int spp,float*O,float*Z){v3 ro=V(cm[0],cm[1],cm[2]),f=nm(sb(V(cm[3],cm[4],cm[5]),ro)),x=nm(cr(f,V(0,0,1))),y=cr(x,f);float F=cm[6];
 for(int v=y0;v<y1;v++)for(int u=0;u<W;u++){sd=hu(u,v,9)|1;v3 s_=V(0,0,0);float dz=0;int gid=0;for(int s=0;s<spp;s++){float jx=spp==1?.5f:(s?.75f:.25f),jy=spp==1?.5f:(s?.25f:.75f);v3 d=nm(ad(ad(mu(x,(u+jx-W*.5f)/F),mu(y,-(v+jy-H*.5f)/F)),f));float t=4000;int id=0;v3 c;if(hit(ro,d,2600,&t,&id)){v3 p=ad(ro,mu(d,t));c=shade(p,d,id,t,0);if(s==0)gid=id;
   if(id==1){float yy=p.y+S[1],pu=puddle(p.x,yy);
     // 雨点落进水里的圈
     float rx=0,ry=0;for(int k=0;k<2;k++){float g=k?17:23;int i=floorf(p.x/g),j=floorf(yy/g);for(int a=-1;a<=0;a++)for(int b=-1;b<=0;b++){int I=i+a+(p.x/g-i>.5f),J=j+b+(yy/g-j>.5f);float ph=hf(I,J,k+40),tt=S[7]*(1.5f+.5f*hf(I,J,41))+ph*7;int cy=floorf(tt);float q=tt-cy;float qx=(I+.2f+.6f*hf(I,J,cy+50))*g,qy=(J+.2f+.6f*hf(I,J,cy+90))*g;v3 cv=rl(V(qx,qy-S[1],HZ_));if(fabsf(cv.x)<(UM?54:RX)&&fabsf(cv.y)<RY)continue;float ox=p.x-qx,oy=yy-qy,r=sqrtf(ox*ox+oy*oy)+1e-3f;float R=q*13,wv=sinf((r-R)*1.7f)*expf(-(r-R)*(r-R)*.35f)*(1-q)*.115f;rx+=wv*ox/r;ry+=wv*oy/r;}}
     float yn=yy+S[7]*3;float bx_=.012f*(n2(p.x/7,yn/11,21)-.5f),by=.020f*(n2(p.x/9,yn/8,22)-.5f);float e=1.4f;float gx=(gh(p.x-e,yy)-gh(p.x+e,yy))/(2*e)*.30f*(1-pu),gy=(gh(p.x,yy-e)-gh(p.x,yy+e))/(2*e)*.30f*(1-pu);float ro_=mx(.075f,.010f,pu);v3 n=nm(V(bx_+gx+rx+(rn()-.5f)*ro_*.55f,by+gy+ry+(rn()-.5f)*ro_,1));v3 r=sb(d,mu(n,2*dt(d,n)));r.z=fmaxf(r.z,.01f);r=nm(r);float ci=cl(-dt(d,n),0,1);float fr=.03f+.97f*powf(1-ci,4.2f);fr*=mx(.62f,1.f,pu);float t2;int i2;v3 q=ad(p,V(0,0,.3f)),k;if(hit(q,r,1500,&t2,&i2)&&i2!=1)k=fog(shade(ad(q,mu(r,t2)),r,i2,t2,1),r,t2+t,1500);else k=fogc(r);c=ad(mu(c,1-fr*.6f),mu(k,fmaxf(fr,.10f)*1.25f));}
   c=fog(c,d,t,1500);}else c=fogc(d);
  dz+=t;c=V(fminf(c.x,6),fminf(c.y,6),fminf(c.z,6));s_=ad(s_,c);}
  float*o=O+(v*W+u)*3;o[0]=s_.x/spp;o[1]=s_.y/spp;o[2]=s_.z/spp;Z[(v*W+u)*2]=dz/spp;Z[(v*W+u)*2+1]=gid;}}
