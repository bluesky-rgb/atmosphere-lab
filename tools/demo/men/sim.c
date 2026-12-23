// 米粒：每粒是一根短杆，位置约束求解；掉落、堆积、吸水变胖
#include <math.h>
#include <stdlib.h>
#include <string.h>
static float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
#define CELL 9.f
#define GN 14
#define GZ 14
// P: n*6 端点, V: n*6, r,l: 每粒半径与杆长, on: 是否已出现, hit: 首次碰撞速度
void step(float*P,float*V,const float*r,const float*l,const int*on,float*hit,int n,float R,float C,float dt,int it,float g,float damp,float fr,float rest){
  float*Q=malloc(sizeof(float)*n*6);memcpy(Q,P,sizeof(float)*n*6);
  static int head[GN*GN*GZ];int*nx=malloc(sizeof(int)*n);int*cx=malloc(sizeof(int)*n*3);
  for(int i=0;i<n;i++)if(on[i]){V[i*6+2]-=g*dt;V[i*6+5]-=g*dt;for(int k=0;k<6;k++)P[i*6+k]+=V[i*6+k]*dt;}
  memset(head,-1,sizeof head);
  for(int i=0;i<n;i++)if(on[i]){int c[3];for(int k=0;k<3;k++){float m=(P[i*6+k]+P[i*6+k+3])*.5f;c[k]=(int)floorf((m+(k<2?GN*CELL*.5f:5.f))/CELL);int M=k<2?GN:GZ;c[k]=c[k]<0?0:c[k]>=M?M-1:c[k];cx[i*3+k]=c[k];}int h=(c[2]*GN+c[1])*GN+c[0];nx[i]=head[h];head[h]=i;}
  // 候选对
  int cap=n*40,np=0;int*pr=malloc(sizeof(int)*2*cap);
  for(int i=0;i<n;i++)if(on[i])for(int z=-1;z<=1;z++)for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){int a=cx[i*3]+x,b=cx[i*3+1]+y,c=cx[i*3+2]+z;if(a<0||b<0||c<0||a>=GN||b>=GN||c>=GZ)continue;for(int j=head[(c*GN+b)*GN+a];j>=0;j=nx[j])if(j>i){float d2=0;for(int k=0;k<3;k++){float m=(P[i*6+k]+P[i*6+k+3]-P[j*6+k]-P[j*6+k+3])*.5f;d2+=m*m;}float s=(l[i]+l[j])*.5f+r[i]+r[j]+.4f;if(d2<s*s&&np<cap){pr[np*2]=i;pr[np*2+1]=j;np++;}}}
  for(int q=0;q<it;q++){
    for(int e=0;e<np;e++){int i=pr[e*2],j=pr[e*2+1];float*a=P+i*6,*b=P+j*6;float d1[3],d2[3],w[3];for(int k=0;k<3;k++){d1[k]=a[k+3]-a[k];d2[k]=b[k+3]-b[k];w[k]=a[k]-b[k];}
      float A=d1[0]*d1[0]+d1[1]*d1[1]+d1[2]*d1[2]+1e-6f,E=d2[0]*d2[0]+d2[1]*d2[1]+d2[2]*d2[2]+1e-6f,F=d2[0]*w[0]+d2[1]*w[1]+d2[2]*w[2],c=d1[0]*w[0]+d1[1]*w[1]+d1[2]*w[2],B=d1[0]*d2[0]+d1[1]*d2[1]+d1[2]*d2[2],den=A*E-B*B;
      float s=den>1e-5f?cl((B*F-c*E)/den,0,1):.5f,t=(B*s+F)/E;if(t<0){t=0;s=cl(-c/A,0,1);}else if(t>1){t=1;s=cl((B-c)/A,0,1);}
      float dv[3],d=0;for(int k=0;k<3;k++){dv[k]=w[k]+d1[k]*s-d2[k]*t;d+=dv[k]*dv[k];}d=sqrtf(d)+1e-6f;float pen=r[i]+r[j]-d;if(pen<=0)continue;
      if(hit[i]<0||hit[j]<0){float vz=0;for(int k=0;k<3;k++)vz+=(V[i*6+k]-V[j*6+k])*(V[i*6+k]-V[j*6+k]);vz=sqrtf(vz);if(hit[i]<0)hit[i]=vz;if(hit[j]<0)hit[j]=vz;}
      float wa0=1-s,wa1=s,wb0=1-t,wb1=t,W=wa0*wa0+wa1*wa1+wb0*wb0+wb1*wb1;float lam=pen/W*.9f;
      // 切向摩擦
      float rel[3],dn=0;for(int k=0;k<3;k++){float da=(a[k]-Q[i*6+k])*wa0+(a[k+3]-Q[i*6+k+3])*wa1,db=(b[k]-Q[j*6+k])*wb0+(b[k+3]-Q[j*6+k+3])*wb1;rel[k]=da-db;dn+=rel[k]*dv[k]/d;}
      float tl=0;for(int k=0;k<3;k++){rel[k]-=dn*dv[k]/d;tl+=rel[k]*rel[k];}tl=sqrtf(tl)+1e-7f;float f=fminf(1.f,fr*pen/tl)/W*.5f;
      for(int k=0;k<3;k++){float m=lam*dv[k]/d-f*rel[k];a[k]+=m*wa0;a[k+3]+=m*wa1;b[k]-=m*wb0;b[k+3]-=m*wb1;}}
    for(int i=0;i<n;i++)if(on[i]){float*a=P+i*6;for(int h=0;h<2;h++){float*p=a+h*3;float ro=sqrtf(p[0]*p[0]+p[1]*p[1])+1e-6f,ri=r[i];float ox=p[0],oy=p[1],oz=p[2];int c=0;
        if(p[2]<C&&ro>R-C){float u=ro-(R-C),v=p[2]-C,d=sqrtf(u*u+v*v),m=C-ri;if(d>m){float k=m/d;float nr=(R-C)+u*k;p[0]*=nr/ro;p[1]*=nr/ro;p[2]=C+v*k;c=1;}}
        else{if(p[2]<ri){p[2]=ri;c=1;}if(ro>R-ri){p[0]*=(R-ri)/ro;p[1]*=(R-ri)/ro;c=1;}}
        if(c){if(hit[i]<0)hit[i]=fabsf(V[i*6+2]);float pn=sqrtf((p[0]-ox)*(p[0]-ox)+(p[1]-oy)*(p[1]-oy)+(p[2]-oz)*(p[2]-oz));float tx=p[0]-Q[i*6+h*3],ty=p[1]-Q[i*6+h*3+1],tl=sqrtf(tx*tx+ty*ty)+1e-7f,f=fminf(1.f,fr*(pn+.002f)/tl)*.6f;p[0]-=tx*f;p[1]-=ty*f;}}
      float d[3],L=0;for(int k=0;k<3;k++){d[k]=a[k+3]-a[k];L+=d[k]*d[k];}L=sqrtf(L)+1e-6f;float m=(L-l[i])/L*.5f;for(int k=0;k<3;k++){a[k]+=d[k]*m;a[k+3]-=d[k]*m;}}
  }
  for(int i=0;i<n;i++)if(on[i]){for(int h=0;h<2;h++){float*v=V+i*6+h*3;float ov=v[2];float s=0,nv[3];for(int k=0;k<3;k++){nv[k]=(P[i*6+h*3+k]-Q[i*6+h*3+k])/dt*damp;s+=nv[k]*nv[k];}s=sqrtf(s);float mx=900;if(s>mx)for(int k=0;k<3;k++)nv[k]*=mx/s;
      if(ov<-190&&nv[2]>ov*.4f)nv[2]+=-ov*rest; for(int k=0;k<3;k++)v[k]=nv[k];}}
  free(Q);free(nx);free(cx);free(pr);}
