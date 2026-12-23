// Camera, compositing, motion blur. window.renderFrame(t[,sub]) is a pure function of t.
(async()=>{
const cv=document.getElementById('c'), gl=cv.getContext('webgl2',{antialias:false,preserveDrawingBuffer:true,alpha:false,premultipliedAlpha:true});
if(!gl.getExtension('EXT_color_buffer_float')) throw new Error('float buffers'); gl.getExtension('EXT_float_blend'); gl.getExtension('OES_texture_float_linear');
const [TL,CFG,PT]=await Promise.all(['timeline.json','worlds.json','assets/extra/toppe.json'].map(u=>new Promise((ok,ko)=>{const x=new XMLHttpRequest();x.open('GET',u);x.onload=()=>ok(JSON.parse(x.responseText));x.onerror=ko;x.send()})));
const N=TL.frames, ARR=ORDER.map(k=>TL.arrivals[k]).concat(N), LEN=ORDER.map(k=>k==='robot'?N-TL.end.dive:TL.dive_len+1);
// ---------- fonts
await Promise.all(['650 40px GSF','800 40px GSF'].map(f=>document.fonts.load(f,'Commenta'))); 
{ const s=document.createElement('span'); s.textContent='Commenta'; s.style.cssText='position:absolute;visibility:hidden;font:800 100px GSF'; document.body.appendChild(s); s.style.fontStretch='25%'; const a=s.getBoundingClientRect().width; s.style.fontStretch='100%'; const b=s.getBoundingClientRect().width; s.remove(); if(!(a/b<.7)) throw new Error('font fallback '+a/b); }
// ---------- GL helpers
const sh=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(o));return o};
const prog=(v,f)=>{const p=gl.createProgram();gl.attachShader(p,sh(gl.VERTEX_SHADER,v));gl.attachShader(p,sh(gl.FRAGMENT_SHADER,f));gl.bindAttribLocation(p,0,'a');gl.bindAttribLocation(p,1,'b');gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(p));const u={};const n=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);for(let i=0;i<n;i++){const a=gl.getActiveUniform(p,i).name.replace('[0]','');u[a]=gl.getUniformLocation(p,a)}return{p,u}};
const pW=prog(GLSL.vsFull,GLSL.world),pS=prog(GLSL.vsSprite,GLSL.fsSprite),pC=prog(GLSL.vsFull,GLSL.copy),pF=prog(GLSL.vsFull,GLSL.final);
const tex=(src,{mip=true,wrap=gl.CLAMP_TO_EDGE,pm=false}={})=>{const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,pm);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,gl.RGBA,gl.UNSIGNED_BYTE,src);if(mip)gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,mip?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,wrap);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,wrap);return t};
const load=u=>new Promise((ok,ko)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=()=>ko(new Error('img '+u));i.src=u});
const A='assets/',X='assets/extra/',G='assets/gen/', CE={wrap:gl.CLAMP_TO_EDGE};
const Tx={}; const T1=async(k,u,o)=>{Tx[k]=tex(await load(u),o)};
const jobs=[]; for(const k of ORDER){ jobs.push([k,({w5:G+'w5-clean',w4:G+'w4-clean',robot:G+'robot-noarm'}[k]||A+k)+'.jpg'],[k+'d',G+k+'-d.png',{mip:false}],[k+'m',G+k+'-m.png',{mip:false,...CE}],[k+'b',(k==='robot'?G:X)+k+'-blink.png',CE],[k+'e',G+(k==='robot'?'robot-win.png':k+'-ext.jpg'),{mip:k!=='robot'}]); }
jobs.push(['w1n',G+'w1-moon.jpg'],['w1arm',G+'w1-arm.png',{pm:true}],['glove',G+'robot-glove.png',{pm:true}],['spring',G+'robot-spring.png',{pm:true}],['w1a',G+'w1-plate.jpg'],['w1x',G+'w1-paws.png'],['w5a',G+'w5-sock.png',CE],['robota',G+'robot-hair-noarm.jpg'],['robotx',G+'robot-bg.png',CE],['lid',X+'coperchio.png',{pm:true,...CE}],['lidw',G+'lid-worn.png',{pm:true,...CE}]);
for(const j of jobs) await T1(...j);
const black=gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D,black); gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(4));
// ---------- titles
paperTile=makePaperTile(); const TT={}; for(const k of ORDER){ TT[k]=buildTitle(k); TT[k].tex=tex(TT[k].at.c,{pm:true,...CE}); }
const END=buildEnd(await load('logo-bianco.png'),null); END.tex=tex(END.at.c,{pm:true,...CE}); const DOT=tex(dotCanvas(),{pm:true,...CE});
const WHITE=[4,4]; { const c=document.createElement('canvas'); c.width=16;c.height=64; const x=c.getContext('2d'); const g=x.createLinearGradient(0,0,16,0); g.addColorStop(0,'rgba(210,220,255,0)');g.addColorStop(.4,'rgba(235,240,255,.95)');g.addColorStop(.6,'rgba(200,212,245,.95)');g.addColorStop(1,'rgba(180,190,240,0)'); x.fillStyle=g;x.fillRect(0,0,16,64); Tx.thread=tex(c,{pm:true,...CE}); }
// ---------- buffers
const vaoF=gl.createVertexArray(); gl.bindVertexArray(vaoF); const b0=gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER,b0); gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);
const vaoS=gl.createVertexArray(); gl.bindVertexArray(vaoS); const b1=gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER,b1); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0,4,gl.FLOAT,false,28,0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1,3,gl.FLOAT,false,28,16);
const fbo=(fmt)=>{const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texStorage2D(gl.TEXTURE_2D,1,fmt,1080,1920);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);const f=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);return{t,f}};
const FS=fbo(gl.RGBA16F), FA=fbo(gl.RGBA16F); gl.bindTexture(gl.TEXTURE_2D,FS.t); gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
// ---------- camera
const C=CFG.centre, SEE=CFG.see, FAR=CFG.end;
const EASE=(()=>{const n=512,a=new Float64Array(n+1);let s=0;for(let i=0;i<n;i++){const p=(i+.5)/n;s+=Math.pow(p,2.6)*Math.pow(1.02-p,1.5);a[i+1]=s}return p=>{p=clamp(p)*n;const i=Math.min(n-1,Math.floor(p));return (a[i]+(a[i+1]-a[i])*(p-i))/s}})();
const settle=(l,v)=>{ if(l<=0) return 0; const A=Math.min(4*Math.abs(v),.010); return A*(1-Math.exp(-l*Math.abs(v)/Math.max(A,1e-6))); }; // the zoom keeps the speed of the dive and fades: it never goes back
const LV={}; const endSpeed=k=>LV[k]??=(()=>{ const j=(k+5)%6, g=f=>{const c=camera(j,f);return c.Lh+c.Ld-Math.log(c.V)}; const a=ARR[j+1]; return (g(a)-g(a-.4))/.4 })();
function camera(k,f){ // local camera of world k at (continuous) film frame f; f may be before the landing
  const w=CFG[ORDER[k]], l=f-ARR[k]; let pl=w.place;
  if(w.place2){ const e=back(Math.pow(clamp((l-44.5)/21.5),1.45),1.1); pl=pl.map((v,i)=>mix(v,w.place2[i],l>44.5?e:0)); }
  const P=[w.hole[0]*pl[0]+pl[1],w.hole[1]*pl[0]+pl[2]], R=w.hole[2]*pl[0];
  const p=(f-(ARR[k+1]-LEN[k]))/LEN[k], e=EASE(p), sl=l>0?l:-30*(1-Math.exp(l/30));
  const Lh=w.rate*sl*(1-e), Ld=e*Math.log(FAR/R), V=(w.see||SEE)*Math.pow(FAR/(w.see||SEE),Math.pow(e,2.2)), g=Math.pow(ss(0,1,p),1.15);
  const sk=w.swayk||1, sway=[sk*34*Math.sin(TAU*f/256),sk*(16*Math.sin(TAU*f/(512/3)+1)-13.46)];
  return {k,w,l,pl,P,R,Lh,Ld,e,V,Fc:[mix(P[0],C[0],g),mix(P[1],C[1],g)],sway,T:[0,0],S:[1,1],life:null}; }
