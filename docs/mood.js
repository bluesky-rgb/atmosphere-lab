// 情绪引擎：18 种情绪，每种一段无尽流动的画面。全部由代码绘制。
// 用法：const m = createMoods(); m.draw(canvas2d, "dew", 秒数, 宽, 高, { warm: 0, deep: .5 })
const HEAD = `#version 300 es
precision highp float; out vec4 O; uniform vec2 R; uniform float T,warm,deep;
#define PI 3.14159265
float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
vec2 h2(vec2 p){return vec2(h1(p),h1(p+17.3));}
float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}
float fb(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n2(p);p=rot(.6)*p*2.03+3.1;a*=.5;}return s;}
float lum(vec3 c){return dot(c,vec3(.3,.59,.11));}
`;
const TAIL = `
void main(){ vec2 p=(gl_FragCoord.xy-.5*R)/max(R.y,R.x*1.25); vec3 c=img(p);
  float k=(deep-.5)*2.; c=mix(vec3(lum(c)),c,1.+k*.35); c=pow(max(c,0.),vec3(1.+k*.38));
  c*=mix(vec3(1),warm>0.?vec3(1.10,.99,.82):vec3(.84,.98,1.14),abs(warm));
  c+=(h1(gl_FragCoord.xy+fract(T)*61.)-.5)*.028; O=vec4(clamp(c,0.,1.),1); }`;

// 水滴：返回 (法线xy, 高度, 半径)
const DROPS = `
vec4 drops(vec2 p,float s,float sd,float dens,float grow){ vec2 g=p*s,i=floor(g),f=fract(g); vec4 o=vec4(0); 
  for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){ vec2 c=vec2(x,y),id=i+c+sd; vec2 r=h2(id); if(h1(id+5.1)>dens)continue;
    vec2 q=f-c-(.22+.56*r); float a=6.28*h1(id+2.); q+=.035*vec2(sin(q.y*9.+a),cos(q.x*8.+a));
    float rad=(.13+.30*pow(h1(id+9.),1.6))*(1.-grow*.35+grow*.35*sin(T*.35+a)); float d=length(q*vec2(1.,.94))/rad;
    if(d<1.){float h=sqrt(1.-d*d); if(h>o.z||o.z==0.) o=vec4(q/rad,h,rad/s);} } return o; }
`;

