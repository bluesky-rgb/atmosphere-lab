#include <math.h>
#include <string.h>
typedef struct{float x,y,z;}v3;
#define V(a,b,c) ((v3){a,b,c})
#define SI static inline
SI v3 ad(v3 a,v3 b){return V(a.x+b.x,a.y+b.y,a.z+b.z);} SI v3 sb(v3 a,v3 b){return V(a.x-b.x,a.y-b.y,a.z-b.z);} SI v3 mu(v3 a,float s){return V(a.x*s,a.y*s,a.z*s);} SI v3 ml(v3 a,v3 b){return V(a.x*b.x,a.y*b.y,a.z*b.z);} SI float dt(v3 a,v3 b){return a.x*b.x+a.y*b.y+a.z*b.z;} SI float ln(v3 a){return sqrtf(dt(a,a));} SI v3 mv_(v3 a,v3 b,float t){return ad(mu(a,1-t),mu(b,t));} SI v3 nm(v3 a){return mu(a,1/sqrtf(dt(a,a)+1e-12f));} SI v3 cr(v3 a,v3 b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
SI float cl(float x,float a,float b){return x<a?a:x>b?b:x;} SI float mx(float a,float b,float t){return a+(b-a)*t;} SI float sm(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);} SI float smin(float a,float b,float k){float h=fmaxf(k-fabsf(a-b),0)/k;return fminf(a,b)-h*h*k*.25f;}
SI unsigned hu(int x,int y,int z){unsigned h=(unsigned)x*374761393u+(unsigned)y*668265263u+(unsigned)z*2147483647u;h=(h^(h>>13))*1274126177u;h^=h>>16;h*=2654435761u;return h^(h>>15);} SI float hf(int x,int y,int z){return (hu(x,y,z)&0xffffff)/16777215.f;}
static float ns(v3 p){int i=floorf(p.x),j=floorf(p.y),k=floorf(p.z);float a=p.x-i,b=p.y-j,c=p.z-k;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);float r=0;for(int q=0;q<8;q++)r+=hf(i+(q&1),j+((q>>1)&1),k+(q>>2))*((q&1)?a:1-a)*(((q>>1)&1)?b:1-b)*((q>>2)?c:1-c);return r;}
SI float cap(v3 p,v3 a,v3 b,float r0,float r1){v3 pa=sb(p,a),ba=sb(b,a);float h=cl(dt(pa,ba)/dt(ba,ba),0,1);return ln(sb(pa,mu(ba,h)))-mx(r0,r1,h);}
SI float ell(v3 p,v3 c,v3 r){v3 q=sb(p,c);v3 k=V(q.x/r.x,q.y/r.y,q.z/r.z);float a=ln(k),b=ln(V(k.x/r.x,k.y/r.y,k.z/r.z));return a<1e-4f?-r.x:a*(a-1)/b;}
static float B,TL,TM;void sett(float t){TM=t;}
static float wetm(v3 p){return sm(-3.5f,-8.5f,p.x+4.5f*(ns(V(p.z*.13f,p.y*.13f,3))-.5f)+2.f*(ns(V(p.z*.5f,p.y*.5f,5))-.5f)+.03f*(p.z-80));}
static float drops(v3 p){float h=0;for(int k=0;k<2;k++){float g=k?.40f:.86f;v3 q=mu(p,1/g);int i=floorf(q.x),j=floorf(q.y),l=floorf(q.z);float best=0;for(int a=0;a<8;a++){int I=i+(a&1),J=j+((a>>1)&1),K=l+(a>>2);(void)I;}float u=hf(i,j*7+k,l);if(u>(k?.52f:.70f)){v3 c=V(i+.3f+.4f*hf(i,l,j+5),j+.5f,l+.3f+.4f*hf(l,i,j+9));float r=(.13f+.20f*hf(i,j,l+31));v3 e=sb(q,c);e.y=0;float d=ln(V(e.x,0,e.z*.86f))/r;best=d<1?sqrtf(1-d*d)*r*g*.55f:0;}h=fmaxf(h,best);}return h;}
static float runs(v3 p){float h=0;float g=2.7f;float c=p.x/g;int i=floorf(c);float u=hf(i,3,1);float wob=.35f*sinf(p.z*.35f+i*2);float x=(c-i-.5f-(u-.5f)*.4f)*g-wob;float L=30,zz=p.z+TM*(3.2f+4.5f*u)+u*L;float f=zz/L-floorf(zz/L);float hd=f*L;float w=.19f;float dd=ln(V(x/w,0,(hd-.9f)/.42f));if(dd<1)h=.17f*sqrtf(1-dd*dd);if(hd>.9f&&hd<15)h=fmaxf(h,.035f*sm(.13f,.03f,fabsf(x))*(1-hd/15));return h;} // 呼吸 0..1，低头
void setb(float b,float t){B=b;TL=t;}
static v3 warp(v3 p){float w=sm(62,90,p.z)*(.35f+.65f*sm(3,16,fabsf(p.x)));p.z-=3.5f*B*w*(1-.55f*sm(100,108,p.z));float g=expf(-(p.z-74)*(p.z-74)/300.f);p.x/=1+.030f*B*g;float z=cl(p.z,50,108);p.y-=.0042f*(z-50)*(z-50);return p;}
static v3 headq(v3 p){v3 q=sb(p,V(.4f,14.8f,104.5f+1.1f*B));float c=cosf(TL),s=sinf(TL);float y=q.y*c+q.z*s*-1,z=q.y*s+q.z*c;(void)y;return V(q.x*.998f-q.z*.03f,q.y*c-q.z*s,q.y*s+q.z*c);}
static float map(v3 p0,int*id,int fine){int k=1;float m;v3 p=warp(p0);float ax=fabsf(p.x);v3 a=V(ax,p.y,p.z);
 // 毛衣
 float d=ell(p,V(0,1,73),V(15.6f,10.4f,26));d=smin(d,ell(p,V(0,2.5f,46),V(18.f,13,12.5f)),9);d=smin(d,cap(a,V(0,0,90.5f),V(14.2f,.3f,89.6f),6.3f,5.4f),9);d=smin(d,cap(a,V(9.5f,.6f,92.5f),V(2.6f,1.2f,103),4.3f,4.4f),6.5f);d=smin(d,ell(a,V(8.4f,-5.6f,80),V(6.2f,4.4f,9.5f)),5);
 float arm=cap(a,V(17.6f,.2f,88.6f),V(22.6f,7.5f,64.5f),5.7f,4.9f);arm=smin(arm,cap(a,V(22.6f,7.5f,64.5f),V(15.5f,30,55),4.8f,3.8f),2);d=smin(d,arm,3.6f);
 d+=.55f*expf(-p.x*p.x/5.f)*sm(52,62,p.z)*(1-sm(88,98,p.z))*(p.y<0);
 if(d<4){float hx=sqrtf(p.x*p.x+45);
  float f=ns(V(p.x*.10f+3,p.y*.1f,p.z*.21f+hx*.10f));float g=ns(V(p.x*.21f+9,p.y*.18f,p.z*.40f-hx*.20f+p.x*.05f));float w=1-.65f*sm(80,96,p.z);d-=(f-.5f)*2.5f*w+(g-.5f)*1.05f*w;
  float pit=expf(-((ax-15)*(ax-15)/22+(p.z-77)*(p.z-77)/90));d+=pit*.9f*(.5f+.5f*sinf((p.z*.9f+ax*.8f)));float hem=sm(49,46.5f,p.z);d+=hem*.7f;
  if(fine&&d<.9f){float tw=sinf((p.x*1.05f+p.y*.4f+p.z)*9.f)*.5f+.5f;float wt=wetm(p);d-=.022f*tw*(1-.7f*wt)+.03f*(ns(mu(p,3))-.5f);if(wt>.35f)d-=(drops(p)*sm(.35f,.7f,wt)+runs(p))*1.f;}}
 d-=.55f;d*=.66f;d=fmaxf(d,41-p.z);m=d;
 {v3 q=sb(p,V(0,2.3f,104.6f));float zz=q.z+q.y*.13f;float r=sqrtf(q.x*q.x*.88f+q.y*q.y);float t=fmaxf(fabsf(r-7.1f-.045f*zz)-.42f,fabsf(zz)-3.9f);t=t-.22f;if(fine&&t<.5f){t-=.02f*(sinf((atan2f(q.x,q.y)*7+q.z)*9.f)*.5f+.5f);t-=.05f*expf(-(zz-3.0f)*(zz-3.0f)*14)*-1.f;if(p.x<-1.5f)t-=drops(p)*.8f;}t*=.72f;if(t<m)m=t;}
 // 脖子
 {float n=cap(p,V(0,2.3f,99),V(0,5.6f,113),5.5f,5.6f);n=smin(n,cap(a,V(2.4f,-1.2f,100),V(2.1f,1.6f,112),2.6f,2.5f),2.2f);if(n<m){m=n;k=2;}}
 // 头
 {v3 q=headq(p0);float o=ln(sb(q,V(0,0,14)))-17;if(o>3){if(o<m){m=o;k=3;}}else{
  float sk=ell(q,V(0,1.5f,14.6f),V(7.3f,9.2f,10.2f));sk=smin(sk,ell(q,V(0,-2.6f,13.6f),V(6.8f,6.4f,7.2f)),3);sk=smin(sk,cap(q,V(0,-1.0f,1),V(0,-1.4f,9),5.1f,5.7f),4);if(sk<m){m=sk;k=2;}
  float th=.16f+1.45f*powf(sm(1.5f,15.f,q.z),1.15f)+.75f*sm(13,22,q.z);float an=atan2f(q.x,-(q.y-1.f));float tw=an+.18f*sinf(q.z*.25f);float h=sk-th;
  if(h<2.5f){float lk=ns(V(tw*5.5f,q.z*.16f,3))*.95f+ns(V(tw*15,q.z*.22f,8))*.55f;h-=(lk-.75f)*1.15f*sm(3,13,q.z);if(fine)h-=(ns(V(tw*42,q.z*.35f,1))-.5f)*.34f*sm(1,9,q.z)+(ns(V(tw*95,q.z*.5f,5))-.5f)*.12f;
   float edge=2.2f+1.5f*(ns(V(q.x*2.6f,1,1))-.5f)+1.1f*(ns(V(q.x*9,2,1))-.5f)+.045f*q.x*q.x-.9f*expf(-q.x*q.x/7);h=fmaxf(h,(edge-q.z)*.5f);{v3 g=V((fabsf(q.x)-8.6f)*.8f,(q.y-2.2f)*.9f,(q.z-10.9f)*.78f);h=fmaxf(h,3.05f+.5f*(lk-.75f)-ln(g));}}
  h*=.6f;if(h<m){m=h;k=3;}
  v3 e=V(fabsf(q.x)-8.15f,q.y-1.9f,q.z-11.2f);{float c=.92f,s=.38f;float x=e.x*c-e.y*s*-1,y=-e.x*s+e.y*c;(void)x;e=V(e.x*c+e.y*s,y,e.z);}float er=ell(e,V(0,0,0),V(.9f,2.1f,3.05f));er=fmaxf(er,-ell(e,V(.9f,.5f,.4f),V(.8f,1.4f,2.3f)));er=smin(er,sk,.8f);if(er<m-.01f&&er<sk-.02f){m=er;k=4;}}}
 // 凳子
 {float x=fabsf(p0.x)-19,y=fabsf(p0.y-3)-13,z=fabsf(p0.z-35.5f)-1.8f;float bx=ln(V(fmaxf(x,0),fmaxf(y,0),fmaxf(z,0)))+fminf(fmaxf(x,fmaxf(y,z)),0)-.6f;v3 l=V(fabsf(p0.x),fabsf(p0.y-3),p0.z);bx=fminf(bx,cap(l,V(16,10,34),V(18.5f,12.5f,0),1.9f,1.5f));if(bx<m){m=bx;k=5;}}
 // 大腿 (看得到一点)
 {float t=cap(V(fabsf(p0.x),p0.y,p0.z),V(9.5f,6,43.5f),V(12,42,44),8.4f,7);t=smin(t,ell(p0,V(0,2,43),V(18.2f,13.5f,7.6f)),4);if(t<m){m=t;k=6;}}
 if(id)*id=k;return m;}
