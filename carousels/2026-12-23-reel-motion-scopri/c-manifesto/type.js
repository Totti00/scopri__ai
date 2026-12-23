// Posters: paper colour, flat shapes, big justified type (Google Sans Flex, variable axes) on 1080x1920 canvases.
'use strict';
const Type=(()=>{
 const W=1080,H=1920,made={}; let buf=null;
 const xhr=(u,t)=>new Promise((ok,no)=>{const x=new XMLHttpRequest();x.open('GET',u);x.responseType=t;x.onload=()=>ok(x.response);x.onerror=()=>no(new Error('cannot read '+u));x.send();});
 async function font(w,wd){w=Math.round(w);wd=Math.round(wd*10)/10;const n='G'+w+'_'+String(wd).replace('.','_');
  if(!made[n]){buf=buf||await xhr('../fonts/gsf-latin.woff2','arraybuffer');const f=new FontFace(n,buf.slice(0),{weight:String(w),stretch:wd+'%'});await f.load();document.fonts.add(f);made[n]=1;}
  return s=>`${w} ${s}px ${n}`;}
 const mc=document.createElement('canvas').getContext('2d');
 async function meas(t,w,wd){const f=await font(w,wd);mc.font=f(1000);const m=mc.measureText(t);return {a:m.width/1000,l:-m.actualBoundingBoxLeft/1000,r:m.actualBoundingBoxRight/1000,up:m.actualBoundingBoxAscent/1000,dn:m.actualBoundingBoxDescent/1000};}
 const AX=[25,50,75,100,125,151], padX=.085, gap=.155;
 const split=t=>{const out=[];t.replace(/\[([^\]]+)\]|([^\[\]]+)/g,(m,a,b)=>{if(a)out.push({t:a,box:1});else out.push({t:b.trim(),sp0:/^\s/.test(b),sp1:/\s$/.test(b)});});return out;};
 function place(items,ms,s,x){ // ink-aligned positions
  let X=x;const out=[];
  items.forEach((it,i)=>{const m=ms[i];const pre=i?(items[i-1].sp1||it.sp0?gap*s:.05*s):0;X+=pre;
   if(it.box){const p=padX*s;out.push({it,m,x:X+p-m.l*s,bx:X,bw:(m.r-m.l)*s+2*p});X+=(m.r-m.l)*s+2*p;}
   else{out.push({it,m,x:X-m.l*s});X+=(m.r-m.l)*s;}});
  return {out,end:X};}
 async function layout(L,x0,x1){
  const items=split(L.t);let wd=L.wd;const at=async v=>Promise.all(items.map(i=>meas(i.t,L.w,v)));
  let s=L.s;
  if(!wd){const ws=[];for(const a of AX)ws.push(place(items,await at(a),s,x0).end-x0);const T=x1-x0;
   if(T<=ws[0]){wd=25;s*=T/ws[0];}else if(T>=ws[5]){wd=151;s*=T/ws[5];}
   else{const k=ws.findIndex((v,i)=>v<=T&&ws[i+1]>T);wd=AX[k]+(AX[k+1]-AX[k])*(T-ws[k])/(ws[k+1]-ws[k]);wd=Math.round(wd*10)/10;}
   let e=place(items,await at(wd),s,x0).end-x0;s*=T/e;}
  const p=place(items,await at(wd),s,x0);const f=await font(L.w,wd);
  return {f:f(s),s,wd,b:L.b,parts:p.out,end:p.end};}
 const rng=seed=>()=>{seed|=0;seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};
 // a rectangle cut with scissors: four almost straight sides
 function cutRect(c,x,y,w,h,r,j=2.2){c.beginPath();const k=()=>(r()-.5)*2*j;const P=[[x+k(),y+k()],[x+w*(.35+.3*r()),y+k()*.6],[x+w+k(),y+k()],[x+w+k()*.6,y+h*(.4+.2*r())],[x+w+k(),y+h+k()],[x+w*(.35+.3*r()),y+h+k()*.6],[x+k(),y+h+k()],[x+k()*.6,y+h*(.4+.2*r())]];P.forEach((p,i)=>i?c.lineTo(...p):c.moveTo(...p));c.closePath();}
 async function poster(key,cfg,logo){const P=cfg.pages[key],cv=document.createElement('canvas');cv.width=W;cv.height=H;const c=cv.getContext('2d',{colorSpace:'srgb'});
  c.fillStyle=P.bg;c.fillRect(0,0,W,H);const rects=[],r=rng(key.charCodeAt(1)*77+5);
  if(P.shape){const S=P.shape;c.fillStyle=S.c;
   if(S.k==='disc'){c.beginPath();c.arc(S.x,S.y,S.r,0,7);c.fill();}
   if(S.k==='poly'){c.beginPath();S.p.forEach((p,i)=>i?c.lineTo(...p):c.moveTo(...p));c.closePath();c.fill();}
   if(S.k==='stripes'){let y=S.y;for(const h of [70,46,104,30,80,52]){const x=r()*90-60;c.beginPath();c.moveTo(-20,y);c.lineTo(1100,y-60);c.lineTo(1100,y-60+h);c.lineTo(-20,y+h);c.fill();y+=h+34;}}}
  for(const L of [...(P.lines||[]),...(P.left||[])]){const l=await layout(L,L.x0||cfg.x0,L.x1||cfg.x1);c.font=l.f;c.textBaseline='alphabetic';
   for(const p of l.parts){
    if(p.it.box){const up=Math.max(p.m.up,.56)*l.s+.07*l.s,dn=p.m.dn*l.s+.075*l.s;p.by=l.b-up;p.bh=up+dn;c.fillStyle=P.box;cutRect(c,p.bx,p.by,p.bw,p.bh,r);c.fill();c.fillStyle=P.boxInk;}
    else c.fillStyle=P.ink;
    c.fillText(p.it.t,p.x,l.b);
    rects.push({text:p.it.t,x:p.it.box?p.bx:p.x+p.m.l*l.s,y:p.it.box?p.by:l.b-p.m.up*l.s,w:p.it.box?p.bw:(p.m.r-p.m.l)*l.s,h:p.it.box?p.bh:(p.m.up+p.m.dn)*l.s,opacity:1});}
   (window.__fit=window.__fit||{})[key+' '+L.t]={wdth:l.wd,size:Math.round(l.s)};}
  if(P.logo){const g=cfg.logo;c.drawImage(logo,g.x,g.y,g.w,g.w*logo.height/logo.width);rects.push({text:'Scopri AI (logo)',x:g.x,y:g.y,w:g.w,h:g.w*600/1538,opacity:1});}
  return {cv,rects};}
 // Paper: R = cuts and door planes, G = fibres, B = cuts for the white pages (thinner, irregular, 30% only scored) (0.5 = neutral)
 function relief(){const cv=document.createElement('canvas');cv.width=W;cv.height=H;const c=cv.getContext('2d'),r=rng(20261223),U=120;
  c.fillStyle='rgb(128,128,128)';c.fillRect(0,0,W,H);
  for(let j=0;j<16;j++)for(let i=0;i<9;i++){const x=i*U,y=j*U,a=r()*6.28,k=2+r()*3,g=c.createLinearGradient(x+60-60*Math.cos(a),y+60-60*Math.sin(a),x+60+60*Math.cos(a),y+60+60*Math.sin(a)),o=(r()-.5)*3.4;
   g.addColorStop(0,`rgb(${128+o+k},${128+o+k},${128+o+k})`);g.addColorStop(1,`rgb(${128+o-k},${128+o-k},${128+o-k})`);c.fillStyle=g;c.fillRect(x,y,U,U);}
  const seg=(x0,y0,x1,y1,v)=>{ // one cut: dark slit with small uncut bridges, light lip on the far side
   const n=6;let run=[];const pts=[];for(let k=0;k<=n;k++){const t=k/n,j=(r()-.5)*1.1;pts.push([x0+(x1-x0)*t+(v?j:0),y0+(y1-y0)*t+(v?0:j)]);}
   const crease=r()<.25,br=.2+.6*r();
   const draw=(dx,dy,col,w)=>{c.strokeStyle=col;c.lineWidth=w;c.beginPath();pts.forEach((p,k)=>k?c.lineTo(p[0]+dx,p[1]+dy):c.moveTo(p[0]+dx,p[1]+dy));c.stroke();};
   draw(v?1.7:0,v?0:1.7,crease?'rgba(255,255,255,.16)':'rgba(255,255,255,.27)',1.3);draw(v?-3:0,v?0:-3,'rgba(0,0,0,.05)',5);draw(0,0,crease?'rgba(0,0,0,.24)':`rgba(0,0,0,${.48+.2*r()})`,crease?1.2:1.25+.5*r());
   if(!crease){const X=x0+(x1-x0)*br,Y=y0+(y1-y0)*br;c.fillStyle='rgb(126,126,126)';c.fillRect(X-(v?2:4),Y-(v?4:2),v?4:8,v?8:4);}};
  for(let j=0;j<16;j++)for(let i=1;i<9;i++)seg(i*U,j*U+3,i*U,j*U+U-3,true);
  for(let j=1;j<16;j++)for(let i=0;i<9;i++)seg(i*U+3,j*U,i*U+U-3,j*U,false);
  const wc=document.createElement('canvas');wc.width=W;wc.height=H;const e=wc.getContext('2d');e.fillStyle='rgb(128,128,128)';e.fillRect(0,0,W,H);
  const wseg=(x0,y0,x1,y1,v)=>{const k=r(),b=6+20*r(),m=.18+.64*r(),j=()=>(r()-.5)*1.3,al=k<.30?.05:.20+.16*r();e.lineWidth=1.5;e.strokeStyle=`rgba(0,0,0,${al})`;
   const L=120,p=t=>v?[x0+j(),y0+(y1-y0)*t]:[x0+(x1-x0)*t,y0+j()];const line=(a,z)=>{if(z<=a)return;e.beginPath();const A=p(a),M=p((a+z)/2),Z=p(z);e.moveTo(...A);e.lineTo(...M);e.lineTo(...Z);e.stroke();};line(0,m-b/2/L);line(m+b/2/L,1);};
  for(let j=0;j<16;j++)for(let i=1;i<9;i++)wseg(i*U,j*U+2+5*r(),i*U,j*U+U-2-5*r(),true);
  for(let j=1;j<16;j++)for(let i=0;i<9;i++)wseg(i*U+2+5*r(),j*U,i*U+U-2-5*r(),j*U,false);
  const f=document.createElement('canvas');f.width=W;f.height=H;const q=f.getContext('2d');q.fillStyle='rgb(128,128,128)';q.fillRect(0,0,W,H);
  const nz=(w,h,amp,al)=>{const n=document.createElement('canvas');n.width=w;n.height=h;const d=n.getContext('2d'),im=d.createImageData(w,h);for(let k=0;k<w*h;k++){const v=128+(r()+r()-1)*amp;im.data[4*k]=im.data[4*k+1]=im.data[4*k+2]=v;im.data[4*k+3]=255;}d.putImageData(im,0,0);q.globalAlpha=al;q.imageSmoothingQuality='high';q.drawImage(n,0,0,W,H);q.globalAlpha=1;};
  nz(14,25,120,.35);nz(90,160,120,.4);nz(540,960,127,.42);
  q.lineCap='round';for(let k=0;k<5200;k++){const x=r()*W,y=r()*H,a=r()*6.28,l=8+r()*30,b=(r()-.5)*14;q.strokeStyle=r()<.55?`rgba(255,255,255,${.05+.13*r()})`:`rgba(0,0,0,${.04+.11*r()})`;q.lineWidth=.7+r()*.9;q.beginPath();q.moveTo(x,y);q.quadraticCurveTo(x+Math.cos(a)*l*.5-Math.sin(a)*b,y+Math.sin(a)*l*.5+Math.cos(a)*b,x+Math.cos(a)*l,y+Math.sin(a)*l);q.stroke();}
  const A=c.getImageData(0,0,W,H),B=q.getImageData(0,0,W,H),D=e.getImageData(0,0,W,H);for(let k=0;k<W*H;k++){A.data[4*k+1]=B.data[4*k];A.data[4*k+2]=D.data[4*k];}c.putImageData(A,0,0);return cv;}
 return {xhr,font,meas,poster,cutRect,relief,rng,W,H};
})();