const SRC = {
dew: DROPS + `
vec3 bg(vec2 p){ float g=fb(p*2.2+vec2(T*.02,0)); vec3 c=mix(vec3(.93,.66,.55),vec3(1.,.86,.76),smoothstep(-.55,.5,p.y+p.x*.6+g*.35-.1));
  c+=vec3(.10,.09,.08)*exp(-9.*dot(p-vec2(-.16,.24),p-vec2(-.16,.24))); return c*(.975+.05*n2(p*90.)*.6); }
vec3 img(vec2 p){ vec3 c=bg(p); vec2 L=normalize(vec2(-.6,.8)); p.y+=.006*T*.3;
  for(int k=0;k<3;k++){ float s=k==0?26.:k==1?10.5:4.2, dn=k==0?.62:k==1?.55:.62, sd=float(k)*31.;
    vec4 sh=drops(p+L*.055/s*3.4,s,sd,dn,1.); c*=1.-.26*smoothstep(0.,.55,sh.z)*vec3(.55,.9,1.);
    vec4 d=drops(p,s,sd,dn,1.); if(d.z>0.){ vec2 n=d.xy; float e=smoothstep(0.,.16,d.z);
      vec3 q=bg(p-n*d.w*1.5)*1.03; float side=dot(n,L);
      q*=1.-.34*smoothstep(.15,1.,side)*vec3(.6,.95,1.); q+=vec3(1.,.93,.85)*.42*pow(max(-side,0.),1.8)*smoothstep(.05,.6,d.z);
      vec2 sp=n-L*.52; q+=1.1*smoothstep(.20,.06,length(sp*vec2(1.,1.5)*rot(.6))); q+=.35*smoothstep(.09,.03,length(n+L*.45));
      q*=1.-.35*smoothstep(.35,.0,d.z); c=mix(c,q,e); } } return c; }`,

cream: `
float H(vec2 p){ float r=length(p),a=atan(p.y,p.x); float w=.012*fb(p*5.); float ph=2.*a+25.*pow(r+.02,.62)-T*.35;
  float s=.5+.5*sin(ph+w*30.); s=pow(s,1.5); return .052*s*smoothstep(.0,.16,r)*(1.1-r*.6)+.10*exp(-r*r*90.)*(1.+.15*sin(a+T*.35))+.006*fb(p*9.+s); }
vec3 img(vec2 p){ p-=vec2(.015,-.02); p*=rot(-.3); p.y*=1.12; float e=.0022,h=H(p); vec3 n=normalize(vec3(h-H(p+vec2(e,0)),h-H(p+vec2(0,e)),e*1.0));
  vec3 L=normalize(vec3(-.62,.62,.55)); float d=dot(n,L), wr=clamp((d+.55)/1.55,0.,1.);
  vec3 sh=vec3(.86,.62,.52), md=vec3(.985,.90,.83), hi=vec3(1.,.985,.96); vec3 c=mix(sh,md,smoothstep(.12,.62,wr)); c=mix(c,hi,.8*smoothstep(.62,1.,wr));
  float ao=clamp(.5+(h-.5*(H(p+.03)+H(p-.03)))*22.,0.,1.); c*=mix(vec3(.88,.76,.70),vec3(1),smoothstep(.1,.7,ao));
  c+=.10*pow(max(dot(n,normalize(L+vec3(0,0,1))),0.),40.); return c*.985; }`,

clear: `
float mp(vec3 p){ float d=9.; for(int i=0;i<7;i++){ float f=float(i); vec3 c=vec3(sin(f*2.4+T*.17)*.62,mod(f*.47+T*.07,2.6)-1.3,cos(f*1.7+T*.13)*.35); float r=.20+.20*h1(vec2(f,3.)); r*=smoothstep(1.3,.9,abs(c.y)); float q=length(p-c)-r; float k=.32,h=clamp(.5+.5*(q-d)/k,0.,1.); d=mix(q,d,h)-k*h*(1.-h);} return d; }
vec3 env(vec3 d){ float y=d.y*.5+.5; vec3 c=mix(vec3(.42,.78,.80),vec3(.93,1.,.98),smoothstep(.15,.85,y)); 
  c+=vec3(1.)*smoothstep(.10,.0,abs(d.x*.8+d.y*.35-.28))*.55*smoothstep(-.2,.3,d.y); c+=vec3(1.,.97,.86)*smoothstep(.93,1.,dot(d,normalize(vec3(-.45,.75,.4))))*1.2; c-=vec3(.30,.13,.10)*smoothstep(-.1,-.8,d.y); return c; }
vec3 img(vec2 p){ vec3 ro=vec3(0,0,3.),rd=normalize(vec3(p*1.0,-1.35)); float t=1.2; bool hit=false; for(int i=0;i<70;i++){float d=mp(ro+rd*t); if(d<.002){hit=true;break;} t+=d*.85; if(t>5.)break;}
  vec3 bg=mix(vec3(.60,.88,.87),vec3(.97,1.,.985),smoothstep(-.5,.55,p.y+.15*fb(p*2.+T*.03))); float caus=pow(1.-abs(n2(p*5.+T*.12)+n2(p*5.-T*.1+7.)-1.),9.); bg+=caus*.16*vec3(.9,1.,.95);
  if(!hit) return bg; vec3 q=ro+rd*t; vec2 e=vec2(.003,-.003); vec3 n=normalize(e.xyy*mp(q+e.xyy)+e.yyx*mp(q+e.yyx)+e.yxy*mp(q+e.yxy)+e.xxx*mp(q+e.xxx));
  float f=pow(1.-max(dot(n,-rd),0.),3.); vec3 c; for(int i=0;i<3;i++){ vec3 r=refract(rd,n,1./(1.28+.03*float(i))); c[i]=env(normalize(r+vec3(0,.0,-.0)-n*.75))[i]; }
  c=mix(c*vec3(.88,.99,.98),env(reflect(rd,n)),.12+.8*f); c*=1.-.28*smoothstep(.35,.95,f)*vec3(1.,.5,.4); c+=pow(max(dot(reflect(rd,n),normalize(vec3(-.45,.75,.5))),0.),130.)*1.6; return c; }`,

still: `
float st(vec2 p,int i){ vec2 c=i==0?vec2(.13,.17):i==1?vec2(-.17,-.13):vec2(-.05,-.20); vec2 r=i==0?vec2(.085,.066):i==1?vec2(.052,.043):vec2(.030,.024); float a=float(i)*1.3; vec2 q=rot(a)*(p-c); q+=.10*r*vec2(sin(q.y/r.y*2.),cos(q.x/r.x*1.7)); return (length(q/r)-1.)*min(r.x,r.y); }
float ds(vec2 p){ float k=.05,a=st(p,0),b=st(p,1),c=st(p,2); float h=clamp(.5+.5*(c-b)/k,0.,1.); float m=mix(c,b,h)-k*h*(1.-h); return min(a,m); }
float H(vec2 p,float amp){ float d=ds(p); float rg=smoothstep(.150,.128,d); float f=mix(p.y+.012*sin(p.x*7.+1.),d,rg); float w=.5+.5*cos(f*2.*PI*46.); float seam=1.-exp(-pow((d-.139)/.006,2.)); return .0034*pow(w,.7)*amp*seam; }
vec3 img(vec2 p){ float cyc=mod(T,40.),fr=mix(-.75,.75,smoothstep(0.,16.,cyc)); float x=p.x*.9+p.y*.18; float am=smoothstep(.02,-.03,x-fr)*(1.-smoothstep(36.,40.,cyc)); if(T<.0)am=1.;
  float e=.0012,h=H(p,am); vec3 n=normalize(vec3(h-H(p+vec2(e,0),am),h-H(p+vec2(0,e),am),e)); vec3 L=normalize(vec3(-.75,.45,.42)); float d=max(dot(n,L),0.)/.42;
  vec3 c=mix(vec3(.50,.47,.44),vec3(.93,.905,.86),clamp(.12+d*.62,0.,1.)); c*=.93+.13*h1(floor(p*620.)); 
  float sd=ds(p+vec2(-.052,.030)); c*=mix(.42,1.,smoothstep(-.012,.022,sd)); float q=ds(p); 
  if(q<0.){ int id=st(p,0)<0.?0:st(p,1)<0.?1:2; float g=st(p,id); vec2 b=vec2(st(p+vec2(.004,0),id)-g,st(p+vec2(0,.004),id)-g)/.004; float z=clamp(-g/.045,0.,1.); vec3 m=normalize(vec3(b*(1.-z*.85),.35+z)); m=normalize(m+.35*(vec3(fb(p*42.),fb(p*42.+9.),0.)-.5)); float l=max(dot(m,L),0.); c=mix(vec3(.10,.105,.115),vec3(.50,.49,.47),l)*(.8+.35*fb(p*70.)); }
  float cl=smoothstep(.42,.66,fb(p*1.9+vec2(T*.035,T*.012))); c*=mix(vec3(1.),vec3(.70,.74,.82),cl*.55); return c; }`,

desire: `
float H(vec2 p){ vec2 q=p*2.1+vec2(.3,-.2); for(int i=1;i<6;i++){float f=float(i); q.x+=.62/f*sin(f*1.55*q.y+T*.16+f*1.7); q.y+=.42/f*cos(f*1.35*q.x-T*.12+f*.9);} return .5+.5*sin(q.x*1.9+q.y*1.3); }
vec3 img(vec2 p){ float e=.0025,h=H(p); vec3 n=normalize(vec3(h-H(p+vec2(e,0)),h-H(p+vec2(0,e)),e*4.2)); vec2 lp=vec2(-.12+.14*sin(T*.21),.16+.06*cos(T*.17)); vec3 L=normalize(vec3(lp-p,.42));
  float d=max(dot(n,L),0.), s=pow(max(dot(n,normalize(L+vec3(0,0,1))),0.),16.), g=pow(1.-n.z,2.2); float pool=exp(-3.6*dot(p-lp,p-lp));
  vec3 c=vec3(.10,.0,.014)+vec3(.62,.012,.045)*pow(d,1.5); c+=vec3(1.,.30,.22)*s*.62+vec3(.95,.10,.13)*g*.30*d; c*=.05+1.5*pool; c*=.75+.5*smoothstep(.0,.9,h); return c/(1.+c*.12); }`,

dream: `
float fl(vec3 p){ return p.y+.75-.42*fb(p.xz*.75+vec2(T*.05,T*.02))-.10*fb(p.xz*3.+T*.04); }
float arch(vec3 p){ p-=vec3(.42,.02,-2.3); p.xz*=rot(.45); vec3 q=abs(p)-vec3(.46,.85,.10); float b=length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-.015; float hole=min(max(abs(p.x)-.29,abs(p.y+.35)-.60),length(p.xy-vec2(0,.25))-.29); return max(b,-hole); }
vec3 bc(int i){ float f=float(i); return i==0?vec3(-.52,.42+.05*sin(T*.4),-1.7):i==1?vec3(.02,.98+.04*sin(T*.5+1.),-2.7):i==2?vec3(-.18,-.12+.04*sin(T*.45+2.),-1.0):vec3(.40,-.02+.05*sin(T*.38+3.),-2.35); }
float br(int i){return i==0?.27:i==1?.13:i==2?.085:.17;}
float bl(vec3 p){ float d=9.; for(int i=0;i<4;i++) d=min(d,length(p-bc(i))-br(i)); return d; }
vec3 sky(vec3 d){ float y=d.y; vec3 c=mix(vec3(1.,.80,.72),vec3(.80,.66,.90),smoothstep(-.05,.42,y)); c=mix(c,vec3(.45,.47,.82),smoothstep(.35,.95,y)); vec3 m=normalize(vec3(-.17,.36,-1.)); float s=dot(normalize(d),m); c+=vec3(1.,.93,.86)*(.75*smoothstep(.9895,.9905,s)+.22*pow(max(s,0.),30.)); c+=.10*fb(d.xy*4.+T*.02)*vec3(1.,.8,.9); return c; }
vec3 img(vec2 p){ vec3 ro=vec3(0,.25,1.2),rd=normalize(vec3(p.x,p.y+.03,-.95)); float t=.3; int m=0; for(int i=0;i<90;i++){ vec3 q=ro+rd*t; float a=fl(q)*.6,b=bl(q),c=arch(q); float d=min(a,min(b,c)); if(d<.0025*t){m=d==a?1:d==b?2:3;break;} t+=d*.9; if(t>14.)break; }
  vec3 sk=sky(rd); if(m==0) return sk; vec3 q=ro+rd*t; vec2 e=vec2(.004,-.004); vec3 n;
  #define G(F) normalize(e.xyy*F(q+e.xyy)+e.yyx*F(q+e.yyx)+e.yxy*F(q+e.yxy)+e.xxx*F(q+e.xxx))
  n=m==1?G(fl):m==2?G(bl):G(arch); vec3 L=normalize(vec3(-.35,.55,-.45)); float d=max(dot(n,L)*.5+.5,0.); vec3 c;
  if(m==1){ c=mix(vec3(.66,.52,.80),vec3(1.,.90,.88),pow(d,1.6)); float sh=smoothstep(0.,.35,min(bl(q+vec3(0,.12,0)),arch(q+vec3(0,.1,0)))); c*=mix(.80,1.,sh); }
  else if(m==2){ float f=pow(1.-max(dot(n,-rd),0.),2.); vec3 ir=.5+.5*cos(6.28*(f*1.1+n.y*.35+vec3(0.,.33,.67)+T*.03)); c=mix(sky(reflect(rd,n)),ir,.42)*(.62+.5*d); c+=pow(max(dot(reflect(rd,n),L),0.),60.)*.9; }
  else c=mix(vec3(.80,.42,.52),vec3(1.,.76,.70),pow(d,1.3)); 
  return mix(c,sk,1.-exp(-max(t-1.2,0.)*.16)); }`,

noble: `
vec3 img(vec2 p){ p-=vec2(0,.04); float r=length(p),a=atan(p.y,p.x); float w=.0215; float ring=floor(r/w); float n=max(6.,floor(6.2832*(ring+.5)*.98)); float sg=a/6.2832*n+h1(vec2(ring,1.))*1.; vec2 id=vec2(ring,mod(floor(sg),n)); vec2 f=vec2(fract(r/w),fract(sg));
  vec2 j=h2(id+3.)-.5; vec2 g=abs(f-.5+j*.06)-(.42+.05*(h2(id+8.)-.5)); float tile=smoothstep(.05,-.02,max(g.x,g.y));
  vec2 tl=(h2(id)-.5)*1.15; vec3 nn=normalize(vec3(tl,1.)); float th=(id.y+.5)/n*6.2832; nn.xy=rot(-th*0.)*nn.xy; vec3 L=normalize(vec3(.75*sin(T*.32),.55*cos(T*.23)+.15,.72)); vec3 hv=normalize(L-normalize(vec3(p,-1.6))); float s=pow(max(dot(nn,hv),0.),26.);
  float arms=.5+.5*cos(a*8.+.0); float star=smoothstep(.02,-.01,r-(.105+.085*pow(arms,1.6))); float band=step(17.,ring)*step(ring,18.)+step(21.,ring)*step(ring,21.); float dotb=step(19.,ring)*step(ring,20.)*step(.5,fract(floor(sg)/4.));
  vec3 gold=vec3(.80,.52,.13); vec3 lap=vec3(.045,.10,.36), rub=vec3(.42,.03,.05), mal=vec3(.03,.27,.21); vec3 b=gold; if(star>.5) b=ring<3.?rub:mix(lap,vec3(.06,.18,.52),h1(id)); if(band>.5) b=lap; if(dotb>.5) b=mix(rub,mal,step(.5,h1(floor(id/vec2(9.,4.))))); 
  bool au=b==gold; b*=.62+.62*h1(id+4.); vec3 c=b*(.22+.55*max(dot(nn,L),0.))+(au?vec3(1.,.82,.42)*1.75:vec3(.65,.72,.9)*.55)*s; c+=(au?vec3(1.,.72,.3):b)*.10; c*=.86+.28*n2(p*240.)*.6;
  c=mix(vec3(.055,.035,.02),c,tile); c*=1.12-.75*smoothstep(.25,.75,r); c+=vec3(1.,.75,.35)*.10*exp(-r*r*16.); return c; }`,

memory: `
float leaf(vec2 p,float s,float bl,float sd){ float m=0.; vec2 g=p*s,i=floor(g),f=fract(g); for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){ vec2 c=vec2(x,y),id=i+c+sd; if(h1(id+4.)>.74)continue; vec2 q=f-c-h2(id); float a=6.28*h1(id+1.)+.35*sin(T*.9+id.x*1.3+id.y); q=rot(a)*q; float w=.17*(1.-pow(min(abs(q.x)/.46,1.),2.)); m=max(m,smoothstep(bl,-bl,abs(q.y)-w)*step(abs(q.x),.46)); } return m; }
vec3 img(vec2 p){ vec2 w=p+vec2(.0,.0); vec2 q=vec2(w.x+w.y*.38,w.y-w.x*.10); q-=vec2(.03,.02); float bx=.235,by=.36,sf=.020; float win=smoothstep(sf,-sf,abs(q.x)-bx)*smoothstep(sf,-sf,abs(q.y)-by); win*=1.-.92*smoothstep(.014+.012,.014-.006,abs(q.x)); win*=1.-.92*smoothstep(.013+.012,.013-.006,abs(q.y-.09));
  vec2 sw=vec2(.020*sin(T*.55)+.010*sin(T*1.3+1.),.012*cos(T*.47)); float l1=leaf(rot(.4)*(p+sw),4.6,.07,3.),l2=leaf(rot(-.7)*(p+sw*1.8+.3),7.5,.13,11.); float gust=smoothstep(.30,.62,fb(p*2.1+vec2(1.7,T*.05))); float sh=clamp(l1*.82+l2*.62,0.,1.)*mix(.55,1.,gust);
  vec3 wall=mix(vec3(.44,.325,.265),vec3(.54,.41,.33),fb(p*3.)); wall*=.95+.08*n2(p*160.); float li=win*(1.-sh*.90); vec3 c=wall*(.62+.18*p.y)+vec3(1.02,.74,.42)*li*.72*(.86+.2*fb(p*2.+9.)); c+=vec3(.95,.55,.28)*.10*exp(-5.*dot(p-vec2(.05,.05),p-vec2(.05,.05)));
  for(int i=0;i<16;i++){ float f=float(i); vec2 d=vec2(fract(h1(vec2(f,1.))+T*.006*(1.+h1(vec2(f,2.))))-.5,fract(h1(vec2(f,3.))+T*.010+.03*sin(T*.3+f))-.5)*vec2(.85,1.); c+=vec3(1.,.85,.6)*.42*smoothstep(.0042,.0008,length(p-d))*win*(.5+.5*sin(T*.8+f*2.)); }
  c=mix(c,vec3(1.,.50,.25),.16*smoothstep(.1,.75,p.x+p.y*.4+.12*sin(T*.2))); c*=1.06-.85*dot(p,p); return pow(c,vec3(.94)); }`,

fresh: `
vec3 sl(vec2 p,float R0,out float al){ float r=length(p)/R0,a=atan(p.y,p.x); al=smoothstep(1.005,.99,r); float n=10.,s=a/6.2832*n; float id=floor(s),f=abs(fract(s)-.5); float mem=smoothstep(.47,.44+.03*r,f+.012/max(r,.08)*.35); 
  float pulp=fb(vec2(a*16.+id*7.,r*3.2-id))*.6+.4*n2(vec2(a*46.,r*9.)); vec3 c=mix(vec3(1.,.42,.02),vec3(1.,.74,.16),pulp); c+=.28*vec3(1.,.8,.3)*smoothstep(.62,.95,n2(vec2(a*60.,r*7.))); c*=.86+.4*(1.-r*.7);
  vec3 pith=vec3(1.,.93,.72); c=mix(pith,c,mem*smoothstep(.07,.12,r)*smoothstep(.885,.86,r)); c=mix(c,vec3(1.,.55,.03),smoothstep(.935,.955,r)); return c; }
vec3 img(vec2 p){ vec3 c=mix(vec3(.98,.86,.10),vec3(1.,.95,.42),smoothstep(-.5,.5,p.y)); c=mix(c,vec3(.70,.90,.16),smoothstep(.1,.9,length(p-vec2(.4,-.5))<.0?1.:1.-length(p-vec2(.42,-.52)))*.65); vec2 of=vec2(0); vec3 bub=vec3(0); float ring=0.;
  for(int L=0;L<3;L++){ float s=L==0?5.:L==1?9.:16.; vec2 g=p*s+vec2(sin(p.y*5.+T*.7+float(L))*.18,-T*(.55+.28*float(L))*s*.09); vec2 i=floor(g),f=fract(g); if(h1(i+float(L)*19.)<.42){ vec2 q=f-.5-(h2(i)-.5)*.42; float r=.10+.22*h1(i+6.); float d=length(q)/r; if(d<1.){ float z=sqrt(1.-d*d); of=-q/s*1.7*(1.-z); ring=smoothstep(.72,1.,d)*smoothstep(1.,.96,d); bub=vec3(1.)*(smoothstep(.22,.08,length(q/r-vec2(-.42,.45)))+.4*smoothstep(.16,.05,length(q/r-vec2(.42,-.42)))); } } }
  vec2 q=p+of; float al,al2; vec2 o1=vec2(-.10,.05); vec3 s1=sl(rot(T*.05)*(q-o1),.315,al); vec2 o2=vec2(.29,-.36); vec3 s2=sl(rot(-T*.07+1.)*(q-o2),.20,al2); float sd=smoothstep(.36,.26,length(q-o1-vec2(.022,-.03))); c=mix(c,c*vec3(.86,.62,.25),sd*.55); c=mix(c,s1*1.06,al); float sd2=smoothstep(.235,.165,length(q-o2-vec2(.018,-.024))); c=mix(c,c*vec3(.86,.62,.25),sd2*.55); c=mix(c,s2*1.06,al2);
  c=mix(c,c*1.12+.05,step(.0001,length(of))); c+=ring*vec3(1.,1.,.85)*.42+bub*.85; return c; }`,

awe: `
float pk(float x){ float s=1.-abs(sin(x)); return s*s*(1.4-.4*s); }
float wv(vec2 p,float i){ float x=p.x+.018*sin(p.x*21.+T*.6+i); return .016*(1.+i*.55)*(pk(x*(9.5-i*.75)+T*(.34+.03*i)+i*2.1)+.45*pk(x*(21.-i*1.6)-T*.42+i*4.)-.55) + .030*(1.+i*.5)*(fb(vec2(p.x*(3.4-i*.2)+i*7.+T*.10,i*3.+T*.07))-.5); }
vec3 img(vec2 p){ vec2 c0=vec2(.07,.13); vec2 q=p-c0; float r=length(q),a=atan(q.y,q.x); float sw=a+1.7*exp(-r*2.2)-T*.035+r*2.4; vec2 u=vec2(cos(sw),sin(sw))*r; float f=fb(u*3.4+vec2(T*.02,0)),g=fb(u*8.+f*2.5+3.); float sk=.5*smoothstep(PI-.7,PI,abs(a)),s2=sw-sign(a)*2.*PI; float st=mix(n2(vec2(sw*3.2+f*2.,r*58.)),n2(vec2(s2*3.2+f*2.,r*58.)),sk)*.55+mix(n2(vec2(sw*7.+g*2.,r*120.+f*9.)),n2(vec2(s2*7.+g*2.,r*120.+f*9.)),sk)*.45;
  vec3 c=mix(vec3(1.,.93,.70),vec3(.86,.66,.36),smoothstep(.02,.26,r+f*.12-.05)); c=mix(c,vec3(.36,.37,.41),smoothstep(.15,.50,r+(g-.5)*.42)); c=mix(c,vec3(.12,.14,.19),smoothstep(.34,.80,r+(f-.5)*.6)); c*=.78+.44*st; c=mix(c,vec3(.95,.90,.80),.35*smoothstep(.60,.85,g+st*.25)*smoothstep(.7,.2,r)); c+=vec3(1.,.88,.58)*.75*exp(-r*r*90.);
  float hz=-.085; for(int k=0;k<8;k++){ float i=float(k); float y=hz-.004-.0085*i*i*.95-.012*i+wv(p,i)*(.35+i*.20); float d=y-p.y; if(d>0.){ vec3 s=mix(vec3(.34,.36,.35),vec3(.055,.085,.105),i/7.); float refl=exp(-pow((p.x-c0.x-.03*sin(p.y*60.+T))/(.05+.06*i*.5),2.)); s+=vec3(.95,.72,.36)*refl*(.42-.04*i); float tx=n2(vec2(p.x*46.+i*9.,d*150.-T*.5))*.6+n2(vec2(p.x*120.,d*320.))*.4; s*=.62+.72*tx; float foam=exp(-d*(120.-i*9.))*smoothstep(.45,.80,n2(vec2(p.x*22.+i*5.+T*.5,i*3.+T*.25))+.25*wv(p,i)*30./(1.+i)); s=mix(s,vec3(.90,.88,.82),foam*.85); c=s; } 
    if(k==2){ vec2 b=p-vec2(-.17,hz-.03+wv(vec2(-.17,0),2.)*.75); b=rot(.16*sin(T*.7))*b; float hull=smoothstep(.0015,-.0015,max(abs(b.x)-.024+b.y*-.35,abs(b.y+.004)-.0055)); float mast=smoothstep(.0012,-.0004,max(abs(b.x+.001)-.0009,abs(b.y-.022)-.022)); float sail=smoothstep(.0012,-.0008,max(max(b.x-.016+b.y*.33,-b.x+.001),max(b.y-.040,.006-b.y))); c=mix(c,vec3(.05,.045,.05),max(hull,mast)); c=mix(c,vec3(.55,.45,.33),sail*.9); } }
  c*=1.08-.62*dot(p,p); return c; }`,

lonely: DROPS + `
vec3 city(vec2 p,float bl){ vec3 c=mix(vec3(.010,.020,.050),vec3(.035,.065,.135),smoothstep(-.6,.4,p.y+.2)); for(int i=0;i<26;i++){ float f=float(i); vec2 q=vec2(h1(vec2(f,1.))-.5,pow(h1(vec2(f,2.)),1.5)*.62-.42)*vec2(1.05,1.); float r=(.016+.034*h1(vec2(f,3.)))*(.35+bl); float k=h1(vec2(f,5.)); vec3 k3=k<.5?vec3(.20,.42,.95):k<.78?vec3(.12,.70,.85):vec3(1.,.42,.16); float tw=.65+.35*sin(T*(.2+k*.4)+f); float d=length(p-q); c+=k3*tw*(.46*smoothstep(r,r*(1.-.55*bl),d)+.10*exp(-d*d/(r*r*5.))); }
  vec2 w=abs(p-vec2(.085,.155))-vec2(.030,.043); float d=length(max(w+.010,0.))+min(max(w.x,w.y)+.010,0.)-.010; float lit=smoothstep(.010*bl+.0015,-.006*bl-.001,d); lit*=1.-.55*smoothstep(.004+.004*bl,.0015,abs(p.x-.085)); c+=vec3(1.,.63,.24)*(1.05*lit*(.8+.3*smoothstep(.10,.20,p.y))+.30*exp(-max(d,0.)*13.)); return c; }
vec3 img(vec2 p){ vec3 c=city(p,1.)*.92+vec3(.016,.024,.040); c+=.020*fb(p*7.); 
  for(int k=0;k<2;k++){ float s=k==0?30.:12.; vec4 d=drops(p,s,float(k)*13.+40.,k==0?.26:.20,0.); if(d.z>0.){ vec3 q=city(-d.xy*.42+vec2(p.x*.25,.02),.35)*1.15; q*=.55+.55*d.z; q+=.20*smoothstep(.24,.08,length(d.xy-vec2(-.35,.45))); c=mix(c,q,smoothstep(0.,.35,d.z)); } }
  for(int k=0;k<2;k++){ float s=k==0?6.:9.; vec2 g=vec2(p.x*s,0.); float i=floor(g.x); float sp=.045+.075*h1(vec2(i,k+2)),ph=h1(vec2(i,k+7))*1.7; float yy=.62-mod(T*sp+ph,1.7); float wob=.16*sin(p.y*14.+i*3.)+.07*sin(p.y*37.+i); float x=(fract(g.x)-.5-wob*.6-(h1(vec2(i,9.))-.5)*.4)/s; vec2 q=vec2(x,p.y-yy); float R0=.0135-.003*float(k); vec2 e=q/vec2(R0,R0*(q.y>0.?1.9:1.1)); float d=length(e); float tr=smoothstep(R0*.62,R0*.25,abs(x))*step(0.,q.y)*exp(-q.y*3.2); c=mix(c,city(p+vec2(x*7.,0.),.45)*1.05,tr*.62); if(d<1.){ float z=sqrt(1.-d*d); vec3 b=city(-e*.42+vec2(p.x*.2,.03),.3)*1.25*(.5+.6*z); b+=.45*smoothstep(.26,.08,length(e-vec2(-.35,.5))); c=mix(c,b,smoothstep(0.,.3,z)); } }
  c*=1.05-.7*dot(p,p); return c*1.18; }`,

joy: `
float shp(vec2 p,float k,float s){ float r=length(p)/s,a=atan(p.y,p.x); if(k<.36){ float y=p.y/s; float w=.50*(1.-y*y)*(.72+.42*cos(y*13.)); return (abs(p.x/s)-max(w,.05))*s*.55+step(1.,abs(y))*9.; } if(k<.62){ float R0=.52+.40*pow(abs(cos(a*2.5)),.7); return (r-R0)*s*.8; } if(k<.82){ float R0=.60+.13*sin(a*3.+1.)+.09*sin(a*2.); return (r-R0)*s; } vec2 q=p/s; q.y+=.28*sin(q.x*4.4); return (max(abs(q.y)-.17,abs(q.x)-1.))*s*.8; }
vec3 pal(float i){ i=mod(i,8.); return i<1.?vec3(.95,.24,.17):i<2.?vec3(.05,.27,.72):i<3.?vec3(1.,.76,.10):i<4.?vec3(.02,.52,.36):i<5.?vec3(.97,.52,.68):i<6.?vec3(.98,.95,.88):i<7.?vec3(.98,.47,.10):vec3(.10,.12,.16); }
vec3 img(vec2 p){ float bt=T*1.05,b=floor(bt),fr=fract(bt); float pop=exp(-fr*5.); vec2 g=vec2(floor((p.x+.4)/.2667),floor((p.y+.5)/.3334)); float ci=mod(g.x*2.+g.y*3.+floor(b/8.),8.); vec3 bgc=pal(ci==7.?5.:ci); vec3 c=bgc; 
  for(int i=0;i<13;i++){ float f=float(i); vec2 r=h2(vec2(f,2.)); vec2 o=vec2((mod(f,3.)-1.)*.262,(floor(f/3.)-1.62)*.268)+(r-.5)*.085; o+=.012*vec2(sin(T*.8+f),cos(T*.7+f*2.)); float dir=mod(f,2.)*2.-1.; float turn=(b+smoothstep(0.,.35,fr))*.392*dir+f*1.7; float s=(.098+.050*h1(vec2(f,6.)))*(1.+.13*pop*step(.35,h1(vec2(f,b)))); float k=h1(vec2(f,8.)); 
    vec2 q=rot(turn)*(p-o); float d=shp(q,k,s)+.0022*(n2(p*70.)-.5); vec2 q2=rot(turn)*(p-o-vec2(.0075,-.0095)); float ds=shp(q2,k,s); c*=1.-.30*smoothstep(.008,-.006,ds); vec3 col=pal(f*3.+2.); vec2 gg=vec2(floor((o.x+.4)/.2667),floor((o.y+.5)/.3334)); float cg=mod(gg.x*2.+gg.y*3.+floor(b/8.),8.); if(length(col-pal(cg==7.?5.:cg))<.28) col=pal(f*3.+4.); c=mix(c,col,smoothstep(.0014,-.0014,d)); }
  c*=.945+.09*fb(p*38.); return c; }`,

ink: `
float rg(float x,float s){ float v=0.,a=.5; for(int i=0;i<6;i++){ v+=a*(1.-abs(2.*n2(vec2(x,s))-1.)); x=x*2.07+3.7; s+=5.3; a*=.5; } return v; }
vec3 img(vec2 p){ vec3 pa=vec3(.925,.895,.825)*(.965+.05*fb(p*vec2(5.,60.))+.035*n2(p*260.)); vec3 c=pa; vec2 su=p-vec2(.185,.265); float sr=length(su); c=mix(c,vec3(.80,.24,.15),smoothstep(.040,.036,sr+.0022*n2(p*130.))*.86*(.86+.2*fb(p*60.)));
  for(int k=0;k<5;k++){ float i=float(k); float x=p.x*(1.15+i*.28)+i*7.3+T*.0035*(i+1.); float h=.205-i*.108+(.30-.012*i)*(rg(x,i*3.1)-.62)*(.62+.38*sin(p.x*3.1+i*2.4+.8)); float d=h-p.y; float ed=smoothstep(-.0012,.0022+.004*n2(p*150.),d); float mist=fb(vec2(p.x*2.2+T*.022*(1.+i*.3)+i*3.,p.y*5.-T*.006+i)); float fall=exp(-d*(7.5-i*.55))*smoothstep(1.02,.30,mist*1.15+d*1.15); float tex=.70+.55*fb(vec2(p.x*36.+d*26.,p.y*20.+d*60.)+i*3.); vec3 ik=mix(vec3(.50,.54,.55),vec3(.085,.095,.105),i/4.); c=mix(c,ik,clamp(ed*fall*tex*(.62+.10*i),0.,.96)); }
  float wy=-.335; vec2 b=p-vec2(-.13+.012*sin(T*.05),wy); b=rot(.03*sin(T*.4))*b; float hl=smoothstep(.0016,-.0008,abs(b.y+.004-b.x*b.x*3.2)-.0042*(1.-pow(min(abs(b.x)/.047,1.),2.))); hl*=step(abs(b.x),.047); float mn=smoothstep(.0014,-.0006,length((b-vec2(.006,.014))*vec2(1.5,1.))-.0085); mn=max(mn,smoothstep(.0012,-.0006,max(abs(b.x-.006)-.010+(b.y-.022)*.9,abs(b.y-.0245)-.0035))); float pl=smoothstep(.0011,.0002,abs(b.x-.020-b.y*.42)); pl*=step(-.018,b.y)*step(b.y,.050); c=mix(c,vec3(.09,.10,.11),max(max(hl,mn),pl*.8)*.93);
  float rp=smoothstep(.55,.95,n2(vec2(p.x*9.+T*.08,p.y*150.)))*smoothstep(wy+.02,wy-.06,p.y)*exp(-pow((p.x+.13)*4.,2.)); c=mix(c,vec3(.35,.38,.39),rp*.42); return c; }`,

flutter: `
vec3 img(vec2 p){ vec3 c=mix(vec3(.98,.70,.70),vec3(1.,.90,.84),smoothstep(-.5,.5,p.y+p.x*.3)); vec2 lp=vec2(.16,.24); float hb=mod(T,1.15)/1.15; float pu=exp(-hb*9.)+.7*exp(-pow((hb-.24)*13.,2.)); c+=vec3(1.,.86,.62)*(.36+.09*pu)*exp(-5.5*dot(p-lp,p-lp)); c=mix(c,vec3(.72,.80,.62),.40*smoothstep(.45,.75,fb(p*2.6+vec2(3.,T*.015)))*smoothstep(.5,-.4,p.y));
  for(int i=0;i<16;i++){ float f=float(i); vec2 q=vec2(h1(vec2(f,1.))-.5,h1(vec2(f,2.))-.5)*vec2(1.,1.15)+.012*vec2(sin(T*.3+f),cos(T*.24+f)); float r=.030+.062*h1(vec2(f,3.)); float d=length(p-q); c+=mix(vec3(1.,.80,.70),vec3(1.,.95,.80),h1(vec2(f,4.)))*.105*smoothstep(r,r*.90,d)*(.65+.5*smoothstep(r*.6,r,d)); }
  for(int L=0;L<4;L++){ float s=L==0?9.:L==1?6.2:L==2?4.1:2.2; float bl=L==0?.05:L==1?.03:L==2?.018:.26; vec2 g=p*s; g.x+=.42*sin(p.y*2.4+T*.45+float(L)*2.)+T*.10; g.y+=T*(.16+.05*float(L))*s*.20; vec2 i0=floor(g); for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){ vec2 id=i0+vec2(x,y)+float(L)*37.; if(h1(id)>(L==3?.16:.30))continue; vec2 q=g-i0-vec2(x,y)-.2-.6*h2(id); float a=6.28*h1(id+1.)+T*(.5+h1(id+2.))*(h1(id+3.)>.5?1.:-1.); q=rot(a)*q; float fo=.30+.70*abs(cos(T*(.7+h1(id+4.))+6.28*h1(id+5.))); q.y/=fo; float sz=.17+.09*h1(id+6.); vec2 u=q/sz; float w=.60*sqrt(max(0.,1.-u.x*u.x))*(1.-.30*u.x); float notch=.24*exp(-pow(u.y*5.,2.)); float d=max(abs(u.y)-w,u.x-(.95-notch)); float m=smoothstep(bl,-bl,d)*step(abs(u.x),1.); vec3 pc=mix(vec3(.93,.40,.47),vec3(1.,.84,.82),smoothstep(-1.,.8,u.x)+.12*sin(u.y*16.)*.3); pc=mix(pc,vec3(1.,.96,.90),.40*(1.-fo)+.22*max(dot(normalize(lp-p),vec2(.6,.8)),0.)); c=mix(c,pc,m*(L==3?.62:.95)); } }
  return c; }`,

rush: `
vec3 img(vec2 p){ vec2 vp=vec2(.02+.010*sin(T*2.1),.055+.006*sin(T*3.3)); vec2 q=p-vp; float r=length(q),a=atan(q.y,q.x); float lr=log(r+.004); vec3 c=mix(vec3(.03,.035,.055),vec3(.006,.008,.016),smoothstep(0.,.6,r)); c+=vec3(1.,.50,.24)*.35*exp(-r*13.)+vec3(.5,.62,1.)*.10*exp(-r*4.);
  for(int L=0;L<4;L++){ float N=L==0?44.:L==1?76.:L==2?118.:200.; float s=(a/6.28318+.5)*N; float id=floor(s),f=abs(fract(s)-.5)*2.; float h=h1(vec2(id,float(L)*7.)); if(h>.60)continue; float sp=(1.4+2.2*h1(vec2(id,float(L)+3.))); float ph=fract(lr*.32-T*sp*.34+h1(vec2(id,float(L)+9.))); float len=.30+.4*h1(vec2(id,5.)); float st=smoothstep(0.,.03,ph)*smoothstep(len,len*.15,ph); float w=(.32+.5*h1(vec2(id,6.)))*smoothstep(.02,.35,r)+.1; float m=smoothstep(w,w*.25,f)*st*smoothstep(.015,.22,r); float k=h1(vec2(id,float(L)+12.)); vec3 kc=k<.36?vec3(1.,.16,.07):k<.62?vec3(1.,.70,.32):k<.86?vec3(.86,.92,1.):vec3(.18,.42,1.); c+=kc*m*(L==0?1.35:.85)*(.3+1.5*r); }
  float road=smoothstep(-.02,-.10,q.y); float z=.10/max(-q.y,.004); float ln=smoothstep(.055,.02,abs(q.x*z*4.2)-.02)*step(.5,fract(z*1.4+T*3.4)); c+=vec3(1.,.95,.86)*ln*road*.75*smoothstep(.6,.1,z*.18); c=c/(1.+c*.35); c*=1.15-.5*dot(p,p); return c; }`,

hearth: `
float fk(float s){ return .5*n2(vec2(T*2.6,s))+.3*n2(vec2(T*6.1,s+4.))+.2*n2(vec2(T*12.,s+9.)); }
vec3 img(vec2 p){ vec3 li=vec3(0); vec3 c=vec3(0); float amb=0.; for(int i=0;i<3;i++){ vec2 b=i==0?vec2(-.175,-.115):i==1?vec2(.005,.045):vec2(.175,-.185); float f=.80+.40*fk(float(i)*11.); vec2 d=p-b-vec2(0,.06); amb+=f*(.115/(dot(d,d)*7.+.10)); }
  vec3 wall=vec3(.30,.145,.075)*(.80+.34*fb(p*3.6)); wall=mix(wall,vec3(.20,.085,.05),smoothstep(-.30,-.34,p.y)); c=wall*amb*.62;
  for(int i=0;i<3;i++){ float fi=float(i); vec2 b=i==0?vec2(-.175,-.115):i==1?vec2(.005,.045):vec2(.175,-.185); float w=i==1?.046:.041; vec2 q=p-b; float fl=fk(fi*11.); float top=.004*sin(q.x*60.+fi)+.010*pow(q.x/w,2.); float body=smoothstep(.0016,-.0010,abs(q.x)-w)*smoothstep(.0016,-.0010,q.y-top); float dn=-q.y; vec3 wx=mix(vec3(1.,.70,.36),vec3(.52,.24,.12),smoothstep(0.,.17,dn)); wx*=.70+.42*sqrt(max(0.,1.-pow(q.x/w,2.)))+.10*sin(q.x*110.+fi*3.)*smoothstep(.10,.0,dn); wx*=.52+.62*exp(-dn*4.6)*(.85+.4*fl); c=mix(c,wx,body); float pool=smoothstep(.003,-.002,length(q*vec2(1.,3.4)-vec2(0.,.018))-w*.80); c=mix(c,vec3(1.,.80,.46),pool*.75);
    vec2 e=q-vec2(0.,.014); float wk=smoothstep(.0022,.0008,abs(e.x+.0015*sin(e.y*200.)))*step(-.006,e.y)*step(e.y,.019); float y=(e.y-.010)/.118; float sway=(fk(fi*11.+40.)-.5)*.055*max(y,0.)*max(y,0.)*1.4; float x=(e.x-sway)/.0265; float hf=1.02+.16*(fl-.5); float yy=y/hf; float wf=yy>0.&&yy<1.?pow(yy,.42)*pow(1.-yy,.86)*1.92:0.; float d=abs(x)-wf; float fm=smoothstep(.16,-.22,d)*step(0.,yy)*step(yy,1.); vec3 fc=mix(vec3(1.,.55,.13),vec3(1.,.93,.66),smoothstep(.02,-.62,d)); fc=mix(vec3(.18,.30,.95),fc,smoothstep(.02,.22,yy)); fc=mix(fc,vec3(.75,.35,.12),.55*smoothstep(.22,.02,yy)*smoothstep(-.2,-.6,d)); c=mix(c,vec3(.10,.05,.03),wk); c=mix(c,fc*1.15,fm*.96); vec2 g=p-b-vec2(sway*.4,.068); c+=vec3(1.,.55,.20)*(.34+.22*fl)*exp(-dot(g,g)*95.)+vec3(1.,.45,.14)*.13*exp(-dot(g,g)*14.); }
  return c*(1.10-.75*dot(p,p)); }`,

abyss: `
vec4 jl(vec2 p,vec2 c,float s,float sd){ vec2 q=(p-c)/s; q=rot(.22*sin(T*.22+sd))*q; float cyc=T*.75+sd; float pu=.5+.5*sin(cyc); pu=pu*pu; float W=1.*(1.-.17*pu),Hh=.80*(1.+.16*pu); vec3 col=vec3(0); float al=0.; vec2 e=vec2(q.x/W,q.y/Hh); float r=length(e); float rim=-.10+.055*cos(e.x*19.)*(.6+.4*pu); float bell=smoothstep(1.01,.985,r)*smoothstep(rim-.03,rim+.03,q.y);
  vec3 k1=vec3(.42,.72,1.),k2=vec3(.93,.45,.95); if(bell>0.){ float f=pow(r,3.2); float ribs=.5+.5*cos(atan(e.x,e.y+.35)*26.); vec3 b=mix(k1*.16,mix(k2,k1,e.y*.8+.3),f*.92); b+=k2*.30*exp(-pow((r-.55)/.13,2.))*ribs; b+=k1*.28*ribs*f; b+=vec3(1.,.85,1.)*.42*exp(-dot(e-vec2(0.,.12),e-vec2(0.,.12))*17.); b+=k1*.75*exp(-pow((q.y-rim)/.035,2.)); col+=b*bell; al=bell*(.30+.55*f); }
  if(q.y<.05){ float dy=-q.y; for(int i=0;i<13;i++){ float f=float(i); float x0=(f/12.-.5)*1.72*W; float ln=1.5+1.6*h1(vec2(f,sd)); float wv=.10*sin(dy*3.1-T*1.25+f*.8+sd)*min(dy,1.4)+.045*sin(dy*7.-T*2.+f*2.)*min(dy,1.); float x=q.x-x0*(1.-.24*min(dy,1.8))-wv; float m=exp(-pow(x/.0125,2.))*smoothstep(ln,ln*.1,dy); col+=mix(k1,k2,h1(vec2(f,sd+2.)))*m*.52; }
    for(int i=0;i<4;i++){ float f=float(i); float x0=(f/3.-.5)*.52; float wv=.13*sin(dy*2.3-T*.95+f*1.6+sd)*min(dy,1.5)+.05*sin(dy*8.+f-T*1.4); float x=q.x-x0-wv; float w=.075*(1.-dy/2.2)*(.7+.5*n2(vec2(dy*9.-T*.6,f+sd))); if(dy<2.2) col+=mix(k2,vec3(1.,.8,.95),.35)*smoothstep(w,w*.1,abs(x))*.24*smoothstep(2.2,.3,dy); } }
  col+=mix(k1,k2,.5)*.17*exp(-dot(q-vec2(0.,.1),q-vec2(0.,.1))*1.5); return vec4(col,al); }
vec3 img(vec2 p){ vec3 c=mix(vec3(.008,.010,.045),vec3(.030,.055,.18),smoothstep(-.6,.6,p.y)); c+=vec3(.05,.11,.26)*.7*pow(max(0.,fb(vec2(p.x*3.+p.y*1.1,T*.04))-.30),1.5)*smoothstep(-.3,.6,p.y)*2.; for(int i=0;i<34;i++){ float f=float(i); vec2 q=vec2(fract(h1(vec2(f,1.))+.02*sin(T*.2+f))-.5,fract(h1(vec2(f,2.))+T*.006*(1.+h1(vec2(f,3.))))-.5)*vec2(.95,1.1); float r=.0011+.0024*h1(vec2(f,4.)); c+=vec3(.55,.78,1.)*.6*smoothstep(r*1.7,r*.2,length(p-q))*(.4+.6*sin(T*.7+f*3.)); }
  vec4 a=jl(p,vec2(.235+.012*sin(T*.18),.26+.02*sin(T*.15)),.070,4.); c=c*(1.-a.a*.4)+a.rgb*.42; a=jl(p,vec2(-.215,-.115+.02*sin(T*.19+2.)),.052,8.); c=c*(1.-a.a*.4)+a.rgb*.34; a=jl(p,vec2(-.035+.015*sin(T*.13),.135+.022*sin(T*.75-.8)),.178,1.); c=c*(1.-a.a*.55)+a.rgb*.95; return c/(1.+c*.22); }`,

relief: `
float fd(vec2 p,vec2 c,vec2 h,float s){ vec2 q=abs(p-c)-h; q+=.020*(vec2(fb(p*vec2(7.,16.)+s),fb(p*vec2(16.,7.)+s+4.))-.5)+.006*(vec2(n2(p*70.+s),n2(p*70.+s+9.))-.5); return smoothstep(.030,-.034,max(q.x,q.y)); }
vec3 img(vec2 p){ float b=.5+.5*sin(T*.22),b2=.5+.5*sin(T*.17+1.4); vec3 g=mix(vec3(.965,.925,.86),vec3(.985,.95,.885),fb(p*3.)); vec3 c=g*(.985+.025*n2(p*180.)); float t1=.70+.45*fb(p*vec2(3.,9.)+vec2(T*.012,0.)),t2=.70+.45*fb(p*vec2(3.5,10.)+vec2(5.-T*.010,2.)),t3=.70+.45*fb(p*vec2(3.,8.)+vec2(9.,T*.012));
  vec3 a1=mix(vec3(.985,.66,.45),vec3(1.,.76,.52),b), a2=mix(vec3(1.,.90,.66),vec3(1.,.95,.78),b2), a3=mix(vec3(.55,.74,.86),vec3(.66,.82,.90),b); float m1=fd(p,vec2(0.,.285+.008*b),vec2(.312,.130),1.),m2=fd(p,vec2(0.,.075+.012*b2),vec2(.318,.052+.022*b2),5.),m3=fd(p,vec2(0.,-.230),vec2(.308,.195-.010*b2),9.); c=mix(c,a1*(.90+.14*t1),m1*.92*min(1.,t1+.12)); c=mix(c,a2*(.94+.10*t2),m2*.92*min(1.,t2+.14)); c=mix(c,a3*(.90+.14*t3),m3*.92*min(1.,t3+.12)); c+=vec3(1.,.94,.80)*.10*(.5+.5*b)*exp(-9.*pow(p.y-.075,2.)); c*=.985+.03*fb(p*vec2(120.,30.)); return c; }`
};

