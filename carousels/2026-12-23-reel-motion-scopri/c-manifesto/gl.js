// Small WebGL2 renderer: paper wall (cells + flaps), flap shadows, warped cut-outs. Linear light, 4x MSAA, sub-frame accumulation.
'use strict';
const GL=(()=>{
 const W=1080,H=1920,CAM=1500,CX=540,CY=900;let WHITE=new Float32Array(20),gl,P={},T={},F={},wallBuf,shBuf,spBuf,spIdx,vw,vs,vm,NL=0;
 const HEAD='#version 300 es\nprecision highp float;precision highp sampler2DArray;\n';
 const PROJ=`vec4 proj(vec3 p){float w=(${CAM}.-p.z)/${CAM}.;vec2 c=vec2(${CX}.,${CY}.);vec2 q=c*w+(p.xy-c);return vec4(q.x/540.-w,w-q.y/960.,-p.z/900.*w,w);}\n`;
 const SRC={
 wall:[`layout(location=0)in vec3 p;layout(location=1)in vec4 uv;layout(location=2)in vec2 lay;layout(location=3)in vec3 n;layout(location=4)in vec4 loc;layout(location=5)in float e;
  out vec4 vu;out vec2 vl;out vec3 vn,vp;out vec4 vc;out float ve;${PROJ}void main(){vu=uv;vl=lay;vn=n;vp=p;vc=loc;ve=e;gl_Position=proj(p);}`,
 `uniform sampler2DArray pages;uniform sampler2D relief;uniform float white[20];in vec4 vu;in vec2 vl;in vec3 vn,vp;in vec4 vc;in float ve;out vec4 o;
  void main(){bool fl=ve<-.5;vec3 n=normalize(vn);bool front=!fl||dot(n,vec3(${CX}.,${CY}.,${CAM}.)-vp)>0.;vec2 uv=front?vu.xy:vu.zw;float L=front?vl.x:vl.y;
   vec3 c=texture(pages,vec3(uv/vec2(1080.,1920.),L)).rgb;vec3 r3=texture(relief,uv/vec2(1080.,1920.)).rgb-.5;float wh=white[int(L+.5)];vec2 r=wh>1.5?vec2(0.):vec2(mix(r3.r,r3.b,min(wh,1.)),r3.g);float wt=wh>.5&&wh<1.5?1.:0.;
   float lum=dot(c,vec3(.2,.7,.1));
   c*=1.+r.x*1.7+r.y*mix(.30,.46,wt);c+=(r.x*.03+r.y*.012)*(1.-lum);
   if(fl){if(!front)n=-n;const vec3 l=vec3(-.40,-.62,.92);float s=dot(n,l)/l.z;s=clamp(s,0.,1.45);c*=s<1.?mix(mix(.42,.60,wt),1.,s):1.+(s-1.)*.35;c+=max(s-1.,0.)*.05;
     float air=smoothstep(.0,10.,vp.z);float ew=vc.w>200.?1.7:1.;float ed=min(min(vc.x,vc.z-vc.x),vc.w-vc.y);c=mix(c,vec3(.80,.81,.86)*mix(.6,1.,min(s,1.)),(1.-smoothstep(.9*ew,2.1*ew,ed))*air*mix(.72,.45,wt)*clamp(2.+ve,0.,1.));}
   else if(ve>0.){float a=min(ve,1.);vec2 d=vc.xy;float s=exp(-d.y/16.)*.75+exp(-d.x/11.)*.55+exp(-(vc.z-d.x)/7.)*.25;float ao=.16;c*=1.-a*clamp(s+ao,0.,.88)*mix(1.,.5,wt);}
   o=vec4(max(c,0.),1.);}`],
 shadow:[`layout(location=0)in vec2 p;layout(location=1)in vec4 q;layout(location=2)in vec2 k;out vec4 vq;out vec2 vk;${PROJ}void main(){vq=q;vk=k;gl_Position=proj(vec3(p,0.));}`,
 `in vec4 vq;in vec2 vk;out vec4 o;void main(){float f=vk.x;float a=smoothstep(-f,f,vq.x)*smoothstep(-f,f,vq.z-vq.x)*smoothstep(-f,f,vq.y)*smoothstep(-f,f,vq.w-vq.y);o=vec4(.0006,.001,.008,1.)*a*vk.y;}`],
 sprite:[`layout(location=0)in vec2 p;layout(location=1)in vec2 uv;uniform vec2 off;out vec2 vu,vs;void main(){vu=uv;vs=p+off;gl_Position=vec4(vs.x/540.-1.,1.-vs.y/960.,0.,1.);}`,
 `uniform sampler2D tex;uniform sampler2DArray pages;uniform vec4 clip;uniform int mode;uniform float alpha,dim;uniform vec4 lens;uniform vec4 eye;uniform vec2 lensS;uniform float page;uniform vec3 col;in vec2 vu,vs;out vec4 o;
  void main(){if(vs.x<clip.x||vs.y<clip.y||vs.x>clip.z||vs.y>clip.w)discard;vec4 t=texture(tex,vu);
   if(mode==1){o=vec4(.0006,.001,.008,1.)*t.r*alpha;return;}
   if(mode==3){o=vec4(col,1.)*t.r*alpha;return;}
   if(mode==2){ // glass: eye = (closed 0-1, 1 = word / 0 = eye, look x, look y); two paper eyelids close over it
     vec2 d=(vu-lens.xy)/lens.z;float r=length(d);if(r<1.02){vec3 g;
      if(eye.y>.5){vec2 sp=lensS+(vs-lensS)*mix(.77,.66,r*r);g=texture(pages,vec3(sp/vec2(1080.,1920.),page)).rgb;g*=1.-.38*smoothstep(.62,1.,r);}
      else g=texture(tex,lens.xy+(d*.80-eye.zw)*lens.z).rgb*(1.-.45*smoothstep(.80,1.,r));
      if(eye.x>.001){float m=.24-.24*d.x*d.x,yu=mix(-1.3,m,eye.x),yl=mix(1.35,m,eye.x);
        float sh=smoothstep(.20,.0,d.y-yu)*step(yu,d.y);g*=1.-.55*sh;
        float tt=(d.y-yu)/(.27+.05*cos(d.x*2.)),xx=d.x/(1.+.34*clamp(tt,0.,1.)),u=abs(fract(xx/.25+.5)-.5)*2.;
        vec3 up=vec3(.0168,.0513,1.),lo=vec3(.0048,.0194,.509),wh=vec3(.90,.90,.93);float aa=.012;
        g=mix(g,lo,smoothstep(yl-aa,yl+aa,d.y));g=mix(g,wh,smoothstep(yl-aa,yl+aa,d.y)*(1.-smoothstep(yl+.035-aa,yl+.035+aa,d.y)));
        float la=max(step(0.,tt)*smoothstep(.05,-.05,u-.30*sqrt(max(1.-tt,0.)))*step(tt,1.)*step(abs(xx),.64),step(0.,tt)*step(d.y-yu,.035))*smoothstep(.15,.4,eye.x);g=mix(g,vec3(.003),la);
        float cu=smoothstep(yu+aa,yu-aa,d.y);g=mix(g,up*(1.-.30*smoothstep(.5,1.,r)),cu);g=mix(g,wh,cu*smoothstep(yu-.035-aa,yu-.035+aa,d.y));}
      g+=.16*smoothstep(.16,.0,abs(length(d-vec2(.10,.13))-.98))*step(d.x+d.y,-.35);
      t.rgb=mix(t.rgb,g,1.-smoothstep(1.,1.02,r));}}
   float a=t.a*alpha;o=vec4(t.rgb*dim*a,a);}`],
 full:[`out vec2 v;void main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);v=p*.5+.5;gl_Position=vec4(p,0.,1.);}`,
 `uniform sampler2D tex;uniform float k;uniform int enc,flip;in vec2 v;out vec4 o;void main(){vec4 c=texture(tex,flip==1?vec2(v.x,1.-v.y):v)*k;if(enc==1){vec3 x=clamp(c.rgb,0.,1.);c=vec4(mix(12.92*x,1.055*pow(x,vec3(1./2.4))-.055,step(.0031308,x)),1.);}o=c;}`]};
 function prog(k){const [v,f]=SRC[k],p=gl.createProgram();for(const [t,s] of [[gl.VERTEX_SHADER,v],[gl.FRAGMENT_SHADER,f]]){const h=gl.createShader(t);gl.shaderSource(h,HEAD+s);gl.compileShader(h);if(!gl.getShaderParameter(h,gl.COMPILE_STATUS))throw new Error(k+' '+gl.getShaderInfoLog(h));gl.attachShader(p,h);}
  gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(p));const u={};const n=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);for(let i=0;i<n;i++){const a=gl.getActiveUniform(p,i);u[a.name]=gl.getUniformLocation(p,a.name);}return {p,u};}
 function target(){const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texStorage2D(gl.TEXTURE_2D,1,gl.RGBA16F,W,H);for(const k of [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,k,gl.NEAREST);const f=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);return {t,f};}
 function init(cv,layers,grid){gl=cv.getContext('webgl2',{antialias:false,alpha:false,preserveDrawingBuffer:true});if(!gl.getExtension('EXT_color_buffer_float'))throw new Error('no float targets');
  for(const k in SRC)P[k]=prog(k);NL=layers;
  T.pages=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D_ARRAY,T.pages);gl.texStorage3D(gl.TEXTURE_2D_ARRAY,1,gl.SRGB8_ALPHA8,W,H,layers);
  for(const [k,v] of [[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D_ARRAY,k,v);
  F.ms=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,F.ms);const c=gl.createRenderbuffer();gl.bindRenderbuffer(gl.RENDERBUFFER,c);gl.renderbufferStorageMultisample(gl.RENDERBUFFER,4,gl.RGBA16F,W,H);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.RENDERBUFFER,c);
  const d=gl.createRenderbuffer();gl.bindRenderbuffer(gl.RENDERBUFFER,d);gl.renderbufferStorageMultisample(gl.RENDERBUFFER,4,gl.DEPTH_COMPONENT24,W,H);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,d);
  if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw new Error('msaa target');
  F.one=target();F.acc=target();F.lay=gl.createFramebuffer();
  const va=(b,st,list)=>{const v=gl.createVertexArray();gl.bindVertexArray(v);gl.bindBuffer(gl.ARRAY_BUFFER,b);let o=0;list.forEach((n,i)=>{gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,n,gl.FLOAT,false,st*4,o*4);o+=n;});return v;};
  wallBuf=gl.createBuffer();vw=va(wallBuf,17,[3,4,2,3,4,1]);shBuf=gl.createBuffer();vs=va(shBuf,8,[2,4,2]);
  spBuf=gl.createBuffer();vm=va(spBuf,4,[2,2]);const id=[];const G=grid;for(let j=0;j<G;j++)for(let i=0;i<G;i++){const a=j*(G+1)+i;id.push(a,a+1,a+G+1,a+1,a+G+2,a+G+1);}
  spIdx=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,spIdx);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(id),gl.STATIC_DRAW);P.n=id.length;gl.bindVertexArray(null);}
 function layer(i,src){gl.bindTexture(gl.TEXTURE_2D_ARRAY,T.pages);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);gl.texSubImage3D(gl.TEXTURE_2D_ARRAY,0,0,0,i,W,H,1,gl.RGBA,gl.UNSIGNED_BYTE,src);}
 function tex(src,srgb=true,mip=true){const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);
  gl.texImage2D(gl.TEXTURE_2D,0,srgb?gl.SRGB8_ALPHA8:gl.RGBA8,gl.RGBA,gl.UNSIGNED_BYTE,src);if(mip)gl.generateMipmap(gl.TEXTURE_2D);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,mip?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);return t;}
 const bind=(u,t,k)=>{gl.activeTexture(gl.TEXTURE0+u);gl.bindTexture(k||gl.TEXTURE_2D,t);};
 const begin=()=>{gl.bindFramebuffer(gl.FRAMEBUFFER,F.ms);gl.viewport(0,0,W,H);gl.clearColor(0,0,0,1);gl.clearDepth(1);gl.depthMask(true);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);};
 function wall(v,relief){if(!v.length)return;const p=P.wall;gl.useProgram(p.p);gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.disable(gl.BLEND);bind(0,T.pages,gl.TEXTURE_2D_ARRAY);bind(1,relief);gl.uniform1fv(p.u['white[0]'],WHITE);gl.uniform1i(p.u.pages,0);gl.uniform1i(p.u.relief,1);
  gl.bindVertexArray(vw);gl.bindBuffer(gl.ARRAY_BUFFER,wallBuf);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(v),gl.DYNAMIC_DRAW);gl.drawArrays(gl.TRIANGLES,0,v.length/17);gl.disable(gl.DEPTH_TEST);}
 function shadows(v){if(!v.length)return;gl.useProgram(P.shadow.p);gl.disable(gl.DEPTH_TEST);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.bindVertexArray(vs);gl.bindBuffer(gl.ARRAY_BUFFER,shBuf);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(v),gl.DYNAMIC_DRAW);gl.drawArrays(gl.TRIANGLES,0,v.length/8);gl.disable(gl.BLEND);}
 function sprite(t,verts,o={}){const p=P.sprite,u=p.u;gl.useProgram(p.p);gl.disable(gl.DEPTH_TEST);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);bind(0,t);bind(1,T.pages,gl.TEXTURE_2D_ARRAY);gl.uniform1i(u.tex,0);gl.uniform1i(u.pages,1);
  gl.uniform2f(u.off,...(o.off||[0,0]));gl.uniform4f(u.clip,...(o.clip||[-9e3,-9e3,9e3,9e3]));gl.uniform1i(u.mode,o.mode||0);gl.uniform1f(u.alpha,o.alpha??1);gl.uniform1f(u.dim,o.dim??1);gl.uniform3f(u.col,...(o.col||[1,1,1]));
  if(o.lens){gl.uniform4f(u.lens,...o.lens);gl.uniform4f(u.eye,...o.eye);gl.uniform2f(u.lensS,...o.lensS);gl.uniform1f(u.page,o.page);}
  gl.bindVertexArray(vm);gl.bindBuffer(gl.ARRAY_BUFFER,spBuf);gl.bufferData(gl.ARRAY_BUFFER,verts,gl.DYNAMIC_DRAW);gl.drawElements(gl.TRIANGLES,P.n,gl.UNSIGNED_SHORT,0);gl.disable(gl.BLEND);}
 function resolve(){gl.bindFramebuffer(gl.READ_FRAMEBUFFER,F.ms);gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER,F.one.f);gl.blitFramebuffer(0,0,W,H,0,0,W,H,gl.COLOR_BUFFER_BIT,gl.NEAREST);}
 function full(src,dst,k,enc,flip,add){gl.bindFramebuffer(gl.FRAMEBUFFER,dst);gl.viewport(0,0,W,H);gl.useProgram(P.full.p);gl.disable(gl.DEPTH_TEST);if(add){gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);}else gl.disable(gl.BLEND);bind(0,src);gl.uniform1i(P.full.u.tex,0);gl.uniform1f(P.full.u.k,k);gl.uniform1i(P.full.u.enc,enc);gl.uniform1i(P.full.u.flip,flip);gl.bindVertexArray(null);gl.drawArrays(gl.TRIANGLES,0,3);gl.disable(gl.BLEND);}
 const accumulate=(i,n)=>{resolve();full(F.one.t,F.acc.f,1/n,0,0,i>0);};
 const show=()=>full(F.acc.t,null,1,1,0,false);
 const toLayer=i=>{resolve();gl.bindFramebuffer(gl.FRAMEBUFFER,F.lay);gl.framebufferTextureLayer(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,T.pages,0,i);full(F.one.t,F.lay,1,0,1,false);gl.finish();};
 return {setWhite:(i,v)=>{WHITE[i]=v;},init,layer,tex,begin,wall,shadows,sprite,accumulate,show,toLayer,W,H};
})();