static __thread unsigned sd;SI float rn(){sd^=sd<<13;sd^=sd>>17;sd^=sd<<5;return (sd&0xffffff)/16777216.f;}
static const v3 LP={-46,58,121};
static float shad(v3 p,v3 l,float tm,float k){float j=.7f+.6f*rn(),r=1,t=.35f*j;for(int i=0;i<60&&t<tm;i++){float h=map(ad(p,mu(l,t)),0,0);r=fminf(r,k*h/t);if(r<.01f)return 0;t+=(cl(h*.6f,.15f,5)+t*.01f)*j;}return sm(0,1,r);}
static v3 nor(v3 p,float e){return nm(V(map(V(p.x+e,p.y,p.z),0,1)-map(V(p.x-e,p.y,p.z),0,1),map(V(p.x,p.y+e,p.z),0,1)-map(V(p.x,p.y-e,p.z),0,1),map(V(p.x,p.y,p.z+e),0,1)-map(V(p.x,p.y,p.z-e),0,1)));}
static float ao(v3 p,v3 n){float a=0,w=1;for(int i=1;i<=4;i++){float h=.7f*i*i*.7f;a+=w*fmaxf(0,h-map(ad(p,mu(n,h)),0,0))/h;w*=.7f;}return cl(1-a*.36f,0,1);}
static v3 shade(v3 p,v3 d,int id){v3 n=nor(p,.045f),nb=nor(p,.9f);v3 tl=sb(LP,p);float dl=ln(tl);v3 l=mu(tl,1/dl);float at=5200/(dl*dl+500);float A=ao(p,nb);float sh=shad(ad(p,mu(nb,.35f)),l,dl-14,7);float nv=cl(-dt(n,d),0,1),nl=dt(n,l);v3 LC=mu(V(2.7f,1.55f,.68f),at);v3 al,c;
 // 环境：身后是冷的，前面有一点水盆反上来的暖光
 v3 am=ad(mu(V(.085f,.115f,.205f),.55f+.45f*n.z),mu(V(.085f,.078f,.085f),cl(-n.y,0,1)));am=ad(am,mu(V(.42f,.24f,.10f),cl(n.y*.8f-n.z*.25f+.05f,0,1)*sm(120,45,p.z)));am=ad(am,mu(V(.16f,.095f,.05f),cl(-n.x*.7f+.3f,0,1)));
 if(id==1){float wt=wetm(p),dr=wt>.35f?fmaxf(drops(p),runs(p)):0;al=mv_(V(.105f,.150f,.180f),V(.026f,.042f,.058f),wt);float t=ns(mu(p,1.7f))*.5f+ns(mu(p,7))*.5f;al=mu(al,.78f+.44f*t);float w=.22f;float df=cl((nl+w)/(1+w),0,1)*mx(sh,1,.03f);c=ml(al,ad(mu(LC,df),mu(am,A)));float bk=cl(dt(l,d)*.5f+.5f,0,1);float fz=powf(1-nv,3.2f)*(.25f+sh)*bk;c=ad(c,ml(V(.30f,.30f,.30f),mu(LC,fz*.40f*(1-.6f*wt))));v3 h=nm(sb(l,d));float g=powf(cl(dt(n,h),0,1),wt>.3f?28:9);c=ad(c,mu(LC,g*sh*(.035f+.30f*wt)));if(dr>.02f){float g2=powf(cl(dt(n,h),0,1),160);v3 r=sb(d,mu(n,2*dt(d,n)));float e=powf(cl(r.z*.6f+.4f,0,1),6);c=ad(c,ad(mu(LC,g2*2.6f*mx(sh,1,.25f)),mu(V(.30f,.38f,.55f),e*.07f)));}}
 else if(id==2||id==4){al=V(.60f,.345f,.225f);al=mu(al,.94f+.12f*ns(mu(p,2.5f)));am=ml(am,V(1.35f,.95f,.72f));float w=.35f,df=cl((nl+w)/(1+w),0,1)*mx(sh,1,.05f)*(id==4?.30f:1);float tm=cl(1-fabsf(nl)*2.2f,0,1)*mx(.25f,1,sh);v3 k=ad(mu(LC,df),mu(am,A));k=ad(k,mu(V(.40f*tm,.07f*tm,.025f*tm),at));if(id==4&&p.x<0)k=ad(k,mu(V(1.9f,.36f,.10f),at*(.45f+.55f*cl(-n.y+.3f,0,1))));c=ml(al,k);c=ad(c,mu(LC,powf(1-nv,4)*sh*(id==4?.12f:.35f)));}
 else if(id==3){al=V(.022f,.014f,.011f);v3 q=headq(p);(void)q;v3 T=nm(ad(V(.15f*n.x,-.35f,-1),mu(n,0)));T=nm(sb(T,mu(nb,dt(T,nb))));v3 h=nm(sb(l,d));float th=dt(T,h);float s1=powf(sqrtf(fmaxf(1-th*th,0)),55),s2=powf(sqrtf(fmaxf(1-(th+.13f)*(th+.13f),0)),14);float w=.3f,df=cl((nl+w)/(1+w),0,1);float vs=cl(nl*1.5f+.55f,0,1)*mx(sh,1,.05f);c=ml(al,ad(mu(LC,df*sh),mu(am,A*1.4f)));c=ad(c,mu(LC,vs*(s1*.10f+s2*.035f)));float tr=powf(1-nv,2.6f)*cl(dt(l,d)*.6f+.45f,0,1)*(.25f+.75f*sh);c=ad(c,ml(V(.62f,.30f,.13f),mu(LC,tr*.42f)));}
 else if(id==5){float g=ns(V(p.x*.5f,p.y*2,p.z*.4f));al=mu(V(.075f,.040f,.022f),.7f+.6f*g);c=ml(al,ad(mu(LC,cl(nl,0,1)*sh),am));}
 else{al=V(.024f,.038f,.088f);c=ml(al,ad(mu(LC,cl((nl+.1f)/1.1f,0,1)*sh),mu(am,A*1.3f)));}
 return c;}
