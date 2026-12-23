// Life of every world. l = local frame (0 = landing), everything is a pure function of it.
// Positions x,y of the parts are in the 500-px-wide contact pictures (easy to read); U converts to picture units.
const U=2.16, TAU=Math.PI*2, RAD=Math.PI/180;
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), mix=(a,b,t)=>a+(b-a)*t, ss=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)};
const twos=(l,n=2)=>Math.floor(l/n)*n;                          // stop-motion poses
const rnd=i=>{const s=Math.sin(i*127.1+311.7)*43758.5453;return s-Math.floor(s)};
const back=(x,s=1.6)=>{x=clamp(x)-1;return 1+(s+1)*x*x*x+s*x*x}; // ease-out with a small overshoot
const part=(x,y,deg=0,tx=0,ty=0,sc=1)=>[x*U,y*U,deg*RAD,sc,tx,ty,1];
const W0=(l,p,a,o=0)=>a*Math.sin(TAU*(l/p+o));
// closed eyes: list of [from,to] in local frames
const eyes=(l,list)=>{let a=0;for(const [f,t] of list) if(l>=f&&l<t) a=(l===f||l===t-1)&&t-f>3?1:1;return a};
// smooth interpolation between key poses [[frame,value],...]
const key=(l,K)=>{ if(l<=K[0][0]) return K[0][1]; for(let i=1;i<K.length;i++) if(l<=K[i][0]) return mix(K[i-1][1],K[i][1],ss(K[i-1][0],K[i][0],l)); return K[K.length-1][1]; };
// the cat works the Moon like pizza dough: pull (f8-16), toss (f16-28), bigger pull (f32-40), crouch, flip (f47)
const MOON={sx:[[0,1],[7,1],[12,1.055],[15,1.05],[18,.98],[22,.99],[26,.995],[28,1.04],[31,1],[33,1],[37,1.085],[40,1.075],[43,1],[46,1.03],[48,1]],
 ty:[[0,0],[7,0],[12,10],[15,9],[18,-10],[22,-26],[25,-15],[28,10],[31,0],[33,0],[37,16],[40,15],[43,6],[46,20],[48,4],[51,0]],
 tilt:[[0,0],[12,1.4],[15,1.4],[20,-2.8],[24,-2.8],[28,1.6],[32,0],[37,1.8],[40,1.6],[46,2.2],[50,-1.6],[60,-1]]};
