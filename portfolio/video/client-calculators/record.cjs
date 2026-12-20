const fs=require('fs'),path=require('path'),http=require('http'),{spawnSync}=require('child_process');
const pw=require('C:/Users/user/.vibe/video/node_modules/playwright-core');
const root=__dirname,workspace=path.resolve(root,'../..');
const sites={multi:path.join(workspace,'multiuzel-antispam/site'),mur:path.join(root,'sites/mur'),buh:path.join(workspace,'demo-buhgalter')};
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const mime={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.svg':'image/svg+xml','.webp':'image/webp','.jpg':'image/jpeg','.png':'image/png'};
const server=http.createServer((req,res)=>{let [key,...parts]=decodeURIComponent(req.url.split('?')[0]).split('/').filter(Boolean);let base=sites[key];if(!base){res.writeHead(404);return res.end();}let f=path.resolve(base,parts.join('/')||'index.html');if(!f.startsWith(base+path.sep)||/\.(php|env)$/i.test(f)){res.writeHead(403);return res.end();}fs.readFile(f,(e,b)=>{res.writeHead(e?404:200,{'Content-Type':mime[path.extname(f)]||'application/octet-stream'});res.end(e?'':b);});});
(async()=>{await new Promise(r=>server.listen(0,'127.0.0.1',r));const browser=await pw.chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true});
const log=process.argv.includes('--buh')?JSON.parse(fs.readFileSync(path.join(root,'verification.json'),'utf8')).filter(x=>x.site!=='buh'):[];
for(const key of (process.argv.includes('--buh')?['buh']:['multi','mur','buh'])){
 const ctx=await browser.newContext({viewport:{width:1440,height:1000},deviceScaleFactor:1});
 await ctx.route('**/*',route=>route.request().url().startsWith('http://127.0.0.1:')?route.continue():route.abort());
 const page=await ctx.newPage();await page.goto(`http://127.0.0.1:${server.address().port}/${key}/`);await sleep(600);
 await page.evaluate(key=>{
  const target=document.querySelector(key==='multi'?'#konstruktor':key==='mur'?'#calc':'#price');
  for(let current=target;current&&current!==document.body;current=current.parentElement){for(const e of current.parentElement.children){if(e!==current&&e.tagName!=='SCRIPT')e.style.display='none';}}
  document.querySelectorAll('a[href^="tel:"],a[href^="mailto:"],a[href*="t.me"],a[href*="wa.me"],a[href*="max.ru"],form').forEach(e=>e.style.display='none');
  const style=document.createElement('style');style.textContent=`html,body{scroll-behavior:auto!important}body{padding-top:76px!important}section{padding:18px 0!important}#capture-title{position:fixed;top:0;left:0;right:0;height:68px;display:flex;align-items:center;justify-content:center;background:#171c24;color:white;font:600 25px Arial;z-index:99999}#capture-cursor{position:fixed;width:22px;height:22px;background:#ffbc38;border:3px solid white;border-radius:50%;box-shadow:0 2px 8px #0008;z-index:999999;pointer-events:none;left:700px;top:500px;transform:translate(-50%,-50%)}#capture-note{position:fixed;bottom:0;left:0;right:0;padding:13px;background:#171c24;color:#fff;text-align:center;font:17px Arial;z-index:99998}#share,#to-order,.preview~.btns{display:none!important}.stage{top:90px!important}.tool .sum{position:sticky;bottom:45px;background:#fff;z-index:5}#calc .btns{display:none!important}`;
  style.textContent+=' .reveal,[data-reveal],.sec{opacity:1!important;transform:none!important}';
  if(key==='buh')style.textContent+=' #price h2,#price>.wrap>.lead{display:none}.tool{margin-top:0}.ctrl{padding:16px;gap:12px}#rows{max-height:350px;overflow:auto}.tool .sum{position:relative;bottom:auto;background:#2E6A52}.ttl{padding-top:12px}.note{display:none}';
  document.head.append(style);
  const title=document.createElement('div');title.id='capture-title';title.textContent=key==='multi'?'Конструктор станка - детали и стоимость':key==='mur'?'Калькулятор шкафа - размеры, материалы, цена':'Бухгалтерские услуги - выбираем нужное и считаем';document.body.append(title);
  const cursor=document.createElement('div');cursor.id='capture-cursor';document.body.append(cursor);
  const note=document.createElement('div');note.id='capture-note';note.textContent='Демонстрация работы сайта • Мария | Дизайн с характером';document.body.append(note);
  window.scrollTo(0,0);
 },key);
 const out=path.join(root,key);fs.mkdirSync(out,{recursive:true});
 await page.screenshot({path:path.join(out,'preview.png')});
 if(process.argv.includes('--inspect')){console.log(key,await page.locator('button').allTextContents());await ctx.close();continue;}
 const cdp=await ctx.newCDPSession(page);const frames=[];let serial=0;let start=Date.now();
 cdp.on('Page.screencastFrame',async e=>{const filename=`frame-${String(serial++).padStart(5,'0')}.jpg`;fs.writeFileSync(path.join(out,filename),Buffer.from(e.data,'base64'));frames.push({file:filename,time:(Date.now()-start)/1000});await cdp.send('Page.screencastFrameAck',{sessionId:e.sessionId}).catch(()=>{});});
 await cdp.send('Page.startScreencast',{format:'jpeg',quality:90,maxWidth:1440,maxHeight:1000,everyNthFrame:1});
 let cursor={x:700,y:500};
 async function click(selector,nth=0){const el=page.locator(selector).nth(nth);await el.scrollIntoViewIfNeeded();const box=await el.boundingBox();if(!box)throw Error(selector);const end={x:box.x+box.width/2,y:box.y+box.height/2};for(let i=1;i<=16;i++){const p={x:cursor.x+(end.x-cursor.x)*i/16,y:cursor.y+(end.y-cursor.y)*i/16};await page.evaluate(p=>{const e=document.getElementById('capture-cursor');e.style.left=p.x+'px';e.style.top=p.y+'px';},p);await sleep(22);}cursor=end;await page.evaluate(()=>document.getElementById('capture-cursor').style.background='#f26736');await el.click();await sleep(200);await page.evaluate(()=>document.getElementById('capture-cursor').style.background='#ffbc38');await sleep(1900);}
 async function price(sel,label){log.push({site:key,label,price:await page.locator(sel).innerText()});}
 await sleep(1800);
 if(key==='multi'){
  await price('#capSum','initial');
  for(const n of [0,1,3,4]){await click('[data-inc]',n);await price('#capSum','add '+n);}
  await click('[data-dec]',1);await price('#capSum','remove');
  await page.locator('#stancii').scrollIntoViewIfNeeded();await click('[data-st]',2);await price('#capSum','station');
 }else if(key==='mur'){
  await price('#sum','initial');await click('#type [data-v="wardrobe"]');await price('#sum','wardrobe');
  await click('#w');await page.locator('#w').fill('240');await page.locator('#w').dispatchEvent('input');await sleep(1700);await price('#sum','width');
  await click('#cnt [data-v="4"]');await price('#sum','doors');
  await click('#fill [data-v="combo"]');await price('#sum','material');
  await click('#prof button',2);await price('#sum','profile');
 }else{
  await price('#s-sum','initial');await click('#rows input:not(:checked)',0);await price('#s-sum','operation1');
  await click('#rows input:not(:checked)',1);await price('#s-sum','operation2');
  await click('#chips-etrn button',1);await price('#s-sum','documents');
  await click('label.sw');await price('#s-sum','staff');
  await click('#chips-mode button',1);await price('#s-sum','tax');
 }
 await sleep(2200);const duration=(Date.now()-start)/1000;await cdp.send('Page.stopScreencast');await sleep(250);await page.screenshot({path:path.join(out,'final.png')});await ctx.close();
 let concat='';for(let i=0;i<frames.length;i++){concat+=`file '${frames[i].file}'\nduration ${Math.max(.02,(frames[i+1]?.time??duration)-frames[i].time).toFixed(3)}\n`;}concat+=`file '${frames.at(-1).file}'\n`;fs.writeFileSync(path.join(out,'frames.txt'),concat);
 const target=path.join(root,`${key}.mp4`);const enc=spawnSync('ffmpeg',['-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i','frames.txt','-vf','fps=30,scale=1440:1000','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',target],{cwd:out,encoding:'utf8'});if(enc.status)throw Error(enc.stderr);console.log(key,'saved',duration.toFixed(1)+'s',frames.length+' frames');fs.writeFileSync(path.join(root,'verification.json'),JSON.stringify(log,null,2));
}
await browser.close();server.close();})().catch(e=>{console.error(e);process.exit(1);});

