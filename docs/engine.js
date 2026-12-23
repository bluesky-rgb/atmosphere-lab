// 氛围引擎：把一组旋钮渲染成画面。用法见 README。
const VS = `#version 300 es
in vec2 p; void main(){ gl_Position = vec4(p,0.,1.); }`;

const FS = `#version 300 es
precision highp float;
out vec4 O;
uniform vec2 R; uniform int kind, AA; uniform float seed;
uniform float size,x,y,horizon,az,el,soft,fill,contrast,melt,pool,glow,land,sat,grain,ink;
uniform float T,tilt,turn,gloss,boil,matte;
uniform vec3 cSky,cLow,cGround,cA,cB,cLight,cInk;
const float F=.8;
float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
  return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
  return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),
             mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fb(vec2 p){return .5*n2(p)+.3*n2(p*2.1+7.)+.2*n2(p*4.3+3.);}
float smin(float a,float b,float k){float h=clamp(.5+.5*(b-a)/k,0.,1.);return mix(b,a,h)-k*h*(1.-h);}
float cap(vec3 p,vec3 a,vec3 b,float r){vec3 q=p-a,d=b-a;return length(q-d*clamp(dot(q,d)/dot(d,d),0.,1.))-r;}
float rbox(vec3 p,vec3 b,float r){vec3 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-r;}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}
float objH(){return kind==0?3.0:kind==1?2.3:3.0;}
// 返回 (距离, 材质)：0 表皮 1 梗/盖 2 叶
vec2 map(vec3 p){
  p.y+=1.; p.xy=rot(tilt)*p.xy; p.y-=1.; p.xz=rot(turn)*p.xz;
  if(kind==0){
    vec3 q=p; q.x-=.10*max(p.y,0.)*p.y*.5;
    float body=smin(length((q+vec3(0,.05,0))*vec3(1.,1.05,1.))-1.,length(q-vec3(0,1.08,0))-.50,.85);
    body+=.10*exp(-9.*length(q.xz))*smoothstep(1.2,1.6,q.y);
    float stem=cap(p,vec3(.12,1.5,0),vec3(.32,2.02,.02),.045);
    vec3 l=p-vec3(.74,2.02,.04); l.xy=rot(.35)*l.xy; l.yz=rot(.95)*l.yz; l.y-=.18*l.x*l.x-.05;
    float w=.27*(1.-pow(abs(l.x)/.52,2.));
    float leaf=max(max(abs(l.y)-.012,abs(l.z)-max(w,0.)),abs(l.x)-.52)*.6;
    vec2 r=vec2(body*.9,0.);
    if(stem<r.x) r=vec2(stem,1.); if(leaf<r.x) r=vec2(leaf,2.); return r;
  }
  if(kind==1){
    vec3 q=p-vec3(0,-.112,0); float rr=length(q.xz), t=clamp((q.y+.87)/1.6,0.,1.);
    float R0=mix(.62,1.05,pow(t,.55));
    float outer=max(rr-R0,abs(q.y)-.87), inner=max(rr-R0+.09,-(q.y+.72));
    float cup=max(outer,-inner)*.7-.015;
    vec3 k=p-vec3(1.02,-.12,0); float hd=length(vec2(length(k.xy*vec2(1.,.92))-.40,k.z))-.085;
    hd=max(hd,-(rr-R0+.05));
    float tea=max(rr-R0+.08,abs(q.y-.52)-.02)*.7;
    vec2 r=vec2(smin(cup,hd,.06),0.); if(tea<r.x) r=vec2(tea,1.); return r;
  }
  float b=rbox(p-vec3(0,-.02,0),vec3(.86,.98,.42),.16);
  float nk=max(length(p.xz)-.24,abs(p.y-1.08)-.16);
  float cp=max(length(p.xz)-.40,abs(p.y-1.6)-.38)-.02;
  vec2 r=vec2(smin(b,nk,.12),0.); if(cp<r.x) r=vec2(cp,1.); return r;
}
vec3 nrm(vec3 p){vec2 e=vec2(.0015,-.0015);
  return normalize(e.xyy*map(p+e.xyy).x+e.yyx*map(p+e.yyx).x+e.yxy*map(p+e.yxy).x+e.xxx*map(p+e.xxx).x);}
vec2 bound(vec3 ro,vec3 rd){vec3 c=ro-vec3(.15,.55,0);float b=dot(c,rd),q=b*b-dot(c,c)+4.6;
  if(q<0.)return vec2(-1);q=sqrt(q);return vec2(-b-q,-b+q);}
// 返回 (t, 材质, 最近擦过距离)
vec3 trace(vec3 ro,vec3 rd){
  vec2 b=bound(ro,rd); if(b.y<0.) return vec3(-1,0,9);
  float t=max(b.x,0.),m=9.;
  for(int i=0;i<110;i++){vec2 d=map(ro+rd*t); m=min(m,d.x);
    if(d.x<.0008*t*.2+.0006) return vec3(t,d.y,0); t+=d.x; if(t>b.y)break;}
  return vec3(-1,0,m);
}
float shadow(vec3 p,vec3 L){
  vec2 b=bound(p,L); if(b.y<0.) return 1.;
  float k=mix(70.,2.2,sqrt(soft)),r=1.,t=max(b.x,.03);
  for(int i=0;i<64;i++){float d=map(p+L*t).x; r=min(r,k*d/t); t+=clamp(d,.02,.25); if(r<.002||t>b.y)break;}
  r=clamp(r,0.,1.); return r*r*(3.-2.*r);
}
float lum(vec3 c){return dot(c,vec3(.299,.587,.114));}
float gHit;
vec3 shade(vec2 fc){
  vec2 uv=fc/R.y; float asp=R.x/R.y, px=1./R.y;
  if(ink>.01) uv+=ink*(vec2(n2(uv*14.+seed+boil*3.7),n2(uv*14.+31.+boil*5.1))-.5)*.008+ink*(vec2(n2(uv*55.+boil*2.3),n2(uv*55.+9.+boil*4.1))-.5)*.0022;
  float yc=-1.+objH()*.5, d=objH()/(size*F);
  float hz=max(horizon,y-size*.5+.015);
  vec3 ro=vec3(0,yc+(hz-y)*d*F,d);
  vec2 off=(uv-vec2(x*asp,y))*F;
  vec3 rd=normalize(vec3(off.x,off.y+(yc-ro.y)/d,-1.));
  float a=radians(az),e=radians(el);
  vec3 L=vec3(sin(a)*cos(e),sin(e),cos(a)*cos(e));
  float up=clamp((uv.y-hz)/max(1.-hz,.05),0.,1.);
  vec3 sky=mix(cLow,cSky,pow(up,.75));
  // 太阳与光晕
  float s=max(dot(rd,L),0.);
  sky+=cLight*glow*(.5*pow(s,70.)+.28*pow(s,14.)+.9*smoothstep(.9983,.9989,s));
  // 远山
  vec3 col=sky;
  if(land>.01) for(int i=0;i<4;i++){float f=float(i);
    float hh=hz+land*(.17-.040*f)*(.35+fb(vec2(uv.x*(1.5+f*.9)+f*13.+seed,f*3.)))-.02*land;
    float hz2=smoothstep(px,-px,uv.y-hh);
    vec3 hc=mix(cLow*.95,cGround*.42,.20+f*.22); hc+=cLight*glow*.22*pow(s,30.);
    col=mix(col,hc,hz2);}
  bool gnd=uv.y<hz&&rd.y<0.; float tg=1e5; vec3 gp=vec3(0); float gsh=1.;
  if(gnd){
    tg=(-1.-ro.y)/rd.y; gp=ro+rd*tg;
    gsh=shadow(gp+vec3(0,.002,0),L);
    float o=map(gp).x, ao=mix(.45,1.,smoothstep(0.,.75,o));
    float deep=(1.-fill)*.92;
    vec3 g=cGround*mix(1.-deep*vec3(.92,.96,1.),vec3(1.),gsh)*mix(1.,ao,.8);
    if(glow>.01){float tex=fb(gp.xz*vec2(.7,2.2)+vec2(T*.12,T*.35));g*=.78+.4*tex; g+=cLight*glow*.35*pow(max(dot(reflect(rd,vec3(0,1,0)),L),0.),18.)*gsh;}
    float m=exp(-(hz-uv.y)/(melt*melt*.38+.0005));
    vec3 back=land>.01?mix(cLow,cGround*.6,.35):cLow;
    col=mix(g,back*mix(1.,min(gsh+fill,1.),.7),m);
  }
  if(pool>.01){vec2 q=(uv-vec2((x-.16*sign(L.x))*asp,y+.06))*vec2(1.1,.9);col*=mix(1.,1.9*exp(-dot(q,q)*5.5),pool);}
  // 主体
  vec3 h=trace(ro,rd); float tone=1.,edge=0.; vec3 flatc=cGround; bool hit=h.x>0.; gHit=hit?1.:0.;
  if(hit){
    vec3 p=ro+rd*h.x,n=nrm(p); float nv=max(dot(n,-rd),0.);
    vec3 alb; float gl;
    if(kind==0&&h.y<.5){
      float bl=smoothstep(.25,.95,.5+.42*dot(n,normalize(vec3(.8,.15,.5)))+.35*(n3(p*2.3+2.)-.5));
      alb=mix(cA,cB,bl*.75); alb*=.92+.16*n3(p*vec3(7,3,7));
      vec3 ps=p*19.+.5*vec3(n3(p*31.),n3(p*31.+5.),n3(p*31.+9.)); float sp=smoothstep(.76,.88,n3(ps)); alb=mix(alb,alb*.62+.02,sp*.55); gl=.28;
    } else if(h.y<.5){alb=kind==1?mix(cA,vec3(.93),.45):mix(cA,cB,smoothstep(1.,-1.,p.y)); gl=kind==1?.6:.9;}
    else if(h.y<1.5){alb=kind==1?cB*.55:kind==2?vec3(.09,.08,.075):vec3(.20,.13,.08); gl=kind==2?.7:.15;}
    else {alb=ink>.5?cB:vec3(.27,.36,.13); gl=.2;}
    float sh=shadow(p+n*.012,L), w=soft*.45;
    float df=max((dot(n,L)+w)/(1.+w),0.); if(h.y>1.5) df=max(df,.75*abs(dot(n,L)));
    float key=df*mix(sh,1.,w*.35);
    float amb=fill*(.55+.45*n.y)*mix(.55,1.,smoothstep(-1.,-.2,p.y));
    vec3 H=normalize(L-rd);
    float spc=pow(max(dot(n,H),0.),mix(110.,14.,soft))*gl*sh*(1.-soft*.55);
    if(gloss>.01){vec3 rf=reflect(rd,n);
      float band=smoothstep(.62,.80,dot(rf,L))*(1.-smoothstep(.90,.97,dot(rf,L)))+smoothstep(.985,.995,dot(rf,L))*1.4;
      spc+=gloss*band*(.35+.65*pow(1.-nv,2.))*smoothstep(-1.02,-.4,p.y); alb*=1.-.25*gloss; }
    float rim=pow(1.-nv,3.)*max(dot(rd,L),0.)*1.6*sh;
    vec3 bounce=cGround*max(-n.y,0.)*.35*fill;
    col=alb*(cLight*key*1.18+mix(vec3(1.),cLow,.4)*amb*.8+bounce)+cLight*(spc+rim*1.1);
    tone=clamp(key*.95+amb*.45,0.,1.);
    edge=1.-smoothstep(.20,.27,nv); if(h.y>1.5) edge=0.; 
  } else edge=1.-smoothstep(.0035,.0055,h.z/(d*F));
  // 手绘：错位色块 + 抖动排线 + 轮廓
  if(ink>.01){
    vec2 o2=off-vec2(.010,-.007)*F; vec3 r2=normalize(vec3(o2.x,o2.y+(yc-ro.y)/d,-1.));
    vec3 q=trace(ro,r2); vec3 pc=gnd?cGround:cLow;
    if(q.x>0.) pc=q.y<.5?mix(cA,cB,.0+ .85*smoothstep(.10,.24,off.x/F/size+.06*n2(uv*30.)-.02)):q.y<1.5?mix(cInk,cA,.2):cB;
    vec2 w=uv*1.; float wb=(n2(uv*26.)-.5)*.5;
    float l1=abs(fract((w.x*.62+w.y)*78.+wb)-.5)*2., l2=abs(fract((w.x*.95-w.y*.6)*78.+wb)-.5)*2.;
    float rag=.75+.5*n2(uv*190.);
    float line=0.;
    if(hit){ line=max(line,smoothstep(.12,-.12,l1-(.80-tone)*1.25*rag)*step(tone,.80));
      line=max(line,smoothstep(.12,-.12,l2-(.42-tone)*1.5*rag)*step(tone,.42)); }
    else if(gnd){
      float dep=(hz-uv.y); float ph=22.*log(dep*9.+.35)+1.1*sin(uv.x*26.+dep*60.+T*2.2)*(.35+dep)-T*.55+wb*1.2;
      float wv=abs(fract(ph*.5)-.5)*2.; float gap=smoothstep(.34,.5,n2(vec2(uv.x*7.+floor(ph*.5+.5)*5.3,floor(ph*.5+.5))));
      line=smoothstep(.16,-.05,wv-.15*rag)*gap*smoothstep(.006,.045,dep);
      line=max(line,smoothstep(.12,-.12,l1-(1.-gsh)*.75*rag)*step(gsh,.8));
      line=max(line,smoothstep(.0028,.0012,abs(dep-.001)));
    } else {
      float cl=fb(vec2(uv.x*2.2+seed+T*.05,uv.y*5.))-.12*up; 
      line=smoothstep(.12,-.12,abs(fract(uv.y*46.+wb*.8)-.5)*2.-(cl-.56)*2.2*rag)*step(.56,cl)*step(up,.60);
    }
    line=max(line,edge*step(.12,rag));
    pc*=.96+.07*n2(uv*240.);
    col=mix(col,mix(pc,cInk,clamp(line,0.,1.)*.93),ink);
  }
  return max(col,0.);
}
void main(){
  vec3 c=vec3(0); float N=float(AA),A=0.;
  for(int i=0;i<AA;i++)for(int j=0;j<AA;j++) {vec3 q=min(shade(gl_FragCoord.xy+(vec2(i,j)+.5)/N-.5),vec3(1.6)); if(matte>.5) q*=gHit; c+=q; A+=gHit;}
  if(matte>.5){A/=N*N; O=vec4(clamp(c/(N*N),0.,1.)*1.,A); return;}
  c/=N*N;
  c=mix(vec3(lum(c)),c,sat);
  c=mix(c,smoothstep(vec3(0),vec3(1),clamp((c-.5)*(1.+contrast*.9)+.5,0.,1.)),contrast);
    float g=n2(gl_FragCoord.xy*900./R.y*.9+seed)+h1(gl_FragCoord.xy+seed)-1.;
  c+=g*grain*.20*(1.15-lum(c)*.6);
  O=vec4(clamp(c,0.,1.),1.);
}`;

