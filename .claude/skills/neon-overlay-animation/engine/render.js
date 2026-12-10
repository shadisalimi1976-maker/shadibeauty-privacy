// Usage: node render.js <scenes.html> <outDir> [still|video] [sceneName]
// The html must define window.SCENES {name: seconds}, window.draw(name,t), window.ready (fonts promise).
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');const {spawn}=require('child_process');
const [html,outArg,mode='video',only]=process.argv.slice(2);
if(!html||!outArg){console.error('node render.js <scenes.html> <outDir> [still|video] [scene]');process.exit(1);}
const out=path.resolve(outArg);fs.mkdirSync(out,{recursive:true});
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+path.resolve(html));await p.evaluate(()=>window.ready);
const scenes=await p.evaluate(()=>window.SCENES);let i=0;const grab=f=>p.evaluate(f=>document.getElementById('c').toDataURL(f),f);
for(const [name,d] of Object.entries(scenes)){i++;if(only&&only!==name)continue;
 if(mode==='still'){for(const f of [.45,.9]){await p.evaluate(([n,t])=>draw(n,t),[name,d*f]);
   fs.writeFileSync(`${out}/still_${name}_${f}.jpg`,Buffer.from((await grab('image/jpeg')).split(',')[1],'base64'));}continue;}
 const fn=`${out}/${String(i).padStart(2,'0')}_${name}.mp4`;
 const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','png','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','18',fn]);
 for(let k=0;k<Math.round(d*30);k++){await p.evaluate(([n,t])=>draw(n,t),[name,k/30]);
   if(!ff.stdin.write(Buffer.from((await grab('image/png')).split(',')[1],'base64')))await new Promise(r=>ff.stdin.once('drain',r));}
 ff.stdin.end();await new Promise(r=>ff.on('close',r));console.log('done',fn);}
await b.close();})();
