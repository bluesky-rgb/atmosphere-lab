// 近景单独用路径追踪：光在白墙之间来回弹，碗上才有真的瓷光
#define render render_old
#include "s.c"
#undef render
static float cap3(v3 p,v3 a,v3 b,float r0,float r1){return cap(p,a,b,r0,r1);}
#define UU(T,K) {t=T;if(t<d){d=t;k=K;}}
static float scene(v3 p,int*id){float d=1e9,t;int k=0;
 // 内胆：带一点竖棱和圆角
 {float cav=bx(sb(p,V(0,-7,(Z0+Z1)*.5f)),V(DW,53.5f,(Z1-Z0)*.5f),3.2f);float rib=p.y>44?.10f*sm(.35f,.5f,fabsf(p.x/6.f-floorf(p.x/6.f)-.5f)):0;UU(fmaxf(-cav-rib,-5.5f-p.y),31)}
 // 玻璃搁板：前沿一条包边
 UU(bx(sb(p,V(0,26,121.5f)),V(26.9f,20.5f,.32f),.12f),40) UU(bx(sb(p,V(0,4.9f,121.4f)),V(26.9f,.55f,.85f),.35f),53) UU(bx(sb(p,V(0,26,149.5f)),V(26.9f,20.5f,.32f),.12f),40) UU(bx(sb(p,V(0,4.9f,149.4f)),V(26.9f,.55f,.85f),.35f),53) UU(bx(sb(p,V(0,26,92)),V(26.9f,20.5f,.32f),.12f),40) UU(bx(sb(p,V(0,4.9f,91.9f)),V(26.9f,.55f,.85f),.35f),53)
 // 碗
 {v3 q=sb(p,V(-2.6f,18.5f,121.85f));float r=sqrtf(q.x*q.x+q.y*q.y);if(r>16||q.z>17){UU(fmaxf(r-14.5f,q.z-15.f),41)}else{float wob=.05f*sinf(atan2f(q.y,q.x)*3+1);float prof=4.4f+7.9f*powf(cl((q.z-1.2f)/8.2f,0,1),.56f)+.45f*sm(8.4f,9.8f,q.z)+wob;float w=fabsf(r-prof+.32f)*.62f-.30f;w=fmaxf(w,fmaxf(q.z-9.9f,1.1f-q.z));float bt=cyl(sb(q,V(0,0,1.5f)),4.7f,.35f,.1f);float ft=fmaxf(fabsf(r-4.35f)-.32f,fabsf(q.z-.7f)-.7f);t=smin(smin(w,bt,.5f),ft,.35f)*.8f;UU(t,41)
   // 倒扣的盘子，稍微歪一点
   v3 e=V(q.x-.55f,q.y+.2f,q.z-10.25f-.035f*q.x);float rr=sqrtf(e.x*e.x+e.y*e.y);float h=2.05f*(1-sm(5.2f,12.6f,rr))+.12f;float pl=fabsf(e.z-h)*.86f-.24f;pl=fmaxf(pl,rr-13.1f);pl-=.06f;UU(pl*.85f,42) UU((fmaxf(fabsf(rr-5.0f)-.24f,fabsf(e.z-2.65f)-.5f)-.05f)*.9f,42)
   // 一双筷子搁在上面
   UU(cap3(e,V(-12.5f,-3.6f,3.42f),V(11.f,1.2f,3.36f),.36f,.24f),54) UU(cap3(e,V(-12.2f,-5.1f,3.44f),V(11.3f,.35f,3.36f),.36f,.24f),54)}}
 // 便条：上边粘着，下边翘起来
 {v3 q=sb(p,V(-3.2f,4.25f,115.1f));float u=cl((5.6f-q.z)/11.4f,0,1.05f);q.y+=1.5f*u*u*u+.10f*u*sinf(q.x*.8f);v3 r=V(q.x*.9994f-q.z*.035f,q.y,q.z*.9994f+q.x*.035f);UU(bx(r,V(5.7f,.045f,5.7f),.02f)*.75f,52)}
 // 右边的罐子（自家腌的菜）、左后面的酱油
 UU(cyl(sb(p,V(16.5f,24,128.6f)),5.4f,6.6f,1.2f),43) UU(cyl(sb(p,V(16.5f,24,136.6f)),5.0f,1.25f,.35f),44)
 {v3 q=sb(p,V(-20.5f,30,121.9f));float r=sqrtf(q.x*q.x+q.y*q.y);float R=q.z<11?3.3f:mx(3.3f,1.25f,sm(11,16,q.z));UU(fmaxf(r-R,fmaxf(q.z-19.5f,-q.z))*.8f-.05f,55) UU(cyl(sb(q,V(0,0,20.3f)),1.5f,1.2f,.2f),44)}
 // 下层：牛奶盒、鸡蛋、番茄
 {v3 q=sb(p,V(-18.5f,20,101.5f));UU(bx(q,V(4.6f,4.6f,9.f),.3f),47) float a=fmaxf(fabsf(q.x)-4.6f,fabsf(q.y)*.62f+(q.z-9)*.78f-2.9f);UU(fmaxf(a,8.9f-q.z)*.9f,47)}
 {float g=bx(sb(p,V(14.6f,16.7f,96)),V(11.6f,8,4.4f),1);if(g>1.2f){UU(g,49)}else for(int i=0;i<3;i++)for(int j=0;j<2;j++){v3 q=V(p.x-(7.2f+i*7.4f),p.y-(13+j*7.4f),p.z-95.6f);float a=atan2f(q.y,q.x);float r=sqrtf(q.x*q.x+q.y*q.y);UU((ln(V(q.x,q.y,q.z*1.14f))-3.55f+.10f*cosf(a*5+i)*sm(0,2,r)+.75f*expf(-r*r/.9f)*(q.z>0))*.8f,49) for(int m=0;m<5;m++){float b=m*1.2566f+i;UU(cap3(q,V(0,0,2.75f),V(cosf(b)*1.7f,sinf(b)*1.7f,2.95f),.16f,.07f),48)}UU(cap3(q,V(0,0,2.6f),V(.25f,.1f,3.9f),.16f,.2f),48)}}
 {v3 q=sb(p,V(-5.5f,30,92.4f));float r=sqrtf(q.x*q.x+q.y*q.y);float R=q.z<13?3.9f:mx(3.9f,1.4f,sm(13,18,q.z));UU(fmaxf(r-R,fmaxf(q.z-23.f,-q.z))*.8f-.05f,56)}
 // 上层：保鲜盒的底
 UU(bx(sb(p,V(-12,33,154.5f)),V(10,11,4.4f),1.4f),45) UU(cyl(sb(p,V(12,33,155)),5,5,.6f),46)
 if(id)*id=k;return d;}
