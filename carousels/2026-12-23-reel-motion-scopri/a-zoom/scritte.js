// Titles, sign and logo as paper objects hanging in the set. Everything is in STAGE px (1080x1920) of its own world.
const TITLES={ w1:[['Fin dove'],['arriva ','[l’AI]','?']], w2:[['Legge i papiri'],['[bruciati]','.']], w3:[['Studia la lingua'],['delle ','[balene]','.']],
 w4:[['Cerca nuovi'],['[antibiotici]','.']], w5:[['Impara i lavori'],['di ','[casa]','.']], robot:[['Ogni giorno'],['più in ','[là]','.']] };
const PAPER='#F5F5F7', INK='#0F26BD', K=2.2; // atlas px per stage px
const FONT=(px,w=800)=>`${w} ${px}px GSF`;
let paperTile=null;
function makePaperTile(){ const c=document.createElement('canvas'); c.width=c.height=256; const x=c.getContext('2d'), d=x.createImageData(256,256); let s=12345; const r=()=>{s=(s*16807)%2147483647;return s/2147483647};
  const a=new Float32Array(65536).map(()=>r()-.5), g=(i,j)=>a[((j+256)%256)*256+(i+256)%256];
  for(let j=0;j<256;j++)for(let i=0;i<256;i++){ let v=0; for(let k=-3;k<=3;k++) v+=g(i+k,j)+.6*g(i,j+k); v=v*.35+g(i,j)*.8; const o=(j*256+i)*4, q=128+v*150; d.data[o]=d.data[o+1]=d.data[o+2]=q; d.data[o+3]=255; } x.putImageData(d,0,0); return c; }
class Atlas{ // shelf-packed canvas -> mipmapped texture
  constructor(w=2048,h=2048){ this.c=document.createElement('canvas'); this.c.width=w; this.c.height=h; this.x=8; this.y=8; this.r=0; this.items=[]; }
  add(w,h,draw){ w=Math.ceil(w); h=Math.ceil(h); if(this.x+w+8>this.c.width){ this.x=8; this.y+=this.r+8; this.r=0; } const s={x:this.x,y:this.y,w,h}; if(this.y+h>this.c.height) throw new Error('atlas full');
    const t=document.createElement('canvas'); t.width=w; t.height=h; draw(t.getContext('2d'),w,h); this.c.getContext('2d').drawImage(t,s.x,s.y); this.x+=w+8; this.r=Math.max(this.r,h);
    s.uv=[s.x/this.c.width,s.y/this.c.height,(s.x+w)/this.c.width,(s.y+h)/this.c.height]; return s; } }
// paints a flat shape (given by a draw function) as thick cut paper: side, face with grain, lit edge
function paper(ctx,w,h,shape,{side=5,face=PAPER,grain=.05}={}){
  const lay=()=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
  const m=lay(),mx=m.getContext('2d'); mx.fillStyle='#fff'; mx.strokeStyle='#fff'; shape(mx);
  const tint=(col)=>{const c=lay(),x=c.getContext('2d');x.drawImage(m,0,0);x.globalCompositeOperation='source-in';x.fillStyle=col;x.fillRect(0,0,w,h);return c};
  const dark=tint('#8d95b8'), mid=tint('#b9c0d8'); for(let i=side*K;i>0;i--) ctx.drawImage(i>side*K*.5?dark:mid,i*.45,i*.8);
  const f=tint(face),x=f.getContext('2d'); x.globalCompositeOperation='source-atop';
  x.globalAlpha=grain; const p=x.createPattern(paperTile,'repeat'); const o=x.globalCompositeOperation; x.fillStyle=p; x.fillRect(0,0,w,h);
  x.globalAlpha=.06; const g=x.createLinearGradient(0,0,w*.3,h); g.addColorStop(0,'#ffffff'); g.addColorStop(1,'#3c4a86'); x.fillStyle=g; x.fillRect(0,0,w,h); x.globalAlpha=1;
  // lit upper-left edge
  const inv=lay(),ix=inv.getContext('2d'); ix.fillStyle='#fff'; ix.fillRect(0,0,w,h); ix.globalCompositeOperation='destination-out'; ix.drawImage(m,1.6,2.2); x.globalAlpha=.9; x.drawImage(inv,0,0); x.globalAlpha=1;
  ctx.drawImage(f,0,0); }
