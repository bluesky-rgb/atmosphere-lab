#include <math.h>
#include <string.h>
typedef struct{float x,y,z;}v3;
#define V(a,b,c) ((v3){a,b,c})
#define SI static inline
SI v3 ad(v3 a,v3 b){return V(a.x+b.x,a.y+b.y,a.z+b.z);} SI v3 sb(v3 a,v3 b){return V(a.x-b.x,a.y-b.y,a.z-b.z);} SI v3 mu(v3 a,float s){return V(a.x*s,a.y*s,a.z*s);} SI v3 ml(v3 a,v3 b){return V(a.x*b.x,a.y*b.y,a.z*b.z);} SI float dt(v3 a,v3 b){return a.x*b.x+a.y*b.y+a.z*b.z;} SI float ln(v3 a){return sqrtf(dt(a,a));} SI v3 nm(v3 a){return mu(a,1/sqrtf(dt(a,a)+1e-12f));} SI v3 cr(v3 a,v3 b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
SI float cl(float x,float a,float b){return x<a?a:x>b?b:x;} SI float mx(float a,float b,float t){return a+(b-a)*t;} SI float sm(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);} SI float smin(float a,float b,float k){float h=fmaxf(k-fabsf(a-b),0)/k;return fminf(a,b)-h*h*k*.25f;}
SI unsigned hu(int x,int y,int z){unsigned h=(unsigned)x*374761393u+(unsigned)y*668265263u+(unsigned)z*2147483647u;h=(h^(h>>13))*1274126177u;h^=h>>16;h*=2654435761u;return h^(h>>15);} SI float hf(int x,int y,int z){return (hu(x,y,z)&0xffffff)/16777215.f;}
static float n2(float x,float y,int s){int i=floorf(x),j=floorf(y);float a=x-i,b=y-j;a=a*a*(3-2*a);b=b*b*(3-2*b);return mx(mx(hf(i,j,s),hf(i+1,j,s),a),mx(hf(i,j+1,s),hf(i+1,j+1,s),a),b);}
SI float bx(v3 q,v3 h,float r){v3 e=V(fabsf(q.x)-h.x+r,fabsf(q.y)-h.y+r,fabsf(q.z)-h.z+r);float x=fmaxf(e.x,0),y=fmaxf(e.y,0),z=fmaxf(e.z,0);return sqrtf(x*x+y*y+z*z)+fminf(fmaxf(e.x,fmaxf(e.y,e.z)),0)-r;}
SI float cap(v3 p,v3 a,v3 b,float r0,float r1){v3 pa=sb(p,a),ba=sb(b,a);float h=cl(dt(pa,ba)/dt(ba,ba),0,1);return ln(sb(pa,mu(ba,h)))-mx(r0,r1,h);}
SI float cyl(v3 q,float r,float h,float e){float d=sqrtf(q.x*q.x+q.y*q.y)-r+e,z=fabsf(q.z)-h+e;float a=fmaxf(d,0),b=fmaxf(z,0);return sqrtf(a*a+b*b)+fminf(fmaxf(d,z),0)-e;}
// S: 0场景(0雪 1厨房) 1门角 2人x 3人y 4人大小 5步相 6脚印走到的y 7人朝向微转 8 起点y 9 暖光强度
static float S[16],GZ;static float snowh(float,float);void sets(const float*s){memcpy(S,s,sizeof S);GZ=0;if(s[0]<.5f){float k=S[6];S[6]=-1e5f;GZ=snowh(S[2],S[3])-2.2f*S[4]/.26f*.45f;S[6]=k;}}
#define KIT (S[0]>.5f)
static const float DW=27,Z0=62,Z1=171;
SI float pathx(float y){return -34*sm(-120,-460,y)+7*sinf(y*.013f);}
static float snowh(float x,float y){float h=9*(n2(x/120+3,y/120,1)-.5f)+3.2f*(n2(x/42,y/42,2)-.5f);float d=fmaxf(fabsf(x)-34,fmaxf(-y-3,y-64));h=mx(h*.25f+2.2f*expf(-fmaxf(d,0)/9),h,sm(0,70,d));if(y>S[6]-6&&y<S[8]+12&&0){}
 if(!KIT&&y<-60){float st=12.5f;int i0=floorf((y-S[8])/st);for(int i=i0;i<=i0+1;i++){float fy=S[8]+i*st;if(i<0||fy>S[6])continue;float sd=(i&1)?1:-1;float fx=pathx(fy)+sd*2.7f+1.0f*(hf(i,1,3)-.5f);float ox=(x-fx),oy=(y-fy-1.f*(hf(i,2,3)-.5f));float r=sqrtf(ox*ox/(1.75f*1.75f)+oy*oy/(3.9f*3.9f));h-=2.7f*(1-sm(.62f,1.05f,r))-.55f*expf(-(r-1.35f)*(r-1.35f)*11);}}
 return h;}
