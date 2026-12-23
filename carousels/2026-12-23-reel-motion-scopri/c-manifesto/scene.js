// Manifesto «Scopri…»: a wall of 9x16 paper doors. window.renderFrame(t) is a pure function of t.
// Mechanics: every door is hinged on one side, swings 180 degrees and lands on its neighbour; its back is printed with the
// neighbour's piece of the new page, and the hole it leaves shows the new page too. Nothing appears by magic.
'use strict';
(()=>{
const U=120,NC=9,NR=16,PI=Math.PI,DEG=PI/180,GRID=36;
const LAY={};['P0','P1','P2','P3','P4','P5','P6a','P6b','G3','G3L','G4','BL','SEG','DOOR','SNAP','IN','HOLE'].forEach((k,i)=>LAY[k]=i);
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,t)=>a+(b-a)*t,ss=x=>{x=cl(x);return x*x*(3-2*x);},hash=(a,b=0,c=0)=>{let h=Math.sin(a*127.1+b*311.7+c*74.7)*43758.5453;return h-Math.floor(h);};
const keys=(x,K)=>{if(x<=K[0][0])return K[0][1];for(let i=1;i<K.length;i++)if(x<=K[i][0]){const [a,u]=K[i-1],[b,v,e]=K[i];let t=(x-a)/(b-a);t=e==='in'?t*t:e==='out'?1-(1-t)*(1-t):e==='lin'?t:ss(t);return lerp(u,v,t);}return K[K.length-1][1];};
let TL,CFG,META,IMG={},TEX={},REL,RECTS={},WAVES=[],snapOf=-1,JN=0,JS=0;
/* ---------- waves ---------- */
const D_FLAP=7,CONTACT=.74;
function delay(p,c,r,h){const x=c+.5,y=r+.5;
 if(p==='center')return Math.hypot((x-4.5)*1.35,y-(h.cy||8.5))/9.6;
 if(p==='left')return (c+Math.sin(r*.8)*.55+.5)/9.4;
 if(p==='right')return (c*.92+Math.abs(y-11.5)*.32)/11.2;
 if(p==='diagonal')return (c*1.25+r*.8)/22.5;
 if(p==='down')return (r+.9*hash(c,5))/16.2;
 if(p==='snail')return (c*.78+Math.abs(y-10.9)*.42)/11.2;
 if(p==='cross')return Math.min(x+(16-y)*.6,9-x+y*.6)/9.3;
 if(p==='lid')return Math.hypot(x*U-CFG.lidBig.knob[0],y*U-CFG.lidBig.knob[1])/560;
 return 0;}
function buildWave(w,i){const D=w.flap||D_FLAP,doors=[],pat=w.pattern,sp=w.len-D,S=new Float32Array(NC*NR).fill(-1);
 const inc=(c,r)=>pat!=='lid'||CFG.lidCells(c,r);
 if(pat==='checker'){for(let r=0;r<NR;r++)for(let c=0;c<NC;c++){let own,dir,ph;if(c<8){const k=c>>1;own=(c%2===0)===(r%2===0);dir=c%2===0?'R':'L';ph=(k+r)%2;}else{own=(r%2===0)===((r>>1)%2===0);dir=r%2===0?'D':'U';ph=(r>>1)%2;}
   if(own&&inc(c,r))doors.push({c,r,dir,s:w.start+sp*(ph*.45+.30*hash(c,r,i))});}}
 else{const pick=(c,r)=>{const dx=c+.5-4.5,dy=r+.5-((w.cy)||8.5);
   if(pat==='center')return Math.abs(dx)*1.2>Math.abs(dy)?(dx>0?'L':'R'):(dy>0?'U':'D');
   if(pat==='diagonal')return (hash(c,r,3)<.5&&c>0)||r===0?'L':'U';if(pat==='down')return 'D';if(pat==='cross')return c+.5+(15.5-r)*.6<8.5-c+(r+.5)*.6?'L':'R';if(pat==='lid')return Math.abs(c+.5-CFG.lidBig.knob[0]/U)<1?'D':c*U>CFG.lidBig.knob[0]?'L':'R';return 'L';};
  for(let r=0;r<NR;r++)for(let c=0;c<NC;c++)if(inc(c,r))doors.push({c,r,dir:pick(c,r),s:w.start+sp*cl(pat==='down'?delay(pat,c,r,w):delay(pat,c,r,w)*.72+.12*hash(c,r,i))});}
 doors.forEach(d=>{const n=d.dir==='L'?[-1,0]:d.dir==='R'?[1,0]:d.dir==='U'?[0,-1]:[0,1];d.nc=d.c+n[0];d.nr=d.r+n[1];S[d.r*NC+d.c]=d.s;});
 if(pat!=='checker')doors.forEach(d=>{if(d.nc>=0&&d.nc<NC&&d.nr>=0&&d.nr<NR){const o=doors.find(q=>q.c===d.nc&&q.r===d.nr);if(o&&o.s>d.s+D*.35)o.s=d.s+D*.35;}});
 return Object.assign({},w,{D,doors,end:w.start+w.len+(pat==='lid'?0:1)});}
/* ---------- wall geometry ---------- */
const DIR={L:[1,0],R:[-1,0],U:[0,1],D:[0,-1]};
function quad(out,x,y,w,h,lay,e){const v=(a,b)=>out.push(x+a*w,y+b*h,0,x+a*w,y+b*h,x+a*w,y+b*h,lay,lay,0,0,1,a*w,b*h,w,h,Math.max(e,0));v(0,0);v(1,0);v(0,1);v(1,0);v(1,1);v(0,1);}
function flap(out,sh,x,y,w,h,dir,th,bend,lf,lb,dark=.40,O={}){const ve=-2+(O.edge??1),bdx=O.bdx||0,cam=O.cam;
 const o=DIR[dir],hor=o[0]!==0,len=hor?w:h,wid=hor?h:w,hx=dir==='R'?x+w:x,hy=dir==='D'?y+h:y,ax=hor?[0,1]:[1,0],SEG=8;
 bend=Math.min(bend,Math.max(th,0));const b=Math.abs(bend)<1e-3?1e-3:bend;
 const pt=(u,v)=>{const X=(Math.sin(th)-Math.sin(th-b*u))/b*len,Z=(Math.cos(th-b*u)-Math.cos(th))/b*len,ph=th-b*u;
  const px=hx+o[0]*X+ax[0]*v*wid,py=hy+o[1]*X+ax[1]*v*wid;
  let sx=px,sy=py;if(cam){const z=Math.max(Z,0)+.4+.3*u,w1=(1500-z)/1500,w2=(cam[2]-z)/cam[2];sx=540+(cam[0]+(px-cam[0])/w2-540)*w1;sy=900+(cam[1]+(py-cam[1])/w2-900)*w1;} // own vanishing point
  return [sx,sy,Math.max(Z,0)+.4+.3*u,hx+o[0]*u*len+ax[0]*v*wid,hy+o[1]*u*len+ax[1]*v*wid,hx-o[0]*u*len+ax[0]*v*wid+bdx,hy-o[1]*u*len+ax[1]*v*wid,lf,lb,-Math.sin(ph)*o[0],-Math.sin(ph)*o[1],Math.cos(ph),v*wid,u*len,wid,len,ve];};
 for(let i=0;i<SEG;i++){const a=i/SEG,c=(i+1)/SEG,p=[pt(a,0),pt(c,0),pt(a,1),pt(c,1)];for(const k of [0,1,2,1,3,2])out.push(...p[k]);}
 const X=(Math.sin(th)-Math.sin(th-b))/b*len,Z=Math.max((Math.cos(th-b)-Math.cos(th))/b*len,0),lx=.34,ly=.52;
 const ex=o[0]*X+lx*Z,ey=o[1]*X+ly*Z,L=Math.max(Math.hypot(ex,ey),1),f=3+Z*.10,al=dark*cl(Z/22);if(al<.01)return;
 const q=(u,v)=>{const s=(u?L+f:-f),t=(v?wid+f:-f);sh.push(hx+ex*s/L+ax[0]*t,hy+ey*s/L+ax[1]*t,s,t,L,wid,f,al);};q(0,0);q(1,0);q(0,1);q(1,0);q(1,1);q(0,1);}
function swing(p){if(p>=1)return PI;const q=p/CONTACT;if(q<1)return PI*(.45*q*q*(3-2*q)+.55*Math.pow(q,1.55));const z=(p-CONTACT)/(1-CONTACT);return PI-.36*Math.sin(PI*z)*(1-.3*z);}
const edgeOf=(p,D)=>{const w=Math.abs(swing(p+.03)-swing(p-.03))/.06/D;return 1-.85*cl((w-.30)/.25);};   // the pale cut edge fades on fast doors
/* ---------- cut-outs: skinned meshes ---------- */
const v4=(ox,oy)=>(x,y)=>[(x-ox)*2.7307,(y-oy)*2.7307],vc=(ox,oy)=>(x,y)=>[(x-ox)*3.9385,(y-oy)*3.9385];
const d4=v4(0,0),pg=vc(520,0),ln=v4(0,750),sn=vc(520,520),rb=v4(750,0);
const RIG={
 dog:{body:[d4(215,355),d4(480,370)],head:[d4(478,285),d4(660,215)],tail:[d4(190,308),d4(138,225)],
  rn:[d4(190,385),d4(168,460)],rn2:[d4(165,466),d4(88,600),'rn'],rf:[d4(268,440),d4(258,520)],rf2:[d4(256,525),d4(300,590),'rf'],
  fn:[d4(402,395),d4(380,480)],fn2:[d4(377,488),d4(428,632),'fn'],ff:[d4(505,455),d4(558,525)],ff2:[d4(562,530),d4(592,592),'ff']},
 pigeon:{body:[pg(700,290),pg(850,270)],head:[pg(842,165),pg(850,60)],tail:[pg(660,300),pg(575,355)],lb:[pg(735,350),pg(738,440)],lf:[pg(832,350),pg(900,415)]},
 rabbit:{body:[rb(1120,480),rb(1150,410)],head:[rb(1140,400),rb(1160,330)],el:[rb(1122,308),rb(1078,240)],er:[rb(1162,298),rb(1166,232)],pl:[rb(1125,470),rb(1155,512)],pr:[rb(1190,460),rb(1215,500)]},
 snail:{body:[sn(650,870),sn(840,850)],shell:[sn(700,820),sn(800,720)],head:[sn(868,840),sn(935,790)],an:[sn(935,780),sn(955,722)],fire:[sn(655,740),sn(540,750)]},
 laptop:{body:[rb(900,400),rb(1380,500)]},lens:{body:[ln(320,1200),ln(415,960)]},hand:{body:[ln(900,1200),ln(1200,1000)]}};
const MESH={};
function mesh(name){if(MESH[name])return MESH[name];const S=META.size,B=Object.entries(RIG[name]),n=(GRID+1)**2,uv=new Float32Array(n*2),im=new Float32Array(n*2),w=[];
 for(let j=0,k=0;j<=GRID;j++)for(let i=0;i<=GRID;i++,k++){uv[2*k]=i/GRID;uv[2*k+1]=j/GRID;const x=im[2*k]=(i/GRID*S-META.M)/META.K,y=im[2*k+1]=(j/GRID*S-META.M)/META.K;
  let t=0;const W=B.map(([,b])=>{const [ax,ay]=b[0],[bx,by]=b[1],dx=bx-ax,dy=by-ay,q=cl(((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy)),d2=(x-ax-q*dx)**2+(y-ay-q*dy)**2,v=1/(d2+900)**2.2;t+=v;return v;});w.push(W.map(v=>v/t));}
 return MESH[name]={uv,im,w,B,n};}
const mul=(A,B)=>[A[0]*B[0]+A[2]*B[1],A[1]*B[0]+A[3]*B[1],A[0]*B[2]+A[2]*B[3],A[1]*B[2]+A[3]*B[3],A[0]*B[4]+A[2]*B[5]+A[4],A[1]*B[4]+A[3]*B[5]+A[5]];
const about=(x,y,r,sx=1,sy=sx,dx=0,dy=0)=>{const c=Math.cos(r),s=Math.sin(r);const M=[c*sx,s*sx,-s*sy,c*sy,0,0];M[4]=x+dx-M[0]*x-M[2]*y;M[5]=y+dy-M[1]*x-M[3]*y;return M;};
function rigVerts(name,g,pose={}){const m=mesh(name),Ms={},root=pose.root?about(...pose.root):[1,0,0,1,0,0];
 for(const [k,b] of m.B){const p=pose[k]||[0],loc=about(b[0][0],b[0][1],(p[0]||0)*DEG,p[3]||1,p[4]||p[3]||1,p[1]||0,p[2]||0);Ms[k]=b[2]?mul(Ms[b[2]],loc):mul(root,loc);}
 const T=g,L=m.B.map(([k])=>mul(T,Ms[k])),out=new Float32Array(m.n*4);
 for(let k=0;k<m.n;k++){const x=m.im[2*k],y=m.im[2*k+1],w=m.w[k];let X=0,Y=0;for(let q=0;q<L.length;q++){const M=L[q],v=w[q];if(v<1e-4)continue;X+=v*(M[0]*x+M[2]*y+M[4]);Y+=v*(M[1]*x+M[3]*y+M[5]);}
  const z=k*4;out[z]=X;out[z+1]=Y;out[z+2]=m.uv[2*k];out[z+3]=m.uv[2*k+1];}return out;}
/* global placement: pivot (image px) -> screen */
const glob=(pv,at,s,r=0,fx=1,sy=1)=>{const c=Math.cos(r),k=Math.sin(r),M=[c*s*fx,k*s*fx,-k*s*sy,c*s*sy,0,0];M[4]=at[0]-M[0]*pv[0]-M[2]*pv[1];M[5]=at[1]-M[1]*pv[0]-M[3]*pv[1];return M;};
function plane(w,h,at,s,r,pv=[w/2,h/2],sy=1){const M=glob(pv,at,s,r,1,sy),out=new Float32Array((GRID+1)**2*4);for(let j=0,k=0;j<=GRID;j++)for(let i=0;i<=GRID;i++,k+=4){const x=i/GRID*w,y=j/GRID*h;out[k]=M[0]*x+M[2]*y+M[4];out[k+1]=M[1]*x+M[3]*y+M[5];out[k+2]=i/GRID;out[k+3]=j/GRID;}return out;}
const popS=x=>x<=0?0:keys(x,[[0,.55],[2.6,1.07,'out'],[4.6,.975],[6.4,1.008],[8,1]]);
function put(name,x,o={}){ // x = frames since the pop started
 const s0=o.noPop?1:popS(x);if(s0<=0)return;const S=CFG.sprites[name],im=o.img||S.img,at=[S.at[0]+(o.dx||0),S.at[1]+(o.dy||0)],rot=((o.rot||0)+(o.noPop?0:(1-cl(x/4))*(o.spin??-5)))*DEG,sc=(o.scale||S.scale)*s0;
 const pv=o.pivot||S.pivot,v=rigVerts(name,glob(pv,at,sc,rot,o.fx||1,o.sy||1),o.pose),lift=(o.lift??1)*(1+2.2*(1-cl(x/5))*(o.noPop?0:1));
 if(!o.noShadow)GL.sprite(TEX[im+'-s'],v,{mode:1,alpha:(o.sha??.60)*(lift>1.5?.75:1),off:[11*lift,19*lift],clip:o.clip});
 GL.sprite(TEX[im],v,{clip:o.clip,mode:o.lens?2:0,...(o.lens||{}),dim:o.dim??1});}
/* ---------- characters: one clear action each, on threes ---------- */
const th=x=>Math.floor(Math.max(x,0)/3);
const ACT={
 dog(x){const q=th(x),sw=[1,.1,-1,-.1][q%4],up=[0,-20,0,-20][q%4];
  put('dog',x,{dx:-34+q*7,dy:up,rot:[-1.6,.8,1.8,.4][q%4],pose:{head:[[-5,4,-3,6][q%4]],tail:[[-20,16,-14,20][q%4]],rn:[-15*sw],rn2:[13*sw],rf:[13*sw],rf2:[-10*sw],fn:[15*sw],fn2:[-14*sw],ff:[-13*sw],ff2:[9*sw]}});},
 pigeon(x){const q=th(x),h=[1,0,1,0][q%4],L=q%4<2?1:0;
  put('pigeon',x,{dx:-62+q*11,dy:h?0:-20,rot:[-2.5,1,2.5,-1][q%4],pose:{head:[h?7:-5,h?62:-34,h?16:0],tail:[[5,-5][q%2]],lb:[L?13:-9,0,L?-46:0],lf:[L?6:-15,0,L?14:-44]}});},
 rabbit(x,f){const q=th(x);put('laptop',x,{rot:[-1.2,.6][q%2]*(x>8?1:0),spin:4});keysFly(f);
  const y=x-1;if(y>0){const s=keys(y,[[0,.30],[3,1.14,'out'],[5,.95],[7,1.02],[9,1]]),w=keys(y,[[0,.85],[3,.93],[5,1.04],[7,1]]);const jig=y>9?[0,-1.8,1.6,0][q%4]:0;
   put('rabbit',9,{fx:w,sy:s,rot:jig,sha:.42*cl(y/3),pose:{el:[[0,-13,3,-5][q%4]],er:[[0,4,15,2][q%4]],head:[[0,-4,3,5][q%4]],pr:[[0,0,-9,0][q%4],0,[0,0,-26,0][q%4]]}});}},
 lens(x,f){ // the eye looks at you, looks up at the word, winks: the glass reads «vero», winks again, comes back and blinks
  const S=CFG.sprites.lens,L=TL.lens,W=CFG.word,[a,b]=L.word,q=th(x);
  const dy=keys(f,[[L.wink1[0],0],[a,W[1]-S.at[1]],[b,W[1]-S.at[1]],[214,0]]),dx=keys(f,[[L.wink1[0],0],[a-1,W[0]-150-S.at[0]],[b,W[0]+165-S.at[0]],[214,0]]);
  const wk=w=>keys(f,[[w[0],0],[w[1],1,'in'],[w[2],0,'out']]),bl=keys(f,[[L.blink[0],0],[L.blink[1],1,'in'],[L.blink[2],1],[L.blink[3],0,'out']]),c=Math.max(wk(L.wink1),wk(L.wink2),bl);
  const word=f>=L.wink1[1]&&f<L.wink2[1]?1:0,ly=f>=L.look&&f<L.wink1[2]?-.11:0,lx=f>=L.look&&f<L.wink1[2]?-.05:f>=223?-.11:0;
  put('lens',x,{dx,dy,rot:keys(f,[[L.wink1[0],0],[a,-7],[b,6],[214,0]])+(f>214||f<L.wink1[0]?[0,1.1][q%2]:0),lens:{lens:[...CFG.lensUV],eye:[c,word,lx,ly],lensS:[S.at[0]+dx,S.at[1]+dy],page:LAY.P4}});},
 snail(x,f){const q=th(x),N=TL.snail,X=keys(f,[[N.start,-1150],[N.stop,24,'out'],[N.stop+3,-16],[N.windup-1,16,'lin'],[N.go,-64],[N.gone,1720,'in']]);
  if(f>N.go)for(let i=0;i<2;i++){const p=X+[-170,-330][i],k=.52-.10*i;GL.sprite(TEX['sbuffo'+i+'-s'],plane(440,440,[p,1385+[18,-22][i]],k,q+i),{mode:1,alpha:.4,off:[10,16]});GL.sprite(TEX['sbuffo'+i],plane(440,440,[p,1385+[18,-22][i]],k,q*1.7+i));}
  put('snail',9,{dx:X,dy:[0,-7,3,-4][q%4],rot:-5+[0,1,-.6,.5][q%4]-(f>N.windup?3*ss((f-N.windup)/3):0),noPop:1,sha:.5,pose:{fire:[[4,-5,2,-3][q%4],0,0,[1.05,.93,1.1,.97][q%4],[1.15,.95,1.05,1.2][q%4]],head:[[0,-4,2,-2][q%4],[0,14,4,12][q%4],0],an:[[-6,10,-10,7][q%4]],shell:[[0,1.2,-1,.6][q%4]]}});}};
// two keys jump out of the laptop and land side by side: A, I
function keysFly(f){CFG.keys.forEach((K,i)=>{const a=TL.pages.P3+i*3,z=TL.pages.P3+8+i*3,t=cl((f-a)/(z-a));if(t<=0)return;const b=f-z,hop=b>0&&b<4?-16*Math.sin(b/4*PI):0;
  const at=[lerp(570,K.at[0],t),lerp(1420,K.at[1],t)-190*4*t*(1-t)*(1-.4*t)+hop],r=(K.r+(1-t)*(i?300:-280)+(b>5?[0,2][(th(f)+i)%2]:0))*DEG,s=CFG.keySize/240*lerp(.45,1,Math.min(1,t*1.4)),v=plane(240,240,at,s,r);
  GL.sprite(TEX['key'+i+'-s'],v,{mode:1,alpha:.55,off:[9+14*(1-t),15+26*(1-t)]});GL.sprite(TEX['key'+i],v);});}
/* ---------- little doors with someone inside ---------- */
const PEEKS=[ // cell, frames, who, hinge
 {c:1,r:12,a:45,b:55,k:'eye',d:'R'},
 {c:0,r:14,a:82,b:97,k:'shoe',d:'R'},{c:0,r:8,a:120,b:137,k:'ear',d:'R'},{c:0,r:7,a:154,b:172,k:'gog',d:'R'},{c:8,r:14,a:200,b:225,k:'nose',d:'L'},{c:1,r:14,a:240,b:257,k:'eye',d:'R'}];
const AJAR={P1:[[8,8,'R',5],[1,15,'U',4],[7,14,'D',6],[0,1,'L',4],[5,0,'U',5]],P4:[[8,9,'R',5],[0,13,'L',6],[2,15,'U',4],[7,8,'D',4],[1,0,'L',5],[7,12,'R',5]]}; // paper never closes perfectly
// the wall rattles: a ring of doors at every knock, all of them just before the big wave
function rattle(f,k,c,r){const g=f>420?f-432:f;let a=0;const d=Math.hypot(c+.5-5,r+.5-11);
 for(const t of TL.knocks){const z=g-t-d*.35;if(z>0&&z<6)a+=.26*Math.exp(-d*.28)*Math.exp(-z*.5)*(.6+.8*hash(k,t));}
 if(g>=60&&g<74){const A=keys(g,[[60,0],[63,.03],[66,.17],[74,.17]]);a+=A*Math.abs(Math.sin(g*2.4+hash(k,5)*6.28))*(.35+.9*hash(k,9));}return a;}
function peeks(f,base,shad,fl,over){for(const p of PEEKS){if(f<p.a||f>p.b)continue;const t=Math.min(1,(f-p.a)/4),z=Math.min(1,(p.b-f)/4),A=138*DEG*Math.min(ss(t)*(1+.12*Math.sin(cl(t)*PI)),ss(z));const x=p.c*U,y=p.r*U;
  quad(base,x,y,U,U,LAY[p.k==='shoe'?'IN':'HOLE'],1);flap(fl,shad,x,y,U,U,p.d,A,.12,p.lay,LAY.IN,.3);
  const q=th(f),clip=[x+1,y+1,x+U-1,y+U-1];
  const put1=(n,pv,sc,o={})=>{const S=CFG.sprites[n];put(n,9,{noPop:1,pivot:pv,scale:sc,dx:x+60-S.at[0],dy:y+60-S.at[1],clip,sha:.4,...o});};
  over.push(()=>p.k==='eye'?put1('lens',[1150+[-90,-90,70,70,0][q%5],590],.235,{noShadow:1,dim:.92}):p.k==='shoe'?put1('pigeon',[1480,1560],.23,{rot:[0,-14,0,-14][q%4]})
   :p.k==='ear'?put1('rabbit',[1060,860],.27,{rot:[-8,8,-8,2][q%4]}):p.k==='gog'?put1('snail',[1660,1050],.27,{rot:[0,0,-9,6][q%4]}):put1('dog',[1700,660],.24,{rot:[0,-6,0,5][q%4]}));}}
/* ---------- the big door and the pigeon ---------- */
function bigDoor(f){const j=(t,a)=>{const x=f-t;return x<0||x>9?0:a*Math.exp(-x*.42)*Math.cos(x*1.5);};const g=f>420?f-432:f;
 if(g>=54&&f<420)return null;const S=65,K=TL.knocks;
 let a=g<0?keys(g,[[-7,0],[-1.5,S+7,'out'],[0,S]]):keys(g,[[17.5,S],[21.5,150,'out'],[24,139],[37.5,139],[41.5,26],[43,40],[50,40],[53,0,'in'],[54,0]]);
 a+=j(K[0],4)+j(K[1],12)+j(K[2],20)+j(K[3],22);return Math.max(a,0)*DEG;}
let BD={};
const turn=(g,t,a,b)=>{const v=keys(g,[[t,a],[t+2,b,'lin']]);return Math.abs(v)<.42?.42*(v<0?-1:1):v;};
function pigeonPeek(f){const g=f>420?f-432:f,[t1,t2]=TL.peek_turns,bk=TL.peek_in;const kn=TL.knocks.reduce((s,t)=>s+(g>=t&&g<t+4?(1-(g-t)/4):0),0);
 const ey=keys(g,[[-6,1760],[-1,1318],[17.5,1318],[21,1172,'out'],[23,1196],[bk,1196],[bk+3,1340,'in'],[bk+4,1318]]),ex=keys(g,[[17.5,678],[21,590],[bk,590],[bk+3,678]]);
 const s=keys(g,[[17.5,1.08],[21,1.2],[23,1.15],[bk,1.15],[bk+3,1.08]]);
 const fx=g<t1+1?1:g<t2+1?0:1,FX=g<t1?1:g<t2?turn(g,t1,1,-1):turn(g,t2,-1,1);const out=g>18.5&&g<bk+2;const q=th(f);
 const o={noPop:1,pivot:[1262,268],fx:FX,scale:s,dx:ex+kn*(-14)-CFG.sprites.pigeon.at[0],dy:ey+kn*8-CFG.sprites.pigeon.at[1],rot:out?(g<t1?[-3,1][q%2]:g<t2?[4,-1][q%2]:-4):kn*-6+(g<17?[0,2.5][q%2]:0),dim:out?1:.9,sha:out?.5:.25};
 return ()=>{const y=out?1396:BD.y;put('pigeon',9,{...o,clip:[BD.x,y,BD.x+BD.s,BD.y+BD.s]});if(out)put('pigeon',9,{...o,clip:[0,0,1080,y]});};}
// curtain call: the bell rings and the cast looks out of three doors under the sign
const CAST={ // pv = image point placed at the door (at = offset from its top left)
 rabbit:{pv:[1230,1000],s:.54,at:[172,186],l:0,up:-18,pose:(q,u)=>({el:[u?-4:[0,-14,4,-6][q%4]],er:[u?4:[0,5,14,2][q%4]],head:[u?u*.3:[-3,3,-2,4][q%4]]}),rot:(q,u)=>u?u*.5:[0,-2,2,0][q%4]},
 dog:{pv:[1500,640],s:.56,at:[140,186],l:1,up:-19,pose:(q,u)=>({head:[u||[-4,3,-2,5][q%4]]}),rot:q=>[0,2,-1,2][q%4]},
 pigeon:{pv:[1262,268],s:.70,at:[128,130],l:0,up:-20,pose:(q,u)=>({head:[u*.6,u?0:[0,26,0,26][q%4],0]}),rot:(q,u)=>u?u*.8:[4,-3,4,-3][q%4]}};
function encore(f){if(f<TL.encore[0].t-5||f>=413)return[];const o=[],end=TL.encore_close,[u0,u1]=TL.look_up;for(const e of TL.encore){const x=f-e.t;if(x<-3.5)continue;const S=e.h*U,X=e.c*U,Y=e.r*U,K=CAST[e.who],q=th(x+30),z=f-end;
  const a=z>0?keys(z,[[1,112],[5.5,0,'in']]):keys(x,[[-3.5,0],[1.2,126,'out'],[3,106],[4.6,115],[6,112]]);if(a<=0)continue;
  const y=z>0?keys(z,[[0,0],[3,460,'in']]):keys(x,[[-1.5,430],[2,-22,'out'],[4,10],[5.5,0]]),up=K.up*(f>=u0&&f<u1?ss((f-u0)/2)*(1-ss((f-u1+2)/2)):0),hold=f>=u0+2&&f<u1-2?0:q;
  const fx=e.who!=='pigeon'?1:f<TL.pigeon_turn?-1:turn(f,TL.pigeon_turn,-1,1),hop=e.who==='pigeon'&&f>TL.pigeon_turn&&f<TL.pigeon_turn+5?-14*Math.sin((f-TL.pigeon_turn)/5*PI):0;
  o.push({x:X,y:Y,w:e.w*U,s:S,a:a*DEG,draw:()=>put(e.who,9,{noPop:1,pivot:K.pv,fx,scale:K.s,dx:X+K.at[0]-(e.who==="pigeon"&&fx>0?38:0)-CFG.sprites[e.who].at[0],dy:Y+K.at[1]+y+hop-CFG.sprites[e.who].at[1],rot:K.rot(hold,up),pose:K.pose(hold,up),
   clip:[X+1,Y-26,e.who==='pigeon'?X+e.w*U+(fx>0?70:-1):X+e.w*U+(K.l?130:0)-1,Y+S-1]})});}return o;}
/* ---------- logo lid, sign, strokes ---------- */
function handOnly(f){const H=TL.hand,a=TL.storm[1].start;if(f<a||f>H.gone)return;const t=keys(f,[[H.leave,0],[H.gone,1,'in']]),d=keys(f,[[a,0],[a+1.2,14],[H.leave,0]]);put('hand',9,{noPop:1,img:'mano-sola',rot:CFG.handRot+10*t,dx:1000*t,dy:d-760*t});}
const lidStart=()=>({at:CFG.lidBig.knob,s:CFG.lidBig.w/376});
function lid(f){const [f0,f1]=TL.lid_fly;if(f<f0)return;const g=CFG.logo,k=g.w/1538,b=lidStart(),W=398,c1=[g.x+(1140+199)*k,g.y+118*k];
 const t=keys(f,[[f0,0],[f1,1,'in']]),s=lerp(b.s,k,t),y=-(f>288?keys(f,[[288,0],[290.5,26,'out'],[293,0,'in'],[294.3,6,'out'],[295.6,0,'in']]):0);
 const ring=t0=>{const z=f-t0;return z<0||z>17?0:Math.exp(-z*.17)*Math.sin(z*1.45);};
 const sq=f>=288&&f<291?1-.10*(1-(f-288)/3):1,a=(13*ring(342)+13*ring(360)+7*ring(288.01)-14*Math.sin(PI*t))*DEG,pv=[W*.607,20],at=[lerp(b.at[0],c1[0]+(pv[0]-199)*k,t),lerp(b.at[1],c1[1]+(pv[1]-118)*k,t)+y-7*Math.abs(ring(342)+ring(360))-60*Math.sin(PI*t)];
 const L=1+3.2*Math.sin(PI*t),shv=plane(W+60,236+60,at,s,a,[pv[0]+30,pv[1]+30],sq);
 GL.sprite(TEX['lid-s'],shv,{mode:1,alpha:.42*cl((f-f0)/1.5),off:[7*L,12*L]});GL.sprite(TEX.lid,plane(W,236,at,s,a,pv,sq),{mode:3,col:[.91,.91,.93]});
 for(const t0 of [288,342,360]){const z=f-t0;if(z<1||z>9)continue;const q=Math.floor(z/2);for(let i=0;i<4;i++){const an=(-158+i*27+[0,4][q%2])*DEG,r=lerp(150,214,1-(1-cl(z/5))**2)+[0,14,4,10][i],v=plane(56,92,[c1[0]+Math.cos(an)*r,c1[1]+22+Math.sin(an)*r*.92],Math.min(1,z/2)*(z>6?1-(z-6)/3.2:1),an+PI/2);
   GL.sprite(TEX['sliver'+i],v,{mode:1,alpha:.35,off:[4,7]});GL.sprite(TEX['sliver'+i],v);}}}
// «Segui» is the biggest door of the film: cut under its place, it swings up from its top edge and lands on the beat; the sentence was behind it
function segui(f,base,shad,fl){const S=CFG.segui,a=TL.segui_open,b=TL.segui;if(f<a-5)return;const x=S.x,y=S.y+S.h;
 const kick=TL.ring.reduce((q,t)=>{const z=f-t;return q+(z>0&&z<12?Math.exp(-z*.28)*Math.abs(Math.sin(z*.9))*7:0);},0);
 const A=f<b?keys(f,[[a-5,0],[a-3.4,9,'out'],[a-1.8,2],[a,16],[b,180,'in']]):180-2.2*cl((f-b)/2)-11*(f<b+6?Math.sin(PI*cl((f-b)/3.2))+.28*Math.sin(PI*cl((f-b-3.2)/2.6)):0)-kick;
 if(f<b+1){quad(base,x,y,S.w,S.h,LAY.P6b,Math.max(.001,1-cl((f-b+3)/4)));}
 const w=f<b?cl((f-a)/6):1;flap(fl,shad,x,y,S.w,S.h,'U',A*DEG,.55*Math.sin(PI*w)*(f<b?1:0),LAY.BL,LAY.SEG,.5,{edge:1,cam:[540,1080,2600]});}
// its slam runs through the doors around and below it
function ripple(f,c,r){const b=TL.segui;if(f<b||f>b+13||r<9&&!(r===5&&c<0))return 0;const d=Math.max(0,(r+.5-9))*.8+Math.abs(c+.5-4.5)*.25,z=f-b-d*.8;return z>0&&z<7?.20*Math.exp(-d*.13)*Math.exp(-z*.34)*Math.abs(Math.sin(z*1.1))*(.6+.8*hash(c,r,4)):0;}
/* ---------- one instant of the film ---------- */
function pageAt(f){let k='P0';for(const w of WAVES)if(f>=w.start)k=w.to;return k==='P6a'&&f>=TL.segui?'P6b':k;}
function draw(f,frozen){ // frozen = index of the wave about to start: draw the page as it is at that moment
 const base=[],shad=[],fl=[],inside=[],state=new Int8Array(NC*NR).fill(LAY.P0),hole=new Float32Array(NC*NR);let active=null,lastEnd=-99;
 WAVES.forEach((w,i)=>{if(f<w.start||(frozen!==undefined&&i>=frozen))return;const to=LAY[w.to],from=w.snap?LAY.SNAP:LAY[w.from],D=w.D;
  if(f>=w.end){state.fill(to);lastEnd=w.end;return;}active=w;state.fill(from);
  for(const d of w.doors){const k=d.r*NC+d.c;d.f=f+(hash(k,JN,7)-.5)*JS;if(d.f<d.s&&i===0){const a=rattle(f,k,d.c,d.r);if(a>.012){state[k]=to;hole[k]=.7;flap(fl,shad,d.c*U,d.r*U,U,U,d.dir,a,a*.5,from,to,.25);}}}
  for(const d of w.doors){const k=d.r*NC+d.c,p=(d.f-d.s)/D;if(p<0)continue;state[k]=to;hole[k]=1-cl((p-.55)/.75);
   if(p<1)flap(fl,shad,d.c*U,d.r*U,U,U,d.dir,swing(p),.75*Math.sin(PI*cl(p/CONTACT)),from,to,.40,{edge:edgeOf(p,D)});}
  for(const d of w.doors){const p=(d.f-d.s)/D;if(p>=CONTACT&&d.nc>=0&&d.nc<NC&&d.nr>=0&&d.nr<NR){const n=d.nr*NC+d.nc,o=w.doors.find(q=>q.c===d.nc&&q.r===d.nr);if(!o||d.f>=o.s)state[n]=to;else if(p>=1)state[n]=to;}}});
 const w=frozen!==undefined?null:active,page=frozen!==undefined?WAVES[frozen].from.replace(/^BL$/,'P6a'):pageAt(f),still=!w,busy=(c,r)=>((f<54||f>424)&&c>=3&&c<7&&r>=9&&r<13)||PEEKS.some(p=>p.c===c&&p.r===r&&f>=p.a&&f<=p.b);
 if(!active&&(f<72||f>424)&&frozen===undefined)for(let r=0;r<NR;r++)for(let c=0;c<NC;c++){const k=r*NC+c;if(busy(c,r))continue;const a=rattle(f,k,c,r);if(a<.012)continue;
   state[k]=f>=60&&f<72?LAY.P1:LAY.HOLE;hole[k]=.7;flap(fl,shad,c*U,r*U,U,U,'LUDR'[Math.floor(hash(k,2)*4)],a,a*.5,LAY.P0,LAY.IN,.25);}
 if(still&&page==='P6b')for(const k of state.keys())state[k]=LAY.P6b;
 if(still&&page==='P6b')for(let r=9;r<NR;r++)for(let c=0;c<NC;c++){const a=ripple(f,c,r);if(a>.012){const k=r*NC+c;state[k]=LAY.HOLE;hole[k]=.7;flap(fl,shad,c*U,r*U,U,U,'U',a,a*.5,LAY.P6b,LAY.IN,.25);}}
 if(still&&AJAR[page]&&f>=lastEnd)for(const [c,r,d,g] of AJAR[page])if(!busy(c,r)){const k=r*NC+c,a=g*DEG*ss((f-lastEnd)/4);if(a<.005)continue;hole[k]=.9;flap(fl,shad,c*U,r*U,U,U,d,a,a*.8,LAY[page],LAY.IN,.55);}
 for(let r=0;r<NR;r++)for(let c=0;c<NC;c++){const k=r*NC+c;quad(base,c*U,r*U,U,U,state[k],hole[k]*.999);}
 if(still||page==='P0'){const list=[];if(still){PEEKS.forEach(p=>p.lay=LAY[page]);peeks(f,base,shad,list,inside);}
  if((page==='P0')&&(f<54||f>424)){const a=bigDoor(f);if(a>0){quad(base,BD.x,BD.y,BD.s,BD.s,LAY.HOLE,1);inside.push(pigeonPeek(f));flap(fl,shad,BD.x,BD.y,BD.s,BD.s,'L',a,.10,LAY.P0,LAY.DOOR,.42,{cam:BD.cam,bdx:400});}}
  if(page==='P6b'&&still)for(const e of encore(f)){quad(base,e.x,e.y,e.w,e.s,LAY.HOLE,1);inside.push(e.draw);flap(fl,shad,e.x,e.y,e.w,e.s,'D',e.a,.10,LAY.P6b,LAY.IN,.42);}
  fl.push(...list);}
 const end=page==='P6a'||page==='P6b';if(end&&still)segui(f,base,shad,fl);
 GL.begin();GL.wall(base,REL);inside.forEach(g=>g());GL.shadows(shad);GL.wall(fl,REL);
 const A=CFG.actors[page],leaving=frozen!==undefined&&WAVES[frozen].to==='G3';if(A&&!leaving){const x=f-A.t;if(x>0)ACT[A.a](x,f);}
 if(page==='G3'&&frozen===undefined&&f<TL.snail.gone+4)ACT.snail(f-CFG.actors.P5.t,f);            // the snail leaves alive, over the doors its wind has opened
 if(end)lid(f);if((page==='G4'||end)&&frozen===undefined)handOnly(f);}
function glimpse(k){GL.begin();const b=[];for(let r=0;r<NR;r++)for(let c=0;c<NC;c++)quad(b,c*U,r*U,U,U,LAY[k],0);GL.wall(b,TEX.flat);
 if(k==='G3')put('hand',9,{noPop:1,rot:CFG.handRot});
 if(k==='G3L')put('hand',9,{noPop:1,rot:CFG.handRot,img:'coperchio'});
 if(k==='G4'){const L=lidStart();GL.sprite(TEX.lid,plane(398,236,L.at,L.s,0,[398*.607,20]),{mode:3,col:[.91,.91,.93]});}
 GL.toLayer(LAY[k]);}
/* ---------- boot ---------- */
const load=u=>new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=()=>no(new Error('image '+u));i.src=u;});
async function boot(){
 [TL,CFG,META]=await Promise.all(['timeline.json','pages.json','assets/cut/meta.json'].map(async u=>JSON.parse(await Type.xhr(u,'text'))));
 const a=await Type.meas('Commenta',800,25),b=await Type.meas('Commenta',800,100);if(!(a.a/b.a<.70))throw new Error('Google Sans Flex did not load');
 const M=META.M,K=META.K,Z=META.size,lc=ln(415,960);CFG.lensUV=[(lc[0]*K+M)/Z,(lc[1]*K+M)/Z,356*K/Z,0];
 CFG.actors={P1:{a:'dog',t:TL.pages.P1-2.2},P2:{a:'pigeon',t:TL.pages.P2-1},P3:{a:'rabbit',t:TL.pages.P3-3},P4:{a:'lens',t:TL.pages.P4-3},P5:{a:'snail',t:TL.snail.start}};BD=CFG.bigdoor;
 {const S=CFG.sprites.hand,g=glob(S.pivot,S.at,S.scale,CFG.handRot*DEG),q=(x,y)=>{const X=(x*2.16-M)/K,Y=(y*2.16-M)/K;return [g[0]*X+g[2]*Y+g[4],g[1]*X+g[3]*Y+g[5]];},kn=q(368,345);CFG.lidBig.knob=[kn[0],kn[1]+34];
  const pt=[[97,480],[145,530],[300,372],[368,330],[480,408],[568,575],[480,602]].map(p=>q(...p)),x0=Math.min(...pt.map(p=>p[0]))-6,x1=Math.max(...pt.map(p=>p[0]))+6,y0=Math.min(...pt.map(p=>p[1])),y1=Math.max(...pt.map(p=>p[1]))+6;CFG.lidCells=(c,r)=>(c+1)*U>x0&&c*U<x1&&(r+1)*U>y0&&r*U<y1;};
 GL.init(document.getElementById('v'),Object.keys(LAY).length,GRID);
 const names=['cane-robot','piccione','portatile','coniglio','lente','lumaca','mano','mano-sola','coperchio','sbuffo0','sbuffo1'];
 await Promise.all(names.map(async n=>{TEX[n]=GL.tex(await load(`assets/cut/${n}.png`));TEX[n+'-s']=GL.tex(await load(`assets/cut/${n}-s.png`),false);}));
 const lb=await load('assets/cut/logo-base.png'),li=await load('assets/cut/logo-lid.png');TEX.lid=GL.tex(li,false);TEX['lid-s']=GL.tex(await load('assets/cut/logo-lid-s.png'),false);
 REL=GL.tex(Type.relief(),false,false);const cv=(w,h,fn)=>{const c=document.createElement('canvas');c.width=w;c.height=h;fn(c.getContext('2d'));return c;};
 TEX.flat=GL.tex(cv(4,4,c=>{c.fillStyle='rgb(128,128,128)';c.fillRect(0,0,4,4);}),false,false);TEX.white=GL.tex(cv(4,4,c=>{c.fillStyle='#fff';c.fillRect(0,0,4,4);}),false,false);
 for(const k of ['P0','P1','P2','P3','P4','P5','P6a','P6b','G3','G3L','G4','BL','SEG']){const p=await Type.poster(k,CFG,lb);GL.layer(LAY[k],p.cv);RECTS[k]=p.rects;}
 const vr=RECTS.P4.find(r=>r.text==='vero');CFG.word=[vr.x+vr.w/2,vr.y+vr.h/2];
 GL.layer(LAY.IN,cv(1080,1920,c=>{c.fillStyle='#8595FF';c.fillRect(0,0,1080,1920);}));GL.layer(LAY.HOLE,cv(1080,1920,c=>{c.fillStyle='#0A0F3A';c.fillRect(0,0,1080,1920);}));
 // inside of the big door: deep blue, with the real logo, seen when the pigeon pushes it open
 const full=await load('../../../brand/logo/ufficiale/logo-bianco.png');GL.layer(LAY.DOOR,cv(1080,1920,c=>{c.fillStyle='#0F26BD';c.fillRect(0,0,1080,1920);const [u,w]=BD.logo,x1=BD.x+400-u,h=w*full.height/full.width;c.imageSmoothingQuality='high';c.drawImage(full,x1-w,BD.y+BD.s*.44-h/2,w,h);}));
 GL.setWhite(LAY.P1,1);GL.setWhite(LAY.P4,1);GL.setWhite(LAY.SEG,1);GL.setWhite(LAY.SNAP,2);
 const kf=await Type.font(900,100),kr=[[8,12],[60,5],[112,9],[114,62],[110,113],[55,116],[9,111],[5,60]];CFG.keys.forEach((k,i)=>{const r=Type.rng(i+40),path=c=>{c.beginPath();kr.forEach((p,n)=>c.lineTo(2*p[0]+r()*8-4,2*p[1]+r()*8-4));c.fill();};
  TEX['key'+i]=GL.tex(cv(240,240,c=>{c.fillStyle='#fbfbfb';path(c);c.fillStyle='#0A0A0D';c.beginPath();c.roundRect(30,30,180,180,30);c.fill();c.strokeStyle='rgba(255,255,255,.30)';c.lineWidth=3;c.beginPath();c.roundRect(44,38,152,152,24);c.stroke();c.fillStyle='#f5f5f7';c.font=kf(152);c.textAlign='center';c.fillText(k.t,120,168);}));
  TEX['key'+i+'-s']=GL.tex(cv(240,240,c=>{c.fillStyle='#000';c.fillRect(0,0,240,240);c.filter='blur(12px)';c.fillStyle='#fff';c.fillRect(26,26,188,188);}),false);});
 for(let i=0;i<4;i++){const r=Type.rng(i+70);TEX['sliver'+i]=GL.tex(cv(80,160,c=>{c.fillStyle='#f5f5f7';c.beginPath();[[29+r()*6,14+r()*16],[46+r()*6,10+r()*16],[50+r()*5,140+r()*10],[34+r()*6,146+r()*8]].forEach(p=>c.lineTo(...p));c.fill();}));}
 ['G3','G3L','G4'].forEach(glimpse);
 const T=[...TL.waves,...TL.storm,{to:'P0',...TL.back_wave}].map(w=>({...w}));let prev='P0';
 WAVES=T.map((w,i)=>{const o=buildWave({...w,from:w.from||(prev==='P6a'?'P6b':prev),snap:/^P[1-6]/.test(prev)},i);prev=w.to;return o;});
 window.__doors=WAVES.map(w=>({to:w.to,start:w.start,pattern:w.pattern,doors:w.doors.map(d=>[d.r,d.c,+(d.s+w.D*CONTACT).toFixed(2)])}));
 window.__waves=WAVES.map(w=>({to:w.to,start:w.start,contact:+(w.doors.reduce((s,d)=>s+d.s,0)/w.doors.length+w.D*CONTACT).toFixed(1),last:+Math.max(...w.doors.map(d=>d.s+w.D)).toFixed(1)}));
 window.__ready=true;}
