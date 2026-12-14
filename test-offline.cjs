const fs=require('node:fs/promises'),os=require('node:os'),path=require('node:path');
const {spawn}=require('node:child_process');const assert=require('node:assert/strict');
const root=path.resolve(__dirname,'site');
(async()=>{
 const dir=await fs.mkdtemp(path.join(os.tmpdir(),'gumanitar-offline-'));
 assert(process.env.CHROME_PATH,'Set CHROME_PATH to local Chrome');
 const chrome=spawn(process.env.CHROME_PATH,['--headless=new','--remote-debugging-port=0','--user-data-dir='+dir,'about:blank'],{windowsHide:true,stdio:'ignore'});
 let cutNetwork=false;
 const server=require('node:http').createServer(async(req,res)=>{
  if(cutNetwork){req.socket.destroy();return;}
  if(req.url.startsWith('/sw.js'))await new Promise(r=>setTimeout(r,1500));
  try{const address=new URL(req.url,'http://127.0.0.1');const file=path.resolve(root,'.'+decodeURIComponent(address.pathname==='/'?'/index.html':address.pathname));assert(file.startsWith(root+path.sep));const ext=path.extname(file);res.setHeader('content-type',ext==='.js'?'text/javascript':ext==='.html'?'text/html; charset=utf-8':ext==='.css'?'text/css':ext==='.webp'?'image/webp':ext==='.svg'?'image/svg+xml':ext==='.png'?'image/png':'application/octet-stream');res.end(await fs.readFile(file));}catch{res.statusCode=404;res.end();}
 });
 await new Promise(ok=>server.listen(0,'127.0.0.1',ok));
 let ws;
 try{
  let port;for(let i=0;i<80;i++){try{port=(await fs.readFile(path.join(dir,'DevToolsActivePort'),'utf8')).split('\n')[0];if(port)break;}catch{}await new Promise(r=>setTimeout(r,150));}
  assert(port);
  const [page]=await (await fetch('http://127.0.0.1:'+port+'/json/list')).json();
  ws=new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((ok,no)=>{ws.onopen=ok;ws.onerror=no;});
  let id=0;const calls=new Map();
  ws.onmessage=e=>{const m=JSON.parse(e.data);if(calls.has(m.id)){const [ok,no]=calls.get(m.id);calls.delete(m.id);m.error?no(m.error):ok(m.result);}};
  const c=(method,params={})=>new Promise((ok,no)=>{calls.set(++id,[ok,no]);ws.send(JSON.stringify({id,method,params}));});
  const ev=async expression=>{const r=await c('Runtime.evaluate',{expression,returnByValue:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description);return r.result.value;};

 const until=async expression=>{for(let i=0;i<80;i++){if(await ev(expression))return;await new Promise(r=>setTimeout(r,75));}throw Error(expression);};


 const origin='http://127.0.0.1:'+server.address().port;
 await c('Page.navigate',{url:origin+'/#practice-E-01'});
 await until("!!document.querySelector('.review-flashcard')");
 assert.equal(await ev("!!navigator.serviceWorker.controller"),false,'test must exercise first visit before control');
 await until("!!navigator.serviceWorker.controller");
 await until("!!window.CATALOGUE.payloads.review");
 const cached=async fragment=>{
  const r=await c('Runtime.evaluate',{expression:"caches.open('eg-lesson-chunks-v1').then(c=>c.keys()).then(keys=>keys.some(k=>k.url.includes("+JSON.stringify(fragment)+")))",awaitPromise:true,returnByValue:true});
  return r.result.value;
 };
 for(let i=0;i<80&&!(await cached('/data/review.'));i++)await new Promise(r=>setTimeout(r,75));
 assert(await cached('/data/review.'),'first-visit review data not cached');
 await c('Page.navigate',{url:origin+'/read/E-01.html'});
 await until("!!document.querySelector('.chapter-quiz')");
 for(let i=0;i<80&&!(await cached('/lessons/E-01.'));i++)await new Promise(r=>setTimeout(r,75));
 assert(await cached('/lessons/E-01.'),'lesson not cached');

 await c('Emulation.setDeviceMetricsOverride',{width:1440,height:900,deviceScaleFactor:1,mobile:false});
 await c('Page.navigate',{url:origin+'/read/X-01.html'});
 await until("!!document.querySelector('#reading picture source')");
 const mapVariants=await ev("window.LESSON_FIGURES['X-01']['X-01-map.png'].variants");
 for(let i=0;i<80&&!(await cached(mapVariants.at(-1).file));i++)await new Promise(r=>setTimeout(r,75));
 assert(await cached(mapVariants.at(-1).file),'full WebP not retained for offline');
 assert(!(await cached(mapVariants[0].file)),'small variant must not already be cached in this scenario');
 await c('Page.navigate',{url:origin+'/read/F-15.html'});
 await until("!!document.querySelector('.inline-debate')");
 for(let i=0;i<80&&!(await cached('/data/debates.'));i++)await new Promise(r=>setTimeout(r,75));
 assert(await cached('/data/debates.'),'full offline chapter needs access to its collapsed comparison');
 assert(!(await cached('/data/chartData.')),'categorical plot must be the first chart visited');
 await c('Page.navigate',{url:origin+'/read/P-06.html'});
 await until("!!document.querySelector('.chart-explorer summary')");
 for(let i=0;i<80&&!(await cached('/data/chartData.'));i++)await new Promise(r=>setTimeout(r,75));
 assert(await cached('/data/chartData.'),'categorical chart needs access to CSV without network');
 await until("document.querySelector('#offline-status').textContent==='Глава сохранена для офлайн-чтения'");
 await c('Page.navigate',{url:origin+'/read/E-26.html'});
 await until("!!document.querySelector('.chart-explorer summary')");
 for(let i=0;i<80&&!(await cached('/data/chartData.'));i++)await new Promise(r=>setTimeout(r,75));
 assert(await cached('/data/chartData.'),'chapter-scoped plot needs its CSV after going offline');
 await until("document.querySelector('#offline-status').textContent==='Глава сохранена для офлайн-чтения'");
 await c('Page.navigate',{url:origin+'/read/O-10.html'});
 await until("!!document.querySelector('.chart-explorer summary')");
 for(let i=0;i<80&&!(await cached('/data/chartData.'));i++)await new Promise(r=>setTimeout(r,75));
 assert(await cached('/data/chartData.'),'monthly figure needs its CSV after going offline');
 await until("document.querySelector('#offline-status').textContent==='Глава сохранена для офлайн-чтения'");
 await c('Page.navigate',{url:origin+'/read/X-22.html'});
 await until("!!document.querySelector('.chart-explorer summary')");
 await until("document.querySelector('#offline-status').textContent==='Глава сохранена для офлайн-чтения'");
 await c('Page.navigate',{url:origin+'/#library'});
 await until("!!document.querySelector('#library-list .library-card')");
 for(let i=0;i<80&&!(await cached('/data/books.'));i++)await new Promise(r=>setTimeout(r,75));
 assert(await cached('/data/books.'),'opened library needs book data offline');

 cutNetwork=true;
 await c('Page.navigate',{url:origin+'/read/P-06.html?cold=offline'});
 await until("location.hash==='#P-06' && !!document.querySelector('.chart-explorer summary')");
 await ev("document.querySelector('.chart-explorer summary').click()");
 await until("document.querySelectorAll('.chart-explorer select option').length===4");
 await ev("const vote=document.querySelector('.chart-explorer select');vote.value='1';vote.dispatchEvent(new Event('change'))");
 assert((await ev("document.querySelector('.chart-explorer .data-values').textContent")).includes('0 членов'));
 await c('Page.navigate',{url:origin+'/read/E-26.html?cold=offline'});
 await until("location.hash==='#E-26' && !!document.querySelector('.chart-explorer summary')");
 await ev("document.querySelector('.chart-explorer summary').click()");
 await until("document.querySelectorAll('.chart-explorer .data-values li').length===2");
 await c('Page.navigate',{url:origin+'/read/O-10.html?cold=offline'});
 await until("location.hash==='#O-10' && !!document.querySelector('.chart-explorer summary')");
 await ev("document.querySelector('.chart-explorer summary').click()");
 await until("document.querySelector('.chart-explorer .data-values')?.textContent.includes('3,775')");
 await c('Page.navigate',{url:origin+'/read/X-22.html?cold=offline'});
 await until("location.hash==='#X-22' && !!document.querySelector('.chart-explorer summary')");
 await ev("document.querySelector('.chart-explorer summary').click()");
 await until("document.querySelectorAll('.chart-explorer .data-break').length===3");
 await c('Page.navigate',{url:origin+'/read/F-15.html?cold=offline'});
 await until("location.hash==='#F-15' && !!document.querySelector('.inline-debate summary')");
 await ev("document.querySelector('.inline-debate summary').click()");
 await until("document.querySelectorAll('.inline-debate .debate-version').length===2");
 await c('Page.navigate',{url:origin+'/read/E-01.html?cold=offline'});
 await until("location.hash==='#E-01' && !!document.querySelector('.chapter-quiz')");
 await ev("document.querySelector('#lesson-review-link').click()");
 await until("location.hash==='#practice-E-01' && !!document.querySelector('.review-flashcard')");
 await ev("document.querySelector('button[aria-controls=review-answer]').click();document.querySelector('.review-actions button:nth-child(3)').click()");
 assert(await ev("Object.values(JSON.parse(localStorage.getItem('eg-review-v1'))).some(v=>v.days===1)"));

 await c('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:false});
 await c('Page.navigate',{url:origin+'/read/X-01.html?cold=offline'});
 await until("location.hash==='#X-01' && !!document.querySelector('#reading picture source')");
 const request=async file=>{
  const r=await c('Runtime.evaluate',{expression:"fetch(" +JSON.stringify(origin+'/assets/'+file)+").then(r=>r.arrayBuffer()).then(b=>b.byteLength)",awaitPromise:true,returnByValue:true});
  if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description);
  return r.result.value;
 };
 assert.equal(await request(mapVariants[0].file),await request(mapVariants.at(-1).file));
 await c('Page.navigate',{url:origin+'/?cold=offline#library'});
 await until("!!document.querySelector('#library-list .library-card')");
 assert(await ev('window.ENCYCLOPEDIA_DATA.books.length > 0'));
 console.log('Offline library: opened book catalogue survives a network cut');
 console.log('Offline images: an unopened mobile WebP size falls back to the full cached version');
 console.log('Offline: review, direct chapters, comparisons, bars and both chart time scales survive a network cut');
 }finally{ws?.close();chrome.kill();server.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});