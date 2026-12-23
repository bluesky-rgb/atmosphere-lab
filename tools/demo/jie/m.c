#include <math.h>
#include <stdlib.h>
typedef struct{float x,y,z;}v3;
#define V(a,b,c) ((v3){a,b,c})
static inline v3 ad(v3 a,v3 b){return V(a.x+b.x,a.y+b.y,a.z+b.z);} static inline v3 sb(v3 a,v3 b){return V(a.x-b.x,a.y-b.y,a.z-b.z);} static inline v3 mu(v3 a,float s){return V(a.x*s,a.y*s,a.z*s);} static inline float dt(v3 a,v3 b){return a.x*b.x+a.y*b.y+a.z*b.z;} static inline v3 cr(v3 a,v3 b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);} static inline v3 nm(v3 a){return mu(a,1/sqrtf(dt(a,a)+1e-12f));}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;} static inline float sm(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);} static inline float mx(float a,float b,float t){return a+(b-a)*t;}
static inline unsigned hu(int x,int y,int z){unsigned h=(unsigned)x*374761393u+(unsigned)y*668265263u+(unsigned)z*2147483647u;h=(h^(h>>13))*1274126177u;h^=h>>16;h*=2654435761u;return h^(h>>15);}
static inline float hf(int x,int y,int z){return (hu(x,y,z)&0xffffff)/16777215.f;}
static float ns(v3 p){int i=floorf(p.x),j=floorf(p.y),k=floorf(p.z);float a=p.x-i,b=p.y-j,c=p.z-k;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);
 float r=0;for(int q=0;q<8;q++)r+=hf(i+(q&1),j+((q>>1)&1),k+(q>>2))*((q&1)?a:1-a)*(((q>>1)&1)?b:1-b)*((q>>2)?c:1-c);return r;}
// 中心线距离场 0.5mm
#define GX 168
#define GZ 64
#define GS .5f
void grid(const float*P,int n,float*G){for(int z=0;z<GZ;z++)for(int y=0;y<GX;y++)for(int x=0;x<GX;x++){v3 p=V((x-GX*.5f+.5f)*GS,(y-GX*.5f+.5f)*GS,(z-GZ*.5f+.5f)*GS);float m=1e9;for(int i=0;i<n;i++){const float*a=P+i*3,*b=P+((i+1)%n)*3;float ax=p.x-a[0],ay=p.y-a[1],az=p.z-a[2],dx=b[0]-a[0],dy=b[1]-a[1],dz=b[2]-a[2];float t=cl((ax*dx+ay*dy+az*dz)/(dx*dx+dy*dy+dz*dz+1e-9f),0,1);ax-=t*dx;ay-=t*dy;az-=t*dz;float d=ax*ax+ay*ay+az*az;if(d<m)m=d;}G[(z*GX+y)*GX+x]=sqrtf(m);}}
static float sam(const float*G,v3 p){float a=cl(p.x/GS+GX*.5f-.5f,0,GX-1.01f),b=cl(p.y/GS+GX*.5f-.5f,0,GX-1.01f),c=cl(p.z/GS+GZ*.5f-.5f,0,GZ-1.01f);int i=a,j=b,k=c;a-=i;b-=j;c-=k;const float*g=G+(k*GX+j)*GX+i;
 float u=mx(mx(g[0],g[1],a),mx(g[GX],g[GX+1],a),b);g+=GX*GX;float v=mx(mx(g[0],g[1],a),mx(g[GX],g[GX+1],a),b);return mx(u,v,c);}
// 物体 O: 0 类型(0结 1盒) 1-3 位置 4 转角 5 半径 6 侵蚀 7-9 色 10 场编号 11-13 盒半尺寸 14 贴图列0 15 贴图列1 16 熔化噪声
#define ON 20
static const float*O_;static int no;static const float*G_;static const float*T_;static int tw,th;
static float rz_;
static v3 loc(const float*o,v3 p){float c=cosf(o[4]),s=sinf(o[4]);v3 q=V(p.x-o[1],p.y-o[2],p.z-o[3]);return V(q.x*c+q.y*s,-q.x*s+q.y*c,q.z);}
static float one(const float*o,v3 p,int fine){v3 q=loc(o,p);if(o[0]<.5f){float ux=fmaxf(fabsf(q.x)-41,0),uy=fmaxf(fabsf(q.y)-41,0),uz=fmaxf(fabsf(q.z)-15,0);float ou=sqrtf(ux*ux+uy*uy+uz*uz);if(ou>42)return ou;float d=sam(G_+(int)o[10]*GX*GX*GZ,q)-o[5]+o[6];if(ou>0)return sqrtf(ou*ou+d*d*(d>0));
   if(o[16]>0)d+=(ns(mu(q,.22f))-.5f)*o[16]*2.2f+(ns(mu(q,.6f))-.5f)*o[16];
   if(fine&&d<1.2f){d+=(ns(mu(q,1.9f))-.5f)*.26f+(ns(mu(q,4.3f))-.5f)*.17f;}return d;}
 float r=1.1f;v3 e=V(fabsf(q.x)-o[11]+r,fabsf(q.y)-o[12]+r,fabsf(q.z)-o[13]+r);float a=fmaxf(e.x,0),b=fmaxf(e.y,0),c=fmaxf(e.z,0);return sqrtf(a*a+b*b+c*c)+fminf(fmaxf(e.x,fmaxf(e.y,e.z)),0)-r;}