/* ---------- frames ---------- */
const N=()=>TL.frames;
const SHUTTER=.40;
function subs(f){let n=1;for(const w of WAVES)if(f>w.start-1&&f<w.end)n=24;for(const k in CFG.actors){const x=f-CFG.actors[k].t;if(x>-1&&x<5)n=Math.max(n,24);else if(x>=5&&x<9)n=Math.max(n,6);}
 for(const [a,b,k] of [[0,3,8],[8,11,8],[17,24,24],[25,27,12],[34,36,12],[38,47,14],[48,55,14],[60,66,8],[143,160,16],[189,215,14],[216,222,12],[229,240,24],[253,268,24],[275,296,24],[294,312,24],[312,319,10],[320,331,20],[329,340,20],[338,352,20],[360,370,12],[372,374,8],[378,384,14],[403,411,20],[424,432,24]])if(f>=a&&f<b)n=Math.max(n,k);return f===0?1:n;}
window.renderFrame=async t=>{let f=((t*TL.fps)%N()+N())%N();if(Math.abs(f-Math.round(f))<1e-4)f=Math.round(f)%N();const Q=new URLSearchParams(location.search),n=+(Q.get('sub')||subs(f));
 const need=WAVES.findIndex(w=>w.snap&&f+.6>w.start&&f<w.end);if(need>=0&&snapOf!==need){JS=0;draw(WAVES[need].start-.01,need);GL.toLayer(LAY.SNAP);snapOf=need;}
 for(let i=0;i<n;i++){JN=i;JS=n>1?SHUTTER/n:0;draw((f+(n>1?(i/n)*SHUTTER:0))%N());GL.accumulate(i,n);}GL.show();window.__f=f;};
window.__textRects=()=>{const f=window.__f||0,r=(RECTS[pageAt(f)]||[]).slice();if(f>=TL.segui&&f<414)r.push(...RECTS.SEG);return r;};
boot().catch(e=>{window.__err=String(e&&e.stack||e);console.log('ERR',window.__err);});
})();
