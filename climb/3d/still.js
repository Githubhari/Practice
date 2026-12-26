const {chromium}=require('playwright');(async()=>{const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>{if(m.type()==='error')console.log('CON',m.text())});
await p.goto('http://localhost:8123/main.html');await p.waitForFunction(()=>window.isReady&&window.isReady(),null,{timeout:120000});await p.waitForTimeout(1500);
const ts=JSON.parse(process.argv[2]);const out=process.argv[3];let i=0;for(const t of ts){const t0=Date.now();
 // warm-up a few frames before t so spring bones settle
 for(let w=6;w>=1;w--)await p.evaluate(x=>window.frame(x),Math.max(0,t-w/24));
 await p.evaluate(x=>window.frame(x),t);const d=await p.evaluate(()=>document.querySelector('canvas').toDataURL('image/jpeg',.9));require('fs').writeFileSync(`${out}_${String(i).padStart(2,'0')}.jpg`,Buffer.from(d.split(',')[1],'base64'));console.log(t,(Date.now()-t0)/7|0,'ms/frame');i++;}
await b.close();})();