static float map(v3 p,int*id,int fine){float m=1e9;for(int i=0;i<no;i++){float d=one(O_+i*ON,p,fine);if(d<m){m=d;if(id)*id=i;}}return m;}
static float shadow(v3 p,v3 l,float k){float r=1,t=.9f;for(int i=0;i<44&&t<150;i++){float h=map(ad(p,mu(l,t)),0,0);r=fminf(r,k*h/t+.0f);if(r<.005f)return 0;t+=cl(h,.35f,9);if(p.z+l.z*t>70)break;}r=cl(r,0,1);return r*r*(3-2*r);}
// S: 0-2 主光方向 3-5 主光色 6-8 天光 9-11 地色 12 地面z 13 地面暗角半径 14 水模式 15 时间 16-18 补光色 19 盐闪
void render(const float*O,int n,const float*G,const float*T,int tw0,int th0,const float*cm,const float*S,int W,int H,int y0,int y1,float jx,float jy,float*out,float*zo){
 O_=O;no=n;G_=G;T_=T;tw=tw0;th=th0;v3 ro=V(cm[0],cm[1],cm[2]),f=nm(V(cm[3]-cm[0],cm[4]-cm[1],cm[5]-cm[2])),x=nm(cr(f,V(cm[7],cm[8],0))),y=cr(x,f);float F=cm[6];v3 l=nm(V(S[0],S[1],S[2])),fl=nm(V(-S[0],-S[1]*.6f,S[2]*.55f));
 for(int v=y0;v<y1;v++)for(int u=0;u<W;u++){v3 d=nm(ad(ad(mu(x,(u+.5f+jx-W*.5f)/F),mu(y,-(v+.5f+jy-H*.5f)/F)),f));
  float tg=d.z<-1e-4f?(S[12]-ro.z)/d.z:1e6f;if(S[14]>.5f&&tg<1e5f){v3 pf=ad(ro,mu(d,tg));int far=1;for(int i=0;i<n;i++){float ex=pf.x-O[i*ON+1],ey=pf.y-O[i*ON+2],rr=62+O[i*ON+3]*1.3f;if(ex*ex+ey*ey<rr*rr){far=0;break;}}if(far){float tx=.94f+.12f*ns(V(pf.x*.05f,pf.y*.05f,3));float*o=out+(v*W+u)*3;for(int k=0;k<3;k++)o[k]=S[9+k]*tx*(S[3+k]*l.z+S[6+k]);zo[v*W+u]=-tg;continue;}}
  float top=(S[12]+(S[15]>1?S[15]:48)-ro.z)/d.z;float t=fmaxf(top,0);int id=-1,hit=0;for(int i=0;i<130&&t<tg;i++){int k=0;float h=map(ad(ro,mu(d,t)),&k,0);if(h<.35f){float g=map(ad(ro,mu(d,t)),&k,1);if(g<.012f+t*2e-5f){hit=1;id=k;break;}h=g;}t+=h*.86f;}
  v3 c;if(hit){v3 p=ad(ro,mu(d,t));const float*o=O+id*ON;float e=o[0]<.5f?.10f:.05f;v3 N=nm(V(map(V(p.x+e,p.y,p.z),0,1)-map(V(p.x-e,p.y,p.z),0,1),map(V(p.x,p.y+e,p.z),0,1)-map(V(p.x,p.y-e,p.z),0,1),map(V(p.x,p.y,p.z+e),0,1)-map(V(p.x,p.y,p.z-e),0,1)));v3 q=loc(o,p);
    v3 al=V(o[7],o[8],o[9]);float ao=1;{float a=0,w=1;for(int i=1;i<=5;i++){float h=.9f*i*i*.55f;v3 pp=ad(p,mu(N,h));float m=fminf(map(pp,0,0),(pp.z-S[12]));a+=w*fmaxf(0,h-m)/h;w*=.72f;}ao=cl(1-a*.42f,0,1);}
    float sh=shadow(ad(p,mu(N,.35f)),l,9);v3 hh=nm(sb(l,d));float nh=cl(dt(N,hh),0,1),nl=dt(N,l);
    if(o[0]<.5f){ // 压制盐：颗粒深浅、细碎的闪、一点点透
      float g1=ns(mu(q,2.3f)),g2=ns(mu(q,5.1f));float v0=.88f+.20f*g1+.12f*g2;al=mu(al,v0);float cryst=sm(.80f,.92f,ns(mu(q,3.1f)));al=V(mx(al.x,1,cryst*.30f),mx(al.y,1,cryst*.30f),mx(al.z,1,cryst*.30f));
      float fk=sm(.86f,.90f,ns(ad(mu(q,1.15f),V(31,7,3))));al=V(mx(al.x,.74f,fk*.55f),mx(al.y,.40f,fk*.55f),mx(al.z,.18f,fk*.55f));
      float th1=cl(-map(sb(p,mu(ad(l,mu(N,.6f)),3.4f)),0,0)/4.2f,0,1);float df=cl((nl+.28f)/1.28f,0,1)*mx(sh,1,.06f);float tr=(1-th1)*.30f*(.35f+.65f*sh);
      v3 aoc=V(powf(ao,.85f),ao,powf(ao,1.1f));c=V(al.x*(S[3]*(df+tr)+S[6]*aoc.x*(.6f+.4f*N.z)),al.y*(S[4]*(df+tr*.85f)+S[7]*aoc.y*(.6f+.4f*N.z)),al.z*(S[5]*(df+tr*.7f)+S[8]*aoc.z*(.6f+.4f*N.z)));
      float ff=cl(dt(N,fl),0,1)*ao;c=ad(c,V(al.x*S[16]*ff,al.y*S[17]*ff,al.z*S[18]*ff));
      int a=floorf(q.x*1.7f),b=floorf(q.y*1.7f),k=floorf(q.z*1.7f);float r=hf(a,b,k);if(r>.80f){v3 rn=nm(V(hf(a+9,b,k)-.5f,hf(a,b+9,k)-.5f,hf(a,b,k+9)-.2f));v3 sn=nm(ad(N,mu(rn,1.1f)));float s=powf(cl(dt(sn,hh),0,1),160)*S[19]*sh;c=ad(c,V(S[3]*s,S[4]*s,S[5]*s));}
      float s=powf(nh,14)*.05f*sh;c=ad(c,V(S[3]*s,S[4]*s,S[5]*s));
    }else{ if(q.z>o[13]-.25f){float uu=mx(o[14],o[15],cl((q.x+o[11])/(2*o[11]),0,1))*(tw-1),vv=cl((o[12]-q.y)/(2*o[12]),0,1)*(th-1);int a=cl(uu,0,tw-2),b=cl(vv,0,th-2);float fu=uu-a,fv=vv-b;const float*t0=T+(b*tw+a)*3;float cc[3];for(int k=0;k<3;k++)cc[k]=mx(mx(t0[k],t0[k+3],fu),mx(t0[k+tw*3],t0[k+tw*3+3],fu),fv);al=V(cc[0],cc[1],cc[2]);}
      else if(o[17]>.5f){int wh=fabsf(q.x)>o[11]-.3f;if(wh)al=V(.80f,.77f,.73f);}
      float fb=.965f+.07f*ns(V(q.x*3,q.y*.7f,q.z*3));al=mu(al,fb);float df=cl(nl,0,1)*sh;c=V(al.x*(S[3]*df+S[6]*ao*(.55f+.45f*N.z)),al.y*(S[4]*df+S[7]*ao*(.55f+.45f*N.z)),al.z*(S[5]*df+S[8]*ao*(.55f+.45f*N.z)));float ff=cl(dt(N,fl),0,1)*ao;c=ad(c,V(al.x*S[16]*ff,al.y*S[17]*ff,al.z*S[18]*ff));float s=powf(nh,22)*.06f*sh;c=ad(c,V(S[3]*s,S[4]*s,S[5]*s));}
  }else{t=tg;v3 p=ad(ro,mu(d,t));float sh=shadow(ad(p,V(0,0,.05f)),l,7);float ao=0,w=1;for(int i=1;i<=5;i++){float h=1.3f*i*i*.5f;ao+=w*fmaxf(0,h-map(V(p.x,p.y,p.z+h),0,0))/h;w*=.72f;}ao=cl(1-ao*.36f,0,1);v3 al=V(S[9],S[10],S[11]);float tx=.985f+.03f*ns(V(p.x*1.6f,p.y*1.6f,0));if(S[14]>.5f)tx=.94f+.12f*ns(V(p.x*.05f,p.y*.05f,3));al=mu(al,tx);float df=l.z*sh;float bn=1;c=V(al.x*(S[3]*df+S[6]*ao),al.y*(S[4]*df+S[7]*ao),al.z*(S[5]*df+S[8]*ao));(void)bn;}
  float*o=out+(v*W+u)*3;o[0]=c.x;o[1]=c.y;o[2]=c.z;zo[v*W+u]=hit?t:-t;}}
