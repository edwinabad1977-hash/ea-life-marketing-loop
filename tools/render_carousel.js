const fs=require('fs'),path=require('path');const {chromium}=require('playwright');
const dirs=process.argv.slice(2);
const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
function parse(md){const slides=[];let cur=null;for(const line of md.split('\n')){const m=line.match(/^## Slide (\d+)/);if(m){cur={n:+m[1],text:[],fine:null};slides.push(cur);continue;}if(!cur||!line.trim())continue;const f=line.match(/^Fine print[^:]*:\s*(.*)$/);if(f){cur.fine=f[1];continue;}cur.text.push(line.trim());}return slides;}
function html(s,N,pillar,cover){const first=s.n===1;const fine=s.fine||'CA Lic. #4379917';return `<!DOCTYPE html><html><head>
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&family=Inter:wght@400;600&display=block" rel="stylesheet">
<style>*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;background:#0B2545;position:relative;overflow:hidden;font-family:Inter,Arial,sans-serif}
.border{position:absolute;inset:36px;border:3px solid #C9A227}
.brand{position:absolute;top:72px;left:84px;color:#C9A227;font:600 24px Inter,Arial,sans-serif;letter-spacing:1px}
.count{position:absolute;top:72px;right:84px;color:#B8934A;font:600 24px Inter,Arial,sans-serif}
.main{position:absolute;left:96px;right:96px;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center}
.kicker{color:#C9A227;font:600 26px Inter,Arial,sans-serif;text-transform:uppercase;letter-spacing:4px;margin-bottom:36px}
h1{color:#F7F4EC;font-family:'Playfair Display',Georgia,serif;font-weight:700;font-size:${first?92:76}px;line-height:1.15}
.bar{width:140px;height:8px;background:#C9A227;margin-top:48px}
.fine{position:absolute;left:96px;right:96px;bottom:84px;color:#F7F4EC;opacity:.75;font:400 22px/1.45 Inter,Arial,sans-serif}
</style></head><body><div class="border"></div><div class="brand">EA Life Solutions</div>${cover?'':`<div class="count">${s.n}/${N}</div>`}
<div class="main">${first?`<div class="kicker">${esc(pillar)}</div>`:''}<h1>${s.text.map(esc).join('<br>')}</h1><div class="bar"></div></div>
<div class="fine">${esc(fine)}</div></body></html>`;}
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350}});
for(const d of dirs){const slides=parse(fs.readFileSync(path.join(d,'slides.md'),'utf8'));const pillar=JSON.parse(fs.readFileSync(path.join(d,'brief.json'))).pillar;
const jobs=slides.map(s=>[s,`slide-${String(s.n).padStart(2,'0')}.jpg`,false]);jobs.push([slides[0],'cover-4x5.jpg',true]);
for(const [s,name,cover] of jobs){await p.setContent(html(s,slides.length,pillar,cover),{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
const ok=await p.evaluate(()=>document.fonts.check("700 76px 'Playfair Display'"));
await p.screenshot({path:path.join(d,name),type:'jpeg',quality:92});console.log(path.join(d,name),ok?'playfair':'FALLBACK');}}
await b.close();})();