const ORDER=['w1','w2','w3','w4','w5','robot'];
const LIFE={
 w1(l,f){ const p=twos(l), q=twos(l,3), m=l<0?Math.min(p+56,32):p, sx=key(m,MOON.sx), sy=1-(sx-1)*.95, ty=key(m,MOON.ty), py=(l>=47?-10*(1-ss(50,58,l)):ty<0?ty*.55:ty)-(1-sy)*205, px=(sx-1)*250, jump=l>46?Math.sin(Math.PI*clamp((l-47)/13)):0;
  const th=Math.PI*ss(47,59,l)*1.0, throwA=W0(p,16,7);
  return {parts:[part(41,-62,W0(q,64,.8)),part(112,-62,W0(q,32,1.1,.3),0,-108),part(454,-62,W0(q,64,.8,.6)),
    part(0,0,0,-px,py),part(88,668,W0(p,32,2.6,.1)),part(300,572,W0(p,32,.7)+key(m,MOON.tilt),0,py*.25),part(0,0,0,W0(q,128,7),W0(q,64,2)),part(456,440,W0(p,20,3.0),0,W0(p,12,2)),part(0,0,0,px,py)],
   arm:throwA, sq:[sx,sy], ty, g1:th,g2:-78*jump+ty,g3:ss(50,60,l),open:l>=47?1:0, flip:Math.abs(Math.cos(th)),lift:-78*jump+ty-9*Math.abs(Math.sin(th))*(th>Math.PI/2?1:0),done:l>=60, see:th>Math.PI/2,
   eyes:eyes(l,[[13,17],[50,99],[-24,-14]]), shade:.75,
   lights:[[25*U,570*U,46,.10*flick(q,1)],[471*U,537*U,34,.12*flick(q,2)],[490*U,640*U,44,.10*flick(q,3)],[140*U,568*U,26,.10*flick(q,4)],[452*U,443*U,26,.28*flick(p,5)]]} },
 w2(l,f){ const p=twos(l), q=twos(l,3), o=ss(46,58,l);
  return {parts:[part(770,420,W0(q,64,1.3,.1),0,W0(q,32,1.5)).map((v,i)=>i==0?v-500*U:v),part(98,655,W0(p,32,3)),part(147,690,W0(p,16,7),0,0),part(424,350,W0(p,24,4),W0(p,16,2)),part(56,366,W0(q,64,.8))],
   open:o,done:l>=59,see:o>0,blur:2.4*(1-ss(47,56,l)),shade:.9,eyes:eyes(l,[[18,21],[38,40]]),
   lights:[[70*U,440*U,70,.10+.10*flick(q,7)],[427*U,352*U,24,.30*flick(p,8)],[70*U,470*U,190,.05*flick(q,7)]],
   glint:l>20&&l<62?ss(22,46,l):0} },
 w3(l,f){ const p=twos(l), q=twos(l,3), o=back((l-47)/12,1.3);
  const wy=W0(l,64,7), wr=W0(l,64,.7,.15), wx=W0(l,128,5);
  return {parts:[part(270,470,wr,wx,wy),part(118,697,W0(p,32,2.5)),part(335,735,W0(p,48,3.5,.3),W0(p,64,5),W0(p,40,6)),part(57,592,W0(p,16,3),W0(p,64,16),W0(p,40,4)),part(444,664,W0(p,16,3,.5),-W0(p,72,16),W0(p,36,4)),part(466,562,W0(p,16,3),-W0(p,80,9),0),part(40,765,W0(q,48,3)),part(53,380,0,W0(p,40,3),W0(p,56,-9))],
   g1:l>46?1.95*o:0,open:l>46?1:0,done:l>=62,see:l>46,shade:1,eyes:eyes(l,[[16,20],[36,38]]),hole:[wr*RAD,270*U,470*U,wx,wy]} },
 w4(l,f){ const p=twos(l), q=twos(l,3), o=ss(47,60,l);
  return {parts:[part(252,668,W0(q,48,1.6),0,W0(q,24,1.2)),part(103,694,W0(p,32,2.6,.2)),part(75,740,W0(p,24,1.6)),part(160,712,W0(p,20,5))],
   open:o,done:l>=62,g1:1+3.2*Math.pow(ss(46,56,l),1.6),g2:ss(47,51,l),g3:1-ss(50,55,l),see:l>47,shade:.75,eyes:eyes(l,[[16,19],[44,99]]),
   lights:[[250*U,395*U,120,.05+.05*Math.sin(TAU*l/32)],[448*U,618*U,24,.25*flick(q,3)]]} },
 w5(l,f){ const p=twos(l), q=twos(l,3), o=clamp((l-46)/13); const turn=p*TAU/72+.35*Math.sin(p*TAU/36);
  return {parts:[part(56,200,W0(p,24,3.2)),part(460,303,W0(p,28,3,.3)),part(44,402,W0(q,40,1.3)),part(142,668,W0(p,32,2.6)),part(190,684,W0(p,16,6)),part(378,622,W0(q,48,2.0,.2)),part(330,665,W0(q,48,2.4,.1),0,W0(q,48,3))],
   open:o*o*(3-2*o),done:l>=62,g1:W0(p,20,1),g2:turn,see:l>46,shade:.9,eyes:eyes(l,[[18,22],[42,99]]),lights:[[240*U,440*U,90,.04*flick(p,4)]]} },
 robot(l,f){ const p=twos(l); // l = f-320
  const wave=ss(4,10,p)*(1-ss(38,46,p))+ss(94,100,p)*(1-ss(154,162,p));
  const raise=key(p,[[4,0],[10,5],[38,5],[46,0],[94,0],[100,2],[116,2],[120,-5],[126,12],[136,8],[142,2],[154,2],[162,0]]);
  const beat=ss(94,98,l)*(1-ss(148,154,l))*(1-ss(114,117,l)*(1-ss(136,142,l)))*(-9*Math.abs(Math.sin(Math.PI*p/16))+3);   // it bounces on the beat
  const bob=beat+key(p,[[114,0],[118,17],[120,18],[122,-8],[124,-24],[126,-20],[128,15],[130,10],[132,-5],[136,0]]);          // and jumps: the landing (f448) shakes the sign
  const ans=[98,114,130].reduce((s,a)=>s+(p>=a?.13*Math.exp(-(p-a)/6)*Math.sin((p-a+1)*.62):0),0);                       // the hair answers the bells
  const slew=l>=130&&l<164?.10*Math.exp(-(p-130)/8)*Math.sin((p-130)*.7):0;
  const look=ss(46,50,l)*(1-ss(74,82,l)), pop=l>=52, hair=l>=46;
  const hk={46:.42,48:.40,50:.44,52:.40,54:1.10,56:1.42,58:1.20,60:.86,62:.94,64:1.12,66:1.06,68:.96,70:1.02}; let k=1; if(hair) k=l>=72?1+W0(p,48,.012)+ans:(hk[twos(l)]??1);
  const sw=pop&&l<80?.5*Math.exp(-(l-52)/9)*Math.sin((l-52)*.8):W0(p,40,.03)+slew;
  const hop=l>=52&&l<76?Math.exp(-(p-52)/8)*Math.sin((p-52)*.55)*10:0;
  return {parts:[part(265,408,(W0(p,48,1.25)*(1-look)+ (pop?W0(p,48,1.4):0)*0)*(1-ss(40,46,l)*(1-ss(84,96,l))),0,-hop),part(0,0),part(0,0),part(383,480,W0(p,56,1.4))],
   g1:hair?1:0,g2:k,g3:sw,open:1,done:true,see:true,shade:1,bob,hole:[0,0,0,0,bob],arm:raise,wr:wave*10*Math.sin(TAU*p/16),glint:l>146&&l<166?ss(148,164,l):0,
   eyes:eyes(l,[[16,22],[66,74],[104,107],[126,140],[146,153]]),hop}; },
};
function flick(l,s){ return Math.sin(l*.9+s*1.7)*.5+Math.sin(l*.37+s*4.1)*.35+(rnd(Math.floor(l/3)+s*31)-.5)*.6; }
