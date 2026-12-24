#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct{float x,y,z;}v3;
#define V(a,b,c) ((v3){a,b,c})
#define SI static inline
SI v3 ad(v3 a,v3 b){return V(a.x+b.x,a.y+b.y,a.z+b.z);} SI v3 sb(v3 a,v3 b){return V(a.x-b.x,a.y-b.y,a.z-b.z);} SI v3 mu(v3 a,float s){return V(a.x*s,a.y*s,a.z*s);} SI v3 ml(v3 a,v3 b){return V(a.x*b.x,a.y*b.y,a.z*b.z);} SI float dt(v3 a,v3 b){return a.x*b.x+a.y*b.y+a.z*b.z;} SI v3 cr(v3 a,v3 b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);} SI v3 nm(v3 a){return mu(a,1/sqrtf(dt(a,a)+1e-12f));}
SI float cl(float x,float a,float b){return x<a?a:x>b?b:x;} SI float mx(float a,float b,float t){return a+(b-a)*t;} SI float sm(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);} 
SI unsigned hu(int x,int y,int z){unsigned h=(unsigned)x*374761393u+(unsigned)y*668265263u+(unsigned)z*2147483647u;h=(h^(h>>13))*1274126177u;h^=h>>16;h*=2654435761u;return h^(h>>15);} SI float hf(int x,int y,int z){return (hu(x,y,z)&0xffffff)/16777215.f;}
static float ns(v3 p){int i=floorf(p.x),j=floorf(p.y),k=floorf(p.z);float a=p.x-i,b=p.y-j,c=p.z-k;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);float r=0;for(int q=0;q<8;q++)r+=hf(i+(q&1),j+((q>>1)&1),k+(q>>2))*((q&1)?a:1-a)*(((q>>1)&1)?b:1-b)*((q>>2)?c:1-c);return r;}
SI float bx(v3 q,float a,float b,float c,float r){v3 e=V(fabsf(q.x)-a+r,fabsf(q.y)-b+r,fabsf(q.z)-c+r);float x=fmaxf(e.x,0),y=fmaxf(e.y,0),z=fmaxf(e.z,0);return sqrtf(x*x+y*y+z*z)+fminf(fmaxf(e.x,fmaxf(e.y,e.z)),0)-r;}
// 盐船：x 从后跟(-1)到鞋尖(1)，底在 z=0，长60 宽27 高20
float boat(v3 p,int fine){float ex=bx(sb(p,V(0,0,10)),31,14,11,0);if(ex>6)return ex;float u=cl(p.x/30,-1,1);float w=13.3f*powf(fmaxf(1-powf(fabsf(u+.02f),2.6f),0),.55f)*(.90f+.10f*sinf(u*2.2f+.5f));float zb=u>.2f?7.5f*powf((u-.2f)/.8f,2.0f):u<-.5f?3.f*powf((-u-.5f)/.5f,2):0;float zt=u<0?mx(15.5f,17.5f,sm(-.2f,-1,u)):mx(15.5f,13.5f,u);zt+=3.2f*expf(-powf((u-.06f)/.22f,2));
 float yy=p.y/(w+.01f),zc=(zb+zt)*.5f,hz=(zt-zb)*.5f,zz=(p.z-zc)/hz;float g=powf(powf(fabsf(yy),2.6f)+powf(fabsf(zz),2.6f),1/2.6f);float d=(g-1)*fminf(w+.5f,hz)*.8f;float ox=fabsf(p.x)-30;if(ox>0)d=fmaxf(d,ox);
 v3 h=V((p.x+11)/14.8f,p.y/9.2f,(p.z-17.5f)/12.8f);float c=(sqrtf(dt(h,h))-1)*8.5f;float k=1.6f,t=fmaxf(k-fabsf(d+c),0)/k;d=fmaxf(d,-c)+t*t*k*.25f;if(fine&&d<1)d+=(ns(mu(p,1.5f))-.5f)*.32f+(ns(mu(p,3.6f))-.5f)*.2f;return d;}