function project(c,x,y,d=0,de=0){ const s=Math.exp(c.Lh*(1+1.3*d)+c.Ld*(1+(de||.2*d))); return [c.T[0]+c.S[0]*(c.Fc[0]+c.sway[0]*d+s*(x-c.P[0])), c.T[1]+c.S[1]*(c.Fc[1]+c.sway[1]*d+s*(y-c.P[1])), s]; }
// texts grow around themselves while the camera pushes in (they never leave the safe zone), then fly past in the dive
function projectText(c,x,y,d,de,cy,k){ const g=Math.exp(k*c.Lh), s=Math.exp(c.Ld*(1+de)); x=540+(x-540)*g; y=cy+(y-cy)*g; return [c.T[0]+c.S[0]*(c.Fc[0]+c.sway[0]*d+s*(x-c.P[0])), c.T[1]+c.S[1]*(c.Fc[1]+c.sway[1]*d+s*(y-c.P[1])), s*g]; }
function setup(f,F){ // the current world and, if visible, the one inside its portal
  f=((f%N)+N)%N; F=((F%N)+N)%N; let k=ORDER.length-1; while(ARR[k]>f) k--;
  const c=camera(k,f), s=Math.exp(settle(c.l,endSpeed(k))); c.Fi=F-ARR[k]; c.S=[s,s]; c.T=[C[0]*(1-s),C[1]*(1-s)]; c.life=LIFE[ORDER[k]](c.l>=0&&F>=ARR[k]?mixL(F-ARR[k],c.l):c.l,f);
  const out=[c]; dive(c,k,f,out); return out; }