static float snowf(float x,float y){return snowh(x,y)+.55f*(n2(x/6,y/6,4)-.5f)+.20f*(n2(x/1.9f,y/1.9f,5)-.5f);}
// 人：身高 168，朝 +y
static float man(v3 p,int*id){float s=S[4];p=V((p.x-S[2])/s,(p.y-S[3])/s,(p.z-GZ)/s);{float q=sqrtf(p.x*p.x+p.y*p.y);if(q>58||p.z>190)return fmaxf(q-46,p.z-182)*s*.95f;}float w=S[5],ph=S[10]*3.14159f;float c=cosf(S[7]),sn=sinf(S[7]);p=V(p.x*c+p.y*sn,-p.x*sn+p.y*c,p.z);p.z-=1.6f*w*fabsf(sinf(ph));p.x-=1.5f*w*cosf(ph);
 float d=1e9;int k=20;for(int i=0;i<2;i++){float sd=i?1:-1,a=sinf(ph+(i?0:3.14159f)),l=fmaxf(0,cosf(ph+(i?0:3.14159f)));v3 hip=V(sd*7.5f,0,86),ft=V(sd*8.f,w*a*24,9+w*l*9),kn=V(sd*8,(ft.y)*.5f+w*(4+l*7),47+w*l*4);float t=smin(cap(p,hip,kn,9,6.8f),cap(p,kn,ft,6.8f,5.6f),2);float b=smin(cap(p,V(ft.x,ft.y-3,5+w*l*9),V(ft.x+sd*1.2f,ft.y+13,4+w*l*8),5,4.2f),cap(p,ft,V(ft.x,ft.y,22+w*l*9),5.8f,6.9f),2.5f);if(b<d){d=b;k=22;}if(t<d){d=t;k=21;}}
 // 大衣
 {float z=p.z;float u=cl((z-52)/92,0,1);float rx=mx(23.5f,19.5f,sm(0,.55f,u))+3.2f*sm(.5f,.88f,u);float ry=mx(16.5f,11.8f,sm(0,.6f,u));float sway=w*3*sinf(ph)*(1-u);float ox=p.x,oy=p.y-sway-1.5f*u*u;float fo=1+.035f*sinf(atan2f(oy,ox)*7+z*.03f)*(1-u);float r=sqrtf(ox*ox/(rx*rx)+oy*oy/(ry*ry))/fo;float c0=(r-1)*ry*.80f;float top=z-(144-.0135f*ox*ox-.02f*oy*oy);float co=fmaxf(smin(-smin(-c0,-top,9),1e3f,1),51-z);co=fmaxf(co,-(fmaxf(fabsf(ox)-(.5f+.05f*(80-z)),fmaxf(oy+2,z-80)))*.7f);co+=.7f*(n2(ox*.13f+z*.05f,z*.07f,8)-.5f)*2;co*=.8f;if(co<d){d=co;k=20;}}
 for(int i=0;i<2;i++){float sd=i?1:-1,a=sinf(ph+(i?3.14159f:0))*w;v3 sh=V(sd*20,1.5f,136),el=V(sd*25.5f,-3+a*11,108),ha=V(sd*24.5f,5+a*22,84);float t=smin(cap(p,sh,el,7.6f,6.6f),cap(p,el,ha,6.6f,5.6f),2);t*=.9f;if(t<d+.0f){d=smin(d,t,2);k=20;}else d=smin(d,t,2);float g=cap(p,ha,V(ha.x,ha.y+1,ha.z-8),4.2f,3.6f);if(g<d){d=g;k=22;}}
 // 围巾、头、毛线帽
 {float q=sqrtf(p.x*p.x*.75f+(p.y-2)*(p.y-2))-7.6f,zz=p.z-146.5f+p.y*.12f;float t=sqrtf(q*q+zz*zz*.42f)-4.3f;t+=.5f*sinf(atan2f(p.x,p.y-2)*5+p.z*.6f);t*=.7f;float tl=bx(sb(p,V(-6.5f+w*1.5f*sinf(ph),-13.2f-1.5f*w,131)),V(4.4f,1.5f,16),1.2f)*.85f;t=fminf(t,tl);if(t<d){d=t;k=23;}v3 h=sb(p,V(0,3,160));float hd=ln(V(h.x/7.6f,h.y/9.2f,h.z/11))-1;hd*=7.2f;if(hd<d){d=hd;k=24;}float ht=ln(V(h.x/8.9f,h.y/10.4f,(h.z-3)/11.6f))-1;ht=fmaxf(ht*8.2f,155.5f-p.z+(p.y-3)*.18f);float rb=fabsf(p.z-158.5f+(p.y-3)*-.18f)-2.4f;ht=fminf(ht,fmaxf((ln(V(h.x/9.7f,h.y/11.2f,(h.z-3)/14.f))-1)*9,rb));ht=fminf(ht,ln(sb(p,V(0,1.5f,176)))-3.4f);if(ht<d){d=ht;k=25;}}
 // 斜挎包
 {float b=bx(sb(p,V(25.5f,-4,84)),V(5,13,11),3);if(b<d){d=b;k=26;}}
 if(id)*id=k;return d*s*.82f;}
