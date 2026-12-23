// Fast renderer: node render.cjs <outDir> <frames: "0-431" | "0-431:6" | "72,80,90"> [jpg|png] [query]   -> f_00000.jpg ...
const { chromium } = require('playwright');const fs=require('fs'),path=require('path');
const [out,spec,ext='jpg',query='']=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});
const list=[];for(const s of spec.split(',')){const m=s.match(/^(\d+)-(\d+)(?::(\d+))?$/);if(m)for(let i=+m[1];i<=+m[2];i+=+(m[3]||1))list.push(i);else list.push(+s);}
(async()=>{const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--force-color-profile=srgb','--allow-file-access-from-files']});
 const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('console',m=>console.log('[page]',m.text()));p.on('pageerror',e=>console.log('[pageerror]',e.message));
 const t0=Date.now();await p.goto('file://'+path.resolve(__dirname,'index.html')+(query?'?'+query:''));await p.waitForFunction('window.__ready===true||window.__err',null,{timeout:120000});const er=await p.evaluate('window.__err');if(er){console.log(er);process.exit(1);}
 console.log('ready',((Date.now()-t0)/1000).toFixed(1)+'s');const t1=Date.now();
 for(const f of list){const u=await p.evaluate(async([f,e])=>{await window.renderFrame(f/30);const c=document.getElementById('v');return e==='png'?c.toDataURL('image/png'):c.toDataURL('image/jpeg',1);},[f,ext]);
  fs.writeFileSync(path.join(out,`f_${String(f).padStart(5,'0')}.${ext}`),Buffer.from(u.split(',')[1],'base64'));}
 console.log(list.length+' frames',((Date.now()-t1)/1000/list.length).toFixed(2)+' s/frame');await b.close();})().catch(e=>{console.error(e);process.exit(1);});