function dive(c,k,f,out){ if(out.length<3&&c.life.see){ const n=(k+1)%6, fn=k===5?f-N:f, i=camera(n===0?0:k+1,fn); const L=c.life; let hx=c.w.hole[0],hy=c.w.hole[1];
    if(L.hole){ const [a,px,py,tx,ty]=L.hole; const dx=hx-px,dy=hy-py; hx=px+dx*Math.cos(a)-dy*Math.sin(a)+tx; hy=py+dx*Math.sin(a)+dy*Math.cos(a)+ty; const g=ss(0,1,c.e)*Math.exp(c.Lh+c.Ld)*c.pl[0]; c.Fc[0]-=(hx-c.w.hole[0])*g; c.Fc[1]-=(hy-c.w.hole[1])*g; }
    if(L.lift) hy+=L.lift; const pc=project(c,hx*c.pl[0]+c.pl[1],hy*c.pl[0]+c.pl[2]); const rho=c.S[0]*c.R*Math.exp(c.Lh+c.Ld), sg=rho/c.V;
    i.S=[sg,sg*(L.flip===undefined?1:Math.max(.02,L.flip))]; i.T=[pc[0]-i.S[0]*C[0],pc[1]-i.S[1]*C[1]]; i.life=LIFE[ORDER[i.k]](Math.floor(i.l),fn); i.blur=L.blur||0; i.clip=[pc[0],pc[1],rho*1.04+3]; i.f=fn; out.push(i); dive(i,n,fn,out); } }
const mixL=(F,l)=>F; // poses use the whole frame: no ghosts from sub-frames
const isMove={w1:1,w2:1,w3:1,w4:1,w5:1};
// ---------- draw a world
function drawWorld(c,f,scissor){ const {p,u}=pW, L=c.life, key=ORDER[c.k], w=c.w; gl.useProgram(p); gl.bindVertexArray(vaoF);
  const B=(i,n,t)=>{gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,t||black);gl.uniform1i(u[n],i)};
  B(0,'uImg',Tx[key]);B(1,'uAlt',Tx[key+'a']);B(2,'uDepth',Tx[key+'d']);B(3,'uMask',Tx[key+'m']);B(4,'uPatch',Tx[key+'b']);B(5,'uAux',Tx[key+'x']);B(6,'uExt',Tx[key+'e']);B(7,'uMoon',Tx[key+'n']);gl.uniform2fv(u.uSq,L.sq||[1,1]);gl.uniform1f(u.uBob,L.bob||0);gl.uniform1f(u.uGl,L.glint||0);
  gl.uniform2fv(u.uT,c.T);gl.uniform2fv(u.uS,c.S);gl.uniform2fv(u.uFc,c.Fc);gl.uniform2fv(u.uP,c.P);gl.uniform2fv(u.uSway,c.sway);gl.uniform3fv(u.uPlace,c.pl);
  gl.uniform1f(u.uLh,c.Lh);gl.uniform1f(u.uLd,c.Ld);gl.uniform1f(u.uDp,w.dp);gl.uniform1f(u.uBlur,c.blur||0);gl.uniform1f(u.uF,f);gl.uniform1f(u.uPose,Math.floor((((f%N)+N)%N)/3)%7);
  gl.uniform4fv(u.uHole,w.hole);gl.uniform1f(u.uOpen,L.open||0);gl.uniform1f(u.uG1,L.g1||0);gl.uniform1f(u.uG2,L.g2||0);gl.uniform1f(u.uG3,L.g3||0);gl.uniform1i(u.uKind,c.k+1);gl.uniform1f(u.uEarly,L.done&&c.e>.02||key==='robot'?1:0);gl.uniform4fv(u.uVel,c.vel||[0,0,0,0]);gl.uniform1f(u.uShade,(L.shade??1)*(1-.5*c.e));
  const a=new Float32Array(36),b=new Float32Array(27);(L.parts||[]).forEach((q,i)=>{a.set(q.slice(0,4),i*4);b.set([q[4],q[5],1],i*3)});gl.uniform4fv(u.uPart,a);gl.uniform3fv(u.uPart2,b);
  const r=PT[key+'-blink'];gl.uniform4f(u.uPatchR,r.x,r.y,r.w,r.h);gl.uniform1f(u.uPatchA,L.eyes||0);const li=new Float32Array(24);(L.lights||[]).forEach((q,i)=>li.set(q,i*4));gl.uniform4fv(u.uLight,li);
  gl.drawArrays(gl.TRIANGLES,0,3); }
