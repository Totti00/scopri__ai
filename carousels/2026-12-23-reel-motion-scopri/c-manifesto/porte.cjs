// writes porte.json: for every wave, [row, column, contact frame] of each door as the page really moves it (read by ../audio/c.py)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');(async()=>{const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--allow-file-access-from-files']});
const p=await b.newPage();await p.goto('file://'+path.resolve(__dirname,'index.html'));await p.waitForFunction('window.__ready||window.__err',null,{timeout:90000});const e=await p.evaluate('window.__err');if(e)throw new Error(e);
fs.writeFileSync(path.join(__dirname,'porte.json'),JSON.stringify(await p.evaluate('window.__doors')));console.log(JSON.stringify(await p.evaluate('window.__waves')));console.log(JSON.stringify(await p.evaluate('window.__fit')));
for(const f of [10,30,90,126,166,200,248,275,295,360]){const r=await p.evaluate(async f=>{await renderFrame(f/30);return __textRects()},f);console.log(f,r.map(x=>`${x.text}[${[x.x,x.y,x.x+x.w,x.y+x.h].map(Math.round)}]`).join(' '));}
await b.close()})();