SI v3 dl(v3 p){float c=cosf(S[1]),s=sinf(S[1]);float x=p.x+32,y=p.y;return V(x*c-y*s,x*s+y*c,p.z);} // 门的局部坐标：x 沿门宽，y 厚度(-6..0)
static const float*NT;static int NW,NH;void setnote(const float*t,int w,int h){NT=t;NW=w;NH=h;}
static float item(v3 p,int*id){ // 冷藏室里的东西
 float d=1e9,t;int k=0;
#define U(T,K) {t=T;if(t<d){d=t;k=K;}}
 float sh=1e9;for(int i=0;i<3;i++){static const float z[3]={91,121.5f,149};sh=fminf(sh,bx(sb(p,V(0,25,z[i])),V(26.6f,21.5f,.45f),.2f));}U(sh,40)
 {v3 q=sb(p,V(-2.6f,2.95f,115.6f));q.y+=.0032f*(5.8f-q.z)*(5.8f-q.z)*.5f;U(bx(q,V(5.9f,.10f,5.8f),.05f)*.8f,52)}
 if(p.z>120){ if(p.z<150){ // 留饭的那一格：扣着盘子的碗
   v3 q=sb(p,V(-3,17,122));float r=sqrtf(q.x*q.x+q.y*q.y);float bo=ln(V(q.x,q.y,(q.z-12.2f)*.98f))-12.4f;bo=fmaxf(fabsf(bo)-.35f,q.z-9.6f);bo=fmaxf(bo,.4f-q.z);U(bo*.9f,41)U(cyl(sb(q,V(0,0,.9f)),4.6f,.9f,.25f),41)float pl=fabsf(q.z-(10.3f+.012f*(144-fminf(r*r,170))+0*r))-.28f;pl=fmaxf(pl*.9f,r-13.2f);U(pl,42)U(fabsf(ln(V(r-3.2f,0,q.z-12.4f)))-.42f,42)
   U(cyl(sb(p,V(17,24,129)),5.2f,7.2f,.8f),43)U(cyl(sb(p,V(17,24,137.2f)),5.4f,1.1f,.4f),44) }
  else{U(bx(sb(p,V(-14,26,153.4f)),V(10,14,3.9f),1),45)U(cyl(sb(p,V(8,20,154.6f)),4.6f,5.1f,.8f),46)U(cyl(sb(p,V(19,26,155.5f)),4.4f,6,.8f),43)} }
 else if(p.z>90){U(bx(sb(p,V(-18,24,100.5f)),V(5,5,9.2f),.5f),47)U(cyl(sb(p,V(-6,27,100)),4.2f,8.6f,1.2f),48)U(cyl(sb(p,V(-6,27,110.5f)),1.7f,3,.4f),48)for(int i=0;i<3;i++)for(int j=0;j<2;j++)U(ln(V(p.x-(7+i*7.1f),p.y-(14+j*7.2f),(p.z-94.9f)*1.08f))-3.5f,49)}
 else{U(bx(sb(p,V(0,24,73.5f)),V(26,21,9.6f),1.5f),50)}
 if(id)*id=k;return d;}