// ---------- sprites
let batch=[],batchTex=null; const flush=()=>{ if(!batch.length)return; gl.useProgram(pS.p); gl.bindVertexArray(vaoS); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D,batchTex); gl.uniform1i(pS.u.uTex,0); gl.bindBuffer(gl.ARRAY_BUFFER,b1); gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(batch),gl.DYNAMIC_DRAW); gl.drawArrays(gl.TRIANGLES,0,batch.length/7); batch=[]; };
function quad(t,q,uv,al=1,lod=-.6){ if(t!==batchTex){flush();batchTex=t} if(al<=.003)return; const v=[[q[0],uv[0],uv[1]],[q[1],uv[2],uv[1]],[q[2],uv[2],uv[3]],[q[3],uv[0],uv[3]]]; for(const i of [0,1,2,0,2,3]) batch.push(v[i][0][0],v[i][0][1],v[i][1],v[i][2],al,lod,0); }
const rotA=(x,y,px,py,a)=>{const c=Math.cos(a),s=Math.sin(a);x-=px;y-=py;return[px+c*x-s*y,py+s*x+c*y]};
const lodBase=(c,q)=>Math.log2(K/(c.S[0]*q[0][2])); let RECTS=[]; const TD=.30, TDE=.26;  // titles hang nearer to the camera than the portal
function drawTitle(c,f,main){ const key=ORDER[c.k],T=TT[key],l=c.l, blur=c.blur||0; let up=0; if(key==='robot'){ if(l>58) return; up=-900*Math.pow(clamp((l-46)/9),2.2)+ (l>43&&l<46?6*Math.sin((l-43)*Math.PI/3):0); }
  const kick=l>0?Math.exp(-l/6.5):0, idle=Math.sin(TAU*f/128);
  const a1=(.10*idle+1.05*kick*Math.sin(l*.52))*RAD, a2=(.12*Math.sin(TAU*f/128-.9)+1.5*kick*Math.sin(l*.52-.55)-(l>0?0:0))*RAD, a20=1.5*Math.sin(-.55)*0;
  const line=(li,x,y)=>{ let p=[x,y+up]; if(li) p=rotA(p[0],p[1],540,330+up,a2); return rotA(p[0],p[1],540,-700,a1); };
  const pr=(q)=>projectText(c,q[0],q[1],TD,TDE,345,.55); const LB=-.7+blur, knock=key==='w1'&&l>=20&&l<46?Math.exp(-(l-20)/6)*Math.sin((l-20)*.62):0, V=c.vel||[0,0,0,0]; 
  const quadOf=(L,dx=0,dy=0)=>{ const a=(L.rot+(L.sign?0:1)*(kick*3.2*Math.sin(l*.62-L.px*.006))+(L.sign?2.2*knock:0))*RAD; return [[0,0],[1,0],[1,1],[0,1]].map(([i,j])=>{ let q=rotA(L.x+i*L.w,L.y+j*L.h,L.px,L.py,a); q=line(L.li,q[0]+dx,q[1]+dy-(L.sign?5*Math.max(0,knock):0)); return pr(q); }); };
  for(const L of T.letters) quad(T.tex,quadOf(L,9,15),L.sh.uv,key==='w3'?.62:.55,LB);
  for(const li of [1,0]){ for(const h of T.threads) if(h.li===li){ const p0=pr(line(li,h.x,h.y)), p1=pr(li?line(0,h.x,h.top):rotA(h.x+4,h.top,540,-700,0)); const w=2.6*c.S[0]*p0[2]; const wy=Math.max(w,1.3), al=Math.min(1,w/1.3); quad(Tx.thread,[[p1[0]-wy,p1[1]],[p1[0]+wy,p1[1]],[p0[0]+wy,p0[1]],[p0[0]-wy,p0[1]]],[0,0,1,1],.85*al,0); }
    for(const L of T.letters) if(L.li===li){ const q=quadOf(L); quad(T.tex,q,L.s.uv,1,Math.max(LB,Math.min(5,Math.log2(Math.max(.01,K/(c.S[0]*q[0][2])*(Math.hypot((q[0][0]+q[2][0])/2-V[0],(q[0][1]+q[2][1])/2-V[1])*V[2]*1.25+V[3])*.05))-lodBase(c,q)))); } }
  if(main){ const g=[0,1].map(li=>{ const b=T.letters.filter(L=>L.li===li).flatMap(L=>[[L.box[0],L.box[1]],[L.box[0]+L.box[2],L.box[1]+L.box[3]]].map(q=>pr(line(li,q[0],q[1])))); const xs=b.map(q=>q[0]),ys=b.map(q=>q[1]); return {text:T.text[li],x:Math.min(...xs),y:Math.min(...ys),w:Math.max(...xs)-Math.min(...xs),h:Math.max(...ys)-Math.min(...ys),opacity:1}; }); RECTS.push(...g); } }
