// All GLSL. WORLD = one picture seen by the camera (depth-aware inverse warp + life + portal gesture).
const GLSL = {};
GLSL.vsFull = `#version 300 es
in vec2 a; void main(){ gl_Position=vec4(a,0.,1.); }`;
GLSL.world = `#version 300 es
precision highp float; precision highp sampler2D;
uniform sampler2D uImg,uAlt,uDepth,uMask,uPatch,uAux,uExt,uMoon; uniform vec2 uSq; uniform float uBob,uGl; uniform vec3 uPl2;
uniform vec2 uT,uS,uFc,uP,uSway; uniform vec3 uPlace; uniform float uLh,uLd,uDp,uBlur,uF,uPose;
uniform vec4 uHole; uniform float uOpen,uG1,uG2,uG3; uniform int uKind;
uniform vec4 uPart[9]; uniform vec3 uPart2[9];   // (pivot, angle, scale) (translation, on/off)
uniform vec4 uPatchR; uniform float uPatchA; uniform vec4 uLight[6];
uniform float uShade,uEarly; uniform vec4 uVel; out vec4 o;
float h21(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ return .5*vn(p)+.28*vn(p*2.1+7.)+.15*vn(p*4.3+3.)+.07*vn(p*8.7); }
const vec2 SZ=vec2(1080.,1919.5);
float lod,edge=0.; bool ext;
vec2 stageOf(vec2 q,float d){ float k=d-uDp; float s=exp(uLh*(1.+1.3*k)+uLd*(1.+.20*k)); return uP+(q-uFc-uSway*k)/s; }
vec2 toU(vec2 x){ return (x-uPlace.yz)/uPlace.x; }
vec2 uh0(vec2 q){ return toU(stageOf(q,uDp)); }
float bobW(vec2 u){ float y0=mix(1430.,1520.,smoothstep(760.,810.,u.x)); return 1.-smoothstep(y0,y0+78.,u.y); } // the robot bounces on the springs of its legs
float dep(vec2 u){ if(ext) u.y-=uBob*bobW(u); vec2 c=u/SZ; if(ext&&(c.x<0.||c.x>1.||c.y<0.)) return 0.; return texture(uDepth,c).r; }
vec3 side(vec3 c,vec2 u){ if(ext) return c; float k=smoothstep(-22.,0.,max(max(-u.x,u.x-1080.),-u.y)); return k>0.?mix(c,textureLod(uExt,(u+vec2(280.,140.))/vec2(1640.,2080.),max(lod-1.,0.)).rgb,k):c; }  // quiet continuation outside the picture
vec3 img(vec2 u,float b){ return side(textureLod(uImg,u/SZ,lod+b).rgb,u); }
vec3 alt(vec2 u,float b){ return side(textureLod(uAlt,u/SZ,lod+b).rgb,u); }
vec3 moon(vec2 u,float b){ return textureLod(uMoon,(u*2.-vec2(486.,706.))/vec2(1200.,1176.),lod+b).rgb; }
vec3 glint(vec2 r){ if(uGl<=0.||uGl>=1.) return vec3(0.); float x=dot(r,vec2(.92,.39))-mix(-1.7,1.7,uGl); return vec3(.86,.93,1.)*(.50*exp(-x*x/.018)+.28*exp(-(x+.34)*(x+.34)/.004))*smoothstep(1.,.93,length(r)); }
vec2 rot(vec2 v,float a){ float c=cos(a),s=sin(a); return vec2(c*v.x-s*v.y,s*v.x+c*v.y); }
vec2 parts(vec2 u){
  vec2 c=u/SZ; if(c.x<0.||c.x>1.||c.y>1.) return u; c.y=max(c.y,.002);
  vec2 m=vec2(c.x/3.,c.y); m.x=clamp(m.x,.002,.3313); vec3 a=texture(uMask,m).rgb,b=texture(uMask,m+vec2(1./3.,0)).rgb,e=texture(uMask,m+vec2(2./3.,0)).rgb;
  float w[9]=float[9](a.r,a.g,a.b,b.r,b.g,b.b,e.r,e.g,e.b); vec2 r=vec2(0);
  for(int i=0;i<9;i++){ if(uPart2[i].z<.5||w[i]<.004) continue; vec2 p=uPart[i].xy; r+=w[i]*(p+rot(u-uPart2[i].xy-p,-uPart[i].z)/uPart[i].w-u); }
  return u+r; }
void main(){
  vec2 p=vec2(gl_FragCoord.x,1920.-gl_FragCoord.y), q=(p-uT)/uS; ext=(uKind==6);
  { vec2 r0=toU(stageOf(q,uDp))-uHole.xy; if(uKind==1) r0.y-=uG2; if(uKind==6) r0.y-=uBob; float r1=length(r0/uHole.zw)/(uKind==1?.975:1.); // already inside the open hole: only its shadow
    if(uEarly>.5&&r1<.93){ vec2 dr=r0/max(length(r0),.001); float r=r1+.10*dot(dr,normalize(vec2(-.5,-.85))); o=vec4(uKind==6?glint(r0/uHole.zw):vec3(0.),(.78*smoothstep(.80,1.03,r)+.26*smoothstep(.45,1.,r))*uShade); return; } }
  float d=1.,pd=1.,pg=0.; vec2 u=toU(stageOf(q,1.)); float g0=dep(u)-1.; pg=g0;       // march from near to far: the nearest surface wins
  for(int i=1;i<=9&&g0<0.;i++){ pd=d; pg=g0; d=1.-float(i)/9.; u=toU(stageOf(q,d)); g0=dep(u)-d; }
  d=mix(pd,d,clamp(-pg/max(g0-pg,1e-4),0.,1.)); u=toU(stageOf(q,d));
  vec2 uh=toU(stageOf(q,uDp));                     // point on the portal plane
  float s0=exp(uLh+uLd)*uPlace.x*abs(uS.x);        // screen px per picture unit
  float tx=2./s0; float stp=length((p-uVel.xy)*uVel.z)+uVel.w; { float out_=ext?0.:max(0.,max(-uh0(q).x,uh0(q).x-1080.)); edge=0.; } lod=max(max(0.,log2(tx)-.55),log2(max(tx*stp*.04,1e-3)))+uBlur+edge*4.5; float px=1./s0;
  vec2 rel=uh-uHole.xy; if(uKind==6) rel.y-=uBob; float rn=length(rel/uHole.zw); float aa=1.6*px/uHole.z;
  float hole=0.; vec3 c; float sh=0.;
  u+=.28*vec2(vn(u*.035+uPose*3.1)-.5,vn(u*.035+uPose*5.7+9.)-.5);      // the hand-made "boil"
  if(uKind==1){ // ---- the Moon is tossed and flips like a coin
    vec2 v=parts(u); c=alt(v,0.); float a=uG1, C=cos(a), Sn=sin(a); float th=9.*abs(Sn); vec2 r=(rel-vec2(0.,uG2+(C>0.?th:-th)))/uSq; float gone=1.-uG3;
    vec2 hr=vec2(r.x,r.y/max(abs(C),.3)); float hn=length(hr/uHole.zw);
    vec2 hu=uHole.xy+hr*max(1.,1.004/max(hn,.01)); float gx=max(hn-1.,0.), sky=smoothstep(.12,.42,c.b-c.r); c+=(.17*exp(-gx/.05)+.235*exp(-gx/.16))*vec3(1.,.56,0.)*sky*smoothstep(1.7,1.4,hn)*smoothstep(.08,.75,abs(C))*(1.-.45*uG3);   // warm halo measured on the photograph
    float D=6000.; float vy=r.y/(C+(r.y>0.?1.:-1.)*0.+r.y*Sn/D+(abs(C)<.02?.02:0.)); float vx=r.x*(1.-vy*Sn/D); float rr=length(vec2(vx,vy)/uHole.zw);
    float ry=r.y+(C>0.?th:-th); float ye=uHole.w*abs(C)*sqrt(max(0.,1.-pow(r.x/uHole.z,2.)))+th;
    if(th>.5&&abs(r.x)<uHole.z){ float e=smoothstep(px,-px,abs(ry)-ye); float sx=r.x/uHole.z; vec3 rim=vec3(.97,.88,.70)*(1.-.30*sx*sx)*(.93+.10*vn(vec2(asin(clamp(sx,-1.,1.))*26.,ry*.3))); c=mix(c,rim,e); }
    if(C>0.){ float e=smoothstep(1.+aa,1.-aa,rr); vec3 m=moon(uHole.xy+vec2(vx,vy)*.998,0.); c=mix(c,m*(1.-.10*Sn),e); }
    else { float yy=r.y/min(C,-.02); float r2=length(vec2(r.x,yy)/uHole.zw); float e=smoothstep(1.+aa,1.-aa,r2); c=mix(c,moon(uHole.xy+vec2(r.x,-yy),1.),e); hole=smoothstep(.975+aa,.975-aa,r2); rn=r2/.975; }
    float pw=textureLod(uAux,v/SZ,0.).r; if(pw>.002){ vec3 pc=img(v,0.); c=mix(c,pc,pw); hole*=1.-pw; }
  } else if(uKind==2){ // ---- focus pull through the lens, the papyrus melts into water
    float n=fbm(uh*.0165+2.), t=uOpen*1.6-.32; float inside=smoothstep(1.+aa,1.-aa,rn); float ed=t-n-.12*(rn-.5);
    float m=smoothstep(-.05,.09,ed); vec2 g=vec2(fbm(uh*.02+3.)-.5,fbm(uh*.02+11.)-.5)*70.*uOpen*inside;
    c=img(parts(u)+g,uOpen*2.*inside); c+=inside*vec3(.20,.42,.58)*smoothstep(-.20,.0,ed)*(1.-m)*.45*step(.001,uOpen); hole=inside*m; c+=glint(rel/uHole.zw);
  } else if(uKind==3){ // ---- the ear cup opens like a hatch hinged on the left
    vec2 v=parts(u); vec2 hr=rel; hr=(parts(uh)-uHole.xy); rn=length(hr/uHole.zw); hole=smoothstep(1.+aa,1.-aa,rn)*step(.001,uOpen);
    float wv=(1.-texture(uMask,vec2(u.x/SZ.x/3.,u.y/SZ.y)).r)*smoothstep(400.,470.,u.y)*smoothstep(720.,640.,u.y);
    v.y+=wv*5.*sin(u.x*.010+uF*.0736)+wv*2.5*sin(u.x*.023-uF*.0982); c=img(v,0.);
    float ca=fbm(vec2(u.x*.006+u.y*.0016,uF*.0245)); c*=1.+.16*(ca-.45)*smoothstep(1500.,200.,u.y);
    c*=mix(vec3(.62,.70,.92),vec3(1.),smoothstep(-100.,620.,u.y));
    if(uOpen>0.){ c*=1.-hole*0.; float a=uG1, C=cos(a), Sn=sin(a), D=420.; float X=hr.x+uHole.z; float den=C+X*Sn/D; float s=X/(abs(den)<.001?.001:den); float vv=hr.y*(1.-s*Sn/D);
      float ring=smoothstep(1.13,1.0,rn)*smoothstep(1.-.02,1.,rn); c*=1.-.45*ring;
      if(s>0.&&den*C>=0.){ float pr=length(vec2(s-uHole.z,vv)/uHole.zw); float e=smoothstep(1.01+aa*2.,1.01-aa*2.,pr); vec3 pc=img(uHole.xy+vec2(s-uHole.z,vv),0.);
        if(C>0.) pc*=1.-.35*Sn; else pc=mix(pc*vec3(.50,.49,.52),vec3(.17,.17,.2),smoothstep(.86,.80,pr))*(1.+.4*(vv/uHole.w)*-1.); c=mix(c,pc,e); hole*=1.-e; } }
  } else if(uKind==4){ // ---- the clean circle grows and pushes the dots away
    float r=length(rel), R=uHole.z, r0=97., r1=mix(r0,304.,uOpen); vec2 su=u; vec2 k=u-uHole.xy; float ru=length(k);
    if(uOpen>0.&&ru<R){ float rs=ru<r1?r0*ru/r1:r0+(ru-r1)/(R-r1)*(R-r0); su=uHole.xy+k/max(ru,.001)*rs; }
    c=img(parts(su),uOpen>0.?.8*uOpen:0.); { float so=smoothstep(.35,.8,uOpen)*smoothstep(R*.985,R*.93,ru); if(so>0.) c=mix(c,.5*img(su,4.)+.5*img(su,5.),so*.9); }  /* squeezed dots melt into soft milky glass */ hole=smoothstep(r1+2.*px,r1-2.*px-3.,r)*uG2; rn=r/r1;
    if(uOpen>0.){ float e=smoothstep(10.,0.,abs(r-r1)); c+=e*.22*uG2; vec2 tr=rel/uG1; float te=smoothstep(22.6,21.4,length(tr*vec2(1.,1.02)))*uG3; if(te>0.){ c=mix(c,img(uHole.xy+tr,1.),te); hole*=1.-te; } }
    c+=.05*vec3(.6,.8,1.)*smoothstep(.10,.0,abs(fract((u.x+u.y*.6)/1500.-uF/128.)-.5))*smoothstep(1.02,1.,length(k)/330.);
  } else if(uKind==5){ // ---- the drum turns; the foam opens like a vortex
    float R=uHole.z; vec2 k=u-uHole.xy; float r=length(k)/R; vec2 v=parts(u); float glass=smoothstep(1.,.985,r);
    if(r<1.){ float w=smoothstep(.93,.55,r); float an=uG1*.10*w+uOpen*5.5*pow(1.-r,1.2); v=uHole.xy+rot(k,-an); }
    c=img(v,uOpen*1.2*glass);
    if(r<1.){ float sc=mix(1.,.12,smoothstep(0.,.75,uOpen)); vec2 k2=rot(k,-uG2-uOpen*5.)/(sc*.94); vec2 sv=(uHole.xy+k2-vec2(450.,925.))/240.; 
      if(sv.x>0.&&sv.x<1.&&sv.y>0.&&sv.y<1.){ vec4 s=textureLod(uAlt,sv,lod); float sa=s.a*smoothstep(.95,.86,r); vec3 base=c; c=mix(c,s.rgb*(1.05-.35*r),sa); c+=max(base-.22,0.)*.55*sa; } }
    float an=atan(k.y,k.x); float e=uOpen*1.12; float wob=e*(1.+.07*sin(an*5.+uOpen*9.)+.05*sin(an*3.-uOpen*14.)+.05*(fbm(k*.05+uOpen*4.)-.5));
    if(uOpen>0.){ hole=smoothstep(wob+.012,wob-.012,r)*smoothstep(1.+aa,1.-aa,length(rel)/R); float band=smoothstep(wob+.26,wob,r)*smoothstep(1.02,.99,r); float fo=fbm(rot(k,-uOpen*3.)*.11); float cells=smoothstep(.25,.62,fo+band*.35); c=mix(c,vec3(.90,.94,.98)*(.72+.4*fo),band*cells*.95); }
    float la=smoothstep(696.,699.,u.x)*smoothstep(994.,997.,u.y)*smoothstep(1089.,1086.,u.y); hole*=1.-la; if(uOpen>0.) c=mix(c,img(u,0.),la); rn=length(rel)/R;
    vec2 w=(u-vec2(716.,1392.))/vec2(30.,150.); float t=-w.y; if(t>0.&&t<1.&&abs(w.x)<2.5){ float x=w.x-1.1*t*sin(t*5.5-uF*.17)-.3*sin(t*11.+uF*.11); float s=exp(-x*x/(.05+.35*t))*smoothstep(0.,.12,t)*smoothstep(1.,.25,t)*(.55+.6*vn(vec2(w.x*2.,t*5.+uF*.09))); c=mix(c,vec3(.93,.95,1.),.75*s); }
  } else { // ---- the robot on endless blue paper
    vec2 b=(u*2./8.+vec2(170.,330.))/vec2(610.,850.); vec3 bg=textureLod(uAux,b,0.).rgb; float g=vn(u*.9)-.5+.6*(vn(u*.33+4.)-.5); bg+=g*.016;
    vec2 v=u; v.y-=uBob*bobW(u); v=parts(v); // squashed / springing hair, along the axis of the lid (tilted 16 deg)
    if(uG1>.5){ vec2 up=vec2(.2756,-.9613); float hh=dot(v-vec2(585.,622.),up); if(hh>0.){ float k=uG2; v+=up*(hh/k-hh)*1.; vec2 sd=vec2(.9613,.2756); v+=sd*uG3*hh*.35; } }
    float m=(v.x<1.||v.x>1079.||v.y<1.||v.y>1918.)?0.:textureLod(uExt,v/SZ,0.).r;
    vec3 f=uG1>.5?alt(v,0.):img(v,0.); u=v; c=mix(bg,f,m); hole=smoothstep(1.+aa,1.-aa,rn);
  }
  if(uPatchA>0.){ vec2 t=(uKind==6?u:parts(u))*2.; t=(t-uPatchR.xy)/uPatchR.zw; if(t.x>0.&&t.x<1.&&t.y>0.&&t.y<1.){ vec4 e=textureLod(uPatch,t,lod); c=mix(c,e.rgb,e.a*uPatchA); } }
  
  for(int i=0;i<6;i++){ vec4 L=uLight[i]; if(L.z>0.){ float f=exp(-dot(u-L.xy,u-L.xy)/(L.z*L.z)); c*=1.+L.w*f; } }
  // thickness of the hole: soft shadow falling on the next world from the upper-left rim
  if(hole>0.){ vec2 dir=rel/max(length(rel),.001); float r=rn+.10*dot(dir,normalize(vec2(-.5,-.85))); sh=(.78*smoothstep(.80,1.03,r)+.26*smoothstep(.45,1.,r))*uShade; }
  float A=1.-hole*(1.-sh); o=vec4(c*(1.-hole)+(uKind==6?hole*glint(rel/uHole.zw):vec3(0.)),A);
}`;
GLSL.vsSprite = `#version 300 es
in vec4 a; in vec3 b; out vec2 uv; out float al,lb; void main(){ gl_Position=vec4(a.x/540.-1.,1.-a.y/960.,0.,1.); uv=a.zw; al=b.x; lb=b.y; }`;
GLSL.fsSprite = `#version 300 es
precision highp float; uniform sampler2D uTex; in vec2 uv; in float al,lb; out vec4 o;
void main(){ o=texture(uTex,uv,lb)*al; }`;
GLSL.copy = `#version 300 es
precision highp float; uniform sampler2D uTex; uniform float uW,uI; uniform vec4 uMv; uniform vec2 uC; uniform int uTaps; out vec4 o;
// the camera move between two sub-frames (zoom around uC by uMv.z, shift uMv.xy) is filled with jittered taps: a real shutter, no ghost copies
void main(){ vec2 f=gl_FragCoord.xy, p=vec2(f.x,1920.-f.y), mv=(p-uC)*uMv.z+uMv.xy; vec3 s=vec3(0.); int n=length(mv)<.6?1:uTaps; float j=fract(52.9829189*fract(dot(f+5.588238*uI,vec2(.06711056,.00583715))));
  for(int i=0;i<n;i++){ vec2 q=n==1?p:p+mv*((float(i)+j)/float(n)-.5); vec3 c=clamp(texture(uTex,vec2(q.x/1080.,1.-q.y/1920.)).rgb,0.,1.); s+=mix(c/12.92,pow((c+.055)/1.055,vec3(2.4)),step(.04045,c)); }
  o=vec4(s/float(n)*uW,1.); }`;
GLSL.final = `#version 300 es
precision highp float; uniform sampler2D uTex; uniform float uSeed; out vec4 o;
float h(vec3 p){ p=fract(p*vec3(.1031,.1030,.0973)); p+=dot(p,p.yzx+33.33); return fract((p.x+p.y)*p.z); }
void main(){ vec3 c=texelFetch(uTex,ivec2(gl_FragCoord.xy),0).rgb; c=mix(c*12.92,1.055*pow(max(c,1e-6),vec3(1./2.4))-.055,step(.0031308,c));
  vec2 q=(gl_FragCoord.xy-vec2(540.,980.))/vec2(980.,1300.); float v=smoothstep(.45,1.15,length(q)); c*=1.-.26*v;
  float l=dot(c,vec3(.25,.65,.10)); c=mix(vec3(l),c,1.03); c=mix(c,c*c*(3.-2.*c),.10);
  float g=h(vec3(gl_FragCoord.xy,uSeed))+h(vec3(gl_FragCoord.yx+71.,uSeed+3.))-1.; c+=g*mix(.026,.012,l); o=vec4(c,1.); }`;