static float fridge(v3 p,int*id){float d,t;int k=30;v3 c=V(0,31,90);t=bx(sb(p,c),V(32,31,88),3);if(t>9&&p.y>-1){d=t;if(id)*id=30;}
 else{float body=bx(sb(p,c),V(32,31,88),2.6f);float cav=bx(sb(p,V(0,22,(Z0+Z1)*.5f)),V(DW,24.5f,(Z1-Z0)*.5f),2.2f);d=fmaxf(body,-cav);if(cav<.6f)k=31;
  t=bx(sb(p,V(0,-3.1f,31)),V(32,2.9f,27.5f),1.8f);if(t<d){d=t;k=30;}t=bx(sb(p,V(26.8f,-7.4f,48)),V(1.f,1.f,7),.9f);if(t<d){d=t;k=33;}
  if(cav<1.5f){int j;t=item(p,&j);if(t<d){d=t;k=j;}}}
 {v3 q=dl(p);t=bx(sb(q,V(32,-3.1f,118.6f)),V(32,2.9f,57.8f),1.8f);if(t<12){if(t<d){d=t;k=(q.y>-.5f)?32:30;}float r=bx(sb(q,V(32,3.2f,118)),V(25,3.4f,48),1);if(r<d){float in=bx(sb(q,V(32,4.4f,118)),V(23.6f,3.6f,46.6f),.5f);float bins=fmaxf(r,-in);float zz=fabsf(q.z-118)-23;float bar=bx(sb(q,V(32,4.6f,fabsf(q.z-107)>14?(q.z>107?140.f:76.f):107)),V(24.5f,2.4f,3),.4f);(void)zz;bins=fminf(bins,bar);if(bins<d){d=bins;k=32;}for(int i=0;i<4;i++){float b=cyl(sb(q,V(14+i*11.5f,4.2f,(i&1?87.f:85.f))),i&1?3.1f:3.6f,i&1?12.f:9.5f,1);if(b<d){d=b;k=60+i;}b=cyl(sb(q,V(15+i*10.5f,4.2f,117.5f)),3.0f,i==2?9.5f:7.f,1);if(b<d){d=b;k=62+(i&1);}}}
   t=bx(sb(q,V(58.8f,-7.4f,96)),V(1.f,1.f,17),.9f);if(t<d){d=t;k=33;}}else if(t<d){d=t;k=30;}}
 if(!KIT){float lx=p.x,ly=p.y-31.5f;float q=(n2(p.x/13+2,p.y/13,9)-.5f);float r4=powf(powf(fabsf(lx)/34.6f,4)+powf(fabsf(ly)/34.2f,4),.25f)+q*.035f;float tp=177.6f+16.5f*sqrtf(fmaxf(0,1-powf(r4,3.2f)))+2.2f*(n2(p.x/19,p.y/19,9)-.5f)*(1-cl(r4,0,1)*.7f);float cp=fmaxf(fmaxf((p.z-tp)*.42f,(177.f-p.z)*.8f),(r4-1)*24);if(cp<d){d=cp;k=2;}}
 if(id)*id=k;return d*.9f;}
static float kit(v3 p,int*id){float d=p.z,t;int k=3;U(66-p.y,4)
 U(bx(sb(p,V(-97,38,43)),V(62,29,43),1),5)U(bx(sb(p,V(-97,36,88.2f)),V(63,31.5f,2),.6f),6)U(bx(sb(p,V(97,38,43)),V(62,29,43),1),5)U(bx(sb(p,V(97,36,88.2f)),V(63,31.5f,2),.6f),6)U(bx(sb(p,V(-97,49,190)),V(62,18,34),1),5)
 {float w=bx(sb(p,V(84,65.5f,146)),V(38,3,38),.5f),h=fmaxf(fabsf(p.x-84)-34.5f,fabsf(p.z-146)-34.5f);float f=fmaxf(w,-h);f=fminf(f,bx(sb(p,V(84,65,146)),V(1.2f,1.6f,36),.4f));U(f,7)if(h<0&&fabsf(p.y-66)<1.2f)k=k==4?8:k;}
 U(cyl(sb(p,V(62,34,97)),7.5f,7,1.5f),9)U(cap(p,V(69.5f,34,99),V(75,34,103),1.4f,1.1f),9)U(cyl(sb(p,V(-52,40,101)),3.4f,11,1),10)U(cyl(sb(p,V(-62,44,98)),4.6f,8,1),11)U(bx(sb(p,V(-88,52,104)),V(12,1.4f,14),1),12)
 if(id)*id=k;return d*.95f;}