function drawEnd(c,f,main){ const l=c.l, F=l; if(l<44) return; const e=TL.end, js=l-(e.jump-e.land), jk=js>=0&&js<30?Math.exp(-js/6.5)*Math.sin(js*.62+.35):0, js2=js-2, jk2=js2>=0&&js2<30?Math.exp(-js2/6)*Math.sin(js2*.66+.2):0, off=e.lid_off-e.land, lock=e.logo_lock-e.land, pr=q=>projectText(c,q[0],q[1],.12,.24,560,.6), add=(t,r)=>main&&RECTS.push({text:t,...r,opacity:1});
  const rect=(x,y,w,h,fn=(q)=>q)=>[[x,y],[x+w,y],[x+w,y+h],[x,y+h]].map(q=>pr(fn(q)));
  const sp=(s,x,y,w,h,fn,al=1,lb=-.6)=>quad(END.tex,rect(x,y,w,h,fn),s.uv,al,lb);
  // logo word comes down on its threads
  const t=clamp((l-(lock-13))/11), dn=-760*(1-back(t,1.25)), dip=l>lock?15*Math.exp(-(l-lock)/4.5)*Math.sin((l-lock)*.75):0, idle=Math.sin(TAU*f/128)*.10*RAD, yy=dn+dip;
  const hang=q=>rotA(q[0],q[1]+yy,540,-600,idle);
  if(l>lock-14){
    // sign + subline hinged under the logo
    const hinge=(start,H)=>{ const s=l-start; let th; if(s<0) th=-1.5; else if(s<8) th=-1.5*(1-ss(0,1,s/8)*1.0)-0; else th=.42*Math.exp(-(s-8)/5)*Math.sin((s-8)*.62); return q=>{ const dy=q[1]-H; return [540+(q[0]-540)*(1+.0007*dy*Math.sin(-th)),H+dy*Math.cos(th)]; }; };
    const HB=LOGO.y+600*LOGO.k-40, sg=e.segui-e.land-8, su=e.subline-e.land-8;
    const sy=SIGN.cy-SIGN.h/2, sx=540-SIGN.w/2;
    const h1=hinge(sg,HB), fs=q=>{ q=rotA(q[0],q[1]-7*Math.max(0,-jk),540,HB-30,6*RAD*jk); return hang(h1(q)); };
    if(l>su){ E_sub(); }
    function E_sub(){ END.sub.forEach((s,i)=>{ const h2=hinge(su+i*2,sy+SIGN.h), x=540-s.w/2, y=SUB.b[i]-SUB.F*.8; if(l<=su+i*2) return; const fn=q=>hang(h2(rotA(q[0],q[1],540,HB-120,1.7*RAD*jk2))); sp(s.sh,x-20+4,y-20+7,s.w+40,SUB.F*1.1+40,fn,.55); sp(s.s,x-20,y-20,s.w+40,SUB.F*1.1+40,fn);
        if(main&&l>=e.subline-e.land+i*2){ const b=rect(x,y,s.w,SUB.F*1.05,fn); add(s.t,{x:b[0][0],y:b[0][1],w:b[2][0]-b[0][0],h:b[2][1]-b[0][1]}); } }); }
    if(l>sg){ sp(END.signSh,sx-30+9,sy-30+16,SIGN.w+60,SIGN.h+60,fs,.55); for(const x of [sx+44,sx+SIGN.w-44]){ const a=pr(hang(h1([x,LOGO.y+497*LOGO.k]))), b=pr(fs([x,sy+17])); quad(Tx.thread,[[a[0]-3,a[1]],[a[0]+3,a[1]],[b[0]+3,b[1]],[b[0]-3,b[1]]],[0,0,1,1],.95,0); }
      sp(END.sign,sx-30,sy-30,SIGN.w+60,SIGN.h+60,fs); if(main&&l>=e.segui-e.land){ const b=rect(sx,sy,SIGN.w,SIGN.h,fs); add('Segui',{x:b[0][0],y:b[0][1],w:b[2][0]-b[0][0],h:b[2][1]-b[0][1]}); } }
    for(const [x,yb] of [[165,255],[905,290]]){ const X=LOGO.x+x*LOGO.k, a=pr(hang([X,-1500])), b=pr(hang([X,LOGO.y+yb*LOGO.k])); quad(Tx.thread,[[a[0]-3,a[1]],[a[0]+3,a[1]],[b[0]+3,b[1]],[b[0]-3,b[1]]],[0,0,1,1],.9,0); }
    const ww=END.word.w/K,wh=END.word.h/K; sp(END.wordSh,LOGO.x-20+6,LOGO.y-20+11,ww,wh,hang,.5); sp(END.word,LOGO.x-20,LOGO.y-20,ww,wh,hang);
    if(main&&l>=lock-4){ const b=rect(LOGO.x,LOGO.y,LOGO.w,600*LOGO.k,hang); add('Scopri AI (logo)',{x:b[0][0],y:b[0][1],w:b[2][0]-b[0][0],h:b[2][1]-b[0][1]}); } }
  // the lid: photographed until it lands, then the logo's own
  const lx=LOGO.x+(LIDF.x+194.5)*LOGO.k, ly=LOGO.y+112*LOGO.k, flatW=375*LOGO.k;
  if((c.Fi??Math.floor(l))>=46&&l<lock+1){ const r=PT.coperchio, s0=c.pl[0], li=c.Fi??Math.floor(l), on=l<off, wob=on?Math.abs(Math.sin((li-45)*1.25))*(5+(li-46)*2.2):0, wa=on?Math.sin((li-45)*2.0)*2.4*RAD:0;
    const cx=(r.x+r.w/2)/2*s0+c.pl[1], cy=(r.y+r.h/2)/2*s0+c.pl[2]; const tt=clamp((l-off)/(lock-off)); const ez=1-Math.pow(1-tt,1.45);
    const x=mix(cx,lx,ez), y=l<off?cy-wob:mix(cy,ly+dn,tt)-Math.sin(Math.PI*tt)*500*(1-.25*tt), sc=s0/2*mix(1,(flatW/(1505*s0/2)),Math.pow(tt,1.15)), a=wa+TAU*ss(0,1,tt)*1;
    const q=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([i,j])=>{const p=rotA(x+i*r.w/2*sc,y+j*r.h/2*sc,x,y,a);const a_=project(c,p[0],p[1],.02,.24),b_=pr(p); return [mix(a_[0],b_[0],tt),mix(a_[1],b_[1],tt),a_[2]]}); const fl=ss(.80,1,tt); quad(on||tt<.05?Tx.lidw:Tx.lid,q,[0,0,1,1],1-ss(.93,1,tt),-.4); if(fl>0) flat(a-TAU,x,y,fl); }
  if(l>=lock+1){ let a=0,hy=0; for(const g of e.ring){ const s=l-(g-e.land); if(s>=0&&s<30){ a+=21*Math.exp(-s/6.5)*Math.sin(s*.92)*RAD; hy-=Math.max(0,Math.sin(s*.5+.15))*17*Math.exp(-s/6); } } if(jk){ a+=9*RAD*jk; hy-=8*Math.max(0,jk); } const s=l-lock; a+=7*Math.exp(-s/4)*Math.sin(s*1.0)*RAD; flat(a,lx,ly+hy,1,true); }
  function flat(a,x,y,al,hung){ const w=END.lid.w/K,h=END.lid.h/K, fn=q=>{const p=rotA(q[0],q[1],x+4,y+24,a);return hung?hang(p):p}; const X0=x-20-194*LOGO.k,Y0=y-20-112*LOGO.k; sp(END.lidSh,X0+5,Y0+9,w,h,fn,.45*al); sp(END.lid,X0,Y0,w,h,fn,al); } }