function shadow(ctx,w,h,shape,blur){ ctx.filter=`blur(${blur}px)`; ctx.fillStyle='rgba(2,8,60,1)'; shape(ctx); ctx.filter='none'; }

function buildTitle(world){ const at=new Atlas(2048,2560); const F=world==='w3'?113:116; const T={world,at,letters:[],threads:[]}; const M0=document.createElement('canvas').getContext('2d'); M0.font=FONT(F*K); M0.letterSpacing=1.5*K+'px';
  const M={measureText:t=>{const m=M0.measureText(t);return{width:m.width/K,l:-m.actualBoundingBoxLeft/K,r:m.actualBoundingBoxRight/K,actualBoundingBoxAscent:m.actualBoundingBoxAscent/K}}};  // same optical size as the drawing
  const BL=[339,467], CAP=.72*F, words_=[]; let seed=ORDER.indexOf(world)*50+3;
  TITLES[world].forEach((segs,li)=>{ const PX=19; let w=0; const meas=segs.map(s=>{const b=s[0]==='['; const t=(b?s.slice(1,-1):s).trimEnd(); const q=M.measureText(t); return {b,t,ink:q.l,w:q.r-q.l+(b?PX*2:0)}}); const gap=i=>i<=0?0:meas[i-1].b?9:27; meas.forEach((m,i)=>w+=m.w+gap(i)); let x=540-w/2;   // centred on the ink
    meas.forEach((m,mi)=>{ x+=gap(mi);
      if(m.b){ const bw=m.w,bh=F*1.03,by=BL[li]-CAP-(bh-CAP)/2, pad=26; const rr=(c)=>{c.beginPath();c.roundRect(pad*K,pad*K,bw*K,bh*K,9*K);c.fill()};
        const s=at.add((bw+pad*2)*K,(bh+pad*2)*K,(c,W,H)=>{paper(c,W,H,rr,{side:7,grain:.045}); c.font=FONT(F*K); c.letterSpacing=1.5*K+'px'; c.fillStyle=INK; c.globalAlpha=1; c.fillText(m.t,(pad+PX-m.ink)*K,(pad+(bh-CAP)/2+CAP)*K);
            c.globalCompositeOperation='source-atop'; c.globalAlpha=.05; c.fillStyle=c.createPattern(paperTile,'repeat'); c.fillRect(0,0,W,H); });
        const sh=at.add((bw+pad*2)*K/2,(bh+pad*2)*K/2,(c,W,H)=>{c.scale(.5,.5);shadow(c,W,H,rr,9*K)});
        T.letters.push({li,x:x-pad,y:by-pad,w:bw+pad*2,h:bh+pad*2,s,sh,px:x+bw/2,py:by,rot:(rnd(seed++)-.5)*.9,sign:true,ch:m.t,box:[x,by,bw,bh]});
        words_.push({li,want:[x+bw*.1,x+bw*.9],lo:x+14,hi:x+bw-14}); }
      else { let pre=''; const words=[]; let cur=null; for(let i=0;i<m.t.length;i++){ const ch=m.t[i]; const x0=M.measureText(m.t.slice(0,i+1)).width-M.measureText(ch).width-m.ink; if(ch===' '){cur=null;continue}
          const cw=M.measureText(ch).width,pad=18; const seg=(c)=>{c.font=FONT(F*K);c.fillText(ch,pad*K,(pad+F*.80)*K)};
          const s=at.add((cw+pad*2)*K,(F*1.05+pad*2)*K,(c,W,H)=>paper(c,W,H,seg,{side:4.5})); const sh=at.add((cw+pad*2)*K/2,(F*1.05+pad*2)*K/2,(c,W,H)=>{c.scale(.5,.5);shadow(c,W,H,seg,7*K)});
          const mt=M.measureText(ch); const top=BL[li]-mt.actualBoundingBoxAscent; const L={li,x:x+x0-pad,y:BL[li]-F*.80-pad,w:cw+pad*2,h:F*1.05+pad*2,s,sh,px:x+x0+cw/2,py:top,rot:(rnd(seed++)-.5)*3.0,ch,box:[x+x0,top,cw,BL[li]-top]}; T.letters.push(L); if(!cur){cur=[];words.push(cur)} cur.push(L); }
        for(const wd of words){ const a=wd.filter(L=>/[A-Za-zàùè]/.test(L.ch)); if(!a.length) continue; const pick=a.length>2?[a[0],a[a.length-1]]:[a[0]]; words_.push({li,want:pick.map(L=>L.ch==='L'?L.box[0]+L.box[2]*.2:L.px),lo:a[0].box[0]+6,hi:a[a.length-1].box[0]+a[a.length-1].box[2]-6}); } }
      x+=m.w; }); });
  // threads start and end on real ink: rays through the drawn lines
  const ray=[0,1].map(li=>{ const c=document.createElement('canvas'); c.width=1080; c.height=620; const x=c.getContext('2d',{willReadFrequently:true}); for(const L of T.letters) if(L.li===li) x.drawImage(at.c,L.s.x,L.s.y,L.s.w,L.s.h,L.x,L.y,L.w,L.h); const d=x.getImageData(0,0,1080,620).data;
    return Array.from({length:1080},(_,i)=>{ let t=-1,b=-1; for(let j=0;j<620;j++) if(d[(j*1080+i)*4+3]>150){ if(t<0)t=j; b=j; } return [t,b]; }); });
  for(const w of words_){ const used=[]; const near=T.letters.filter(L=>L.li===w.li&&L.px>w.lo-30&&L.px<w.hi+30), okTop=x=>{ const t=ray[w.li][x][0]; return t>=0&&near.some(L=>x>=L.box[0]-(L.sign?0:4)&&x<=L.box[0]+L.box[2]+4&&t<=L.box[1]+9); };
    for(const wx of w.want){ let best=null; for(let d=0;d<130&&best===null;d++) for(const s of [1,-1]){ const x=Math.round(wx+s*d); if(x<w.lo||x>w.hi||used.some(u=>Math.abs(u-x)<64)||!okTop(x)) continue; if(w.li&&(ray[0][x][1]<BL[0]-12||ray[0][x-3][1]<BL[0]-14||ray[0][x+3][1]<BL[0]-14)) continue; best=x; break; }
      if(best!==null){ used.push(best); T.threads.push({li:w.li,x:best,y:ray[w.li][best][0]+7,top:w.li?ray[0][best][1]-7:-1500}); } }
    if(!used.length){ const x=Math.round(w.want[0]); T.threads.push({li:w.li,x,y:ray[w.li][x][0]+7,top:-1500}); } }
  T.text=TITLES[world].map(s=>s.join('').replace(/[\[\]]/g,'')); return T; }

