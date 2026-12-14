'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs/promises');
const http=require('node:http');
const os=require('node:os');
const path=require('node:path');
const {spawn}=require('node:child_process');
const root=path.resolve(__dirname,'site');
const mime={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.svg':'image/svg+xml','.woff2':'font/woff2','.png':'image/png','.jpg':'image/jpeg','.webmanifest':'application/manifest+json'};
const screens=[
 ['home','/','!!document.querySelector("#topics article")'],
 ['area','/area/E.html','(document.querySelector("#area-steps")?.children.length||0)>0'],
 ['reader','/read/E-01.html','document.querySelectorAll(".chapter-quiz").length===3'],
 ['review','/#practice-E-01','!!document.querySelector(".review-flashcard")'],
 ['progress','/#progress','document.querySelectorAll(".area-progress-ring").length===14'],
 ['atlas','/#atlas','document.querySelectorAll("#atlas-indicator option").length===4'],
 ['graph','/#graph','document.querySelector("#graph")?.hidden===false'],
 ['route','/#week-12','document.querySelectorAll(".route-week").length===12'],
 ['weekly-practice','/#week-8','!!document.querySelector("#week-8 > details > summary")'],
 ['thinker','/#person-locke','!!document.querySelector("#people-list .person-card")'],
 ['search','/','!!document.querySelector("#topics article")']
];

function withStressGraph(bytes){
 const content=bytes.toString('utf8');
 const data=JSON.parse(content.replace(/^window\.CATALOGUE = /,'').trim().replace(/;$/,''));
 const original=[...data.records], codes=Object.keys(data.areas);
 for(let i=0;data.records.length<480;i++){
  const area=codes[i%codes.length], prior=data.records.slice(-3).map(r=>r.id);
  const related=original.filter(r=>r.area===area).slice(0,4).map(r=>r.id);
  data.records.push({id:area+'-'+(1000+i),area,title:'Synthetic graph case '+i,step:original[0].step,needs:[...new Set([...prior,...related])]});
 }
 return Buffer.from('window.CATALOGUE = '+JSON.stringify(data)+';\n');
}
const delay=ms=>new Promise(resolve=>setTimeout(resolve,ms));
async function main(){
 const chromePath=process.env.CHROME_PATH;
 assert(chromePath,'Set CHROME_PATH to a local Chrome executable (Node.js 22+).');
 const profile=await fs.mkdtemp(path.join(os.tmpdir(),'gumanitar-design-'));
 let stressGraph=false;
 const server=http.createServer(async(req,res)=>{
  try{
   const url=new URL(req.url,'http://127.0.0.1');
   const file=path.resolve(root,'.'+decodeURIComponent(url.pathname==='/'
    ?'/index.html':url.pathname));
   assert(file.startsWith(root+path.sep));
   let bytes=await fs.readFile(file);
   if(stressGraph&&file===path.join(root,"catalogue.js"))bytes=withStressGraph(bytes);
   res.writeHead(200,{'Content-Type':mime[path.extname(file)]||'application/octet-stream'}).end(bytes);
  }catch{res.writeHead(404).end();}
 });
 await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
 const origin='http://127.0.0.1:'+server.address().port;
 const chrome=spawn(chromePath,['--headless=new','--remote-debugging-port=0','--user-data-dir='+profile,'about:blank'],{stdio:'ignore',windowsHide:true});
 let socket;
 try{
  let port;
  for(let i=0;i<80;i++){
   try{port=(await fs.readFile(path.join(profile,'DevToolsActivePort'),'utf8')).split('\n')[0];if(port)break;}catch{}
   await delay(150);
  }
  assert(port,'Chrome DevTools port not available.');
  const targets=await (await fetch('http://127.0.0.1:'+port+'/json/list')).json();
  const page=targets.find(target=>target.type==='page'&&target.url==='about:blank');
  assert(page,'Expected the dedicated about:blank browser page');
  socket=new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((ok,no)=>{socket.onopen=ok;socket.onerror=no;});
  let id=0;const calls=new Map();
  socket.onmessage=e=>{
   const m=JSON.parse(e.data), cb=calls.get(m.id);if(!cb)return;
   calls.delete(m.id);m.error?cb[1](Error(m.error.message)):cb[0](m.result);
  };
  const send=(method,params={})=>new Promise((resolve,reject)=>{
   calls.set(++id,[resolve,reject]);socket.send(JSON.stringify({id,method,params}));
  });
  const evaluate=async(expression,awaitPromise=false)=>{
   const reply=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise});
   if(reply.exceptionDetails)throw Error(reply.exceptionDetails.exception?.description||expression);
   return reply.result.value;
  };
  const until=async expr=>{
   for(let i=0;i<100;i++){if(await evaluate('document.readyState!=="loading"&&('+expr+')'))return;await delay(60);}
   throw Error(expr);
  };
  if(process.env.DESIGN_CAPTURE_DIR){
   const output=path.resolve(process.env.DESIGN_CAPTURE_DIR);
   await fs.mkdir(output,{recursive:true});
   const captures=[];
   const names={home:"\u0413\u043b\u0430\u0432\u043d\u0430\u044f",area:"\u041e\u0431\u043b\u0430\u0441\u0442\u044c",reader:"\u0423\u0440\u043e\u043a"};
   for(const [width,height] of [[390,844],[1440,900]]){
    const mobile=width===390;
    await send('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile});
    await send('Emulation.setTouchEmulationEnabled',{enabled:mobile,maxTouchPoints:1});
    for(const theme of ['light','dark']){
     await send('Emulation.setEmulatedMedia',{features:[{name:'prefers-color-scheme',value:theme},{name:'prefers-reduced-motion',value:'reduce'}]});
     const title=(theme==='light'?"\u0421\u0432\u0435\u0442\u043b\u0430\u044f":"\u0422\u0451\u043c\u043d\u0430\u044f")+' \u00b7 '+width+' \u00d7 '+height;
     const cards=[];
     for(const [name,route,ready] of screens.filter(([n])=>Object.hasOwn(names,n))){
      await send('Page.navigate',{url:origin+route+(route.includes('?')?'&':'?')+'capture='+theme+'-'+width});
      await until(ready);
      await evaluate('document.fonts.ready.then(()=>{window.scrollTo(0,0);return true})',true);
      await delay(250);
      assert.equal(await evaluate('innerWidth'),width);
      assert(await evaluate('matchMedia("(prefers-color-scheme: '+theme+')").matches'));
      const {data}=await send('Page.captureScreenshot',{format:'png'});
      cards.push('<figure><figcaption>'+names[name]+'</figcaption><a href="'+({home:'./',area:'area/E.html',reader:'read/E-01.html'})[name]+'"><img alt="'+names[name]+'" src="data:image/png;base64,'+data+'"></a></figure>');
     }
     captures.push('<section class="'+(mobile?'mobile':'wide')+'"><h2>'+title+'</h2><div>'+cards.join('')+'</div></section>');
    }
   }
   const head='<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><base href="https://niksoul1881.github.io/gumanitar/"><title>'+"\u042d\u043b\u0438\u0442\u043d\u044b\u0439 \u0433\u0443\u043c\u0430\u043d\u0438\u0442\u0430\u0440\u0438\u0439 \u00b7 \u043e\u0431\u0437\u043e\u0440 \u0434\u0438\u0437\u0430\u0439\u043d\u0430"+'</title><style>body{margin:2rem auto;max-width:1450px;padding:0 1rem;background:#eeebe4;color:#211b16;font:16px/1.5 system-ui}h1{font-family:Georgia,serif}section{margin:2rem 0}section div{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,290px),1fr));gap:1rem}figure{padding:.75rem;margin:0;background:#fff;border-radius:12px}figcaption{font-weight:700;margin-bottom:.65rem}img{width:100%;height:auto;display:block;border:1px solid #d5ccc0;border-radius:8px}.mobile img{max-width:390px;margin:auto}</style>';
   await fs.writeFile(path.join(output,'gumanitar-design.html'),head+'<h1>'+"\u042d\u043b\u0438\u0442\u043d\u044b\u0439 \u0433\u0443\u043c\u0430\u043d\u0438\u0442\u0430\u0440\u0438\u0439 \u00b7 \u043e\u0431\u0437\u043e\u0440 \u0434\u0438\u0437\u0430\u0439\u043d\u0430"+'</h1><p>'+"\u0421\u043d\u0438\u043c\u043a\u0438 \u043f\u0435\u0440\u0432\u043e\u0433\u043e \u044d\u043a\u0440\u0430\u043d\u0430 \u0432 \u0447\u0438\u0441\u0442\u043e\u043c \u043f\u0440\u043e\u0444\u0438\u043b\u0435 Chrome. \u041d\u0430\u0436\u043c\u0438 \u043d\u0430 \u0441\u043d\u0438\u043c\u043e\u043a, \u0447\u0442\u043e\u0431\u044b \u043e\u0442\u043a\u0440\u044b\u0442\u044c \u0441\u043e\u043e\u0442\u0432\u0435\u0442\u0441\u0442\u0432\u0443\u044e\u0449\u0438\u0439 \u044d\u043a\u0440\u0430\u043d \u043d\u0430 \u0441\u0430\u0439\u0442\u0435."+'</p>'+captures.join('')+'</html>');
   console.log('Design capture: 12 screenshots in '+path.join(output,'gumanitar-design.html'));
   return;
  }
  const axe=process.env.AXE_PATH?await fs.readFile(process.env.AXE_PATH,'utf8'):null;
  for(const width of [360,768,1024,1440,1920]){
   await send('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:false});
   for(const [name,route,ready] of screens){
    await send('Page.navigate',{url:origin+route});
    await until(ready);
    if(name==='search'){
     const key={key:'k',code:'KeyK',modifiers:2,windowsVirtualKeyCode:75};
     await send('Input.dispatchKeyEvent',{type:'keyDown',...key});
     await send('Input.dispatchKeyEvent',{type:'keyUp',...key});
     await until('document.querySelector("#command-search").open');
    }
    if(name==='weekly-practice'){
     await evaluate('document.querySelector("#week-8 > details > summary").click()');
     await until('!!document.querySelector("#week-8 > details[open] .callout summary")');
     await evaluate('document.querySelector("#week-8 .callout .callout summary").click()');
     await until('!!document.querySelector("#week-8 .callout details[open] p")');
    }
    assert(await evaluate('document.documentElement.scrollWidth<=innerWidth'),name+' overflows at '+width+'px');
    if(width!==360)continue;
    assert(await evaluate('[...document.querySelectorAll("#mobile-nav button")].every(b=>b.offsetWidth>=44&&b.offsetHeight>=44)'));
    if(name==='home'){
     assert.equal(await evaluate('document.querySelector("#today-review-count").textContent'),'Начни с нескольких карточек');
     assert(await evaluate(`(()=>{
      const word=document.querySelector('#site-home span').firstChild;
      const range=document.createRange(), start=word.textContent.indexOf(' ')+1;
      range.setStart(word,start);range.setEnd(word,word.length);
      const theme=document.querySelector('#theme');
      return range.getClientRects().length===1 && theme.getBoundingClientRect().width>=44 && theme.getAttribute('aria-label');
     })()`));
    }
    if(name==='reader'){
     assert(await evaluate('!!document.querySelector("#reading .callout-summary p") && getComputedStyle(document.querySelector("#reader-tools #note-toggle")).display==="none" && document.querySelector("#dock-note").offsetHeight>=44'));
    }
    if(!axe)continue;
    if(name==='reader')await evaluate('document.querySelector("#reader-outline-toggle").click()');
    if(name==='review')await evaluate('document.querySelector("#review-choose").click()');
    if(name==='atlas')await evaluate('const sel=document.querySelector("#atlas-indicator");sel.value="D-09";sel.dispatchEvent(new Event("change"))');
    await send('Runtime.evaluate',{expression:axe});
    for(const theme of ['light','dark']){
     await evaluate('document.documentElement.dataset.theme='+JSON.stringify(theme));
     const errors=await evaluate("axe.run({runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}}).then(r=>r.violations.map(v=>[v.id,v.nodes.map(n=>n.target)]))",true);
     assert.deepEqual(errors,[],name+' '+theme+' '+JSON.stringify(errors));
    }
   }
   console.log(width+'px: '+screens.length+' screens without horizontal overflow'+(width===360&&axe?'; both themes passed axe':''));
  }


  await send('Network.enable');
  await send('Network.setBlockedURLs',{urls:['*app.js','*catalogue.js']});
  await send('Page.navigate',{url:origin+'/?first-visit=1'});
  await until('document.querySelector("#hero-constellation svg")?.querySelectorAll(".constellation-node").length===14');
  assert(await evaluate('window.CATALOGUE===undefined'), 'First-visit check must not use the script');
  assert(await evaluate(`[...document.querySelectorAll("#hero-constellation .constellation-link")].length===14 && !!document.querySelector('#hero-constellation a[href="area/E.html"][aria-label]')`));
  assert(await evaluate('document.querySelector("#hero-stats").textContent.includes("324")'));
  await evaluate('document.querySelector("#continue-reading").click()');
  await until('location.pathname.endsWith("/read/O-01.html") && !!document.querySelector("[data-static-reader] #reading p")');
  assert(await evaluate('document.querySelector("[data-static-summary] p").textContent.trim().length>20'));
  await send('Network.setBlockedURLs',{urls:[]});
  console.log('First visit: one click to a first lesson with catalogue and application scripts blocked');


  await send('Network.setCacheDisabled',{cacheDisabled:true});
  await send('Network.setBypassServiceWorker',{bypass:true});
  await send('Network.setBlockedURLs',{urls:['*/lessons/E-01.*.js']});
  await send('Page.navigate',{url:origin+'/read/E-01.html?retry=1'});
  await until('!!document.querySelector(".reader-load-notice button")');
  const reopen=await evaluate('document.querySelector(".reader-load-notice a").href');
  assert.equal(new URL(reopen).pathname,'/read/E-01.html');
  assert(new URL(reopen).searchParams.has('reopen'));
  const previewSummary=await evaluate('document.querySelector("[data-static-summary] p").textContent');
  assert(previewSummary.trim().length>20);
  const previewOpening=await evaluate('document.querySelector("#reading > p").textContent');
  assert.match(previewOpening,/^Три свободных часа сегодня/);
  await evaluate('window.readerBeforeRetry=document.querySelector("#reading > p")');
  await send('Network.setBlockedURLs',{urls:[]});
  await evaluate('document.querySelector(".reader-load-notice button").focus(); document.activeElement.click()');
  await until('!!document.querySelector("#reading h2") && !document.querySelector(".reader-load-notice")');
  assert(await evaluate('document.activeElement.id==="chapter-title"'));
  assert.equal(await evaluate('document.querySelector("#reading .callout-summary p").textContent'),previewSummary);
  assert(await evaluate('document.querySelector("#reading > p")===window.readerBeforeRetry'));
  assert.equal(await evaluate('document.querySelector("#reading > p").textContent'),previewOpening);
  assert(await evaluate('document.querySelectorAll("#reading .callout-summary").length===1 && !document.querySelector("[data-static-summary]")'));
  console.log('Reader recovery: preview retained on failed lesson request, retry renders chapter and restores focus');

  await send('Emulation.setDeviceMetricsOverride',{width:1440,height:900,deviceScaleFactor:1,mobile:false});
  await send('Page.navigate',{url:origin+'/read/E-01.html?quiz-input=1'});
  await until('document.querySelectorAll(".chapter-quiz .quiz-drag-bank").length===2');
  assert.equal(await evaluate('document.querySelector("#review-chapter").options.length'),0);
  assert(!await evaluate('performance.getEntriesByType("resource").some(r=>r.name.includes("/data/areaChecks."))'));
  const chapterRequests=await evaluate('performance.getEntriesByType("resource").filter(e=>e.name.includes("/lessons/E-01.")).map(e=>e.initiatorType)');
  assert.deepEqual(chapterRequests,['link'],'The lesson must reuse its preload without a second request');
  const quizCheck=`(()=>{
   const forms=[...document.querySelectorAll('.chapter-quiz')];
   return forms.map((form,i)=>{
    const bank=form.querySelector('.quiz-drag-bank');
    if(!bank)return null;
    const entry=window.LESSON_QUIZZES['E-01'][i];
    const fields=[...form.querySelectorAll('label')];
    const submit=()=>form.requestSubmit();
    const drag=(text,field)=>{
     const chip=[...bank.querySelectorAll('.quiz-drag-chip')].find(x=>x.textContent===text);
     const dataTransfer=new DataTransfer();
     const send=(el,type)=>el.dispatchEvent(new DragEvent(type,{bubbles:true,cancelable:true,dataTransfer}));
     send(chip,'dragstart');send(field,'dragover');
     const highlighted=field.dataset.dropReady==='true';
     send(field,'drop');send(chip,'dragend');
     return highlighted&&field.dataset.dropReady===undefined;
    };
    const visible=getComputedStyle(bank).display!=='none';
    const filled=fields.every((field,j)=>drag(entry.items[j][1][entry.keys[j]],field)&&field.querySelector('select').value===String(entry.keys[j]));
    submit();
    const scored=form.querySelector('.quiz-feedback').dataset.correct==='true';
    const select=fields[0].querySelector('select');
    select.value=String((entry.keys[0]+1)%entry.items[0][1].length);
    select.dispatchEvent(new Event('change',{bubbles:true}));
    const cleared=!form.querySelector('.quiz-feedback').textContent;
    submit();
    return {visible,filled,scored,cleared,incorrect:form.querySelector('.quiz-feedback').dataset.correct==='false'};
   }).filter(Boolean);
  })()`;
  assert.deepEqual(await evaluate(quizCheck),Array.from({length:2},()=>({visible:true,filled:true,scored:true,cleared:true,incorrect:true})));
  await send('Emulation.setTouchEmulationEnabled',{enabled:true,maxTouchPoints:1});
  await send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
  assert(await evaluate('[...document.querySelectorAll(".quiz-drag-bank")].every(e=>getComputedStyle(e).display==="none")'));
  const mobileChoices=await evaluate('[...document.querySelectorAll(".chapter-quiz select")].every(e=>!e.disabled&&e.getBoundingClientRect().height>=44)');
  assert(mobileChoices);
  await evaluate('document.querySelector(".chapter-quiz select").focus()');
  const down={key:'ArrowDown',code:'ArrowDown',windowsVirtualKeyCode:40};
  await send('Input.dispatchKeyEvent',{type:'keyDown',...down});
  await send('Input.dispatchKeyEvent',{type:'keyUp',...down});
  assert.equal(await evaluate('document.querySelector(".chapter-quiz select").selectedIndex'),1);

  await send('Emulation.setTouchEmulationEnabled',{enabled:false});
  await send('Page.navigate',{url:origin+'/?review-select=1#practice-E-01'});
  await until('document.querySelector("#review-chapter")?.value==="E-01" && !!document.querySelector(".review-flashcard")');
  assert(await evaluate('document.querySelector("#review-chapter").options.length===Object.keys(window.CATALOGUE.reviewCounts).length+1'));
  console.log('Reader quizzes: both drag exercises score correctly, native selects remain available on touch');
  // The inventory has no untraced image. Check both the known-origin/unknown-license
  // case and explicitly licensed schemes, including the attribution in the zoom dialog.
  await send('Page.navigate',{url:origin+'/read/M-18.html?figure-credit=1'});
  await until("!![...document.querySelectorAll('.figure-evidence a')].find(a=>a.href.includes('cdc.gov/tuskegee/'))");
  await evaluate("document.querySelector('img[src$=\"/M-18.svg\"]').closest('figure').querySelector('button').click()");
  assert(await evaluate("document.querySelector('#figure-dialog').open && document.querySelector('#figure-dialog-source').textContent.includes('Лицензия не указана')"));
  assert(await evaluate("!![...document.querySelectorAll('#figure-dialog-source a')].find(a=>a.href.includes('cdc.gov/tuskegee/'))"));
  for(const id of ['A-02','D-01','D-02','D-03','D-04','P-04']){
   await send('Page.navigate',{url:origin+'/read/'+id+'.html?figure-credit=1'});
   await until("!![...document.querySelectorAll('.figure-evidence a')].find(a=>a.href.startsWith('https://creativecommons.org/'))");
   assert(await evaluate('!document.querySelector(".figure-credit-pending")'));
  }
  for(const id of ['O-01','M-16']){
   await send('Page.navigate',{url:origin+'/read/'+id+'.html?figure-credit=1'});
   await until("!![...document.querySelectorAll('.figure-evidence a')].find(a=>a.href.includes('/commit/'))");
   assert(await evaluate("!!document.querySelector('.figure-evidence small') && !document.querySelector('.figure-credit-pending')"));
  }
  for(const [id,host] of [['D-05','www.un.org'],['D-07','data.worldbank.org'],['D-11','ember-energy.org'],['D-18','www.stat.go.jp']]){
   await send('Page.navigate',{url:origin+'/read/'+id+'.html?data-credit=1'});
   const selector='.figure-evidence a[href^="https://'+host+'/"]';
   await until('!!document.querySelector('+JSON.stringify(selector)+')');
   assert(await evaluate('!document.querySelector(".figure-credit-pending")'));
  }
  console.log('Figure credits: origin links and missing licenses are distinct; sources survive image zoom');

  await send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:false});
  await send('Page.navigate',{url:origin+'/?contrast=1#progress'});
  await until('document.querySelector(".area-progress-ring")');
  await send('Emulation.setEmulatedMedia',{features:[{name:'prefers-contrast',value:'more'}]});
  assert(await evaluate('matchMedia("(prefers-contrast: more)").matches'));
  for(const [theme,color] of [['light','#28231e'],['dark','#ece4d9']]){
   await evaluate('document.documentElement.dataset.theme='+JSON.stringify(theme));
   assert.equal(await evaluate('getComputedStyle(document.documentElement).getPropertyValue("--muted").trim()'),color);
   assert.equal(await evaluate('getComputedStyle(document.querySelector("#site-header")).backdropFilter'),'none');
  }
  await send('Emulation.setEmulatedMedia',{features:[{name:'forced-colors',value:'active'}]});
  assert(await evaluate('matchMedia("(forced-colors: active)").matches'));
  assert.equal(await evaluate('getComputedStyle(document.querySelector(".area-progress-ring")).borderTopWidth'),'2px');
  assert.equal(await evaluate('getComputedStyle(document.querySelector("#mobile-progress")).borderTopWidth'),'2px');
  const tab={key:'Tab',code:'Tab',windowsVirtualKeyCode:9};
  await send('Input.dispatchKeyEvent',{type:'keyDown',...tab});await send('Input.dispatchKeyEvent',{type:'keyUp',...tab});
  assert(await evaluate('document.activeElement.matches(":focus-visible") && getComputedStyle(document.activeElement).outlineStyle==="solid"'));
  await send('Emulation.setEmulatedMedia',{features:[]});
  console.log('System contrast: both themes, forced-color selection, visible focus and progress rings verified');
  for(const width of [390,1440,1920]){
   await send('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:false});
   await send('Page.navigate',{url:origin+'/read/A-02.html?sidenote='+width});
   await until('!!document.querySelector(".sidenote-marker")');
   const note=await evaluate(`(()=>{
    const marker=document.querySelector('.sidenote-marker'), row=marker.closest('.sidenote-row');
    const card=document.getElementById(marker.getAttribute('aria-controls'));
    const next=row.nextElementSibling;
    const before=next.getBoundingClientRect().top+scrollY;
    marker.click();
    const box=card.getBoundingClientRect(), main=row.querySelector('p').getBoundingClientRect();
    const after=next.getBoundingClientRect().top+scrollY;
    return {fixed:getComputedStyle(card).position==='fixed',onScreen:box.top>=0&&box.bottom<=innerHeight,closeFocused:document.activeElement===card.querySelector('.sidenote-close'),visible:!card.hidden,expanded:marker.getAttribute('aria-expanded'),right:box.left>main.right&&box.right<=innerWidth,delta:Math.abs(before-after),column:main.width};
   })()`);
   assert(note.visible&&note.expanded==='true');
   if(width>=1440){assert(note.right&&note.delta<1);assert(note.column>=640&&note.column<=700);}
   else{
    assert(note.fixed&&note.onScreen&&note.closeFocused&&note.delta<1);
    const esc={key:'Escape',code:'Escape',windowsVirtualKeyCode:27};
    await send('Input.dispatchKeyEvent',{type:'keyDown',...esc});
    await send('Input.dispatchKeyEvent',{type:'keyUp',...esc});
    assert(await evaluate('document.activeElement.classList.contains("sidenote-marker") && document.activeElement.getAttribute("aria-expanded")==="false" && document.querySelector(".sidenote-card").hidden'));
   }
  }
  console.log('Sidenotes: mobile overlay closes with Escape; text stays in place at 390, 1440 and 1920 px');

  await send('Page.navigate',{url:origin+'/read/E-01.html?reader-keys=1'});
  await until('document.querySelectorAll("#reading h2").length>=3');
  const press=async(key,code,v,modifiers=0)=>{
   const data={key,code,modifiers,windowsVirtualKeyCode:v};
   await send('Input.dispatchKeyEvent',{type:'keyDown',...data});
   await send('Input.dispatchKeyEvent',{type:'keyUp',...data});
  };
  await evaluate("document.querySelectorAll('#reading > p')[4].scrollIntoView({block:'center',behavior:'instant'})");
  assert(await evaluate(`(()=>{
   const reader=document.querySelector('#reading');
   const y=innerHeight*.42;
   const rect=reader.getBoundingClientRect();
   const x=rect.left+Math.min(rect.width*.4,140);
   window.focusTestPosition=document.caretRangeFromPoint(x,y);
   return !!window.focusTestPosition && reader.contains(window.focusTestPosition.startContainer);
  })()`));
  const position="window.focusTestPosition.getBoundingClientRect().top";
  const before=await evaluate(position);
  await evaluate("document.querySelector('#lesson-focus').click()");
  assert(await evaluate("document.querySelector('#lesson-focus').getAttribute('aria-pressed')==='true'"));
  assert(Math.abs((await evaluate(position))-before)<4);
  assert(await evaluate("(()=>{const a=document.querySelector('#reading').getBoundingClientRect(),b=document.querySelector('.reader-layout').getBoundingClientRect();return Math.abs(a.left+a.width/2-b.left-b.width/2)<2})()"));
  await evaluate("document.querySelector('#lesson-focus').click()");
  assert(Math.abs((await evaluate(position))-before)<4);
  console.log('Focus: centered column and anchor preserved in both directions');
  await evaluate('window.scrollTo(0,0);document.querySelector("#chapter-title").focus({preventScroll:true})');
  const headingIndex='[...document.querySelectorAll("#reading h2")].indexOf(document.activeElement)';
  await press('j','KeyJ',74);
  const first=await evaluate(headingIndex);
  assert(first>=0);
  await press('j','KeyJ',74);
  assert.equal(await evaluate(headingIndex),first+1);
  await press('k','KeyK',75);
  assert.equal(await evaluate(headingIndex),first);
  await press('?','Slash',191,8);
  assert(await evaluate('document.querySelector("#shortcut-dialog").open'));
  await press('Escape','Escape',27);
  assert(await evaluate('!document.querySelector("#shortcut-dialog").open'));
  await press('g','KeyG',71);await press('h','KeyH',72);
  await until('location.pathname==="/" && document.activeElement.id==="hero-heading"');
  console.log('Reader shortcuts: repeated j advances, k returns, ? opens help, g h returns home');

  await send('Page.navigate',{url:origin+'/?short-practice=1'});
  await until('!!document.querySelector("#topics article")');
  await evaluate('document.querySelector(".today-review a").click()');
  await until('location.hash==="#practice-today" && !!document.querySelector(".review-flashcard")');
  for(let i=0;i<5;i++){
   await evaluate('document.querySelector("button[aria-controls=review-answer]").click();document.querySelector(".review-actions button:nth-child(3)").click()');
  }
  assert(await evaluate('document.querySelector("#review-session-status").textContent.endsWith("5 / 5") && !document.querySelector(".review-flashcard")'));
  assert(await evaluate('Object.keys(JSON.parse(localStorage.getItem("eg-review-v1"))).length===5'));
  await evaluate('document.querySelector("#cards a[href=\\"#practice\\"]").click()');
  await until('location.hash==="#practice" && !!document.querySelector(".review-flashcard") && document.querySelector("#review-session-status").hidden');
  console.log('Short practice: starts from Today, stops after five grades, then offers the full queue');

  await send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:false});
  await send('Emulation.setTouchEmulationEnabled',{enabled:true,maxTouchPoints:1});
  await send('Page.navigate',{url:origin+'/read/E-01.html?touch-preview=1'});
  await until('!!document.querySelector("#reading .lesson-preview-toggle")');
  const preview=await evaluate(`(()=>{
   const wrap=document.querySelector('#reading .lesson-preview'), toggle=wrap.querySelector('button'), card=wrap.querySelector('[role=tooltip]');
   const before=getComputedStyle(card).display;
   toggle.click();
   return {before,visible:getComputedStyle(card).visibility,expanded:toggle.getAttribute('aria-expanded'),width:toggle.getBoundingClientRect().width,height:toggle.getBoundingClientRect().height,hash:location.hash,status:!!card.querySelector('small').textContent};
  })()`);
  assert(preview.before==='none'&&preview.visible==='visible'&&preview.expanded==='true'&&preview.width>=44&&preview.height>=44&&preview.hash===''&&preview.status);
  await evaluate('document.querySelector("#reading .lesson-preview-toggle").click()');
  assert(await evaluate('getComputedStyle(document.querySelector("#reading .lesson-preview-card")).display==="none"'));
  await evaluate('document.querySelector("#reading .lesson-preview a").click()');
  await until('location.hash.length>0 && document.querySelector("#chapter-title").textContent!==""');
  await send('Emulation.setTouchEmulationEnabled',{enabled:false});
  console.log('Touch previews: separate button shows status, ordinary link navigates directly');

  await send('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'reduce'},{name:'prefers-reduced-transparency',value:'reduce'}]});
  await send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:false});
  await send('Page.navigate',{url:origin+'/?reduced-design=1'});
  await until('location.search==="?reduced-design=1" && typeof document.querySelector("#area-map a")?.onclick==="function"');
  assert(await evaluate('matchMedia("(prefers-reduced-motion: reduce)").matches && matchMedia("(prefers-reduced-transparency: reduce)").matches'));
  await evaluate('window.transitionsUnderReduce=0; document.startViewTransition=()=>{window.transitionsUnderReduce++;throw Error("unexpected transition")};document.querySelector("#area-map a").click()');
  await until('!document.querySelector("#area-detail").hidden');
  assert.equal(await evaluate('window.transitionsUnderReduce'),0);
  await send('Page.navigate',{url:origin+'/read/E-01.html?reduced-design=2'});
  await until('!!document.querySelector(".callout-summary h2, .chapter-quiz")');
  await evaluate('document.querySelector("#reader-outline-toggle").click()');
  assert(await evaluate('document.querySelector("#reader-outline-sheet").open && getComputedStyle(document.querySelector("#reader-outline-sheet")).animationName==="none" && getComputedStyle(document.querySelector(".callout-summary")).backdropFilter==="none"'));
  for(const reduced of [true,false]){
   await send('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:reduced?'reduce':'no-preference'}]});
   await send('Page.navigate',{url:origin+'/?review-motion='+reduced+'#practice-E-01'});
   await until('!!document.querySelector(".review-flashcard")');
   await evaluate('document.querySelector("button[aria-controls=review-answer]").click()');
   const state=await evaluate('({shown:!document.querySelector("#review-answer").hidden,motion:getComputedStyle(document.querySelector("#review-answer")).animationName})');
   assert(state.shown&&state.motion===(reduced?'none':'review-answer-reveal'));
  }
  await send('Emulation.setEmulatedMedia',{features:[]});
  console.log('Reduced effects: area navigation skips transitions, reader uses opaque surfaces, review animation is optional');

  await send('Network.setBlockedURLs',{urls:['*app.js','*catalogue.js']});
  await send('Page.navigate',{url:origin+'/area/E.html?prerequisite-static=1'});
  await until('!!document.querySelector("[data-static-area]")');
  assert(await evaluate('document.querySelector("#area-start").href.endsWith("/read/O-09.html") && document.querySelector("#area-start-skip").href.endsWith("/read/E-01.html")'));
  assert(await evaluate('!!document.querySelector("#area-steps .area-check") && document.querySelector("#area-steps li a").href.endsWith("/read/E-01.html")'));
  await send('Network.setBlockedURLs',{urls:[]});
  for(const [done,next] of [[null,'O-09'],['O-09','O-10'],['O-10','E-01']]){
   if(done){
    await send('Page.navigate',{url:origin+'/read/'+done+'.html?mark-foundation=1'});
    await until('document.querySelector("#read")?.hidden===false && !!document.querySelector("#reading h2")');
    await evaluate('document.querySelector("#read").click()');
    assert(await evaluate('JSON.parse(localStorage.getItem("eg-read"))['+JSON.stringify(done)+']===true'));
   }
   await send('Page.navigate',{url:origin+'/area/E.html?prerequisite='+next});
   await until('!!document.querySelector("#area-steps li") && !document.querySelector("[data-static-area]")');
   assert.equal(await evaluate('document.querySelector("#area-start").hash'),'#'+next);
   assert.equal(await evaluate('document.querySelector("#area-start-skip").hidden'),next==='E-01');
  }
  await until('!!document.querySelector(".area-check:not([hidden])")');
  assert(await evaluate('performance.getEntriesByType("resource").some(r=>r.name.includes("/data/areaChecks."))'));
  console.log('Area entry: static and interactive economics start offer the next unread prerequisite or the first chapter');

  await send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:false});
  await send('Page.navigate',{url:origin+'/read/A-02.html?resume=mobile'});
  await until('document.querySelectorAll("#reading h2").length>=4');
  const sectionName=await evaluate(`(()=>{
   const [,heading,next]=document.querySelectorAll('#reading h2');
   const a=heading.getBoundingClientRect().top,b=next.getBoundingClientRect().top;
   scrollTo(0,scrollY+a+.3*(b-a)-readerHeadingCursor());
   return heading.textContent;
  })()`);
  const notePosition=await evaluate('scrollY');
  await evaluate('document.querySelector("#dock-note").click()');
  assert(await evaluate('document.querySelector("#note-dialog").open'));
  await evaluate('document.querySelector("#note-dialog").close()');
  assert(Math.abs(await evaluate('scrollY')-notePosition)<2);
  await evaluate('document.querySelector("#site-home").click()');
  const savedSpot=await evaluate('JSON.parse(localStorage.getItem("eg-position-v1"))["A-02"]');
  assert.equal(savedSpot.heading,sectionName);
  assert(Math.abs(savedSpot.fraction-.3)<.03);
  await send('Emulation.setDeviceMetricsOverride',{width:1440,height:900,deviceScaleFactor:1,mobile:false});
  await send('Page.navigate',{url:origin+'/read/A-02.html?resume=desktop'});
  await until('document.querySelectorAll("#reading h2").length>=4');
  const restored=await evaluate('readerSectionOffset(document.querySelector("#reading").getBoundingClientRect())');
  assert.equal(restored.heading,sectionName);
  assert(Math.abs(restored.fraction-savedSpot.fraction)<.03);
  console.log('Reading position: note leaves scroll unchanged and desktop resumes the section saved at mobile width');

  for(const [width,scale] of [[320,100],[390,200],[768,200]]){
   await send('Emulation.setDeviceMetricsOverride',{width,height:844,deviceScaleFactor:1,mobile:false});
   for(const [name,route,ready] of screens.filter(([n])=>['home','area','reader','search','review','progress','atlas'].includes(n))){
    await send('Page.navigate',{url:origin+route+(route.includes('#')?'':'?a11y='+scale)});
    await until(ready);
    if(name==='search')await evaluate('document.querySelector("#mobile-search").click()');
    await evaluate('document.documentElement.style.fontSize="'+scale+'%"');
    const state=await evaluate(`(()=>{
     const root=document.documentElement;
     const controls=[...document.querySelectorAll('#site-header a,#site-header button,#site-header summary,#mobile-nav button,#reader-dock a,#reader-dock button,#command-search input,#command-search button')].filter(e=>e.getClientRects().length);
     const bad=controls.filter(e=>{const r=e.getBoundingClientRect();return r.left<-.5||r.right>root.clientWidth+.5||e.scrollWidth>e.clientWidth+1;}).map(e=>[e.id||e.textContent,e.scrollWidth,e.clientWidth]);
     return [root.scrollWidth,root.clientWidth,bad];
    })()`);
    assert.equal(state[0],state[1],name+' document width at '+width+' and '+scale+'%');
    assert.deepEqual(state[2],[],name+' controls at '+width+' and '+scale+'%');
   }
  }
  console.log('Reflow: seven screens fit at 320 px and at 200% root text size on 390 / 768 px');

  for(const [id,year,source] of [['P-11','1965','OWID-VDEM-EDI'],['P-16','1985','OWID-VDEM-EDI'],['P-19','2000','OWID-POLITICAL-CORRUPTION']]){
   await send('Page.navigate',{url:origin+'/read/'+id+'.html?chart=1'});
   await until('!!document.querySelector(".chart-explorer > summary")');
   await evaluate('document.querySelector(".chart-explorer > summary").click()');
   await until('!!document.querySelector(".chart-explorer input[type=range]")');
   const chartState=await evaluate(`(()=>{
    const explorer=document.querySelector('.chart-explorer'), range=explorer.querySelector('input[type=range]');
    range.value='0';range.dispatchEvent(new Event('input',{bubbles:true}));
    return {year:range.getAttribute('aria-valuetext'),values:explorer.querySelectorAll('.data-values li').length,
     source:explorer.querySelector('.data-links a').hash,table:explorer.querySelectorAll('table tr').length,
     dataset:explorer.querySelector('.data-snapshot a')?.href,
     datasetNote:explorer.querySelector('.data-snapshot')?.textContent,
     scale:[...explorer.querySelectorAll('.data-plot text')].slice(0,5).map(e=>e.textContent)};
   })()`);
   assert.equal(chartState.year,year);
   assert.equal(chartState.source,'#source-'+source);
   assert.match(chartState.dataset,/^https:\/\/github\.com\/Niksoul1881\/gumanitar\/blob\/[a-f0-9]{40}\/.+\.csv$/);
   assert.match(chartState.datasetNote,/\d{2}\.\d{2}\.\d{4}.*Дата выгрузки у поставщика не зафиксирована/u);
   assert.equal(chartState.values,2);
   assert(chartState.table>=6);
   assert.equal(chartState.scale[0],'0');assert.equal(chartState.scale[4],'1');
  }
  await evaluate('document.querySelector(".data-legend input").focus()');
  await press(' ','Space',32);
  assert(await evaluate('document.querySelectorAll(".data-series[hidden]").length===1 && document.querySelectorAll(".data-values li").length===1 && !!document.querySelector(".data-legend input:checked:disabled")'));
  assert(await evaluate('document.querySelectorAll(".chart-explorer table th[scope=col]").length===3 && getComputedStyle(document.querySelector(".data-swatch.series-1")).borderTopStyle==="dashed"'));
  await press(' ','Space',32);
  assert(await evaluate('document.querySelectorAll(".data-series[hidden]").length===0 && document.querySelectorAll(".data-values li").length===2'));
  console.log('V-Dem figures: three time sliders use original year rows, tables, sources and a fixed 0-1 scale');

  await send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:false});
  await send('Page.navigate',{url:origin+'/?historical-compare=1#historical-1950-vs-1924'});
  await until('document.querySelectorAll("#historical-maps img").length===2');
  const getMapYears='[...document.querySelectorAll("#historical-maps img")].map(e=>Number(e.src.match(/europe-(\\d+)\\.svg/)[1]))';
  assert.deepEqual(await evaluate(getMapYears),[1924,1950]);
  assert(await evaluate('document.querySelector(".historical-credit a").href.includes("cshapes") && document.querySelectorAll("#historical-links a[href^=\\"#timeline-event-\\"]").length>=2'));
  await evaluate('const y=document.querySelector("#historical-compare-year");y.value="1993";y.dispatchEvent(new Event("change"))');
  assert.deepEqual(await evaluate(getMapYears),[1993,1950]);
  await evaluate('document.querySelector("#historical-links a[href=\\"#H-34\\"]").click()');
  await until('!document.querySelector("#chapter").hidden');
  await evaluate('document.querySelector("#back").click()');
  await until('location.hash==="#historical-1950-vs-1993" && document.querySelectorAll("#historical-maps img").length===2');
  assert.deepEqual(await evaluate(getMapYears),[1993,1950]);
  console.log('Historical atlas: comparison permalink, comparison control and chapter return preserve both years');

  await send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:false});
  await send('Page.navigate',{url:origin+'/?graph-mobile=1#graph-E-01'});
  await until('!!document.querySelector(".graph-lists a[href=\\"#graph-E-02\\"]")');
  assert(await evaluate('getComputedStyle(document.querySelector("#graph-overview")).display==="none" && !document.querySelector("#graph-panel svg")'));
  await evaluate('document.querySelector("#graph-area").value="E";document.querySelector("#graph-state").value="ready";document.querySelector("#graph-state").onchange()');
  await evaluate('document.querySelector(".graph-lists a[href=\\"#graph-E-02\\"]").click()');
  await until('document.querySelector("#graph-topic").value==="E-02"');
  assert(await evaluate('document.querySelector("#graph-area").value==="E" && document.querySelector("#graph-state").value==="ready" && !!document.querySelector(".graph-lists li small").textContent'));
  await evaluate('document.querySelector(".graph-lists a[href=\\"#graph-E-01\\"]").click()');
  await until('document.querySelector("#graph-topic").value==="E-01"');
  await evaluate('document.querySelector(".graph-lists a[href=\\"#graph-O-10\\"]").click()');
  await until('document.querySelector("#graph-topic").value==="O-10"');
  assert(await evaluate('document.querySelector("#graph-area").value==="" && document.querySelector("#graph-state").value==="ready"'));
  console.log('Mobile graph: list links show status and preserve compatible filters across topic navigation');

  await send('Page.navigate',{url:origin+'/?source-registry=1#source-OWID-POLITICAL-CORRUPTION'});
  await until('!!document.querySelector("#source-OWID-POLITICAL-CORRUPTION")');
  assert(await evaluate('document.querySelector("#source-list").children.length===1 && !!document.querySelector("#source-list a[href=\\"#P-19\\"]") && document.activeElement.id==="source-OWID-POLITICAL-CORRUPTION"'));
  await evaluate('document.querySelector("#source-all").click()');
  await until('document.querySelector("#source-list").children.length===24');
  await evaluate('document.querySelector("#source-more").click()');
  assert.equal(await evaluate('document.querySelector("#source-list").children.length'),48);
  await evaluate('const q=document.querySelector("#source-query");q.value="P-19";q.dispatchEvent(new Event("input",{bubbles:true}))');
  assert(await evaluate('!!document.querySelector("#source-OWID-POLITICAL-CORRUPTION") && [...document.querySelectorAll("#source-list article")].every(e=>e.querySelector(\'a[href="#P-19"]\'))'));
  console.log('Sources: direct share link opens one card, list paginates, chapter search returns coverage');

  if(process.env.INTERACTION_REPORT==='1'){
   await send('Page.enable');
   await send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:false});
   await send('Emulation.setCPUThrottlingRate',{rate:4});
   await send('Page.addScriptToEvaluateOnNewDocument',{source:"window.designEvents=[]; new PerformanceObserver(list=>{for(const e of list.getEntries())if(e.interactionId)designEvents.push([e.interactionId,e.name,e.duration])}).observe({type:'event',durationThreshold:16,buffered:true})"});
   const key=async(key,code,v,text)=>{
    const event={key,code,windowsVirtualKeyCode:v};if(text)event.text=text;
    await send('Input.dispatchKeyEvent',{type:'keyDown',...event});
    delete event.text;await send('Input.dispatchKeyEvent',{type:'keyUp',...event});
   };

   const activate=async selector=>{
    const point=await evaluate('(()=>{const e=document.querySelector('+JSON.stringify(selector)+'); e.scrollIntoView({block:"center"});const r=e.getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2};})()');
    for(const type of ['mousePressed','mouseReleased'])await send('Input.dispatchMouseEvent',{type,button:'left',clickCount:1,...point});
   };
   const scenarios=[
    ['search','/?interaction=search','!!document.querySelector("#topics article")',async()=>{
     await activate('#mobile-search');
     await until('document.querySelector("#command-search").open');
     for(const c of 'inflation')await key(c,'Key'+c.toUpperCase(),c.toUpperCase().charCodeAt(0),c);
     assert.equal(await evaluate('document.querySelector("#command-query").value'),'inflation');
     await activate('#command-close');await until('!document.querySelector("#command-search").open');
    }],
    ['reader','/read/E-01.html?interaction=reader','!!document.querySelector(".chapter-quiz")',async()=>{
     await activate('#dock-note');
     await until('document.querySelector("#note-dialog").open');
     await activate('#note-dialog form button');await until('!document.querySelector("#note-dialog").open');
     await activate('#reader-outline-toggle');
     await until('document.querySelector("#reader-outline-sheet").open');
     await activate('#reader-outline-sheet form button');await until('!document.querySelector("#reader-outline-sheet").open');
    }],
    ['graph','/?interaction=graph#graph-A-02','document.querySelector("#graph-topic")?.options.length>1',async()=>{
     await activate('#graph-route-mode');
     await until('document.querySelector("#graph-route-mode").checked');
    }],
    ['atlas','/?interaction=atlas#atlas-russia','!!document.querySelector(".atlas-layer-options button")',async()=>{
     await activate('.atlas-layer-options button:nth-child(2)');
     await until('document.querySelector(".atlas-layer-options button:nth-child(2)").getAttribute("aria-pressed")==="true"');
    }],
    ['review','/?interaction=review#practice-E-01','!!document.querySelector(".review-flashcard")',async()=>{
     await activate('button[aria-controls="review-answer"]');
     await until('!document.querySelector("#review-answer").hidden');
     await key('3','Digit3',51,'3');
     await until('!document.querySelector("#review-answer")||document.querySelector("#review-answer").hidden');
    }],
   ];
   for(const [name,route,ready,run] of scenarios){
    await send('Page.navigate',{url:origin+route});
    await until(ready);await delay(200);
    await run();await delay(250);
    const entries=await evaluate('window.designEvents');
    assert(Array.isArray(entries));
    const sample=new Map();
    for(const [id,,duration] of entries)sample.set(id,Math.max(sample.get(id)||0,duration));
    const times=[...sample.values()].sort((a,b)=>a-b);
    const slowest=entries.slice().sort((a,b)=>b[2]-a[2]).slice(0,4).map(([,name,n])=>name+':'+n).join(',');
    console.log('Event Timing '+name+': '+times.length+' observed interactions, max '+(times.at(-1)??'<16')+' ms'+(slowest?' ('+slowest+')':''));
   }
   await send('Network.emulateNetworkConditions',{offline:false,latency:150,downloadThroughput:200000,uploadThroughput:90000});
   await send('Page.navigate',{url:origin+'/?search-cold=1'});
   await until('!!document.querySelector("#topics article")');
   assert(!await evaluate('performance.getEntriesByType("resource").some(r=>r.name.endsWith("/pagefind.js"))'));
   await activate('#mobile-search');
   const open=await evaluate('document.querySelector("#command-search").open');
   assert(open);
   await send('Input.insertText',{text:'E-01'});
   const titleStart=await evaluate('performance.now()');
   await until('!!document.querySelector("#command-results a[href=\\"#E-01\\"]")');
   const titles=await evaluate('performance.now()')-titleStart;
   await key('Backspace','Backspace',8);
   await key('Backspace','Backspace',8);
   await key('Backspace','Backspace',8);
   await key('Backspace','Backspace',8);
   await send('Input.insertText',{text:'датасет'});
   const fullStart=await evaluate('performance.now()');
   await until('!!document.querySelector("#command-text-results a[href=\\"#E-01\\"]")');
   const full=await evaluate('performance.now()')-fullStart;
   const requestStart=await evaluate('performance.getEntriesByType("resource").find(r=>r.name.endsWith("/pagefind.js"))?.startTime');
   assert(Number.isFinite(requestStart)&&requestStart<fullStart, 'Full-text index should start loading when search opens');

   console.log('Cold search: exact topic '+Math.round(titles)+' ms; Russian text result '+Math.round(full)+' ms (includes polling)');
   await send('Network.emulateNetworkConditions',{offline:false,latency:0,downloadThroughput:-1,uploadThroughput:-1});
   await send('Emulation.setCPUThrottlingRate',{rate:1});
  }
  if(process.env.GRAPH_STRESS==='1'){
   stressGraph=true;
   await send('Network.enable');
   await send('Network.setCacheDisabled',{cacheDisabled:true});
   await send('Network.setBypassServiceWorker',{bypass:true});
   await send('Emulation.setDeviceMetricsOverride',{width:1440,height:900,deviceScaleFactor:1,mobile:false});
   await send('Emulation.setCPUThrottlingRate',{rate:4});
   await send('Page.navigate',{url:origin+'/?stress=1#graph-A-02'});
   await until('document.querySelector("#graph-topic")?.options.length===480');
   await evaluate('document.querySelector("#graph-overview").click()');
   const result=await evaluate(`(()=>{
    const svg=document.querySelector('.graph-overview');
    const expected=window.CATALOGUE.records.reduce((n,r)=>n+r.needs.length,0);
    const paths=[...svg.querySelectorAll('path[data-edges]')];
    const actual=paths.reduce((sum,p)=>sum+Number(p.dataset.edges),0);
    const times=[];
    const opts=document.querySelector('#graph-topic'), old=opts.options[0];
    const count=svg.querySelectorAll('a').length;
    for(const id of ['A-02','A-01','O-01','E-01','H-01','D-01']){
     const t=performance.now();renderGraph(id);times.push(performance.now()-t);
    }
    return {expected,actual,count,paths:paths.length,selectorReused:old===opts.options[0],times};
   })()`);
   assert.equal(result.count,480);
   assert.equal(result.actual,result.expected);
   assert(result.paths<=3&&result.selectorReused);
   const times=result.times.sort((a,b)=>a-b);
   console.log('Stress fixture: '+result.count+' nodes, '+result.actual+' edges; synchronous render at 4x slowdown p50 '+times[2].toFixed(1)+' ms, max '+times.at(-1).toFixed(1)+' ms');
   await send('Emulation.setDeviceMetricsOverride',{width:360,height:800,deviceScaleFactor:1,mobile:false});
   await until('!document.querySelector("#graph-panel svg") && !!document.querySelector(".graph-lists")');
   assert.equal(await evaluate('document.querySelector("#graph-topic").options.length'),480);
   await send('Emulation.setCPUThrottlingRate',{rate:1});
  }
  if(!axe)console.log('Accessibility scan skipped: set AXE_PATH to axe.min.js.');
 }finally{socket?.close();chrome.kill();server.close();}
}
main().catch(e=>{console.error(e);process.exitCode=1;});