float boatvol(float zmax,int hull){double v=0;for(float x=-31;x<31;x+=.4f)for(float y=-15;y<15;y+=.4f){int in=0;for(float z=zmax;z>-.5f;z-=.4f){int s=boat(V(x,y,z),0)<0;if(hull){}if(s)in=1;if(hull?in:s)v+=.064;}}return v/1000;}
typedef struct{const float*t;int w,h;}Tx;static Tx TX[5];
void settex(int i,const float*t,int w,int h){TX[i].t=t;TX[i].w=w;TX[i].h=h;}
static v3 tex(int i,float u,float v){Tx*q=TX+i;float a=cl(u,0,1)*(q->w-1.01f),b=cl(v,0,1)*(q->h-1.01f);int x=a,y=b;a-=x;b-=y;const float*p=q->t+(y*q->w+x)*3;float o[3];for(int k=0;k<3;k++)o[k]=mx(mx(p[k],p[k+3],a),mx(p[k+q->w*3],p[k+q->w*3+3],a),b);return V(o[0],o[1],o[2]);}
// 场景
static float BP[4],LP[7];static int hasbase,paper;static float bo[40][4];static int nb;static float cp[1200][7];static int nc;static float cbb[64][4];
void scene(const float*B,const float*L,int pap,const float*b,int n,const float*c,int m){memcpy(BP,B,16);memcpy(LP,L,28);paper=pap;memcpy(bo,b,n*16);nb=n;memcpy(cp,c,m*28);nc=m;for(int g=0;g*20<m;g++){v3 s=V(0,0,0);int e=m<g*20+20?m:g*20+20,k=e-g*20;for(int i=g*20;i<e;i++)s=ad(s,V(c[i*7],c[i*7+1],c[i*7+2]));s=mu(s,1.f/k);float R=0;for(int i=g*20;i<e;i++)for(int j=0;j<2;j++){v3 d=sb(V(c[i*7+j*3],c[i*7+j*3+1],c[i*7+j*3+2]),s);R=fmaxf(R,sqrtf(dt(d,d))+c[i*7+6]);}cbb[g][0]=s.x;cbb[g][1]=s.y;cbb[g][2]=s.z;cbb[g][3]=R;}}
SI v3 rot(v3 p,float a){float c=cosf(a),s=sinf(a);return V(p.x*c+p.y*s,-p.x*s+p.y*c,p.z);}
SI v3 lb(v3 p){return rot(sb(p,V(BP[0],BP[1],0)),BP[2]);}
// 盖：位置 x y z(盖底), 转角, 俯仰
SI v3 ll(v3 p){v3 q=rot(sb(p,V(LP[0],LP[1],LP[2])),LP[3]);float c=cosf(LP[4]),s=sinf(LP[4]);return V(q.x*c+q.z*s,q.y,-q.x*s+q.z*c);}
static float map(v3 p,int*id,int fine){float m=p.z;int k=0;float d;
#define U(D,I) {d=D;if(d<m){m=d;k=I;}}
 if(BP[3]>0){v3 q=lb(p);float o=bx(sb(q,V(0,0,33)),111,65,33,.5f);if(o>4||!paper){U(o,1)}else{float in=bx(sb(q,V(0,0,36)),109.3f,63.3f,34.5f,.3f);d=fmaxf(o,-in);U(d,1)
   float cz=33+3.2f*(fabsf(2*ns(V(q.x*.045f,q.y*.06f,1))-1)+.6f*fabsf(2*ns(V(q.x*.11f+q.y*.05f,q.y*.12f,4))-1))+.9f*fabsf(2*ns(V(q.x*.3f,q.y*.34f,9))-1);d=fmaxf((q.z-cz)*.55f,bx(sb(q,V(0,0,36)),109,63,30,.2f));U(d,2)}}
 if(LP[5]>0){v3 q=ll(p);float o=bx(sb(q,V(0,0,11)),114,68,11,.6f);if(o>4){U(o,3)}else{d=fmaxf(o,-bx(sb(q,V(0,0,8.8f)),112.2f,66.2f,11,.3f));U(d,3)}}
 for(int i=0;i<nb;i++){v3 q=sb(p,V(bo[i][0],bo[i][1],bo[i][2]));float R=sqrtf(q.x*q.x+q.y*q.y+(q.z-9)*(q.z-9))-34;if(R>m)continue;if(R>5){U(R,10+i)}else{q=rot(q,bo[i][3]);U(boat(q,fine)*.72f,10+i)}}
 for(int g=0;g*20<nc;g++){v3 q=sb(p,V(cbb[g][0],cbb[g][1],cbb[g][2]));float R=sqrtf(dt(q,q))-cbb[g][3];if(R>m)continue;if(R>6){U(R,4)}else{int e=nc<g*20+20?nc:g*20+20;for(int i=g*20;i<e;i++){v3 a=V(cp[i][0],cp[i][1],cp[i][2]),b=V(cp[i][3],cp[i][4],cp[i][5]),pa=sb(p,a),ba=sb(b,a);float h=cl(dt(pa,ba)/(dt(ba,ba)+1e-9f),0,1);v3 w=sb(pa,mu(ba,h));float l=sqrtf(dt(w,w)),r=cp[i][6];if(fine&&l<r+1)l+=.16f*sinf((h+i)*sqrtf(dt(ba,ba))*2.4f+atan2f(w.z,w.x*.7f+w.y*.7f)*2);U(l-r,4)}}}
 if(id)*id=k;return m;}