static v3 snr(v3 p){float e=.018f;return nm(V(scene(V(p.x+e,p.y,p.z),0)-scene(V(p.x-e,p.y,p.z),0),scene(V(p.x,p.y+e,p.z),0)-scene(V(p.x,p.y-e,p.z),0),scene(V(p.x,p.y,p.z+e),0)-scene(V(p.x,p.y,p.z-e),0)));}
static int hit2(v3 o,v3 d,float tm,float*T,int*id){float t=.02f;for(int i=0;i<140&&t<tm;i++){v3 p=ad(o,mu(d,t));if(p.y<-9&&d.y<=0)return 0;float h=scene(p,id);if(h<.006f+t*3e-5f){*T=t;return 1;}t+=h*.93f;}return 0;}
static float line(float x,float c,float w,float s){return 1-sm(w,w+s,fabsf(x-c));}
// 材质：漫反射色 + 光泽(0..1) + 粗糙
static v3 mat(v3 p,int id,float*gl,float*ro){*gl=.04f;*ro=.35f;v3 blue=V(.030f,.075f,.235f);switch(id){
 case 31:*gl=.03f;*ro=.4f;return V(.86f,.845f,.81f);
 case 40:*gl=.06f;*ro=.05f;return V(.62f,.70f,.68f);
 case 53:*gl=.05f;*ro=.2f;return V(.80f,.80f,.78f);
 case 41:{v3 q=sb(p,V(-2.6f,18.5f,121.85f));float a=atan2f(q.y,q.x);*gl=.05f;*ro=.06f;v3 c=V(.80f,.775f,.715f);float n=n2(a*14,q.z*2.2f,3),j=.10f*(n2(a*6,q.z,7)-.5f);float k=0;k=fmaxf(k,line(q.z+j,8.9f,.16f,.10f));k=fmaxf(k,line(q.z+j,8.15f,.36f,.12f)*(.78f+.3f*n));k=fmaxf(k,line(q.z+j,2.5f,.09f,.08f));
   // 手画的缠枝：一笔一笔，浓淡不一
   float w=a*10/6.2832f,f=w-floorf(w)-.5f;float cv=5.35f+.95f*sinf(a*10);k=fmaxf(k,line(q.z,cv,.11f+.07f*n,.10f)*.92f);float lx=f*4.4f,lz=q.z-5.35f-.55f*(sinf(a*10)>0?-1:1);float lf=ln(V(lx*.9f+lz*.35f,0,lz*1.5f-lx*.3f));k=fmaxf(k,(1-sm(.62f,.80f,lf))*(.62f+.5f*n));k=cl(k,0,1);c=V(mx(c.x,blue.x*(1.2f+.9f*n),k),mx(c.y,blue.y*(1.2f+.8f*n),k),mx(c.z,blue.z*(1.1f+.5f*n),k));return c;}
 case 42:{v3 q=sb(p,V(-2.05f,18.3f,132));float r=sqrtf(q.x*q.x+q.y*q.y),a=atan2f(q.y,q.x);*gl=.05f;*ro=.06f;v3 c=V(.81f,.785f,.725f);float n=n2(a*18,r,5);float k=fmaxf(line(r,12.5f,.14f,.10f),line(r,11.7f,.05f,.06f));k*=.75f+.4f*n;k=cl(k,0,1);return V(mx(c.x,blue.x*1.6f,k),mx(c.y,blue.y*1.6f,k),mx(c.z,blue.z*1.3f,k));}
 case 54:{float g=n2(p.x*.7f,(p.y+p.z)*9,2);*gl=.04f;*ro=.25f;return V(.34f+.10f*g,.155f+.05f*g,.055f+.02f*g);}
 case 52:{*gl=0;v3 q=sb(p,V(-3.2f,4.25f,115.1f));float x=q.x*.9994f-q.z*.035f,z=q.z*.9994f+q.x*.035f;int a=cl((x+5.7f)/11.4f,0,.999f)*NW,b=cl((5.7f-z)/11.4f,0,.999f)*NH;const float*t=NT+(b*NW+a)*3;float g=.96f+.07f*n2(p.x*7,p.z*7,4);return V(cl(t[0]*.92f,0,.86f)*g,t[1]*.92f*g,t[2]*.9f*g);}
 case 43:{*gl=.05f;*ro=.05f;float z=p.z-122;float n=n2(p.x*.9f+p.y*.7f,p.z*1.1f,3),m=n2(p.x*2.3f+p.y*2,p.z*2.6f,8);v3 c=V(mx(.34f,.55f,n),mx(.045f,.15f,m),.022f);if(z>9.6f)c=V(.45f,.16f,.05f);return c;}
 case 44:*gl=.05f;*ro=.18f;return V(.42f,.045f,.030f);
 case 45:*gl=.04f;*ro=.2f;return V(.42f,.55f,.54f);
 case 46:*gl=.05f;*ro=.08f;return V(.66f,.42f,.13f);
 case 47:{*gl=.03f;*ro=.25f;v3 q=sb(p,V(-18.5f,20,101.5f));if(q.z>-3.5f&&q.z<3.2f)return V(.07f,.21f,.44f);return V(.80f,.80f,.78f);}
 case 48:return V(.10f,.20f,.045f);
 case 49:{*gl=.05f;*ro=.07f;float n=n2(p.x*.6f,p.y*.6f+p.z*.3f,2);return V(.55f+.10f*n,.035f+.035f*n,.018f);}
 case 55:*gl=.05f;*ro=.05f;if(p.z>125&&p.z<131.5f)return V(.55f,.42f,.24f);return V(.045f,.018f,.012f);
 case 56:*gl=.05f;*ro=.04f;return V(.055f,.16f,.055f);}
 return V(.6f,.6f,.6f);}