void render(const float*cm,int W,int H,int y0,int y1,int spp,float*out){v3 ro=V(cm[0],cm[1],cm[2]),f=nm(sb(V(cm[3],cm[4],cm[5]),ro)),x=nm(cr(f,V(0,0,1))),y=cr(x,f);float F=cm[6];
 for(int v=y0;v<y1;v++)for(int u=0;u<W;u++){sd=hu(u,v,9)|1;v3 S=V(0,0,0);float al=0;for(int s=0;s<spp;s++){float jx=spp==1?.5f:(s%2)*.5f+.25f,jy=spp==1?.5f:spp==2?(s?.75f:.25f):(s/2)*.5f+.25f;v3 d=nm(ad(ad(mu(x,(u+jx-W*.5f)/F),mu(y,-(v+jy-H*.5f)/F)),f));float t=ln(ro)-75;int id;for(int i=0;i<130;i++){v3 p=ad(ro,mu(d,t));if(p.y>62)break;float h=map(p,&id,0);if(h<.25f)h=map(p,&id,1);if(h<.03f){S=ad(S,shade(p,d,id));al+=1;break;}t+=h*.85f;}}
  float*o=out+(v*W+u)*4;o[0]=S.x/spp;o[1]=S.y/spp;o[2]=S.z/spp;o[3]=al/spp;}}