// rigid paper-puppet limbs: a cut-out rotated around its joint, never deformed. r=[x,y,w,h] in 2160 px, chain of [pivot(px), degrees], shift in u
function limb(c,t,r,chain,dy,d){ const s0=c.pl[0]; quad(t,[[0,0],[1,0],[1,1],[0,1]].map(([i,j])=>{ let q=[r[0]+i*r[2],r[1]+j*r[3]]; for(const [px,py,a] of chain) q=rotA(q[0],q[1],px,py,a*RAD); return project(c,q[0]/2*s0+c.pl[1],(q[1]/2+dy)*s0+c.pl[2],d); }),[0,0,1,1],1,(c.blur||0)-.5); }
function drawLife(c,f){ const key=ORDER[c.k], l=c.l, P=twos(l), L=c.life;
  if(key==='w1') limb(c,Tx.w1arm,[540,2560,240,360],[[576,2868,L.arm]],0,ARMD.w1-c.w.dp);
  if(key==='robot'){ const sh=[622,2010,L.arm]; limb(c,Tx.spring,[60,1330,660,790],[sh],L.bob,ARMD.robot-c.w.dp); limb(c,Tx.glove,[60,1330,660,790],[[305,1806,L.wr],sh],L.bob,ARMD.robot-c.w.dp); } // small things in the air
  const dv=1-ss(.02,.16,c.e); if(key==='w1'){ for(let i=0;i<46;i++){ const per=30, a=((P+i*per/46*1.0)%per+per)%per/per, n=Math.floor((P+i*per/46)/per), r=j=>rnd(i*7.3+j+((n%4)+4)%4*3.1); const vx=(r(1)-.35)*150, x0=158*U,y0=612*U+127; const x=x0+vx*a+r(2)*18, y=y0-190*a*(.6+r(3)*.7)+420*a*a, s=(1.1+r(4)*2.2); const o=project(c,x,y,.05), q=s*c.S[0]*o[2]; const al=dv*.8*ss(0,.06,a)*(1-ss(.65,1,a)); quad(DOT,[[o[0]-q,o[1]-q],[o[0]+q,o[1]-q],[o[0]+q,o[1]+q],[o[0]-q,o[1]+q]],[0,0,1,1],al,0); }
    if(l>46){ for(let i=0;i<70;i++){ const a=(P-46)/18; if(a>1) break; const sd=i%2?1:-1, x0=sd<0?172*U:345*U, y0=400*U+127; const x=x0+(rnd(i)-.5)*260*a, y=y0-(120+rnd(i+90)*260)*a+430*a*a, s=1.4+rnd(i+50)*2.8; const o=project(c,x,y,.1), q=s*c.S[0]*o[2]; quad(DOT,[[o[0]-q,o[1]-q],[o[0]+q,o[1]-q],[o[0]+q,o[1]+q],[o[0]-q,o[1]+q]],[0,0,1,1],dv*.85*(1-a*a),0); } } }
  if(key==='w3'){ for(let i=0;i<16;i++){ const per=128, a=(((P+i*per/16)%per)+per)%per/per, col=i%4, x=[250,1010,905,60][col]+rnd(i)*40+9*Math.sin(a*14+i), y=1560-1500*a, s=5+rnd(i+9)*10; const o=project(c,x,y,.05), q=s*c.S[0]*o[2]; const uv=[(268-34)/2160,(1477-34)/3840,(268+34)/2160,(1477+34)/3840]; quad(BUB,[[o[0]-q,o[1]-q],[o[0]+q,o[1]-q],[o[0]+q,o[1]+q],[o[0]-q,o[1]+q]],[0,0,1,1],.9*ss(0,.05,a)*(1-ss(.72,.8,a)),0); } } }
