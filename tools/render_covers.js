const { chromium } = require('/opt/node-tools/node_modules/playwright');
const fs = require('fs'), path = require('path');
const root = '/home/user/ea-life-marketing-loop/queue/pending';
const folders = ['2027-01-01-day02-who-needs-life-insurance','2027-01-01-vgli-holiday-ends-jan31','2027-01-01-day05-beneficiary-form'];
const esc = s => s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
function html(kicker, headline){ return `<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=Inter:wght@500;700&display=block" rel="stylesheet">
<style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;background:#0B2545}
.frame{position:absolute;inset:48px;border:4px solid #C9A227;display:flex;flex-direction:column;justify-content:center;padding:0 80px}
.kicker{font-family:Inter,sans-serif;font-weight:700;font-size:34px;letter-spacing:6px;text-transform:uppercase;color:#C9A227;margin-bottom:56px}
h1{font-family:'Playfair Display',Georgia,serif;font-weight:700;font-size:100px;line-height:1.12;color:#F7F4EC}
.bar{width:180px;height:10px;background:#C9A227;margin:64px 0 48px}
.brief{font-family:'Playfair Display',Georgia,serif;font-style:normal;font-size:54px;color:#C9A227}
.foot{position:absolute;left:80px;right:80px;bottom:80px;font-family:Inter,sans-serif;font-weight:500;font-size:28px;color:#F7F4EC;opacity:.85}
</style></head><body><div class="frame">
<div class="kicker">${esc(kicker)}</div><h1>${esc(headline)}</h1><div class="bar"></div>
<div class="brief">Here&rsquo;s the brief.</div>
<div class="foot">Edwin Abad &middot; Licensed insurance agent &middot; CA Lic. #4379917</div>
</div></body></html>`; }
(async()=>{
  const browser = await chromium.launch({executablePath:'/usr/bin/google-chrome'});
  const page = await browser.newPage({viewport:{width:1080,height:1920}});
  for (const f of folders){
    const dir = path.join(root,f);
    const first = fs.readFileSync(path.join(dir,'script.md'),'utf8').split('\n').find(l=>l.startsWith('# '));
    const headline = first.slice(2).replace(/\s*\((30-day series[^)]*|timely[^)]*)\)\s*$/,'').trim();
    const kicker = JSON.parse(fs.readFileSync(path.join(dir,'brief.json'),'utf8')).pillar;
    const h = html(kicker, headline);
    fs.writeFileSync(`/tmp/claude-0/s/259036902065/scratchpad/covers/${f}.html`, h);
    await page.setContent(h,{waitUntil:'networkidle'});
    await page.evaluate(()=>document.fonts.ready);
    const ok = await page.evaluate(()=>[document.fonts.check("700 100px 'Playfair Display'"), document.fonts.check("700 34px Inter")]);
    const overflow = await page.evaluate(()=>{const fr=document.querySelector('.frame'),b=document.querySelector('.brief'),ft=document.querySelector('.foot');return b.getBoundingClientRect().bottom > ft.getBoundingClientRect().top - 20 || fr.scrollHeight>fr.clientHeight;});
    await page.screenshot({path:path.join(dir,'cover.jpg'),type:'jpeg',quality:92});
    console.log(JSON.stringify({f,kicker,headline,playfair:ok[0],inter:ok[1],overflow}));
  }
  await browser.close();
})();