static float SK[24];
void light(const float*s){memcpy(SK,s,sizeof SK);}
static v3 alb(v3 p,v3 N,int id){if(id==0){float t=.985f+.03f*ns(V(p.x*.9f,p.y*.9f,0));return mu(V(SK[9],SK[10],SK[11]),t);}
 if(id==1){v3 q=lb(p),n=rot(N,BP[2]);int out=fabsf(q.x)>110.4f||fabsf(q.y)>64.4f;if(!out||q.z>65.3f)return q.z>65.3f&&!0?V(.80f,.74f,.62f):V(SK[12],SK[13],SK[14]);if(fabsf(n.y)>fabsf(n.x))return tex(1,n.y<0?q.x/222+.5f:.5f-q.x/222,1-q.z/66);return tex(2,n.x>0?q.y/130+.5f:.5f-q.y/130,1-q.z/66);}
 if(id==2)return V(.90f,.85f,.76f);
 if(id==3){v3 q=ll(p);if(q.z>21.3f)return tex(0,q.x/228+.5f,.5f-q.y/136);if(fabsf(q.y)>67.3f)return tex(3,q.y<0?q.x/228+.5f:.5f-q.x/228,1-q.z/22);if(fabsf(q.x)>113.3f)return tex(4,q.x>0?q.y/136+.5f:.5f-q.y/136,1-q.z/22);return V(SK[12],SK[13],SK[14]);}
 if(id==4)return V(.90f,.84f,.73f);
 float g=ns(mu(p,2.3f));v3 a=V(.90f,.89f,.86f);a=mu(a,.90f+.12f*g);float f=sm(.80f,.85f,ns(ad(mu(p,.75f),V(31,7,3))));return V(mx(a.x,.86f,f*.6f),mx(a.y,.50f,f*.6f),mx(a.z,.24f,f*.6f));}
