// Render an Eraser War episode page to a 40 s 1920x1080 MP4 with music and sound effects.
// usage: node tools/render-video.js <abs path to episode.html> <abs path to out.mp4> [--seed N] [--no-audio]
// Needs Playwright (pre-installed), ffmpeg and python3 with numpy.
const {chromium}=require('playwright');const {spawn,execFileSync}=require('child_process');
const fs=require('fs'),path=require('path'),os=require('os');
(async()=>{
const argv=process.argv.slice(2);const noAudio=argv.includes('--no-audio');
const si=argv.indexOf('--seed');const seed=si>=0?argv[si+1]:null;
const [html,out]=argv.filter((a,i)=>!a.startsWith('--')&&(si<0||i!==si+1));const FPS=30;
const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'ew-'));const silent=noAudio?out:path.join(tmp,'video.mp4');
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:1000}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('file://'+html+'?render');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
const dur=await p.evaluate(()=>window.__ew.dur);const n=Math.round(dur*FPS);console.log('duration',dur,'frames',n);
const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',String(FPS),'-i','-','-vf','pad=1920:1080:60:0:color=0xd6c29c,format=yuv420p','-c:v','libx264','-preset','medium','-crf','20','-movflags','+faststart',silent],{stdio:['pipe','inherit','inherit']});
for(let i=0;i<n;i++){const d=await p.evaluate(dt=>{window.__ew.frame(dt);return document.getElementById('c').toDataURL('image/jpeg',.93).split(',')[1];},1/FPS);
 if(!ff.stdin.write(Buffer.from(d,'base64')))await new Promise(r=>ff.stdin.once('drain',r));}
ff.stdin.end();await new Promise(r=>ff.on('close',r));
const cues=await p.evaluate(d=>({dur:d,marks:window.__ew.marks,events:window.__ew.fxlog}),dur);
await b.close();console.log('errors',errs);
if(noAudio)return;
const cj=path.join(tmp,'cues.json'),wav=path.join(tmp,'bgm.wav');fs.writeFileSync(cj,JSON.stringify(cues));
const ep=(path.basename(html).match(/\d+/)||['1'])[0];
execFileSync('python3',[path.join(__dirname,'make-bgm.py'),cj,wav,'--seed',seed||ep],{stdio:'inherit'});
execFileSync('ffmpeg',['-y','-loglevel','error','-i',silent,'-i',wav,'-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','44100','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],{stdio:'inherit'});
fs.copyFileSync(cj,out.replace(/\.mp4$/,'.cues.json'));
fs.rmSync(tmp,{recursive:true,force:true});console.log('wrote',out);
})();