static float map(v3 p,int*id){int a,b=0;float d=fridge(p,&a);if(KIT){float t=kit(p,&b);if(t<d){d=t;a=b;}}if(S[4]>0){float t=man(p,&b);if(t<d){d=t;a=b;}}if(id)*id=a;return d;}
static __thread unsigned sd;SI float rn(){sd^=sd<<13;sd^=sd>>17;sd^=sd<<5;return (sd&0xffffff)/16777216.f;}
// 冰箱里那盏灯照出来：开口当面光源；挡光的只有门和人
SI int hitbox(v3 o,v3 d,v3 lo,v3 hi){float a=0,b=1;const float*O=&o.x,*D=&d.x,*L=&lo.x,*H=&hi.x;for(int i=0;i<3;i++){float iv=1/(fabsf(D[i])<1e-6f?1e-6f:D[i]);float t0=(L[i]-O[i])*iv,t1=(H[i]-O[i])*iv;if(t0>t1){float q=t0;t0=t1;t1=q;}a=fmaxf(a,t0);b=fminf(b,t1);if(a>b)return 0;}return 1;}
static int occ(v3 p,v3 q){v3 a=dl(p),b=dl(q);if(hitbox(a,sb(b,a),V(0,-6,61),V(64,7.5f,176.4f)))return 1;if(p.y>-.2f)return 1; // 
 if(S[4]>0){v3 d=sb(q,p);float s=S[4];v3 c=V(S[2],S[3],90*s+GZ);float L=ln(d);v3 u=mu(d,1/L);v3 pc=sb(c,p);float t=cl(dt(pc,u),0,L);v3 e=sb(ad(p,mu(u,t)),c);if(sqrtf(e.x*e.x+e.y*e.y)<34*s&&fabsf(e.z)<95*s){float t0=fmaxf(0,t-105*s);t=t0<1.2f*s?1.2f*s:t0;for(int i=0;i<26&&t<L;i++){float h=man(ad(p,mu(u,t)),0);if(h<.25f*s)return 1;t+=fmaxf(h,.7f*s);if(t>t0+230*s)break;}}}
 return 0;}
static float gather(v3 p,v3 n,int N,float wrap){if(S[1]<.004f)return 0;float E=0;int nx=N>=16?4:2,nz=N/nx;float A=2*DW*(Z1-Z0);float jx=rn(),jz=rn();for(int i=0;i<nx;i++)for(int j=0;j<nz;j++){v3 q=V(-DW+2*DW*(i+fmodf(jx+j*.618f,1))/nx,-.05f,Z0+(Z1-Z0)*(j+fmodf(jz+i*.618f,1))/nz);v3 d=sb(q,p);float r2=dt(d,d),r=sqrtf(r2);d=mu(d,1/r);float cl_=-(-d.y)*1;cl_=d.y;if(cl_<=0)continue;float cs=n.x==0&&n.y==0&&n.z==0?.5f:(dt(n,d)+wrap)/(1+wrap);if(cs<=0)continue;if(occ(p,q))continue;E+=cs*cl_/(r2+60);}return E*A/(nx*nz)/3.14159f;}
static float ao(v3 p,v3 n,float s){float a=0,w=1;for(int i=1;i<=4;i++){float h=s*i*i*.5f;a+=w*fmaxf(0,h-map(ad(p,mu(n,h)),0))/h;w*=.7f;}return cl(1-a*.40f,0,1);}
static float insh(v3 p,v3 n,int N){ // 箱内的灯：顶上一条
 float E=0;for(int i=0;i<N;i++){v3 q=V(-20+40*(i+rn())/N,7+8*rn(),169);v3 d=sb(q,p);float r=ln(d);d=mu(d,1/r);float c=(dt(n,d)+.18f)/1.18f;if(c<=0)continue;float t=.4f,s=1;for(int k=0;k<34&&t<r-3;k++){v3 x=ad(p,mu(d,t));int id;float h=fridge(x,&id);if(id==40&&h<.6f){t+=1.6f;s*=.93f;continue;}if(id==40)h=fmaxf(h,.8f);s=fminf(s,9*h/t+.0f);if(s<.02f){s=0;break;}t+=fmaxf(h,.25f);}E+=c*s*2600/(r*r+900);}return E/N;}
