// Render an Eraser War episode page to an MP4 with music and sound effects.
// Horizontal pages give 1920x1080; pages with <html data-format="vertical"> give a 1080x1920 Short.
// Writes: out.mp4 (full mix), out-voice.mp4 (music turned down for a narration track on top),
//         out.beats.txt (timestamped story beats to write narration from), out.cues.json.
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
const dur=await p.evaluate(()=>window.__ew.dur);const vert=await p.evaluate(()=>!!window.__ew.vertical);const n=Math.round(dur*FPS);console.log('duration',dur,'frames',n);
const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',String(FPS),'-i','-','-vf',vert?'format=yuv420p':'pad=1920:1080:60:0:color=0xd6c29c,format=yuv420p','-c:v','libx264','-preset','medium','-crf','20','-movflags','+faststart',silent],{stdio:['pipe','inherit','inherit']});
for(let i=0;i<n;i++){const d=await p.evaluate(dt=>{window.__ew.frame(dt);return document.getElementById('c').toDataURL('image/jpeg',.93).split(',')[1];},1/FPS);
 if(!ff.stdin.write(Buffer.from(d,'base64')))await new Promise(r=>ff.stdin.once('drain',r));}
ff.stdin.end();await new Promise(r=>ff.on('close',r));
const cues=await p.evaluate(d=>({dur:d,marks:window.__ew.marks,events:window.__ew.fxlog}),dur);
await b.close();console.log('errors',errs);
if(noAudio)return;
const cj=path.join(tmp,'cues.json'),wav=path.join(tmp,'bgm.wav');fs.writeFileSync(cj,JSON.stringify(cues));
const ep=(path.basename(html).match(/\d+/)||['1'])[0];
const mux=(w,o,lufs)=>execFileSync('ffmpeg',['-y','-loglevel','error','-i',silent,'-i',w,'-map','0:v','-map','1:a','-c:v','copy','-af',`loudnorm=I=${lufs}:TP=-1.5:LRA=11,alimiter=limit=0.79:level=disabled`,'-ar','44100','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',o],{stdio:'inherit'});
execFileSync('python3',[path.join(__dirname,'make-bgm.py'),cj,wav,'--seed',seed||ep],{stdio:'inherit'});
mux(wav,out,-14);
// narration bed: music about 9 dB lower, effects kept, overall quieter so a voice can sit on top
const wav2=path.join(tmp,'bed.wav');
execFileSync('python3',[path.join(__dirname,'make-bgm.py'),cj,wav2,'--seed',seed||ep,'--music-gain','0.35'],{stdio:'inherit'});
mux(wav2,out.replace(/\.mp4$/,'-voice.mp4'),-20);
const ts=t=>`${Math.floor(t/60)}:${(t%60).toFixed(1).padStart(4,'0')}`;
const beats=[`Story beats for ${path.basename(out)} (${dur.toFixed(1)} s${cues.marks.loop?', loops: the last second runs straight back into the first':''})`,'time   | on screen'];
cues.events.filter(e=>e.type==='cap'||e.type==='fx'||e.type==='eraser').forEach(e=>beats.push(`${ts(e.t).padStart(6)} | ${e.type==='cap'?'caption: '+e.txt:e.type==='eraser'?'(the giant eraser comes down)':'sound/word: '+e.txt}`));
fs.writeFileSync(out.replace(/\.mp4$/,'.beats.txt'),beats.join('\n')+'\n');
fs.copyFileSync(cj,out.replace(/\.mp4$/,'.cues.json'));
fs.rmSync(tmp,{recursive:true,force:true});console.log('wrote',out);
})();