const ARMD=await(async()=>{ const o={}; for(const [k,x,y] of [['w1',576,2868],['robot',640,2010]]){ const im=await load(G+k+'-d.png'), c=document.createElement('canvas'); c.width=540;c.height=960; const g=c.getContext('2d'); g.drawImage(im,0,0); o[k]=g.getImageData(Math.round(x/4),Math.round(y/4),1,1).data[0]/255; } return o; })();
const BUB=await(async()=>{ const im=await load(A+'w3.jpg'), c=document.createElement('canvas'); c.width=c.height=80; const x=c.getContext('2d'); x.drawImage(im,268-40,1477-40,80,80,0,0,80,80); const d=x.getImageData(0,0,80,80); for(let j=0;j<80;j++)for(let i=0;i<80;i++){ const o=(j*80+i)*4, r=Math.hypot(i-40,j-40); const lum=(d.data[o]*.5+d.data[o+1]*.3+d.data[o+2]*.2); const a=Math.max(0,Math.min(1,(lum-92)/110))*(1-ss(30,38,r)); d.data[o+3]=a*255; } x.putImageData(d,0,0); return tex(c,{pm:true,...CE}); })();
// ---------- one instant
function drawAt(f,F,df){ const st=setup(f,F), main=st[0]; if(df){ const sb=setup(f+df,F); st.forEach((c,i)=>{ const b=sb[i]; if(!b||b.k!==c.k) return; const p0=project(c,c.P[0],c.P[1]),p1=project(b,b.P[0],b.P[1]); c.vel=[p0[0],p0[1],Math.abs(Math.log((b.S[0]*p1[2])/(c.S[0]*p0[2]))),Math.hypot(p1[0]-p0[0],p1[1]-p0[1])*.7]; }); } gl.bindFramebuffer(gl.FRAMEBUFFER,FS.f); gl.viewport(0,0,1080,1920); gl.disable(gl.BLEND); gl.disable(gl.SCISSOR_TEST); gl.clearColor(0,0,0,1); gl.clear(gl.COLOR_BUFFER_BIT); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
  const all=(c,fr,m)=>{ drawWorld(c,fr); drawLife(c,fr); if(ORDER[c.k]==='robot'){ drawTitle(c,fr,m); drawEnd(c,fr,m); } else drawTitle(c,fr,m); flush(); batchTex=null; };
  for(let j=st.length-1;j>0;j--){ const [x,y,r]=st[j].clip, x0=Math.max(0,Math.floor(x-r)),y0=Math.max(0,Math.floor(1920-y-r)),x1=Math.min(1080,Math.ceil(x+r)),y1=Math.min(1920,Math.ceil(1920-y+r)); if(x1>x0&&y1>y0){ gl.enable(gl.SCISSOR_TEST); gl.scissor(x0,y0,x1-x0,y1-y0); all(st[j],st[j].f,j===1&&main.e>.9); gl.disable(gl.SCISSOR_TEST); } }
  all(main,f,true); return st; }
