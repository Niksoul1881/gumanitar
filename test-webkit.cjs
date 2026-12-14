'use strict';
const fs=require('node:fs/promises');
const http=require('node:http');
const path=require('node:path');
const assert=require('node:assert/strict');
const {webkit,devices}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const root=path.join(__dirname,'site');
const mime={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.json':'application/json','.css':'text/css','.svg':'image/svg+xml','.woff2':'font/woff2','.webp':'image/webp','.png':'image/png','.wasm':'application/wasm'};
(async()=>{
 let cutNetwork=false;
 const server=http.createServer(async(req,res)=>{
  if(cutNetwork){req.socket.destroy();return;}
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
  const staticContext=await browser.newContext({...devices['iPhone 13'],javaScriptEnabled:false});
  try{
   const staticPage=await staticContext.newPage();
   await staticPage.goto(origin+'/');
   await staticPage.locator('#open-map').tap();
   await staticPage.waitForURL('**/#area-map-title');
   const tiles=staticPage.locator('#area-map .area-tile');
   assert.equal(await tiles.count(),14);
   await tiles.filter({hasText:'Экономика'}).tap();
   await staticPage.waitForURL('**/area/E.html');
   assert.match(await staticPage.locator('#area-title').innerText(),/Экономика/);
  }finally{await staticContext.close();}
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
  await page.locator('#open-map').tap();
  assert(await page.locator('#area-map-title').evaluate(heading=>document.activeElement===heading));
  const economics=page.locator('#area-map [data-area="E"]');
  assert.equal(await economics.getAttribute('href'),origin+'/area/E.html');
  await economics.tap();
  await page.waitForURL('**/#area-E');
  assert.match(await page.locator('#area-title').innerText(),/Экономика/);
  await visit('/read/E-01.html','#reading h2');
  await page.locator('#site-home').click();
  assert.equal(await economics.getAttribute('href'),origin+'/area/E.html');
  await visit('/','#topics article');
  const trigger=page.locator('#mobile-search');
  await trigger.focus();
  await trigger.press('Enter');
  const search=page.locator('#command-search'), query=page.locator('#command-query');
  assert(await query.evaluate(input=>document.activeElement===input));
  assert.equal(await search.evaluate(dialog=>getComputedStyle(dialog).contain),'layout style');
  await query.fill('E-01');
  const exact=page.locator('#command-results a[href="#E-01"]');
  await exact.waitFor();
  await query.press('ArrowDown');
  assert(await exact.evaluate(link=>document.activeElement===link));
  await page.keyboard.press('Escape');
  await search.waitFor({state:'hidden'});
  assert(await trigger.evaluate(button=>document.activeElement===button));
  await trigger.tap();
  await query.fill('\u0434\u0430\u0442\u0430\u0441\u0435\u0442');
  await page.locator('#command-text-results a[href="#E-01"]').waitFor();
  const indexed=await page.evaluate(async()=>{
   const {index:pagefind}=await loadTextSearch();
   const filters=await pagefind.filters();
   return {areas:filters.area,status:filters.status};
  });
  assert.equal(Object.keys(indexed.areas).length,14);
  assert.equal(Object.values(indexed.areas).reduce((a,b)=>a+b,0),Object.values(indexed.status).reduce((a,b)=>a+b,0));
  const e01Status=await page.evaluate(()=>editorialLabel('E-01'));
  await query.fill('область:экономика статус:"'+e01Status+'" датасетом');
  await page.locator('#command-text-results a[href="#E-01"]').waitFor();
  const filtered=await page.locator('#command-text-results a').evaluateAll(anchors=>anchors.map(a=>a.getAttribute('href').slice(1)));
  assert(filtered.length>0&&filtered.every(id=>id.startsWith('E-')));

  const textLinks=page.locator('#command-text-results a');
  await query.fill('24 поддержали перенос');
  await textLinks.first().and(page.locator('a[href="#S-08"]')).waitFor();
  assert.equal(await page.locator('#command-text-results a[href="#S-08"]').count(),1);
  await query.fill('область:социология "24 поддержали перенос"');
  await textLinks.first().and(page.locator('a[href="#S-08"]')).waitFor();
  await page.waitForFunction(() => document.querySelectorAll('#command-text-results a').length===1);
  assert(await search.evaluate(dialog=>{const box=dialog.getBoundingClientRect();return box.left>=0&&box.right<=innerWidth&&box.height<=innerHeight;}));
  await page.locator('#command-close').tap();
  console.log('WebKit mobile: title, Russian inflection and combined full-text filters');
  for(const [chapter,image,originHost,rightsHost] of [
   ['A-11','A-11-tablet.png','www.metmuseum.org','www.metmuseum.org'],
   ['A-15','A-15-fundamentals.png','commons.wikimedia.org','creativecommons.org'],
   ['F-04','F-04-descartes.png','commons.wikimedia.org','creativecommons.org'],
   ['H-34','H-34-armistice.png','docsteach.org','creativecommons.org'],
   ['H-34','H-34-schabowski.png','commons.wikimedia.org','creativecommons.org']
  ]){
   await visit('/read/'+chapter+'.html','#reading h2');
   const figure=page.locator('figure').filter({has:page.locator('img[src$="/'+image+'"]')});
   const evidence=figure.locator('.figure-evidence');
   assert.match(await evidence.innerText(),/Цифровая репродукция/);
   assert.doesNotMatch(await evidence.innerText(),/Снимок интерфейса|Лицензия не указана отдельно/);
   assert.equal(new URL(await evidence.locator('a').first().getAttribute('href')).hostname,originHost);
   const rightsLinks=await evidence.locator('a').evaluateAll(links=>links.slice(1).map(link=>new URL(link.href).hostname));
   assert(rightsLinks.includes(rightsHost),image+' missing a rights link');
   await figure.getByRole('button',{name:/Увеличить рисунок/}).first().tap();
   const zoom=page.locator('#figure-dialog[open] #figure-dialog-source');
   assert.match(await zoom.innerText(),/Цифровая репродукция/);
   assert.equal(await zoom.locator('a').count(),await evidence.locator('a').count());
   await page.keyboard.press('Escape');
   await page.locator('#figure-dialog').waitFor({state:'hidden'});
  }
  await visit('/read/O-10.html','#reading .exercise-editor');
  const dataFigure=page.locator('figure').filter({has:page.locator('img[src$="/O-10-fig5-yaytsa-bls.svg"]')}).locator('.figure-evidence');
  assert.match(await dataFigure.innerText(),/данные BLS находятся в общественном достоянии США/);
  assert.match(await dataFigure.innerText(),/Условия повторного использования оформления графика не указаны/);
  assert.equal(await dataFigure.getByRole('link',{name:/Таблица первоисточника BLS/}).getAttribute('href'),'https://data.bls.gov/timeseries/APU0000708111');
  assert.equal(await dataFigure.getByRole('link',{name:/общественном достоянии/}).getAttribute('href'),'https://www.bls.gov/bls/linksite.htm');
  console.log('WebKit reader: reproduction credits, image zoom, and separate rights for BLS data.');
  await page.setViewportSize({width:320,height:680});
  await visit('/#graph','#graph-panel .graph-lists');
  await page.locator('#graph-topic').selectOption({value:'E-01'});
  assert.equal(await page.locator('#graph-topic').inputValue(),'E-01');
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),320);
  await page.setViewportSize(devices['iPhone 13'].viewport);
  console.log('WebKit graph: topic filter stays within a 320 px viewport.');
  const readerLink=id=>new RegExp('(?:/read/'+id+'\\.html|#'+id+')$');
  assert(await page.evaluate(()=>matchMedia('(pointer:coarse)').matches));
  async function checkTouchTargets(selector){
   const targets=page.locator(selector);
   await targets.first().waitFor();
   const small=await targets.evaluateAll(elements=>elements.flatMap(element=>{
    const {width,height}=element.getBoundingClientRect();
    return width>0&&height>0&&(width<44||height<44)?[element.textContent.trim()]:[];
   }));
   assert.deepEqual(small,[],selector);
  }
  await visit('/read/O-10.html','#reading .exercise-editor');
  await checkTouchTargets('#reading details > summary');
  await visit('/#route','#week-1');
  await checkTouchTargets('#route-obsidian,#route details > summary');
  const weekly=page.locator('#week-1').getByText('Открыть задание',{exact:true});
  await weekly.tap();
  await page.locator('#week-1').getByText('Выбери новость с графиком',{exact:false}).waitFor();
  await checkTouchTargets('#week-1 details > summary');
  await visit('/#practice','#review-export');
  await checkTouchTargets('#review-export');
  console.log('WebKit touch: native lesson, weekly practice and export controls meet the 44 CSS pixel target.');
  for(const [id,shape] of [
   ['O-10',/3,649.*3,775.*6,227/],
   ['D-08',/1990.*12,159.*2023.*29,562/],
   ['P-06',/от 0 до 48.*4 из 4/]
  ]){
   await visit('/read/'+id+'.html','#reading .chart-explorer');
   const graph=page.locator('#reading .chart-explorer').first();
   await graph.locator(':scope > summary').press('Enter');
   const overview=graph.locator('.data-overview li').first();
   await overview.waitFor();
   assert.match(await overview.innerText(),shape);
   if(id==='D-08'){
    await graph.getByRole('checkbox',{name:'Италия'}).uncheck();
    await graph.locator('.data-overview li').filter({hasText:'Италия'}).waitFor({state:'hidden'});
    assert(await overview.isVisible());
   }
   await graph.getByText('Таблица всех значений',{exact:true}).press('Enter');
   const headers=graph.getByRole('rowheader');
   await headers.first().waitFor();
   if(id==='P-06')assert.equal(await headers.filter({hasText:'Против'}).count(),1);
   assert.equal(await headers.first().getAttribute('scope'),'row');
  }
  console.log('WebKit charts: CSV summaries, series filtering and table row headers verified.');
  await visit('/area/E.html','#area-steps li');
  const start=page.locator('#area-start');
  assert.match(await start.getAttribute('href'),readerLink('O-09'));
  await start.click();
  await page.waitForURL(readerLink('O-09'));
  await page.locator('#reading .exercise-editor').first().waitFor();
  await visit('/read/D-14.html','#reading h2');
  const sourceItem=page.locator('#reading li').filter({hasText:'Три механизма агломерации: совместное использование, подбор и обучение.'});
  await sourceItem.getByRole('link',{name:/Duranton и Puga/}).waitFor();
  assert.equal(await sourceItem.locator('a').getAttribute('href'),'https://www.nber.org/papers/w9931');
  const blocks=await page.evaluate(()=>{
   const fragment=document.createElement('div');
   renderReading(['| **Польза** | [Документ](https://example.com/doc) |','|---|---|','| $P_1$ | [[O-10]] |','','$(p-y)^2>0$ и $x<2$.','','> [!question]- Проверка','> Первый абзац','>','> [Документ](https://example.com/doc) и **вывод**.','', '- <b>текст</b> [тест](javascript:alert(1))'].join('\n'),fragment);
   return {
    bold:fragment.querySelector('th strong')?.textContent,
    tableLink:fragment.querySelector('th a')?.getAttribute('href'),
    formula:fragment.querySelector('td sub')?.textContent,
    exponent:fragment.querySelector('p .inline-math sup')?.textContent,
    inequality:[...fragment.querySelectorAll('p .inline-math')].map(n=>n.textContent),
    wiki:fragment.querySelector('td a')?.getAttribute('href'),
    callout:fragment.querySelector('details a')?.getAttribute('href'),
    paragraphs:fragment.querySelectorAll('details p').length,
    hasUnsafe:!!fragment.querySelector('li b, li a'),
    literal:fragment.querySelector('li').textContent
   };
  });
  assert.equal(blocks.bold,'Польза');
  assert.equal(blocks.tableLink,'https://example.com/doc');
  assert.equal(blocks.formula,'1');
  assert.equal(blocks.exponent,'2');
  assert.deepEqual(blocks.inequality,['(p-y)2>0','x<2']);
  assert.match(blocks.wiki,/O-10/);
  assert.equal(blocks.callout,'https://example.com/doc');
  assert.equal(blocks.paragraphs,2);
  assert.equal(blocks.hasUnsafe,false);
  assert.match(blocks.literal,/<b>текст<\/b>/);
  const ordered=await page.evaluate(()=>{
   const fragment=document.createElement('div');
   renderReading('3. **Тезис**\n4. [Источник](https://example.com)\n7. Перескок номера\n\n- Другой список\n\n1) Новый ряд\n2) Второй пункт',fragment);
   return [
    ...[...fragment.querySelectorAll('ol')].map(list=>[list.getAttribute('start'),
     [...list.children].map(item=>[item.textContent,item.getAttribute('value')])]),
    fragment.querySelector('ol strong')?.textContent,
    fragment.querySelector('ol a')?.getAttribute('href'),
    fragment.querySelector('ul').textContent
   ];
  });
  assert.deepEqual(ordered,[
   ['3',[['Тезис',null],['Источник',null],['Перескок номера',null]]],
   [null,[['Новый ряд',null],['Второй пункт',null]]],
   'Тезис','https://example.com','Другой список'
  ]);
  await visit('/read/M-17.html','#reading .exercise-editor');
  const namedTable=page.locator('#reading').getByRole('table',{name:/Как отличить эффект формулировки от скорости и ошибки учёта/});
  await namedTable.waitFor();
  assert.equal(await namedTable.locator('th[scope="col"]').count(),5);
  const tableCaptions=await page.evaluate(()=>{
   const fragment=document.createElement('div');
   renderReading([
    '| A |','|---|','| Первый |','','*Таблица 1. Первая подпись.*','',
    '| B |','|---|','| Второй |','','Таблица 2. Вторая подпись.','',
    '| C |','|---|','| Третий |','','Абзац между таблицей и подписью.','','Таблица 3. Отдельная строка.'
   ].join('\n'),fragment);
   return [...fragment.querySelectorAll('table')].map(table=>{
    const ref=table.getAttribute('aria-labelledby');
    return [ref,ref&&fragment.querySelector('#'+ref)?.textContent];
   });
  });
  assert.equal(new Set(tableCaptions.slice(0,2).map(([id])=>id)).size,2);
  assert.deepEqual(tableCaptions.map(([,text])=>text),['Таблица 1. Первая подпись.','Таблица 2. Вторая подпись.',null]);
  console.log('WebKit reader: list, table names and callout formatting');
  for(const [id,next] of [['O-07','O-11'],['O-08','S-01'],['O-15','H-01'],['E-03','E-04'],['R-22',null]]){
   await visit('/read/'+id+'.html','#reading .exercise-editor');
   const control=page.locator('#lesson-next');
   if(next){
    assert.match(await control.getAttribute('href'),readerLink(next));
    assert.match(await control.getAttribute('aria-label'),/^Следующий урок по маршруту/);
   }else assert(await control.evaluate(el=>el.hidden));
  }
  await visit('/read/O-08.html','#reading .exercise-editor');
  await page.locator('#lesson-next').click();
  await page.waitForURL(readerLink('S-01'));
  await page.waitForFunction(()=>document.querySelector('#chapter-title')?.textContent===window.CATALOGUE?.records.find(r=>r.id==='S-01')?.title);
  await page.locator('#reading .exercise-editor').first().waitFor();
  console.log('WebKit reader: authored next chapter, cross-area navigation and final chapter');


  await page.addInitScript(()=>{
   if(!/\/read\/(E-01|A-02)\.html$/.test(location.pathname))return;
   const watch=new MutationObserver(()=>{
    const opening=document.querySelector('#reading > p');
    if(opening){window.initialReaderParagraph=opening;watch.disconnect();}
   });
   watch.observe(document,{subtree:true,childList:true});
  });
  for(const id of ['E-01','A-02']){
   await visit('/read/'+id+'.html','#reading .exercise-editor');
   assert(await page.evaluate(()=>!!window.initialReaderParagraph&&
    window.initialReaderParagraph===document.querySelector('#reading > p')),
    'The initial paragraph was replaced during reader setup: '+id);
   assert.equal(await page.locator('#reading .exercise-editor').count(),20);
   assert.equal(await page.locator('#reading .exercise-editor textarea').count(),0);
   const answer=page.locator('#reading .exercise-editor').first();
   await answer.locator('summary').tap();
   await answer.getByRole('textbox',{name:'Свой ответ'}).waitFor();
   assert.equal(await page.locator('#reading .exercise-editor textarea').count(),1);
   await answer.getByRole('textbox',{name:'Свой ответ'}).fill('Проверка раскрытого ответа');
  }
  console.log('WebKit direct reader: original first paragraph survives full lesson setup');

  await visit('/read/A-02.html','#reading h2');
  await page.locator('.sidenote-marker').first().tap();
  await page.locator('.sidenote-card:not([hidden])').first().waitFor();
  await page.locator('.sidenote-card:not([hidden]) button').first().tap();
  await page.locator('.sidenote-card:not([hidden])').first().waitFor({state:'hidden'});
  await page.locator('.lesson-preview-toggle').first().tap();
  await page.locator('.lesson-preview-card[data-pinned]').first().waitFor();
  await page.locator('.lesson-preview-toggle').first().tap();
  console.log('WebKit mobile: area entry, sidenotes and lesson previews');
  await visit('/#timeline','#timeline-events h2');
  await page.locator('#timeline-events h2').nth(10).evaluate(heading=>heading.scrollIntoView({block:'start'}));
  await page.waitForFunction(()=>document.querySelectorAll('#timeline-ribbon button')[10]?.getAttribute('aria-current')==='date');
  assert(await page.locator('#timeline-ribbon').evaluate(r=>Math.abs(r.getBoundingClientRect().top)<2));
  await page.locator('#timeline-ribbon button').nth(11).tap();
  await page.waitForFunction(()=>document.activeElement===document.querySelectorAll('#timeline-events h2')[11]);
  console.log('WebKit timeline: sticky dates follow scrolling and date buttons focus events');
  await visit('/#historical-1950-vs-1924','#historical-maps img');
  assert.equal(await page.locator('#historical-maps img').count(),2);
  await visit('/#graph-E-01','.graph-lists a');
  assert.equal(await page.locator('#graph-panel svg').count(),0);
  await visit('/#practice-E-01','.review-flashcard');
  await page.locator('button[aria-controls="review-answer"]').tap();
  await page.locator('#review-answer').waitFor();
  await visit('/#source-OWID-POLITICAL-CORRUPTION','#source-OWID-POLITICAL-CORRUPTION');
  console.log('WebKit mobile: historical comparison, graph, review and source links');
  await visit('/#practice-E-01','.review-flashcard');
  await page.waitForFunction(()=>navigator.serviceWorker.controller);
  const cached=fragment=>page.waitForFunction(async key=>{
   const cache=await caches.open('eg-lesson-chunks-v1');
   return (await cache.keys()).some(r=>r.url.includes(key));
  },fragment);
  await cached('/data/review.');
  await cached('/data/areaChecks.');
  await visit('/read/E-01.html','.chapter-quiz');
  await cached('/lessons/E-01.');
  cutNetwork=true;
  await visit('/area/E.html?webkit-offline-area=1','.area-check:not([hidden])');
  assert.equal(new URL(page.url()).hash,'#area-E');
  await visit('/read/E-01.html?webkit-offline=1','.chapter-quiz');
  assert.equal(new URL(page.url()).hash,'#E-01');
  assert.equal(await page.locator('#reading .exercise-editor textarea').count(),0);
  const offlineExercise=page.locator('#reading .exercise-editor').first();
  await offlineExercise.locator('summary').tap();
  const field=offlineExercise.getByRole('textbox',{name:'Свой ответ'});
  await field.fill('Ответ без сети');
  await offlineExercise.getByRole('button',{name:'Сохранить ответ'}).tap();
  assert.match(await offlineExercise.locator('summary').innerText(),/Ответ сохранён/);
  await visit('/read/E-01.html?webkit-offline-answer=1','.exercise-editor');
  assert.equal(await page.locator('#reading .exercise-editor textarea').count(),0);
  await offlineExercise.locator('summary').tap();
  assert.equal(await field.inputValue(),'Ответ без сети');
  await page.locator('#lesson-review-link').tap();
  await page.locator('.review-flashcard').waitFor();
  const graded=await page.locator('.review-flashcard h2').textContent();
  await page.locator('button[aria-controls="review-answer"]').tap();
  await page.locator('.review-actions button:nth-child(3)').tap();
  assert(await page.evaluate(()=>Object.values(JSON.parse(localStorage.getItem('eg-review-v1'))).some(v=>v.days===1)));
  await visit('/?webkit-offline-reload=1#practice-E-01','.review-flashcard');
  assert.notEqual(await page.locator('.review-flashcard h2').textContent(),graded);
  assert(await page.evaluate(()=>Object.values(JSON.parse(localStorage.getItem('eg-review-v1'))).some(v=>v.days===1)));
  const pendingExport=page.waitForEvent('download');
  await page.locator('#review-export').tap();
  const exported=await pendingExport;
  assert.equal(exported.suggestedFilename(),'review.tsv');
  const deck=await fs.readFile(await exported.path(),'utf8');
  assert.match(deck,/^#separator:Tab\n#html:false\n#columns:Front\tBack\tTags\n#tags column:3\n/);
  assert(deck.includes('[E-13] Что входит в рабочую силу?\t'));
  assert(deck.includes('[H-39] Что входит в рабочую силу?\t'));
  assert.equal(deck.trimEnd().split('\n').length,4+await page.evaluate(()=>window.ENCYCLOPEDIA_DATA.review.length));
  cutNetwork=false;
  console.log('WebKit offline: cached lesson, review grade and chapter-qualified Anki export');
  assert.deepEqual(errors,[]);
  await context.close();
  const desktop=await browser.newContext({viewport:{width:1440,height:900}});
  const wide=await desktop.newPage();
  await wide.goto(origin+'/read/A-02.html');
  await wide.locator('.sidenote-marker').first().click();
  const widths=await wide.locator('.sidenote-card:not([hidden])').first().evaluate(card=>[card.getBoundingClientRect().left,document.querySelector('#reading').getBoundingClientRect().right]);
  assert(widths[0]>widths[1]);
  console.log('WebKit desktop: sidenote opens in the right margin');
  await wide.goto(origin+'/#timeline');
  await wide.locator('#timeline-events h2').first().waitFor();
  assert.equal(await wide.locator('.timeline-preview img').count(),0);
  await wide.locator('#timeline-event-H-29-1914 h2').evaluate(heading=>heading.scrollIntoView({block:'start'}));
  await wide.locator('.timeline-preview img[src$="atlas-europe-1914.svg"]').waitFor();
  assert.equal(await wide.locator('.timeline-preview a[href="#historical-1924-vs-1914"]').count(),1);
  assert.equal(await wide.locator('.timeline-preview a[href="https://icr.ethz.ch/data/cshapes/"]').count(),1);
  console.log('WebKit desktop: timeline changes the attributed map only when a source frame exists');
  await desktop.close();
  const staleContext=await browser.newContext({...devices['iPhone 13']});
  const stalePage=await staleContext.newPage();
  const retired='/pagefind/000000000000/pagefind.js';
  const fallbackRequests=[];
  stalePage.on('request',req=>{
   const pathname=new URL(req.url()).pathname;
   if(pathname===retired||pathname==='/pagefind-current.txt')fallbackRequests.push(pathname);
  });
  await stalePage.route('**/catalogue.js',async route=>{
   const response=await route.fetch();
   const current=await response.text();
   assert.match(current,/"fullText":\s*"pagefind\/[0-9a-f]{12}\/pagefind\.js"/);
   const body=current.replace(/"fullText":\s*"pagefind\/[0-9a-f]{12}\/pagefind\.js"/,'"fullText":"'+retired.slice(1)+'"');
   await route.fulfill({response,body});
  });
  await stalePage.goto(origin+'/');
  await stalePage.locator('#mobile-search').tap();
  await stalePage.locator('#command-query').fill('датасет');
  await stalePage.locator('#command-text-results a[href="#E-01"]').waitFor();
  assert.deepEqual(fallbackRequests,[retired,'/pagefind-current.txt']);
  console.log('WebKit search: an open tab with an expired index finds results from the current revision');
  await staleContext.close();
  const staleDataContext=await browser.newContext({...devices['iPhone 13'],serviceWorkers:'block'});
  const staleDataPage=await staleDataContext.newPage();
  const expiredSources='/data/sources.000000000000.js';
  const studyRequests=[];
  staleDataPage.on('request',req=>{
   const address=new URL(req.url());
   if(address.pathname.startsWith('/data/sources.')||address.search==='?current-data=1')
    studyRequests.push(address.pathname+address.search);
  });
  await staleDataPage.route('**/catalogue.js',async route=>{
   const response=await route.fetch();
   const current=await response.text();
   const older=current.replace(/data\/sources\.[a-f0-9]{12}\.js/,expiredSources.slice(1));
   assert.notEqual(older,current);
   await route.fulfill({response,body:older});
  });
  await staleDataPage.goto(origin+'/read/E-01.html');
  await staleDataPage.locator('#reading .exercise-editor').first().waitFor();
  await staleDataPage.locator('#lesson-evidence-summary').press('Enter');
  await staleDataPage.locator('#lesson-evidence-list li').first().waitFor();
  assert.equal(studyRequests.length,3);
  assert.deepEqual(studyRequests.slice(0,2),[expiredSources,'/catalogue.js?current-data=1']);
  assert.match(studyRequests[2],/^\/data\/sources\.[a-f0-9]{12}\.js$/);
  assert.notEqual(studyRequests[2],expiredSources);
  await staleDataContext.close();
  console.log('WebKit reader: an open tab recovers the current source registry after a retired file returns 404');
  const oldReaderContext=await browser.newContext({...devices['iPhone 13']});
  const oldReader=await oldReaderContext.newPage();
  const staleLesson='lessons/E-01.000000000000.js';
  const provideOldCatalogue=async route=>{
   const response=await route.fetch();
   const catalogue=await response.text();
   const body=catalogue.replace(/lessons\/E-01\.[a-f0-9]{12}\.js/,staleLesson);
   assert.notEqual(body,catalogue);
   await route.fulfill({response,body});
  };
  await oldReader.route('**/catalogue.js',provideOldCatalogue);
  await oldReader.goto(origin+'/#E-01');
  const reload=oldReader.locator('.reader-load-notice a');
  await reload.waitFor();
  await oldReader.unroute('**/catalogue.js',provideOldCatalogue);
  await reload.click();
  await oldReader.waitForURL(/\/read\/E-01\.html\?reopen=\d+$/);
  await oldReader.locator('#reading h2').first().waitFor();
  assert.equal(await oldReader.locator('.reader-load-notice').count(),0);
  console.log('WebKit reader: a retired versioned file links to the current chapter');
  await oldReaderContext.close();
  const keyContext=await browser.newContext({...devices['iPhone 13']});
  const keyPage=await keyContext.newPage();
  const help=keyPage.locator('#shortcut-dialog');
  const toggle=keyPage.getByRole('checkbox',{name:'Быстрые команды без Ctrl или ⌘'});
  async function openHelp(){
   await keyPage.locator('#site-menu-toggle').press('Enter');
   await keyPage.locator('#open-shortcuts').press('Enter');
   await help.waitFor();
  }
  async function closeHelp(){
   await help.getByRole('button',{name:'Закрыть',exact:true}).press('Enter');
   await help.waitFor({state:'hidden'});
   assert(await keyPage.locator('#site-menu-toggle').evaluate(node=>node===document.activeElement));
  }
  await keyPage.goto(origin+'/read/E-01.html');
  await keyPage.locator('#reading .exercise-editor').first().waitFor();
  const heading=keyPage.locator('#chapter-title');
  await heading.focus();
  await keyPage.keyboard.press('j');
  assert(await keyPage.evaluate(()=>document.activeElement.matches('#reading h2')));
  await keyPage.keyboard.press('?');
  await help.waitFor();
  assert(await toggle.isChecked());
  await toggle.press('Space');
  assert(!await toggle.isChecked());
  await keyPage.keyboard.press('Escape');
  await heading.focus();
  await keyPage.keyboard.press('j');
  assert(await heading.evaluate(node=>node===document.activeElement));
  await keyPage.keyboard.press('g');
  await keyPage.keyboard.press('h');
  await keyPage.keyboard.press('?');
  assert(!await help.isVisible());
  assert.equal(new URL(keyPage.url()).pathname.split('/').pop(),'E-01.html');
  await keyPage.keyboard.press('Control+k');
  await keyPage.locator('#command-search[open]').waitFor();
  await keyPage.keyboard.press('Escape');

  await keyPage.goto(origin+'/#practice-E-01');
  const flip=keyPage.getByRole('button',{name:'Показать ответ',exact:true});
  await flip.waitFor();
  const reviewAnswer=keyPage.locator('#review-answer');
  await keyPage.locator('.review-flashcard h2').focus();
  await keyPage.keyboard.press('Space');
  assert(!await reviewAnswer.isVisible());
  await flip.press('Enter');
  await reviewAnswer.waitFor();
  await keyPage.keyboard.press('3');
  const grades=()=>keyPage.evaluate(()=>Object.keys(JSON.parse(localStorage.getItem('eg-review-v1')||'{}')).length);
  assert.equal(await grades(),0);
  await openHelp();
  assert(!await toggle.isChecked());
  await toggle.press('Space');
  assert(await toggle.isChecked());
  await keyPage.keyboard.press('3');
  assert.equal(await grades(),0);
  await closeHelp();
  await keyPage.locator('.review-actions button').first().focus();
  await keyPage.keyboard.press('3');
  assert.equal(await grades(),1);
  console.log('Printable shortcuts can be disabled persistently across chapters and reviews; modal keys do not grade, search and normal buttons work.');
  await keyContext.close();
 }finally{if(browser)await browser.close();server.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});
