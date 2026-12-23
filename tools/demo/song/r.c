// 线的绘制：最近点着色，两股捻线，带面霜涂层
#include <math.h>
#include <string.h>
#include <stdlib.h>
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
static inline float sm(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
// 图层：每像素保存归一化距离、弧长、涂层、法线方向
void thread(const float*x,const float*y,const float*s,const float*rad,const float*coat,int n,int W,int H,float*img,float wgt,float*acc,float wet){
  // acc: W*H*4 premult rgb + a
  float*bd=(float*)malloc(sizeof(float)*W*H);int*bi=(int*)malloc(sizeof(int)*W*H);float*bt=(float*)malloc(sizeof(float)*W*H);
  int y0=H,y1=0;for(int i=0;i<n;i++){float R=rad[i]+coat[i]+4;int a=y[i]-R,b=y[i]+R+1;if(a<y0)y0=a;if(b>y1)y1=b;}
  if(y0<0)y0=0;if(y1>=H)y1=H-1; for(int j=y0;j<=y1;j++)for(int i=0;i<W;i++)bd[j*W+i]=1e9;
  for(int k=0;k<n-1;k++){float ax=x[k],ay=y[k],dx=x[k+1]-ax,dy=y[k+1]-ay,l2=dx*dx+dy*dy+1e-9f;float R=fmaxf(rad[k]+coat[k],rad[k+1]+coat[k+1])+2;
    int u0=cl(fminf(ax,x[k+1])-R,0,W-1),u1=cl(fmaxf(ax,x[k+1])+R+1,0,W-1),v0=cl(fminf(ay,y[k+1])-R,0,H-1),v1=cl(fmaxf(ay,y[k+1])+R+1,0,H-1);
    for(int v=v0;v<=v1;v++)for(int u=u0;u<=u1;u++){float px=u+.5f-ax,py=v+.5f-ay,t=cl((px*dx+py*dy)/l2,0,1),ex=px-t*dx,ey=py-t*dy;float Rk=rad[k]+coat[k]+t*(rad[k+1]+coat[k+1]-rad[k]-coat[k]);float d=sqrtf(ex*ex+ey*ey)/Rk;int q=v*W+u;if(d<bd[q]){bd[q]=d;bi[q]=k;bt[q]=t;}}}
  for(int v=y0;v<=y1;v++)for(int u=0;u<W;u++){int q=v*W+u;if(bd[q]>1.4f)continue;int k=bi[q];float t=bt[q];
    float r=rad[k]+t*(rad[k+1]-rad[k]),c=coat[k]+t*(coat[k+1]-coat[k]),Rk=r+c,ss=s[k]+t*(s[k+1]-s[k]);
    float dx=x[k+1]-x[k],dy=y[k+1]-y[k],l=sqrtf(dx*dx+dy*dy)+1e-9f;dx/=l;dy/=l;float px=u+.5f-(x[k]+t*(x[k+1]-x[k])),py=v+.5f-(y[k]+t*(y[k+1]-y[k]));
    float sd=(-dy*px+dx*py); float dd=bd[q]*Rk; 
    float cov=cl(Rk-dd+.5f,0,1); if(cov<=0)continue;
    // 线本身
    float a=cl(sd/r,-1,1),nz=sqrtf(fmaxf(0,1-a*a));float ph=ss/9.5f+asinf(a)*1.15f; float g=fabsf(sinf(ph*1.5708f)); g=powf(g,.55f);
    float fib=.5f+.5f*sinf(ss*1.9f+a*7.f+3.f*sinf(ss*.31f)); float nx=-dy*a,ny=dx*a; // 法线
    float bump=cosf(ph*1.5708f)*(sinf(ph*1.5708f)>0?1:-1)*.45f; float mx=nx+dx*bump,my=ny+dy*bump,mz=nz+.15f;float ml=sqrtf(mx*mx+my*my+mz*mz);mx/=ml;my/=ml;mz/=ml;
    float dif=cl((-.46f*mx-.66f*my+.60f*mz)*.8f+.32f,0,1.2f); float k1=(.38f+.62f*g)*(.86f+.14f*fib);
    float R0=.50f*dif*k1+.035f,G0=.115f*dif*k1+.012f,B0=.115f*dif*k1+.016f;
    float hx=-.30f,hy=-.45f,hz=.84f,sp=powf(cl(mx*hx+my*hy+mz*hz,0,1),26);float sh=wet*.55f*sp+.05f*sp;R0+=sh;G0+=sh*.9f;B0+=sh*.85f;
    float tc=sm(r+.5f,r-.8f,dd);
    // 面霜
    float w=cl(c/3.f,0,1); if(w>0){float b=cl(sd/Rk,-1,1),bz=sqrtf(fmaxf(0,1-b*b));float slope=(rad[k+1]+coat[k+1]-rad[k]-coat[k])/l; float ex=-dy*b-dx*slope*bz,ey=dx*b-dy*slope*bz,ez=bz;float el=sqrtf(ex*ex+ey*ey+ez*ez)+1e-6f;ex/=el;ey/=el;ez/=el;
      float d2=cl((-.46f*ex-.66f*ey+.60f*ez),-1,1);float wr=cl((d2+.6f)/1.6f,0,1); float cr=.80f+.20f*wr,cg=.66f+.32f*wr,cb=.60f+.36f*wr; float s2=powf(cl(ex*hx+ey*hy+ez*hz,0,1),70)*.8f; cr+=s2;cg+=s2;cb+=s2;
      float op=w*(.93f-.25f*tc*(1-cl(c/9.f,0,1)));
      float A=tc+(1-tc)*0; float rr=R0*A,gg=G0*A,bb=B0*A; float oa=op+(1-op)*A; R0=(cr*op+rr*(1-op))/fmaxf(oa,1e-4f);G0=(cg*op+gg*(1-op))/fmaxf(oa,1e-4f);B0=(cb*op+bb*(1-op))/fmaxf(oa,1e-4f);cov*=oa;}
    else cov=tc*cl(cov*1.2f,0,1);
    acc[q*4]+=wgt*cov*R0;acc[q*4+1]+=wgt*cov*G0;acc[q*4+2]+=wgt*cov*B0;acc[q*4+3]+=wgt*cov;}
  free(bd);free(bi);free(bt);}
// 细毛：抗锯齿短线
void hair(const float*p,int m,int W,int H,float wgt,float*acc){ // p: x0 y0 x1 y1 w a
  for(int k=0;k<m;k++){const float*q=p+k*6;float dx=q[2]-q[0],dy=q[3]-q[1],l2=dx*dx+dy*dy+1e-6f,w=q[4],al=q[5];int u0=cl(fminf(q[0],q[2])-w-1,0,W-1),u1=cl(fmaxf(q[0],q[2])+w+2,0,W-1),v0=cl(fminf(q[1],q[3])-w-1,0,H-1),v1=cl(fmaxf(q[1],q[3])+w+2,0,H-1);
    for(int v=v0;v<=v1;v++)for(int u=u0;u<=u1;u++){float px=u+.5f-q[0],py=v+.5f-q[1],t=(px*dx+py*dy)/l2;t=cl(t,0,1);float ex=px-t*dx,ey=py-t*dy;float c=cl(w-sqrtf(ex*ex+ey*ey)+.5f,0,1)*al*wgt;if(c<=0)continue;float*o=acc+(v*W+u)*4;float ia=1-o[3]/fmaxf(wgt,1e-6f)*0;c*=1-cl(o[3],0,1);o[0]+=c*.36f;o[1]+=c*.10f;o[2]+=c*.10f;o[3]+=c;}}}