static const v3 WARM={1.f,.56f,.19f};
static v3 skyc(v3 d){float h=cl(d.z*2.2f+.02f,0,1);v3 a=V(.040f,.066f,.130f),b=V(.0075f,.014f,.040f);return ad(mu(a,1-powf(h,.55f)),mu(b,powf(h,.55f)));}
typedef struct{v3 amb,alb;float E;v3 add;}Sh; // 颜色 = amb + alb*WARM*E*S9 + add
static v3 nrm(v3 p,float e){return nm(V(map(V(p.x+e,p.y,p.z),0)-map(V(p.x-e,p.y,p.z),0),map(V(p.x,p.y+e,p.z),0)-map(V(p.x,p.y-e,p.z),0),map(V(p.x,p.y,p.z+e),0)-map(V(p.x,p.y,p.z-e),0)));}
static v3 note(v3 p,int*hit){*hit=0;return V(0,0,0);}
static Sh shade(v3 p,v3 d,int id,int N){Sh r;r.add=V(0,0,0);v3 n;v3 moon=nm(V(.55f,-.42f,.62f));v3 mc=V(.030f,.046f,.092f),am=V(.022f,.034f,.072f);if(KIT){mc=V(.0f,.0f,.0f);am=V(.012f,.016f,.030f);}
 int in=(p.y>-.5f&&fabsf(p.x)<DW+1&&p.z>Z0-1.5f&&p.z<Z1+1&&p.y<48&&id>=30);
 if(id==1){float e=.45f;float e2=fmaxf(.45f,ln(sb(p,V(0,-600,100)))*.0012f);e=e2;n=nm(V(snowf(p.x-e,p.y)-snowf(p.x+e,p.y),snowf(p.x,p.y-e)-snowf(p.x,p.y+e),2*e));r.alb=V(.86f,.87f,.90f);float a=1;{float c=snowh(p.x,p.y),q=(snowh(p.x+5,p.y)+snowh(p.x-5,p.y)+snowh(p.x,p.y+6)+snowh(p.x,p.y-6))*.25f;a=cl(1-(q-c)*.22f,.35f,1.15f);}
  r.amb=ml(r.alb,ad(mu(am,a*(.6f+.4f*n.z)),mu(mc,cl((dt(n,moon)+.25f)/1.25f,0,1))));r.E=gather(ad(p,V(0,0,.4f)),n,N,.22f)*mx(a,1,.4f);
  int gx=floorf(p.x*1.9f),gy=floorf(p.y*1.1f);float g=hf(gx,gy,17);if(g>.985f)r.add=mu(V(1,.8f,.55f),r.E*S[9]*(g-.985f)*90*(.4f+hf(gx,gy,18)));return r;}
 n=nrm(p,id>=40?.10f:(id>=20&&id<30?.35f*S[4]:.18f));
 if(in){r.alb=V(0,0,0);v3 al=V(.88f,.87f,.84f);float sp=0;
  switch(id){case 40:al=V(.80f,.86f,.84f);if(fabsf(n.z)<.5f){al=V(.9f,1.1f,1.f);r.add=V(.9f,.62f,.32f);}break;case 41:al=V(.84f,.82f,.76f);{v3 q=sb(p,V(-3,17,122));float a=atan2f(q.y,q.x);if(fabsf(q.z-8.2f)<.45f||fabsf(q.z-7.0f)<.18f)al=V(.08f,.17f,.42f);if(fabsf(q.z-4.4f-1.1f*sinf(a*9))<.35f)al=V(.08f,.17f,.42f);}sp=.35f;break;case 42:al=V(.86f,.84f,.78f);{v3 q=sb(p,V(-3,17,122));float rr=sqrtf(q.x*q.x+q.y*q.y);if(fabsf(rr-11.9f)<.3f)al=V(.08f,.17f,.42f);}sp=.4f;break;case 43:al=V(.42f,.13f,.05f);sp=.4f;break;case 52:if(NT&&n.y<0){int a=cl((p.x+8.5f)/11.8f,0,.999f)*NW,b=cl((121.4f-p.z)/11.6f,0,.999f)*NH;const float*q=NT+(b*NW+a)*3;al=V(q[0],q[1],q[2]);}else al=V(.8f,.55f,.1f);break;case 44:al=V(.75f,.12f,.07f);break;case 45:al=V(.20f,.42f,.40f);break;case 46:al=V(.85f,.55f,.16f);sp=.3f;break;case 47:al=V(.86f,.86f,.86f);if(p.z>97&&p.z<103)al=V(.10f,.30f,.58f);break;case 48:al=V(.13f,.34f,.12f);sp=.5f;break;case 49:al=V(.72f,.075f,.035f);sp=.5f;break;case 50:al=V(.62f,.74f,.74f);if(n.y<-.7f){float q=n2(p.x*.16f,p.z*.2f,3);al=V(.32f+.25f*q,.50f+.15f*q,.20f+.1f*q);}break;default:al=V(.90f,.89f,.86f);}
  float A=ao(p,n,1.2f);float L=insh(ad(p,mu(n,.3f)),n,N>=16?6:3);v3 lc=V(1.22f,.82f,.42f);float gl=.36f+.20f*cl((p.z-Z0)/110,0,1);v3 k=ad(mu(lc,L*1.05f),mu(V(1.f,.72f,.40f),gl*A));r.amb=mu(ml(al,k),S[9]*.36f);if(sp>0){v3 h=nm(sb(nm(sb(V(0,10,169),p)),d));float s=powf(cl(dt(n,h),0,1),60)*sp*L;r.add=ad(r.add,mu(V(1,.85f,.6f),s*.8f));}r.add=mu(r.add,S[9]*.36f);r.E=0;return r;}
 v3 al;float w=.05f,sp=0;switch(id){case 2:al=V(.86f,.87f,.90f);w=.25f;break;case 3:{float gx=p.x/30,gy=p.y/30+.3f;float fx=fabsf(gx-floorf(gx)-.5f),fy=fabsf(gy-floorf(gy)-.5f);al=((int)(floorf(gx)+floorf(gy))&1)?V(.30f,.27f,.24f):V(.42f,.38f,.33f);al=mu(al,.9f+.2f*n2(p.x*.05f,p.y*.05f,2));if(fx>.488f||fy>.488f)al=V(.12f,.11f,.10f);sp=1;break;}case 4:al=V(.30f,.32f,.34f);if(p.z<152&&p.z>90){float a=p.x/11,b=p.z/11;float f1=fabsf(a-floorf(a)-.5f),f2=fabsf(b-floorf(b)-.5f);al=(f1>.475f||f2>.475f)?V(.2f,.2f,.2f):V(.42f,.44f,.44f);}break;case 5:al=V(.085f,.12f,.13f);{float a=p.x+97;if(fabsf(fabsf(a)-0)<.35f&&n.y<-.5f)al=V(.02f,.03f,.03f);if(fabsf(p.x-97)<.35f&&n.y<-.5f)al=V(.02f,.03f,.03f);}break;case 6:al=V(.36f,.24f,.14f);break;case 7:al=V(.55f,.54f,.50f);break;case 8:al=V(0,0,0);r.add=V(.020f,.036f,.085f);r.add=mu(r.add,1.2f-.5f*(p.z-110)/70);break;case 9:al=V(.60f,.16f,.07f);break;case 10:al=V(.2f,.3f,.12f);break;case 11:al=V(.6f,.55f,.45f);break;case 12:al=V(.42f,.24f,.11f);break;
  case 20:al=V(.050f,.060f,.085f);w=.12f;break;case 21:al=V(.035f,.035f,.045f);break;case 22:al=V(.05f,.032f,.022f);break;case 23:al=V(.60f,.055f,.03f);w=.2f;break;case 24:al=V(.10f,.06f,.04f);break;case 25:al=V(.52f,.46f,.36f);w=.2f;break;case 26:al=V(.20f,.10f,.045f);break;case 32:al=V(.88f,.87f,.84f);break;case 33:al=V(.55f,.50f,.42f);break;case 60:al=V(.45f,.10f,.04f);break;case 61:al=V(.75f,.70f,.60f);break;case 62:al=V(.62f,.42f,.10f);break;case 63:al=V(.16f,.32f,.12f);break;default:al=V(.62f,.70f,.66f);}
 // 帽子和肩上的雪
 if(id>=20&&id<30){float q=n2(p.x/S[4]*.45f,p.y/S[4]*.45f+p.z/S[4]*.3f,6);float s=sm(.45f,.75f,n.z+.45f*(q-.5f));al=ad(mu(al,1-s),mu(V(.85f,.86f,.9f),s));}
 float A=ao(p,n,id>=20&&id<30?1.5f*S[4]+.3f:3);r.alb=al;r.amb=ad(ml(al,ad(mu(am,A*(.65f+.35f*n.z)),mu(mc,cl(dt(n,moon),0,1)*(id==2||id==30||id>=20?1:.6f)))),r.add);r.add=V(0,0,0);r.E=id==2?0:gather(ad(p,mu(n,.5f)),n,N,w)*mx(A,1,.5f);
 if(id>=20&&id<30){float nv=1-cl(-dt(n,d),0,1);v3 tl=nm(sb(V(0,0,115),p));float bk=cl(dt(tl,d),0,1);if(S[1]>.05f)r.add=mu(V(1.f,.62f,.27f),powf(nv,3.f)*bk*S[9]*gather(ad(p,mu(n,1.2f*S[4])),V(0,0,0),4,0)*.9f);}
 if(KIT){r.amb=ad(r.amb,mu(ml(al,V(1.f,.6f,.28f)),.022f*S[9]*sm(0,.8f,S[1])*A));if(id>=3&&id<=12||id==30){float cold=sm(160,0,fabsf(p.x-84))*sm(0,60,66-p.y)*sm(260,60,66-p.y);r.amb=ad(r.amb,mu(ml(al,V(.10f,.17f,.36f)),.10f*cold*cl(n.z*.7f+.3f-n.x*.2f,0,1)));}}
 (void)sp;return r;}
