const {chromium}=require('playwright');const {spawn}=require('child_process');
(async()=>{const out=process.argv[2],t0=+process.argv[3],t1=+process.argv[4];const FPS=24;
const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://localhost:8123/main.html');await p.waitForFunction(()=>window.isReady&&window.isReady(),null,{timeout:180000});await p.waitForTimeout(2000);
const ff=spawn('ffmpeg',['-loglevel','error','-y','-f','image2pipe','-framerate',String(FPS),'-c:v','mjpeg','-i','-','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p',out]);
const n0=Math.round(t0*FPS),n1=Math.round(t1*FPS);for(let w=8;w>=1;w--)await p.evaluate(x=>window.frame(x),Math.max(0,(n0-w)/FPS));
for(let n=n0;n<n1;n++){await p.evaluate(x=>window.frame(x),n/FPS);const d=await p.evaluate(()=>document.querySelector('canvas').toDataURL('image/jpeg',.92));
 if(!ff.stdin.write(Buffer.from(d.split(',')[1],'base64')))await new Promise(r=>ff.stdin.once('drain',r));if(n%48==0)console.log(out,n,'/',n1);}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();})();
