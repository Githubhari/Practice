// usage: node render.js <html> <out.mp4>
const {chromium}=require('playwright');const {spawn}=require('child_process');
(async()=>{const [html,out]=process.argv.slice(2);const FPS=30;
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:1000}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('file://'+html+'?render');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
const dur=await p.evaluate(()=>window.__ew.dur);const n=Math.round(dur*FPS);console.log('duration',dur,'frames',n);
const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',String(FPS),'-i','-','-vf','pad=1920:1080:60:0:color=0xd6c29c,format=yuv420p','-c:v','libx264','-preset','medium','-crf','20','-movflags','+faststart',out],{stdio:['pipe','inherit','inherit']});
for(let i=0;i<n;i++){const d=await p.evaluate(dt=>{window.__ew.frame(dt);return document.getElementById('c').toDataURL('image/jpeg',.93).split(',')[1];},1/FPS);
 if(!ff.stdin.write(Buffer.from(d,'base64')))await new Promise(r=>ff.stdin.once('drain',r));}
ff.stdin.end();await new Promise(r=>ff.on('close',r));console.log('errors',errs);await b.close();})();
