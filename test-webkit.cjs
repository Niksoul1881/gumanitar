'use strict';
const fs=require('node:fs/promises');
const http=require('node:http');
const path=require('node:path');
const assert=require('node:assert/strict');
const {webkit,devices}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const root=path.join(__dirname,'site');
const mime={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.json':'application/json','.css':'text/css','.svg':'image/svg+xml','.woff2':'font/woff2','.webp':'image/webp','.png':'image/png','.wasm':'application/wasm'};
(async()=>{
 const server=http.createServer(async(req,res)=>{
  try{
   const url=new URL(req.url,'http://127.0.0.1');
   const file=path.resolve(root,'.'+decodeURIComponent(url.pathname==='/'?'/index.html':url.pathname));
   assert(file.startsWith(root+path.sep));
   const bytes=await fs.readFile(file);
   res.writeHead(200,{'Content-Type':mime[path.extname(file)]||'application/octet-stream'}).end(bytes);
  }catch{res.writeHead(404).end();}
 });
 await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
 const origin='http://127.0.0.1:'+server.address().port;
 let browser;
 try{
  browser=await webkit.launch();
  const context=await browser.newContext({...devices['iPhone 13'],colorScheme:'dark'});
  const page=await context.newPage();
  page.setDefaultTimeout(7500);
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  async function visit(route,ready){
   await page.goto(origin+route,{waitUntil:'domcontentloaded'});
   await page.locator(ready).first().waitFor({state:'visible'});
   const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>document.documentElement.clientWidth+1);
   assert(!overflow,'Horizontal overflow: '+route);
  }
  await visit('/','#topics article');
  await page.locator('#mobile-search').tap();
  await page.locator('#command-query').fill('E-01');
  await page.locator('#command-results a[href="#E-01"]').waitFor();
  await page.locator('#command-query').fill('\u0434\u0430\u0442\u0430\u0441\u0435\u0442');
  await page.locator('#command-text-results a[href="#E-01"]').waitFor();
  await page.locator('#command-close').tap();
  console.log('WebKit mobile: title and Russian full-text search');
  await visit('/area/E.html','#area-steps li');
  assert.equal(await page.locator('#area-start').getAttribute('href'),'#O-09');
  await visit('/read/A-02.html','#reading h2');
  await page.locator('.sidenote-marker').first().tap();
  await page.locator('.sidenote-card:not([hidden])').first().waitFor();
  await page.locator('.sidenote-card:not([hidden]) button').first().tap();
  await page.locator('.sidenote-card:not([hidden])').first().waitFor({state:'hidden'});
  await page.locator('.lesson-preview-toggle').first().tap();
  await page.locator('.lesson-preview-card[data-pinned]').first().waitFor();
  await page.locator('.lesson-preview-toggle').first().tap();
  console.log('WebKit mobile: area entry, sidenotes and lesson previews');
  await visit('/#historical-1950-vs-1924','#historical-maps img');
  assert.equal(await page.locator('#historical-maps img').count(),2);
  await visit('/#graph-E-01','.graph-lists a');
  assert.equal(await page.locator('#graph-panel svg').count(),0);
  await visit('/#practice-E-01','.review-flashcard');
  await page.locator('button[aria-controls="review-answer"]').tap();
  await page.locator('#review-answer').waitFor();
  await visit('/#source-OWID-POLITICAL-CORRUPTION','#source-OWID-POLITICAL-CORRUPTION');
  console.log('WebKit mobile: historical comparison, graph, review and source links');
  assert.deepEqual(errors,[]);
  await context.close();
  const desktop=await browser.newContext({viewport:{width:1440,height:900}});
  const wide=await desktop.newPage();
  await wide.goto(origin+'/read/A-02.html');
  await wide.locator('.sidenote-marker').first().click();
  const widths=await wide.locator('.sidenote-card:not([hidden])').first().evaluate(card=>[card.getBoundingClientRect().left,document.querySelector('#reading').getBoundingClientRect().right]);
  assert(widths[0]>widths[1]);
  console.log('WebKit desktop: sidenote opens in the right margin');
  await desktop.close();
 }finally{if(browser)await browser.close();server.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});