function subs(f){ const a=setup(f-.3,f)[0], b=setup(f+.3,f)[0]; let v=0; if(a.k===b.k) v=Math.abs((b.Ld+b.Lh)-(a.Ld+a.Lh))*800+Math.hypot(b.Fc[0]-a.Fc[0],b.Fc[1]-a.Fc[1])*Math.exp(0); else v=60; const l=f-ARR[5]; if(l>=44&&l<=66) v=Math.max(v,60); if(l>=70&&l<=100) v=Math.max(v,24); const k=((f%64)+64)%64; if(f<330&&k>0&&k<12) v=Math.max(v,18); if(l>=51&&l<=66) return 20; return clamp(Math.ceil(v/9),1,10); }
// screen motion of the camera between film times f0 and f1, as zoom around a point + shift
function moveOf(f0,f1){ let a=setup(f0,f0)[0], b=setup(f1,f1)[0], g=1; if(a.k!==b.k){ const m=(f0+f1)/2, c=setup(m,m)[0]; g=2; if(c.k===a.k) b=c; else a=c; } const p0=project(a,a.P[0],a.P[1]), p1=project(b,b.P[0],b.P[1]), R=(b.S[0]*p1[2])/(a.S[0]*p0[2]); return {c:[p0[0],p0[1]],z:(R-1)*g,t:[(p1[0]-p0[0])*g,(p1[1]-p0[1])*g]}; }
window.renderFrame=(t,sub)=>{ const f=t*TL.fps, F=Math.round(f), n=sub||(F%N===0?1:subs(((F%N)+N)%N)), sh_=.42; RECTS=[];
  gl.bindFramebuffer(gl.FRAMEBUFFER,FA.f); gl.clearColor(0,0,0,0); gl.clear(gl.COLOR_BUFFER_BIT);
  for(let i=0;i<n;i++){ RECTS=[]; drawAt(f+(n>1?sh_*((i+.5)/n-.5):0),F,n>1?sh_/n:0); gl.bindFramebuffer(gl.FRAMEBUFFER,FA.f); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE,gl.ONE); gl.useProgram(pC.p); gl.bindVertexArray(vaoF); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D,FS.t); gl.uniform1i(pC.u.uTex,0); gl.uniform1f(pC.u.uW,1/n); { const t0=f+(n>1?sh_*((i+.5)/n-.5):0), h=sh_/n/2, m=n>1?moveOf(t0-h,t0+h):{c:[0,0],z:0,t:[0,0]}; const far=Math.hypot(Math.max(m.c[0],1080-m.c[0]),Math.max(m.c[1],1920-m.c[1]))*Math.abs(m.z)+Math.hypot(...m.t); gl.uniform4f(pC.u.uMv,m.t[0],m.t[1],m.z,0); gl.uniform2fv(pC.u.uC,m.c); gl.uniform1f(pC.u.uI,i); gl.uniform1i(pC.u.uTaps,clamp(Math.ceil(far/1.8),1,9)); } gl.drawArrays(gl.TRIANGLES,0,3); }
  gl.disable(gl.BLEND); gl.bindFramebuffer(gl.FRAMEBUFFER,null); gl.viewport(0,0,1080,1920); gl.useProgram(pF.p); gl.bindTexture(gl.TEXTURE_2D,FA.t); gl.uniform1i(pF.u.uTex,0); gl.uniform1f(pF.u.uSeed,((F%N)+N)%N*.37); gl.drawArrays(gl.TRIANGLES,0,3); gl.finish(); return n; };
window.__textRects=()=>RECTS.filter(r=>r.x<1080&&r.y<1920&&r.x+r.w>0&&r.y+r.h>0); window.__cam=f=>setup(f,f).map(c=>({k:c.k,l:c.l,T:c.T,S:c.S,e:c.e,V:c.V,Fc:c.Fc,Ld:c.Ld,Lh:c.Lh}));
window.__ready=true;
})().catch(e=>{console.error('INIT '+e.message);window.__error=e.message});