// ---- ending: logo, lid, sign, subline -------------------------------------------------
const LOGO={w:610,x:235,y:262}; LOGO.k=LOGO.w/1538;                     // position of the whole logo picture on the stage
const LIDF={x:1150,y:0,w:388,h:230};                                     // flat lid in logo px
const SIGN={F:124,cy:612,h:164}, SUB={F:50,b:[778,842],t:['Novità, scoperte','e cose assurde fatte con l’AI.']};
function buildEnd(logoImg,lidImg){ const at=new Atlas(3072,2400), E={at}; const kk=K*LOGO.k;
  const wordShape=c=>{ c.save(); c.beginPath(); c.rect(0,0,W,H); c.clip(); c.drawImage(wc,20*K,20*K,1538*kk,600*kk); c.restore(); }; const W=1538*kk+40*K,H=600*kk+40*K;
  const wc=document.createElement('canvas'); wc.width=1538; wc.height=600; const wx=wc.getContext('2d'); wx.drawImage(logoImg,0,0); wx.clearRect(1100,0,438,233);
  const lc=document.createElement('canvas'); lc.width=LIDF.w; lc.height=LIDF.h; lc.getContext('2d').drawImage(logoImg,-LIDF.x,-LIDF.y); lc.getContext('2d').clearRect(0,233,1,1);
  E.word=at.add(W,H,(c)=>paper(c,Math.ceil(W),Math.ceil(H),wordShape,{side:3.5,grain:.035})); E.wordSh=at.add(W/2,H/2,(c)=>{c.scale(.5,.5);c.filter='blur(14px) brightness(0)';wordShape(c)});
  const LW=LIDF.w*kk+40*K,LH=LIDF.h*kk+40*K; E.lidShape=c=>c.drawImage(lc,20*K,20*K,LIDF.w*kk,LIDF.h*kk);
  E.lid=at.add(LW,LH,(c)=>paper(c,Math.ceil(LW),Math.ceil(LH),E.lidShape,{side:3.5,grain:.03})); E.lidSh=at.add(LW/2,LH/2,(c)=>{c.scale(.5,.5);c.filter='blur(12px) brightness(0)';E.lidShape(c)});
  const M=document.createElement('canvas').getContext('2d'); M.font=FONT(SIGN.F*K); const mt=M.measureText('Segui'), inkL=-mt.actualBoundingBoxLeft/K; SIGN.w=mt.actualBoundingBoxRight/K-inkL+112; const pad=30;
  const rr=c=>{c.beginPath();c.roundRect(pad*K,pad*K,SIGN.w*K,SIGN.h*K,14*K);c.fill()};
  E.sign=at.add((SIGN.w+pad*2)*K,(SIGN.h+pad*2)*K,(c,w,h)=>{ paper(c,w,h,rr,{side:9,grain:.045}); c.font=FONT(SIGN.F*K); c.fillStyle=INK; c.fillText('Segui',(pad+56-inkL)*K,(pad+SIGN.h/2+SIGN.F*.335)*K); c.fillStyle='#8d95b8'; for(const x of [44,SIGN.w-44]){c.beginPath();c.arc((pad+x)*K,(pad+17)*K,5*K,0,7);c.fill()} });
  E.signSh=at.add((SIGN.w+pad*2)*K/2,(SIGN.h+pad*2)*K/2,(c)=>{c.scale(.5,.5);shadow(c,0,0,rr,10*K)});
  E.sub=SUB.t.map(t=>{ M.font=FONT(SUB.F*K,650); const mt=M.measureText(t), l=-mt.actualBoundingBoxLeft/K, w=mt.actualBoundingBoxRight/K-l; const sh=c=>{c.font=FONT(SUB.F*K,650);c.fillText(t,(20-l)*K,(20+SUB.F*.8)*K)}; return {w,t,s:at.add((w+40)*K,(SUB.F*1.1+40)*K,(c,a,b)=>paper(c,a,b,sh,{side:1.6,grain:.02})),sh:at.add((w+40)*K/2,(SUB.F*1.1+40)*K/2,(c)=>{c.scale(.5,.5);shadow(c,0,0,sh,6*K)})}; });
  return E; }
// dots: flour and bubbles
function dotCanvas(){ const c=document.createElement('canvas'); c.width=c.height=64; const x=c.getContext('2d'),g=x.createRadialGradient(32,32,0,32,32,30); g.addColorStop(0,'rgba(255,255,255,1)'); g.addColorStop(.45,'rgba(255,255,255,.85)'); g.addColorStop(1,'rgba(255,255,255,0)'); x.fillStyle=g; x.fillRect(0,0,64,64); return c; }