static int trace(v3 o,v3 d,float tm,float*T,int*id){float t=0;int k=0;float ts=1e9; // 雪面
 if(!KIT){float top=7.5f;float u=d.z<0?(top-o.z)/d.z:(o.z<top?0:1e9);if(u<0)u=0;if(u<tm){float a=u,pa=a;for(int i=0;i<200&&a<tm;i++){v3 p=ad(o,mu(d,a));float h=p.z-snowf(p.x,p.y);if(h<.02f){float lo=pa,hi=a;for(int j=0;j<6;j++){float m=(lo+hi)*.5f;v3 q=ad(o,mu(d,m));if(q.z<snowf(q.x,q.y))hi=m;else lo=m;}ts=hi;break;}if(h>14)break;pa=a;a+=fmaxf(h*.75f/(fabsf(d.z)+.18f),.12f+a*.0006f);}}}
 for(int i=0;i<150&&t<tm&&t<ts;i++){v3 p=ad(o,mu(d,t));float h=map(p,&k);if(h<.02f+t*1e-4f){*T=t;*id=k;return 1;}t+=h;if(p.y>70&&d.y>0&&!KIT)break;}
 if(ts<tm){*T=ts;*id=1;return 1;}return 0;}
static int XA=0,XB=1<<20;void setx(int a,int b){XA=a;XB=b;}
void render(const float*cm,int W,int H,int y0,int y1,int spp,int N,float*O){v3 ro=V(cm[0],cm[1],cm[2]),f=nm(sb(V(cm[3],cm[4],cm[5]),ro)),x=nm(cr(f,V(0,0,1))),y=cr(x,f);float F=cm[6];
 for(int v=y0;v<y1;v++)for(int u=XA;u<W&&u<XB;u++){sd=hu(u,v,9)|1;float*o=O+(v*W+u)*10;memset(o,0,40);for(int s=0;s<spp;s++){float jx=spp==1?.5f:(s%2)*.5f+.25f,jy=spp==1?.5f:spp==2?(s?.75f:.25f):(s/2)*.5f+.25f;v3 d=nm(ad(ad(mu(x,(u+jx-W*.5f)/F),mu(y,-(v+jy-H*.5f)/F)),f));float t;int id=0;v3 c,a=V(0,0,0);float E=0,dep;
  if(trace(ro,d,2600,&t,&id)){v3 p=ad(ro,mu(d,t));Sh h=shade(p,d,id,N);c=ad(h.amb,h.add);a=h.alb;E=h.E;dep=t;
   if(KIT&&id==3){v3 rd=V(d.x+.003f*(n2(p.x*.5f,p.y*.4f,1)-.5f),d.y,-d.z);rd=nm(rd);float t2;int i2;float fr=.035f+.5f*powf(1-fabsf(d.z),4);if(trace(ad(p,V(0,0,.3f)),rd,500,&t2,&i2)){v3 q=ad(p,mu(rd,t2));Sh g=shade(q,rd,i2,8);v3 k=ad(ad(g.amb,g.add),mu(ml(g.alb,WARM),g.E*S[9]));c=ad(c,mu(k,fr));}}
   if(!KIT){float fg=1-expf(-powf(t/1500,2));v3 sk=skyc(V(d.x,d.y,0));c=ad(mu(c,1-fg),mu(sk,fg));a=mu(a,1-fg);}}
  else{c=KIT?V(0,0,0):skyc(d);dep=2600;}
  // 空气里的光
  float vol=0;{int M=5;float tm=fminf(dep,1000);float t0=fmaxf(0,ln(ro)-420);if(ro.y>-200)t0=0;for(int i=0;i<M;i++){float q=t0+(tm-t0)*(i+rn())/M;if(tm<=t0)break;v3 p=ad(ro,mu(d,q));if(p.y>-.5f)continue;vol+=gather(p,V(0,0,0),4,0)*(tm-t0)/M;}}
  o[0]+=c.x;o[1]+=c.y;o[2]+=c.z;o[3]+=a.x;o[4]+=a.y;o[5]+=a.z;o[6]+=E;o[7]+=vol;o[8]+=dep;if(s==0)o[9]=id;}
  for(int k=0;k<9;k++)o[k]/=spp;}}