const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255);

export const KNOBS = ["size","x","y","horizon","az","el","soft","fill","contrast","melt","pool","glow","land","sat","grain","ink"];
export const SUBJECTS = [{ id: 0, name: "梨" }, { id: 1, name: "杯子" }, { id: 2, name: "瓶子" }];

export function createEngine(canvas) {
  const gl = canvas.getContext("webgl2", { preserveDrawingBuffer: true, antialias: false });
  if (!gl) return null;
  const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o);
    if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(o)); return o; };
  const pr = gl.createProgram();
  gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr);
  if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(pr));
  gl.useProgram(pr);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1,3,-1,-1,3]), gl.STATIC_DRAW);
  const at = gl.getAttribLocation(pr, "p"); gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0);
  const loc = {}, U = n => loc[n] ??= gl.getUniformLocation(pr, n);
  return {
    canvas,
    // recipe: recipes.json 里的一项；w、h 是像素尺寸；aa 是每边采样数
    // o: 动画用的附加量 T 时间、tilt 倾斜、turn 自转、gloss 光泽、boil 手绘抖动帧、matte 只输出主体
    render(recipe, subject, w, h, aa = 1, o = {}) {
      if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
      gl.viewport(0, 0, w, h);
      gl.uniform2f(U("R"), w, h); gl.uniform1i(U("kind"), subject); gl.uniform1i(U("AA"), aa); gl.uniform1f(U("seed"), 4.2);
      for (const k of ["T","tilt","turn","gloss","boil","matte"]) gl.uniform1f(U(k), o[k] || 0);
      for (const k of KNOBS) gl.uniform1f(U(k), recipe.knob[k]);
      const c = recipe.color;
      for (const [n, k] of [["cSky","sky"],["cLow","low"],["cGround","ground"],["cA","a"],["cB","b"],["cLight","light"],["cInk","ink"]]) gl.uniform3fv(U(n), rgb(c[k]));
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    }
  };
}
