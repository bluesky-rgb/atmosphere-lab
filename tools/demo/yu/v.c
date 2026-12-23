// 丝绒：分层绒毛 + 逐根高光。输入世界场（倒向 lx,ly 与压实 c），输出线性颜色
#include <math.h>
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
static inline float sm(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
#define NT 1024
#define FF 3.3f
static inline float tex(const float*t,float x,float y){x-=floorf(x/NT)*NT;y-=floorf(y/NT)*NT;int i=(int)x&1023,j=(int)y&1023;float a=x-(int)x,b=y-(int)y;int i1=(i+1)&1023,j1=(j+1)&1023;return (t[j*NT+i]*(1-a)+t[j*NT+i1]*a)*(1-b)+(t[j1*NT+i]*(1-a)+t[j1*NT+i1]*a)*b;}
// cam: tx,ty,zoom,tilt,focal ; lig: cx,cy,nx,ny,half,pen0,pen1,power, shadow pos, shadow width, shadow amt, fill
void render(const float*F,int gw,int gh,float gx,float gy,float gs,const float*n1,const float*n2,const float*cam,const float*lig,int W,int H,int y0,int y1,float*out,float*zb){
  const int K=16; float ct=cosf(cam[3]),st=sinf(cam[3]),f=cam[4],D=f/cam[2];
  float ldx=lig[3],ldy=-lig[2]; if(ldy>0){ldx=-ldx;ldy=-ldy;}
  float Lx=ldx*.86f+.30f,Ly=ldy*.86f,Lz=.40f,ln=sqrtf(Lx*Lx+Ly*Ly+Lz*Lz);Lx/=ln;Ly/=ln;Lz/=ln;
  for(int v=y0;v<y1;v++)for(int u=0;u<W;u++){
    float rx=(u+.5f-W*.5f)/f,ry=(v+.5f-H*.5f)/f; // 相机在下方偏后，向上看平面
    float dx=rx,dy=ry*ct-st,dz=-(ry*st+ct); // 平面法线 +z 朝相机
    float ox=cam[0],oy=cam[1]+D*st,oz=D*ct; float t=-oz/dz,px=ox+dx*t,py=oy+dy*t;
    float*o=out+(v*W+u)*3; zb[v*W+u]=t/D; 
    float il=1/sqrtf(dx*dx+dy*dy+dz*dz),Vx=-dx*il,Vy=-dy*il,Vz=-dz*il;
    float s=(px-lig[0])*lig[2]+(py-lig[1])*lig[3], al=(px-lig[0])*ldx+(py-lig[1])*ldy; float pen=lig[5]+lig[6]*cl(-al/900.f,0,1.6f);
    float li=sm(-lig[4]-pen,-lig[4]+pen*.6f,s)*(1-sm(lig[4]-pen*.6f,lig[4]+pen,s)); {float gw2=lig[4]>200?cl((lig[4]-200)/600,0,1):0; float g1=expf(-(s*s)/(620.f*620.f)-powf(fabsf(al+40)/900.f,2.2f)); li*=lig[7]*((1-gw2)*expf(-cl(-al-200,0,4000)/1900.f)+gw2*(.10f+1.15f*g1));}
    float q=(s-lig[8])/lig[9]; li*=1-lig[10]*expf(-q*q);
    // 场
    float a=(px-gx)/gs,b=(py-gy)/gs;a=cl(a,0,gw-1.01f);b=cl(b,0,gh-1.01f);int i=a,j=b;a-=i;b-=j;const float*p=F+(j*gw+i)*3,*p2=p+gw*3;float w[3];for(int c=0;c<3;c++)w[c]=(p[c]*(1-a)+p[c+3]*a)*(1-b)+(p2[c]*(1-a)+p2[c+3]*a)*b;
    float lx=w[0],ly=w[1],cp=w[2],L2=lx*lx+ly*ly; if(L2>.95f){float k=sqrtf(.95f/L2);lx*=k;ly*=k;L2=.95f;}
    float HH=8.f*(1-.70f*cp); float cr=0,cg=0,cb=0,tr=1; float fz=lig[11];
    float ff=FF; // 噪声密度
    for(int k=0;k<K&&tr>.03f;k++){ float h=1-(k+.5f)/K; float x=px+Vx/Vz*h*HH,y=py+Vy/Vz*h*HH; float bend=h*(.35f+.65f*h)*9.5f; float rx2=x-lx*bend,ry2=y-ly*bend;
      float d=tex(n1,rx2*ff*.5f,ry2*ff*.5f); float al2=sm(h*.80f-.02f,h*.80f+.20f,d)*.62f; if(al2<=.004f)continue;
      float jt=tex(n2,rx2*ff*.5f+37,ry2*ff*.5f+91)-.5f, jt2=tex(n2,rx2*ff*.5f+411,ry2*ff*.5f+203)-.5f;
      float hx=lx*(.45f+.55f*h)+jt*.34f,hy=ly*(.45f+.55f*h)+jt2*.34f; float hz=sqrtf(fmaxf(.06f,1-hx*hx-hy*hy)); float n=1/sqrtf(hx*hx+hy*hy+hz*hz);hx*=n;hy*=n;hz*=n;
      float tl=hx*Lx+hy*Ly+hz*Lz,tv=hx*Vx+hy*Vy+hz*Vz; float sl=sqrtf(fmaxf(0,1-tl*tl)),sv=sqrtf(fmaxf(0,1-tv*tv));
      float spc=fmaxf(0,sl*sv-tl*tv); // 主高光
      float s1=powf(spc,20.f),s2=powf(spc,4.f); float oc=(.16f+.84f*h*h)*(1-.52f*cp); 
      float df=sl*.5f*oc; float hr=.75f+.5f*(jt+.5f);
      float so=.16f+.84f*h; float R=((.115f*df+.074f*s2)*oc+.40f*s1*so*(1-.30f*cp))*hr,G=((.044f*df+.032f*s2)*oc+.36f*s1*so*(1-.30f*cp))*hr,B=((.012f*df+.010f*s2)*oc+.25f*s1*so*(1-.30f*cp))*hr;
      float e=oc*(.35f+.65f*sv)*hr*fz; float r=R*li*1.00f+.0085f*e,g=G*li*.82f+.0070f*e,bb=B*li*.60f+.0088f*e;
      cr+=tr*al2*r;cg+=tr*al2*g;cb+=tr*al2*bb;tr*=1-al2;}
    o[0]=cr;o[1]=cg;o[2]=cb;}
}