static v3 cosd(v3 n){float a=rn()*6.2831853f,z=2*rn()-1,r=sqrtf(fmaxf(0,1-z*z));return nm(ad(n,V(r*cosf(a)*.999f,r*sinf(a)*.999f,z*.999f)));}
// 灯：顶上一条，加两侧背板各一条细的
static const v3 LCOL={1.f,.735f,.43f};
static v3 direct(v3 p,v3 n,int*vis){v3 q;float A;int w=rn()<.62f;v3 ln_;if(w){q=V(-19+38*rn(),-4.5f+6*rn(),169.6f);A=38*6/.62f;ln_=V(0,0,-1);}else{float s=rn()<.5f?-1:1;q=V(s*(25.6f+.5f*rn()),44.f,96+70*rn());A=2*1.6f*70/.38f;ln_=V(-s*.75f,-.66f,0);}
 v3 d=sb(q,p);float r=ln(d);d=mu(d,1/r);float c=dt(n,d),cl_=-dt(ln_,d);if(c<=0||cl_<=0)return V(0,0,0);float t;int id;v3 th=V(1,1,1);v3 o=ad(p,mu(n,.03f));float left=r-.6f;for(int k=0;k<3;k++){if(!hit2(o,d,left,&t,&id))return mu(ml(LCOL,th),c*cl_*A/(r*r)*32.f);if(id!=40)return V(0,0,0);th=mu(th,.80f);o=ad(o,mu(d,t+1.4f/fmaxf(fabsf(d.z),.25f)));left-=t+1.4f/fmaxf(fabsf(d.z),.25f);if(left<=0)return mu(ml(LCOL,th),c*cl_*A/(r*r)*32.f);}return V(0,0,0);}