static int hit(v3 ro,v3 d,float tm,float*T,int*id){float t=0;for(int i=0;i<170&&t<tm;i++){v3 p=ad(ro,mu(d,t));if(p.z>130&&d.z>=0)return 0;float h=map(p,id,0);if(h<.4f){h=map(p,id,1);if(h<.02f+t*2e-5f){*T=t;return 1;}}t+=h*.85f;}return 0;}
static v3 nor(v3 p,int id){float e=id>=10?.12f:.08f;return nm(V(map(V(p.x+e,p.y,p.z),0,1)-map(V(p.x-e,p.y,p.z),0,1),map(V(p.x,p.y+e,p.z),0,1)-map(V(p.x,p.y-e,p.z),0,1),map(V(p.x,p.y,p.z+e),0,1)-map(V(p.x,p.y,p.z-e),0,1)));}
SI v3 sky(v3 d){float k=.55f+.45f*d.z;return V(SK[6]*k,SK[7]*k,SK[8]*k);}
static const unsigned char*MK;void setmask(const unsigned char*m){MK=m;}
static __thread unsigned sd;SI float rn(){sd^=sd<<13;sd^=sd>>17;sd^=sd<<5;return (sd&0xffffff)/16777216.f;}
static v3 sun(v3 p,v3 N,float rad){v3 l=nm(ad(V(SK[0],SK[1],SK[2]),mu(V(rn()-.5f,rn()-.5f,rn()-.5f),rad)));float nl=dt(N,l);if(nl<=0)return V(0,0,0);float t;int i;if(hit(ad(p,mu(N,.25f)),l,500,&t,&i))return V(0,0,0);return mu(V(SK[3],SK[4],SK[5]),nl);}
static v3 cosd(v3 N){float a=rn()*6.2831853f,z=2*rn()-1,r=sqrtf(1-z*z);return nm(ad(N,V(r*cosf(a)*.999f,r*sinf(a)*.999f,z*.999f)));}
void render(const float*cm,int W,int H,int y0,int y1,int spp,float*out,float*gb){v3 ro=V(cm[0],cm[1],cm[2]),f=nm(sb(V(cm[3],cm[4],cm[5]),ro)),x=nm(cr(f,V(0,0,1))),y=cr(x,f);float F=cm[6];
 for(int v=y0;v<y1;v++)for(int u=0;u<W;u++){if(MK&&!MK[v*W+u])continue;v3 S=V(0,0,0),A=V(0,0,0),M=V(0,0,0);sd=hu(u,v,7)|1;for(int s=0;s<spp;s++){float jx=(s%4+rn())/4,jy=((s/4)%4+rn())/4;v3 d=nm(ad(ad(mu(x,(u+jx-W*.5f)/F),mu(y,-(v+jy-H*.5f)/F)),f));float t;int id;if(!hit(ro,d,2500,&t,&id)){S=ad(S,V(SK[9],SK[10],SK[11]));A=ad(A,V(1,1,1));continue;}
   v3 p=ad(ro,mu(d,t)),N=nor(p,id),a=alb(p,N,id);v3 L=sun(p,N,.16f);v3 g=cosd(N);float t2;int i2;v3 q0=ad(p,mu(N,.25f));if(!hit(q0,g,400,&t2,&i2))L=ad(L,sky(g));else{v3 q=ad(q0,mu(g,t2)),n2=nor(q,i2),a2=alb(q,n2,i2);v3 l2=ad(sun(q,n2,.1f),mu(sky(n2),.45f));L=ad(L,ml(a2,l2));}
   if(id>=10){L=ad(L,V(.07f,.065f,.055f));v3 hh=nm(sb(V(SK[0],SK[1],SK[2]),d));int a1=floorf(p.x*1.5f),b1=floorf(p.y*1.5f),c1=floorf(p.z*1.5f);if(hf(a1,b1,c1)>.86f){v3 r=nm(ad(N,mu(V(hf(a1+9,b1,c1)-.5f,hf(a1,b1+9,c1)-.5f,hf(a1,b1,c1+9)-.2f),1.f)));float k=powf(cl(dt(r,hh),0,1),120)*.7f;L=ad(L,V(k,k,k));}}
   S=ad(S,ml(L,a));A=ad(A,a);M=ad(M,N);}
  float*o=out+(v*W+u)*3,*b=gb+(v*W+u)*6;float k=1.f/spp;o[0]=S.x*k;o[1]=S.y*k;o[2]=S.z*k;b[0]=A.x*k;b[1]=A.y*k;b[2]=A.z*k;b[3]=M.x*k;b[4]=M.y*k;b[5]=M.z*k;}}