export const MOODS = Object.keys(SRC);

export function createMoods() {
  const canvas = document.createElement("canvas"), gl = canvas.getContext("webgl2", { preserveDrawingBuffer: true, antialias: false }); if (!gl) return null;
  const vs = gl.createShader(gl.VERTEX_SHADER); gl.shaderSource(vs, "#version 300 es\nin vec2 p; void main(){gl_Position=vec4(p,0.,1.);}"); gl.compileShader(vs);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  const P = {};
  const prog = id => { if (P[id]) return P[id]; const f = gl.createShader(gl.FRAGMENT_SHADER); gl.shaderSource(f, HEAD + SRC[id] + TAIL); gl.compileShader(f); if (!gl.getShaderParameter(f, gl.COMPILE_STATUS)) throw Error(id + ": " + gl.getShaderInfoLog(f));
    const p = gl.createProgram(); gl.attachShader(p, vs); gl.attachShader(p, f); gl.bindAttribLocation(p, 0, "p"); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw Error(id + ": " + gl.getProgramInfoLog(p));
    return P[id] = { p, u: Object.fromEntries(["R", "T", "warm", "deep"].map(k => [k, gl.getUniformLocation(p, k)])) }; };
  return { canvas, draw(cv, id, t, w, h, o = {}) {
    const g = prog(id), q = o.quality || 1, rw = Math.max(2, Math.round(w * q)), rh = Math.max(2, Math.round(h * q)); if (canvas.width !== rw || canvas.height !== rh) { canvas.width = rw; canvas.height = rh; }
    gl.viewport(0, 0, rw, rh); gl.useProgram(g.p); gl.uniform2f(g.u.R, rw, rh); gl.uniform1f(g.u.T, t); gl.uniform1f(g.u.warm, o.warm || 0); gl.uniform1f(g.u.deep, o.deep ?? .5); gl.drawArrays(gl.TRIANGLES, 0, 3);
    if (!o.alpha && (cv.width !== w || cv.height !== h)) { cv.width = w; cv.height = h; } const c = cv.getContext("2d"); c.globalAlpha = o.alpha ?? 1; c.drawImage(canvas, 0, 0, w, h); c.globalAlpha = 1; } };
}