static v3 emit(v3 o,v3 d,float T){ // 高光里看得见灯条
 if(d.z>.02f){float t=(169.6f-o.z)/d.z;if(t<T+.7f){float x=o.x+d.x*t,y=o.y+d.y*t;if(fabsf(x)<19&&y>-4.5f&&y<1.5f)return mu(LCOL,60.f);}}return V(0,0,0);}
static v3 path(v3 o,v3 d){v3 L=V(0,0,0),T=V(1,1,1);int spec=1;for(int b=0;b<5;b++){float t=1e4;int id;int h=hit2(o,d,260,&t,&id);if(spec&&b)L=ad(L,ml(T,emit(o,d,h?t:400)));if(!h){L=ad(L,ml(T,V(.20f,.135f,.085f)));break;}
  v3 p=ad(o,mu(d,t)),n=snr(p);float gl,ro;v3 c=mat(p,id,&gl,&ro);float cs=cl(-dt(n,d),0,1);float F=gl+(1-gl)*powf(1-cs,5)*(gl>0?.9f:0);
  if(id==40&&rn()>.30f+F){T=mu(T,.93f);o=ad(p,mu(d,1.2f/fmaxf(fabsf(dt(d,n)),.2f)));continue;}
  if(rn()<F){v3 r=sb(d,mu(n,2*dt(d,n)));r=nm(ad(r,mu(V(rn()-.5f,rn()-.5f,rn()-.5f),ro*1.3f)));if(dt(r,n)<=0)break;o=ad(p,mu(n,.03f));d=r;spec=1;continue;}
  int vv;v3 e=direct(p,n,&vv);L=ad(L,ml(T,mu(ml(c,e),.31831f)));T=ml(T,c);if(id==52&&rn()<.22f){n=mu(n,-1);T=ml(T,V(1.f,.9f,.6f));}
  if(b>1){float m=fmaxf(T.x,fmaxf(T.y,T.z));if(rn()>m)break;T=mu(T,1/m);}o=ad(p,mu(n,.03f));d=cosd(n);spec=0;}
 return L;}
void render(const float*cm,int W,int H,int y0,int y1,int spp,int seed,float foc,float ap,float*O,float*G){v3 ro=V(cm[0],cm[1],cm[2]),f=nm(sb(V(cm[3],cm[4],cm[5]),ro)),x=nm(cr(f,V(0,0,1))),y=cr(x,f);float F=cm[6];memset(S,0,sizeof S);S[0]=1;
 for(int v=y0;v<y1;v++)for(int u=0;u<W;u++){sd=hu(u,v,seed)|1;v3 S_=V(0,0,0),A=V(0,0,0),N=V(0,0,0);for(int s=0;s<spp;s++){float a=rn()*6.2832f,r=sqrtf(rn())*ap;v3 d=ad(ad(mu(x,(u+rn()-W*.5f)/F),mu(y,-(v+rn()-H*.5f)/F)),f);v3 q=ad(ro,mu(d,foc));v3 o=ad(ro,ad(mu(x,r*cosf(a)),mu(y,r*sinf(a))));d=nm(sb(q,o));float t;int id;if(hit2(o,d,260,&t,&id)){v3 p=ad(o,mu(d,t));float g,rr;A=ad(A,mat(p,id,&g,&rr));N=ad(N,snr(p));}v3 c=path(o,d);float m=fmaxf(c.x,fmaxf(c.y,c.z));if(m>7)c=mu(c,7/m);S_=ad(S_,c);}
  float*o=O+(v*W+u)*3,*g=G+(v*W+u)*6;o[0]+=S_.x/spp;o[1]+=S_.y/spp;o[2]+=S_.z/spp;g[0]+=A.x/spp;g[1]+=A.y/spp;g[2]+=A.z/spp;g[3]+=N.x/spp;g[4]+=N.y/spp;g[5]+=N.z/spp;}}
