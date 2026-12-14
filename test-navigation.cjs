const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
class Element {
 constructor(tag){this.tag=tag;this.children=[];this.attrs={};this.dataset={};this.value='';}
 get cells(){return this.children.filter(node=>node.tag==="th"||node.tag==="td");}
 append(...nodes){this.children.push(...nodes)}
 replaceChildren(...nodes){this.children=nodes}
 setAttribute(k,v){this.attrs[k]=v}
 getAttribute(k){return this.attrs[k]??null;}
 removeAttribute(k){delete this.attrs[k];}
 addEventListener(){}
 scrollIntoView(){}
 focus(){}
 showModal(){this.open=true;}
 close(){this.open=false;}
}
const els=new Map();
const get=id=>{if(!els.has(id))els.set(id,new Element('div'));return els.get(id)};
const buttons=['catalogue','route','practice','sources'].map(mode=>Object.assign(new Element('button'),{dataset:{mode}}));
const location={hash:'',pathname:'/gumanitar/'};
const handlers={};
let now=1000000;
const saved=new Map();
const env={window:{addEventListener:(name,fn)=>handlers[name]=fn},document:{getElementById:get,createElement:t=>new Element(t),createElementNS:(_,t)=>new Element(t),createTextNode:t=>t,querySelectorAll:()=>buttons},location,history:{replaceState(){location.hash=''}},Date:class extends Date{constructor(...a){super(...(a.length?a:[now]));}static now(){return now;}},localStorage:{getItem:k=>saved.get(k)||null,setItem:(k,v)=>saved.set(k,v)}};
const homeMarkup=fs.readFileSync('site/index.html','utf8');
const staticMap=homeMarkup.match(/<div id="area-map"[^>]*>(.*?)<\/div>/s)[1];
for(const match of staticMap.matchAll(/<a href="(area\/([A-Z])\.html)" class="area-tile" data-area="([A-Z])"/g)){
 const [,href,code,dataArea]=match;
 assert.equal(code,dataArea);
 assert(fs.existsSync('site/'+href));
 get('area-map').append(Object.assign(new Element('a'),{href,dataset:{area:dataArea}}));
}
vm.createContext(env);
const zlib=require('node:zlib');
const catalogue=fs.readFileSync('site/catalogue.js','utf8');
assert(zlib.gzipSync(catalogue).length<130000);
vm.runInContext(catalogue,env);
assert(Object.values(env.window.CATALOGUE.chapters).every(path=>/^lessons\/[A-Z]-\d+\.[0-9a-f]{12}\.js$/.test(path)));
assert.equal(env.window.CATALOGUE.cards,undefined);
assert.equal(env.window.CATALOGUE.sources,undefined);
assert(env.window.CATALOGUE.debates.every(d=>!Object.hasOwn(d,'versions')));
assert.match(env.window.CATALOGUE.payloads.debates,/^data\/debates\.[0-9a-f]{12}\.js$/);
assert(env.window.CATALOGUE.records.every(record=>!Object.hasOwn(record,'visual')));
assert.equal(env.window.CATALOGUE.sourceIds,undefined);
for(const name of [...Object.values(env.window.CATALOGUE.chapters),...Object.values(env.window.CATALOGUE.payloads)])vm.runInContext(fs.readFileSync('site/'+name,'utf8'),env);
vm.runInContext(fs.readFileSync('site/app.js','utf8'),env);
assert.match(env.window.CATALOGUE.payloads.chartData,/^data\/chartData\.[0-9a-f]{12}\.js$/);
const chapterCharts=Object.values(env.window.LESSON_FIGURES).flatMap(figures=>
 Object.entries(figures).filter(([,figure])=>figure.chart).map(([name,figure])=>[name.replace(/\.svg$/,''),figure.chart]));
assert(chapterCharts.length>=7);
assert(chapterCharts.every(([id])=>!env.window.CATALOGUE.charts[id]),'New chart metadata must not enlarge the shared catalogue');
for(const [id,chart] of [...Object.entries(env.window.CATALOGUE.charts),...chapterCharts]){
 assert.equal(chart.rows,undefined,'Catalogue must not carry a second copy of chart observations');
 assert.equal(chart.raw,undefined,'Catalogue must defer the CSV');
 const rows=JSON.parse(vm.runInContext('JSON.stringify(chartRows(fullChart('+JSON.stringify(id)+','+JSON.stringify(chart)+')))',env));
 const csv=new Map(env.window.ENCYCLOPEDIA_DATA.chartData).get(id).trim().split(/\r?\n/).slice(1).map(row=>row.split(','));
 if(chart.series){
  const years=Array.from(new Set(csv.map(row=>Number(row[1])))).sort((a,b)=>a-b);
  assert.deepEqual(rows,years.map(year=>[year,...chart.series.map(country=>Number(csv.find(row=>row[0]===country&&Number(row[1])===year)[2]))]),chart.file);
 }else if(chart.period==='category'){
  assert.equal(chart.categories.length,csv.length);
  assert.deepEqual(rows,csv.map((row,i)=>[i,...chart.columnIndices.map(n=>row[n]===''?null:Number(row[n]))]),chart.file);
 }else if(chart.period==='month'||chart.period==='day'){
  assert(chart.chapter);
  assert.deepEqual(rows,csv.map(row=>{
   const [year,month]=row[0].split('-').map(Number);
   const period=chart.period==='month'?year*12+month-1:Date.parse(row[0]+'T00:00:00Z')/864e5;
   return [period,...chart.columnIndices.map(i=>row[i].trim()===''?null:Number(row[i]))];
  }),chart.file);
 }else assert.deepEqual(rows,csv.map(row=>row.map(cell=>cell.trim()===''?null:Number(cell))),chart.file);
}
assert.equal(vm.runInContext("chartRows({rows:[[2000,1],[2001,2]]})[1][1]",env),2);
const rawDateCase=(chapter,figure)=>JSON.parse(vm.runInContext('JSON.stringify(chartRows(fullChart('+
 JSON.stringify(figure)+',window.LESSON_FIGURES['+JSON.stringify(chapter)+']['+JSON.stringify(figure+'.svg')+'].chart)))',env));
const hh=rawDateCase('E-03','E-03-fig5-henry-hub');
const wti=rawDateCase('E-30','E-30-fig3-wti');
assert.deepEqual(hh.find(([date])=>date===Date.UTC(2021,1,15)/864e5),[Date.UTC(2021,1,15)/864e5,null]);
assert.deepEqual(wti.find(([date])=>date===Date.UTC(2020,3,20)/864e5),[Date.UTC(2020,3,20)/864e5,-37.63]);
const testBreaks={labels:['Срез'],bounds:[0,6],breaks:[2002],sources:[],unit:'доля',raw:'year,value\n2000,1\n2001,2\n2002,4\n2003,5\n'};
const brokenChart=vm.runInContext("chartExplorer('T-00','Разрыв',"+JSON.stringify(testBreaks)+")",env);
brokenChart.open=true;brokenChart.ontoggle();
const brokenSvg=brokenChart.children.find(node=>node.tag==='svg');
assert.equal(brokenSvg.children.filter(node=>node.attrs.class==='data-break').length,1);
assert.equal((brokenSvg.children.find(node=>node.tag==='path').attrs.d.match(/M/g)||[]).length,2);
const quotedChart={series:['A, B'],raw:'country,year,value\n"A, B",2000,1\n"A, B",2001,2\n'};
assert.equal(vm.runInContext('chartRows('+JSON.stringify(quotedChart)+')[1][1]',env),2);
const links=e=>typeof e==='string'?[]:[...(e.href?[e.href]:[]),...e.children.flatMap(links)];
const plannedId=env.window.CATALOGUE.records.find(r=>!env.window.CATALOGUE.chapters[r.id])?.id;
assert.equal(get('weeks').children.length,0);
location.hash='#week-1';handlers.hashchange();
assert.equal(get('weeks').children.length,12);
location.hash='';buttons[0].onclick();
assert.equal(get('route-jumps').children.length,12);
assert.equal(get('route-progress').value,0);
assert.equal(get('route-next').href,'#O-01');
assert.equal(get('area-map').children.length,14);
assert.equal(get('hero-constellation').children[0].children.filter(e=>e.tag==='a').length,14);
assert(fs.statSync('site/fonts/inter-ru-en.woff2').size+fs.statSync('site/fonts/literata-ru-en.woff2').size<150000);

get('command-query').value='A-02';
get('jump-search').onclick();
assert.equal(get('command-search').open,true);
assert.equal(links(get('command-results'))[0],'#A-02');
if(plannedId){
 get('command-query').value='статус:в-плане '+plannedId;
 get('jump-search').onclick();
 get('command-close').onclick();
 get('jump-search').onclick();
 assert.equal(links(get('command-results'))[0],'#'+plannedId);
 get('command-close').onclick();
}else get('command-close').onclick();
assert.equal(location.hash,'');
get('theme').onclick();
assert.equal(saved.get('eg-theme'),'light');
assert.equal(get('continue-reading').href,'read/O-01.html');
location.hash='#graph-A-02';handlers.hashchange();
assert.equal(get('graph').hidden,false);
assert.equal(get('graph-topic').value,'A-02');
assert(links(get('graph-panel')).includes('#graph-A-01'));
assert(links(get('graph-panel')).includes('#A-02'));
location.hash='#A-02';handlers.hashchange();
get('back').onclick();
assert.equal(location.hash,'#graph-A-02');
assert.equal(get('graph').hidden,false);
buttons[0].onclick();
assert(links(get('weeks')).includes('#O-01'));
assert(links(get('weeks')).includes('#O-04'));
get('area-map').children[0].onclick({preventDefault(){}});handlers.hashchange();
assert.equal(get('area-detail').hidden,false);
assert(get('area-steps').children.length>=2);
const areaStart=get('area-start').href;
assert(links(get('area-steps')).includes(areaStart));
location.hash=areaStart;handlers.hashchange();
assert.equal(get('read').hidden,false);
get('back').onclick();
assert.equal(get('area-detail').hidden,false);
assert(location.hash.startsWith('#area-'));
location.hash='';handlers.hashchange();
assert.equal(get('catalogue').hidden,false);
buttons[1].onclick();
for (const id of ['O-01','O-02','O-03','O-04','O-05','O-13','M-01','O-07','O-11','O-06','O-09','O-10','O-08','O-12','O-14','O-15','H-01','H-02','H-03','R-01','F-02','H-04','H-05','F-01','E-01','E-03','M-03','S-01','S-02','R-02','R-03','P-01','F-15','P-02','E-07','G-01','G-02','E-02','E-04','E-05','E-06','E-08','E-09','E-10','E-11','E-12','E-13','E-14','E-15','E-16','E-17','E-18','E-19','E-20','E-21','E-22','E-23','E-24','E-25','E-26','E-27','E-28','E-29','E-30','E-31','P-03','P-04','P-05','P-06','P-07','P-08','P-09','P-10','P-11','P-12','P-13','P-14','P-15','P-16','P-17','P-18','P-19','P-20','P-21','P-22','P-23','P-24','P-25','G-03','G-04','G-05','G-06','G-07','G-08','G-09','G-10','G-11','G-12','G-13','G-14','G-15','G-16','G-17','G-18','G-19','G-20','G-21','G-22','G-23','G-24','D-01','D-02','D-03','D-04','D-05','D-06','D-07','D-08','D-09','D-10','D-11','D-12','D-13','D-14','D-15','D-16','D-17','D-18','R-04','R-05','R-06','R-07','R-08','R-09','R-10','R-11','R-12','R-13','R-14','R-15','R-16','R-17','R-18','R-19','R-20','R-21','R-22','L-01','L-02','L-03','L-04','L-05','L-06','L-07','L-08','L-09','L-10','L-11','L-12','L-13','L-14','L-15','L-16','L-17','L-18','L-19','L-20','L-21','L-22','M-02','M-09','M-13','M-04','M-10','M-11','M-12','M-14','M-05','M-06','M-07','M-08','M-15','M-16','M-17','M-18','H-06','H-07','H-08','H-09','H-10','H-11','H-12','H-13','H-14','H-15','H-16','H-17','H-18','H-19','H-20','H-21','H-22','H-23','H-24','H-25','H-26','H-27','H-28','H-29','H-30','H-31','H-32','H-33','H-34','H-35','H-36','H-37','H-38','H-39','S-03','S-04','S-05','S-06','S-07','S-08','S-09','S-10','S-11','S-12','S-13','S-14','S-15','S-16','S-17','S-18','S-19','S-20','S-21','S-22','A-01','A-02']) {
 location.hash='#'+id;handlers.hashchange();
 assert.equal(get('read').hidden,false);
 get('back').onclick();
 assert.equal(get('route').hidden,false);
}
location.hash='#M-10';handlers.hashchange();
const images=e=>typeof e==='string'?[]:[...(e.tag==='img'?[e.src]:[]),...e.children.flatMap(images)];
assert.deepEqual(images(get('reading')),['assets/M-10-mmd1.svg','assets/M-10-mmd2.svg']);
for(const asset of images(get('reading'))) assert(fs.existsSync('site/'+asset));
get('back').onclick();
location.hash='#A-01';handlers.hashchange();
assert(get('chapter-outline').children.length>=3);
assert.equal(get('chapter-outline').hidden,false);
assert.equal(get('continue-reading').href,'read/A-01.html');
assert(links(get('chapter-context')).includes('#A-02'));
location.hash='#A-02';handlers.hashchange();
assert.equal(get('chapter-outline').hidden,false);
assert.deepEqual(images(get('reading')),['assets/A-02.svg','assets/A-02-fig4-observed.svg']);
assert.equal(get('reader-dock').hidden,false);
assert.equal(get('reader-progress').hidden,false);
assert.equal(get('lesson-prev').href,'#A-01');
const sidenote=get('reading').children.find(e=>e.className==='sidenote-row');
const marker=sidenote.children[0].children.find(e=>e.className==='sidenote-marker');
const note=sidenote.children[1].children[0];
assert.equal(note.hidden,true);
assert.equal(marker.attrs['aria-controls'],note.id);
marker.onclick();
assert.equal(note.hidden,false);
assert.equal(marker.attrs['aria-expanded'],'true');
marker.onclick();
assert.equal(note.hidden,true);

get('bookmark').onclick();
assert.equal(get('bookmark').attrs['aria-pressed'],'true');
get('note-toggle').onclick();
assert.equal(get('note-panel').hidden,false);
get('note-text').value='fieldwork example';
get('note-save').onclick();
assert.deepEqual(JSON.parse(saved.get('eg-reader-v1')),{'A-02':{bookmark:true,note:'fieldwork example',applied:false}});
assert(links(get('saved-lessons')).includes('#A-02'));
location.hash='#A-01';handlers.hashchange();
assert.equal(get('note-panel').hidden,true);
assert.equal(get('note-text').value,'');
location.hash='#A-02';handlers.hashchange();
assert.equal(get('note-text').value,'fieldwork example');
get('bookmark').onclick();
assert(links(get('saved-lessons')).includes('#A-02'));
get('note-text').value='';
get('note-save').onclick();
assert.equal(get('saved-lessons').hidden,true);
if(plannedId){
 location.hash='#'+plannedId;handlers.hashchange();
 assert.equal(get('reader-tools').hidden,true);
 assert.equal(get('reader-dock').hidden,true);
 assert.equal(get('reader-progress').hidden,true);
 assert.equal(get('chapter-outline').hidden,true);
 assert.equal(get('chapter').hidden,false);
 assert.equal(get('read').hidden,true);
 get('back').onclick();
 assert.equal(get('route').hidden,false);
}
location.hash='#O-04';handlers.hashchange();
assert.equal(get('read').hidden,false);
assert(links(get('reading')).includes('#O-05'));
get('back').onclick();
assert.equal(get('route').hidden,false);
console.log('Route: 12 weeks; planned topic, live chapter, internal link and return passed');

buttons[2].onclick();
const face=()=>get('cards').children[0];
const count=()=>Number(get('review-count').dataset.due);
const initial=count(), first=face().children[1].textContent;
assert(get('review-count').textContent.startsWith('Пора повторить: 0'));
assert.equal(face().children[3].hidden,true);
face().children[3].children[2].children[2].onclick();
assert.equal(count(),initial);
face().children[2].onclick();
face().children[3].children[2].children[2].onclick();
assert.equal(count(),initial-1);
const record=Object.values(JSON.parse(saved.get('eg-review-v1')))[0];
assert.deepEqual(record,{days:1,due:now+86400000,reps:1,ease:2.5,pending:false});
const retry=face().children[1].textContent;
face().children[2].onclick();
face().children[3].children[2].children[0].onclick();
assert.equal(count(),initial-2);
now+=600000;
buttons[2].onclick();
assert.equal(count(),initial-1);
assert.equal(face().children[1].textContent,retry);
now+=86400000;
buttons[2].onclick();
assert.equal(count(),initial);
assert.notEqual(first,'');
const reviewExport=fs.readFileSync('site/review.tsv','utf8').trim().split(/\r?\n/);
assert.deepEqual(reviewExport.slice(0,4),['#separator:Tab','#html:false','#columns:Front\tBack\tTags','#tags column:3']);
const reviewRows=reviewExport.slice(4);
assert.equal(reviewRows.length,Object.values(env.window.CATALOGUE.reviewCounts).reduce((a,b)=>a+b,0));
assert.equal(reviewRows.filter(line=>line.trimEnd().endsWith('\tЭлитный-гуманитарий::O-10')).length,env.window.ENCYCLOPEDIA_DATA.review.filter(card=>card.chapter==='O-10').length);
assert(reviewRows.some(line=>line.startsWith('[E-13] Что входит в рабочую силу?\t')));
assert(reviewRows.some(line=>line.startsWith('[H-39] Что входит в рабочую силу?\t')));
console.log('Review: remembered, ten-minute retry, persisted schedule and TSV passed');
buttons[3].onclick();
assert.equal(get('sources').hidden,false);
assert.equal(get('source-list').children.length,24);
assert(get('source-count').textContent.endsWith(String(env.window.ENCYCLOPEDIA_DATA.sources.length)));
get('source-more').onclick();
assert.equal(get('source-list').children.length,48);
assert(links(get('source-list')).includes('#H-01'));
assert(links(get('source-list')).includes('#O-03'));
assert(links(get('source-list')).includes('https://www.loc.gov/item/mcc.061/'));
location.hash='#H-01';handlers.hashchange();get('back').onclick();
assert.equal(get('sources').hidden,false);
console.log('Sources: external reference, chapter and return passed');

location.hash='#R-02';handlers.hashchange();
const readingTable=get('reading').children.find(e=>e.className==='reading-table').children[0];
assert.equal(readingTable.tag,'table');
assert.equal(readingTable.children.length,5);
assert.equal(readingTable.children[0].children[0].attrs.scope,'col');
location.hash='#F-02';handlers.hashchange();
const logicBlocks=get('reading').children;
const logicTables=logicBlocks.filter(block=>block.className==='reading-table');
assert.equal(logicTables.length,6);
for(const wrapper of logicTables){
 const table=wrapper.children[0];
 const caption=logicBlocks.find(block=>block.id===table.attrs['aria-labelledby']);
 assert(caption,'A legacy table caption should give the table an accessible name');
 assert.match(caption.children[0],/^Таблица \d+\./);
 assert.equal(table.children[0].children[0].attrs.scope,'col');
}
console.log('Reader: legacy table captions label all six F-02 tables');
location.hash='#week-1';handlers.hashchange();
assert.equal(get('route').hidden,false);
location.hash='#O-01';handlers.hashchange();
get('read').onclick();
assert.equal(get('route-progress').value,1);
assert.equal(get('route-next').href,'#O-02');
get('back').onclick();
assert.equal(location.hash,'#week-1');
handlers.hashchange();
location.hash='#week-12';handlers.hashchange();
assert.equal(get('route').hidden,false);
const assessment=get('weeks').children.find(e=>e.id==='week-12');
assert(links(assessment).includes('#O-03'));
assert(links(assessment).includes('#R-03'));
assert(assessment.children.find(e=>e.className==='reading-content').children.some(e=>e.className==='reading-table'));
console.log('Week 12: deep link, revision links and assessment rubric passed');

location.hash='#progress';handlers.hashchange();
assert.equal(get('progress').hidden,false);
assert.equal(get('progress-areas').children.length,14);
assert.equal(get('progress-summary').children[0].children[1].textContent,'1');
location.hash='#A-02';handlers.hashchange();
get('note-toggle').onclick();
get('note-text').value='fieldwork exercise';
get('note-applied').checked=true;
get('note-save').onclick();
get('back').onclick();
assert.equal(location.hash,'#progress');
assert.equal(get('progress-summary').children[2].children[1].textContent,'1');
assert(links(get('progress-journal')).includes('#A-02'));
console.log('Progress: read, practice journal and return passed');

location.hash='#atlas-russia';handlers.hashchange();
assert.equal(get('atlas').hidden,false);
assert.equal(get('atlas-regions').children.length,8);
assert(links(get('atlas-panel')).includes('#X-01'));
assert(links(get('atlas-panel')).includes('#D-16'));
const layers=get('atlas-panel').children.find(e=>e.className==='atlas-reading-start').children.find(e=>e.className==='atlas-layer-options');
assert.equal(layers.children.length,4);
layers.children[1].onclick();
assert.equal(layers.children[1].getAttribute('aria-pressed'),'true');
assert(links(get('atlas-panel')).includes('#E-29'));
for(const [id,title,...ids] of vm.runInContext('regionSpecs',env)){
 location.hash='#atlas-'+id;handlers.hashchange();
 const panel=get('atlas-panel').children.find(e=>e.className==='atlas-reading-start');
 const choices=panel.children.find(e=>e.className==='atlas-layer-options');
 for(const choice of choices.children){
  choice.onclick();
  assert(links(panel).some(href=>env.window.CATALOGUE.chapters[href.slice(1)]),title);
 }
}
location.hash='#atlas-russia';handlers.hashchange();

location.hash='#D-16';handlers.hashchange();
get('back').onclick();
assert.equal(location.hash,'#atlas-russia');
assert.equal(get('atlas').hidden,false);
console.log('Atlas: region links, existing prerequisites and return passed');

location.hash='#timeline';handlers.hashchange();
assert.equal(get('timeline').hidden,false);
assert.equal(get('timeline-events').children.length,21);
assert(links(get('timeline-events')).includes('#source-MET-URUK-TABLET-327385'));
get('timeline-era').value='medieval';
get('timeline-era').onchange();
assert.equal(get('timeline-events').children.length,3);
location.hash='#H-13';handlers.hashchange();
get('back').onclick();
assert.equal(location.hash,'#timeline');
assert.equal(get('timeline-events').children.length,3);
console.log('Timeline: sourced events, era filtering and return passed');

location.hash='#term-T-001';handlers.hashchange();
assert.equal(get('glossary').hidden,false);
assert(links(get('glossary-list')).includes('#H-35'));
location.hash='#term-T-018';handlers.hashchange();
assert(links(get('glossary-list')).includes('#E-11'));
location.hash='#term-T-073';handlers.hashchange();
assert(links(get('glossary-list')).includes('#G-16'));
assert(!links(get('glossary-list')).includes('#L-11'));
location.hash='#term-T-243';handlers.hashchange();
assert(links(get('glossary-list')).includes('#M-05'));
assert(links(get('glossary-list')).includes('#O-03'));
location.hash='#H-35';handlers.hashchange();
const inline=get('reading').children.flatMap(e=>e.children||[]).find(e=>e.className==='inline-term');
assert(inline);
inline.children[0].onclick();
assert.equal(inline.children[1].hidden,false);
assert(links(inline).includes('#term-T-001'));
assert.equal(inline.children[0].getAttribute('aria-controls'),inline.children[1].id);
assert.equal(inline.children[1].getAttribute('popover'),'manual');
location.hash='#glossary';handlers.hashchange();
assert.equal(inline.children[1].hidden,true);
assert.equal(get('glossary-list').children.length,24);
console.log('Glossary: 361 terms, chapter preview, direct links and pagination passed');

get('site-menu').open=true;
get('mobile-areas').onclick();
assert.equal(get('site-menu').open,false);
assert.equal(get('catalogue').hidden,false);
assert.equal(location.hash,'');
env.document.activeElement=get('site-home');
get('mobile-search').onclick({currentTarget:get('mobile-search')});
assert.equal(get('command-search').open,true);
assert.equal(vm.runInContext('searchOrigin',env),get('mobile-search'));
get('command-close').onclick();
console.log('Navigation: mobile catalogue and search shortcuts passed');

location.hash='#D-08';handlers.hashchange();
const explorer=get('reading').children.find(e=>e.className==='chart-explorer');
assert(explorer);
assert.equal(explorer.children.length,1);
explorer.open=true;explorer.ontoggle();
assert.equal(explorer.children.find(e=>e.tag==='output').textContent,'2023');
assert(links(explorer).includes('#source-WB-AGE-65-JPN-ITA'));
assert(explorer.children.find(e=>e.tag==='svg'));
location.hash='#O-10';handlers.hashchange();
const monthlyExplorer=get('reading').children.find(e=>e.className==='chart-explorer');
assert(monthlyExplorer);
assert.equal(monthlyExplorer.children.length,1);
monthlyExplorer.open=true;monthlyExplorer.ontoggle();
assert.match(monthlyExplorer.children.find(e=>e.tag==='output').textContent,/июн/i);
assert(links(monthlyExplorer).includes('#source-O10-V3-02'));
assert.match(monthlyExplorer.children.find(e=>e.className==='data-values').children[0].textContent,/3,775/);
console.log('Charts: lazy explorers, annual and monthly observations and registered sources passed');

const direct=fs.readFileSync('site/read/A-02.html','utf8');
assert(direct.includes('/read/A-02.html'));
assert(direct.includes('data-scripts="../catalogue.js ../app.js"'));
assert(direct.includes('"LearningResource"'));
const sitemapEntries=[...fs.readFileSync('site/sitemap.xml','utf8').matchAll(/<loc>https:\/\/niksoul1881\.github\.io\/gumanitar\/([^<]*)<\/loc>/g)].map(m=>m[1]);
assert.deepEqual(sitemapEntries.sort(),['','reading-plan.html',...Object.keys(env.window.CATALOGUE.chapters).map(id=>'read/'+id+'.html'),...Object.keys(env.window.CATALOGUE.areas).map(id=>'area/'+id+'.html')].sort());
location.pathname='/gumanitar/read/A-02.html';location.hash='';handlers.hashchange();
assert.equal(get('chapter').hidden,false);
assert.equal(get('lesson-permalink').href,'read/A-02.html');
console.log('Permalinks: direct path, metadata, sitemap and old hashes passed');

assert.match(env.window.CATALOGUE.payloads.books,/^data\/books\.[0-9a-f]{12}\.js$/);
assert.equal(env.window.CATALOGUE.books,undefined);
const books=env.window.ENCYCLOPEDIA_DATA.books;
assert(books.length>0);
assert.equal(new Set(books.map(b=>b.id)).size,books.length);
assert(books.every(b=>b.chapters.length));
const book=books.find(b=>b.sources.includes('ARISTOTLE-RHETORIC-I'));
assert(book?.chapters.length);
location.hash='#book-'+book.id;handlers.hashchange();
assert.equal(get('library').hidden,false);
assert(links(get('library-list')).includes('#source-ARISTOTLE-RHETORIC-I'));
assert(links(get('library-list')).includes('#'+book.chapters[0]));
location.hash='#'+book.chapters[0];handlers.hashchange();
get('back').onclick();
assert.equal(location.hash,'#book-'+book.id);
location.hash='#library';handlers.hashchange();
get('library-block').value=book.blocks[0];get('library-block').onchange();
assert.equal(get('library-list').children.length,books.filter(b=>b.blocks.includes(book.blocks[0])).length);
console.log('Library: exact-source coverage, area filter and chapter return passed');

location.hash='#A-02';handlers.hashchange();
assert.equal(get('editorial-badge').attrs['data-status'],'draft');
assert.equal(get('lesson-evidence').hidden,false);
assert(links(get('lesson-evidence-list')).includes('#source-GEERTZ-THICK-DESCRIPTION'));
const sources=env.window.ENCYCLOPEDIA_DATA.sources;
assert.equal(new Set(sources.map(source=>source.id)).size,sources.length);
const sourceCounts=new Map();
for(const source of sources)for(const id of Object.keys(source.coverage))sourceCounts.set(id,(sourceCounts.get(id)||0)+1);
assert.equal(env.window.CATALOGUE.standaloneSourceIds,undefined);
for(const record of env.window.CATALOGUE.records){
 assert.equal(record.sources,undefined);
 assert.equal(record.sourceCount,sourceCounts.get(record.id)||0,record.id);
}
location.hash='#source-GEERTZ-THICK-DESCRIPTION';handlers.hashchange();
assert.equal(get('sources').hidden,false);
assert.equal(get('source-list').children[0].id,'source-GEERTZ-THICK-DESCRIPTION');

if(plannedId){
 location.hash='#'+plannedId;handlers.hashchange();
 assert.equal(get('editorial-badge').attrs['data-status'],'planned');
 assert.equal(get('lesson-evidence').hidden,true);
}
console.log('Editorial status: shown independently of progress, sources linked and IDs unique');

location.hash='#debate-legitimacy';handlers.hashchange();
assert.equal(get('debates').hidden,false);
assert.equal(get('debate-list').children.length,4);
const debateControls=get('debate-panel').children.find(e=>e.className==='debate-controls');
const firstSelect=debateControls.children[0].children[0];
firstSelect.value='2';firstSelect.onchange();
assert(links(get('debate-panel')).includes('#source-SEP-ROUSSEAU'));
assert(links(get('debate-panel')).includes('#source-SEP-LOCKE-POLITICS'));
location.hash='#F-15';handlers.hashchange();
assert(links(get('chapter-context')).includes('#debate-legitimacy'));
get('back').onclick();
assert.equal(location.hash,'#debate-legitimacy');
console.log('Debates: distinct positions, source links and reader return passed');

location.hash='#historical-1950';handlers.hashchange();
assert.equal(get('historical-atlas').open,true);
assert.equal(get('historical-year').value,'2');
assert.equal(get('historical-maps').children[0].children[0].src,'assets/atlas-europe-1950.svg');
get('historical-compare').checked=true;get('historical-compare').onchange();
assert.equal(get('historical-maps').children.length,2);
assert(links(get('historical-links')).includes('#H-34'));
for(const year of [1914,1924,1950,1993])assert(fs.statSync('site/assets/atlas-europe-'+year+'.svg').size>1000);
console.log('Historical atlas: four dated CShapes layers and comparison mode passed');

location.hash='#A-02';handlers.hashchange();
const exercise=()=>get('reading').children.find(e=>e.className==='exercise-editor');
assert(get('reading').children.filter(e=>e.className==='exercise-editor').length>=20);
const openExercise=()=>{
 const editor=exercise();assert.equal(editor.children.length,1);
 editor.ontoggle();assert.equal(editor.children.length,1);
 editor.open=true;editor.ontoggle();assert.equal(editor.children.length,5);
 assert.equal(editor.ontoggle,null);
 return editor;
};
openExercise().children[2].value='observed behavior';
exercise().children[3].onclick();
assert.equal(Object.values(JSON.parse(saved.get('eg-exercises-v1')))[0].text,'observed behavior');
location.hash='#progress';handlers.hashchange();
assert(get('progress-journal').children.some(e=>e.className==='journal-exercises'));
location.hash='#A-02';handlers.hashchange();
assert.equal(exercise().children[0].textContent,'Ответ сохранён · изменить');
assert.equal(openExercise().children[2].value,'observed behavior');
exercise().children[2].value='';exercise().children[3].onclick();
assert.equal(Object.keys(JSON.parse(saved.get('eg-exercises-v1'))).length,0);
console.log('Exercise answers: save, journal, restore and delete passed');

const exported=vm.runInContext('makeStudyBackup()',env);
assert.equal(exported.format,'gumanitar-study');
assert.equal(exported.data.read['O-01'],true);
env.incoming=JSON.parse(JSON.stringify(exported));
env.incoming.data.notes['A-02']={note:'do not overwrite existing',bookmark:false};
env.incoming.data.read['H-01']=true;
env.incoming.data.exercises[JSON.stringify(['A-02','Question'])]={id:'A-02',question:'Question',text:'Imported answer'};
const outcome=vm.runInContext('restoreStudyBackup(incoming)',env);
assert.equal(outcome.added,2);
assert.equal(JSON.parse(saved.get('eg-read'))['H-01'],true);
assert.equal(JSON.parse(saved.get('eg-reader-v1'))['A-02'].note,'fieldwork exercise');
const stored=JSON.stringify([...saved]);
env.incoming.data.read['bad-id']=true;
assert.throws(()=>vm.runInContext('restoreStudyBackup(incoming)',env));
assert.equal(JSON.stringify([...saved]),stored);
console.log('Backups: export schema, import merge, conflict preservation and invalid-file rejection passed');

location.hash='#person-locke';handlers.hashchange();
assert.equal(get('people').hidden,false);
assert(links(get('people-list')).includes('#source-SEP-LOCKE-POLITICS'));
assert(links(get('people-list')).includes('#debate-legitimacy'));
location.hash='#F-15';handlers.hashchange();
assert(links(get('chapter-context')).includes('#person-locke'));
get('back').onclick();
assert.equal(location.hash,'#person-locke');
console.log('People: linked biographies, source and debate links, reverse chapter navigation passed');

assert(env.window.CATALOGUE.terms.every(t=>!('definition' in t)));
assert(env.window.LESSON_FIGURES['A-02']['A-02.svg'].size.every(Number.isFinite));
get('search').value='';buttons[0].onclick();
assert.equal(get('topics').children.length,24);
get('topics-more').onclick();
assert.equal(get('topics').children.length,48);
console.log('First render: page-size cap, separate glossary definitions and reserved image geometry passed');

for(const name of ['index.html',...Object.keys(env.window.CATALOGUE.chapters).map(id=>'read/'+id+'.html')]){
 const html=fs.readFileSync('site/'+name,'utf8');
 const images=[...html.matchAll(/property="og:image" content="https:\/\/niksoul1881\.github\.io\/gumanitar\/(og\/[^"]+)"/g)];
 assert.equal(images.length,1,name);
 assert.equal(fs.readFileSync('site/'+images[0][1]).readUInt16BE(0),0xffd8,name);
}
console.log('Share covers: one valid JPEG for home and every published lesson');

location.hash='#A-02';handlers.hashchange();
assert.equal(get('reader-outline-toggle').hidden,false);
assert.equal(get('reader-outline-toggle').getAttribute('aria-expanded'),'false');
get('reader-outline-toggle').onclick();
assert.equal(get('reader-outline-toggle').attrs['aria-expanded'],'true');
assert.equal(get('reader-outline-sheet').open,true);
assert(get('reader-outline-sheet-stops').children.length>=3);
get('reader-outline-toggle').onclick();
assert.equal(get('reader-outline-toggle').getAttribute('aria-expanded'),'false');
assert.equal(get('reader-outline-sheet').open,false);
console.log('Reader outline: collapsed by default and accessible toggle');

assert(/^pagefind\/[a-f0-9]{12}\/pagefind\.js$/.test(env.window.CATALOGUE.fullText));
assert(fs.statSync('site/'+env.window.CATALOGUE.fullText).size>1000);
console.log('Full-text search: versioned Pagefind bundle is present');

const sm2=(old,grade)=>{env.sm2Previous=old;env.sm2Grade=grade;return JSON.parse(vm.runInContext('JSON.stringify(gradeReview(sm2Previous,sm2Grade,1234567))',env));};
const one=sm2(null,4), six=sm2(one,4), fifteen=sm2(six,4);
assert.deepEqual([one.days,six.days,fifteen.days],[1,6,15]);
const hard=sm2(six,3), afterHard=sm2(hard,4);
assert.equal(hard.pending,true);
assert.equal(hard.due,1834567);
assert.equal(hard.reps,afterHard.reps);
assert.equal(afterHard.days,hard.days);
assert.equal(afterHard.pending,false);
const lapse=sm2(fifteen,2);
assert.equal(lapse.reps,0);
assert.equal(lapse.ease,fifteen.ease);
assert.equal(sm2(lapse,4).days,1);
assert.equal(sm2({days:8,due:42},4).days,20);
console.log('SM-2: 1/6/15-day sequence, same-session retry and old state compatibility passed');

location.hash='#graph-A-02';handlers.hashchange();
get('graph-overview').onclick();
const graph=get('graph-panel').children.find(e=>e.tag==='svg');
assert.equal(env.window.CATALOGUE.records.filter(r=>!r.extra).length,324,'The approved programme is unchanged');
assert.equal(graph.children.filter(e=>e.tag==='a').length,env.window.CATALOGUE.records.length);
const edgePaths=graph.children.filter(e=>e.tag==='path');
assert(edgePaths.length>0&&edgePaths.length<=3);
assert.equal(edgePaths.reduce((sum,e)=>sum+Number(e.attrs['data-edges']),0),env.window.CATALOGUE.records.reduce((sum,r)=>sum+r.needs.length,0));

get('graph-route-mode').checked=true;get('graph-route-mode').onchange();
assert(get('graph-panel').children.some(e=>e.className==='graph-route-path'));
assert(links(get('graph-panel')).includes('#A-01'));
get('graph-step').value='1';get('graph-step').onchange();
assert.equal(get('graph-topic').children.length,env.window.CATALOGUE.records.filter(r=>r.step.startsWith('Ступень 1.')).length);
console.log('Knowledge graph: full overview, shortest branch and level filter passed');

const storedCardHashes=vm.runInContext('[...currentCardHashes]',env);
assert.equal(storedCardHashes.length,reviewRows.length);
const actualCardHashes=vm.runInContext('window.ENCYCLOPEDIA_DATA.review.map(card=>hashReviewKey(keyFor(card))).sort((a,b)=>a-b)',env);
assert.deepEqual(Array.from(storedCardHashes),Array.from(actualCardHashes));
assert.deepEqual(Array.from(vm.runInContext('unpackReviewHashes([10, 20])',env)),[10,20]);
const daily=new Set(env.window.CATALOGUE.dailyCards.map(c=>c.question));
assert(daily.has(get('today-question').textContent));
assert(/^#week-[0-9]+$/.test(get('today-route-next').href));
assert(links(get('today-question-link')).every(url=>url in env.window.CATALOGUE.chapters||url.slice(1) in env.window.CATALOGUE.chapters));
console.log('Today: exact review counts without full deck, daily question and next study week');

location.hash='#area-A';handlers.hashchange();
assert(get('area-why').textContent.length>20);
assert.equal(get('area-view-graph').href,'#graph-area-A');
assert(get('area-steps').children[0].children.some(c=>c.className==='area-check'));
get('area-view-list').onclick();
assert.equal(get('area-steps').children.length,1);
get('area-view-ladder').onclick();
assert.equal(get('area-steps').children.length,4);
location.hash='#graph-area-A';handlers.hashchange();
assert.equal(get('graph-area').value,'A');
assert.equal(get('graph').hidden,false);
assert.equal(get('graph-topic').children.length,env.window.CATALOGUE.records.filter(r=>r.area==='A').length);
console.log('Area pages: learning outcomes, list and ladder, prerequisite info, scoped graph');

location.hash='#A-02';handlers.hashchange();
assert.equal(get('lesson-reading-time').hidden,false);
assert(Number.isInteger(env.window.CATALOGUE.records.find(r=>r.id==='A-02').minutes));
const figure=get('reading').children.find(e=>e.className==='reader-figure');
assert(figure.children.some(e=>e.tag==='figcaption'));
figure.children.find(e=>e.tag==='button').onclick();
assert.equal(get('figure-dialog').open,true);
assert.equal(get('figure-dialog-image').src,'assets/A-02.svg');
assert(get('chapter-outline').children.length>=3);
console.log('Reader: reading estimate, contextual outline, caption and figure zoom');

for(const code of Object.keys(env.window.CATALOGUE.areas)){
 const html=fs.readFileSync('site/area/'+code+'.html','utf8');
 assert(html.includes('id="area-detail" data-static-area'));
 assert(html.includes('area/'+code+'.html">'));
 assert(html.includes(env.window.CATALOGUE.areaGuides[code].why.replaceAll('&','&amp;')));
}
console.log('Area permalinks: static cover, canonical and explanatory text for all subjects');

const activity=JSON.parse(saved.get('eg-activity-v1'));
assert.equal(Object.values(activity).reduce((a,b)=>a|b,0),7);
const calendar=vm.runInContext('activityWindow(new Date(2026, 2, 30, 12))',env);
assert.equal(calendar.length,90);
assert.equal(calendar.at(-1).key,'2026-03-30');
assert.equal(new Set(calendar.map(d=>d.key)).size,90);
assert.equal(JSON.stringify(vm.runInContext('makeStudyBackup().data.activity',env)),JSON.stringify(activity));
const merged=vm.runInContext("const b=makeStudyBackup(); b.data.activity={'2026-03-30':5}; restoreStudyBackup(b); makeStudyBackup().data.activity",env);
assert.equal(merged['2026-03-30'],5);
assert(Object.keys(activity).every(day=>merged[day]===activity[day]));
console.log('Study calendar: local days, study modes and backup export verified');

location.hash='#atlas-south-asia';handlers.hashchange();
get('atlas-indicator').value='D-09';get('atlas-indicator').onchange();
assert.equal(get('atlas-data-points').children.length,2);
assert.equal(get('atlas-observation-values').children.length,2);
assert(links(get('atlas-observation-source')).includes('#source-WB-URBAN-BRA-IND'));
get('atlas-observation-year').value='0';vm.runInContext('paintAtlasData()',env);
const atlasFirstYear=new Map(env.window.ENCYCLOPEDIA_DATA.chartData).get('D-09').trim().split(/\r?\n/)[1].split(',')[0];
assert(get('atlas-observation').textContent.startsWith(atlasFirstYear));
assert.equal(get('atlas-observation-year').getAttribute('aria-valuetext'),atlasFirstYear);
console.log('Atlas data overlays: original country observations, selected year and registered source');

const quizzes=env.window.LESSON_QUIZZES['E-01'];
assert.equal(quizzes.length,3);
assert(!env.window.LESSONS['E-01'].includes('quiz:json'));
assert(!env.window.LESSON_QUIZZES['A-02']);
for(const quiz of quizzes){
 for(const caption of [quiz.type,quiz.question,quiz.why,...quiz.items.flat(2)]){
  assert(/[\u0400-\u04ff]/.test(caption),caption);
  assert(!/\?{2,}/.test(caption),caption);
 }
}
location.hash='#D-09';handlers.hashchange();
const dataFigure=get('reading').children.find(e=>e.className==='reader-figure');
assert(links(dataFigure).includes('#source-WB-URBAN-BRA-IND'));
console.log('Reader integrity: Russian quiz copy and source links on data figures verified');

location.hash='#E-01';handlers.hashchange();
assert.equal(get('lesson-review').hidden,false);
assert.equal(get('lesson-review-link').href,'#practice-E-01');
location.hash='#practice-E-01';handlers.hashchange();
assert.equal(get('review-chapter').value,'E-01');
assert.equal(get('review-back-to-chapter').href,'#E-01');
assert(links(get('cards')).every(href=>href==='#E-01'));
location.hash='#E-01';handlers.hashchange();
get('back').onclick();
assert.equal(location.hash,'#practice-E-01');
location.hash='#practice';handlers.hashchange();
assert.equal(get('review-chapter').value,'');
console.log('Chapter repetition: direct queue filter and return work without resetting scheduled cards');

const samples=env.window.ENCYCLOPEDIA_DATA.review;
const example=samples.find(c=>c.chapter==='E-01');
const choices=vm.runInContext('answerChoices',env)(example,samples);
assert.equal(choices.length,3);
assert(choices.includes(example.answer));
assert(choices.every(text=>samples.some(c=>c.chapter==='E-01'&&c.answer===text)));
assert.equal(new Set(choices).size,choices.length);
console.log('Review choices: unique actual answers, correct reference present, no invented alternatives');

const rank=vm.runInContext('searchRank',env);
assert(rank('Что такое исторический источник',['историческими','источниками'])>=6);
assert(rank('Выбор и альтернативные издержки',['алтьернативные','издержками'])>=5);
assert(rank('Федерализм и региональные элиты',['федреализмом'])>0);
assert(rank('История',['историей'])>0);
assert(rank('Налоги',['футбол'])<0);
assert(rank('Инфляция',['инфляция'])>rank('Инфляция',['инфляцией']));
get('command-query').value='область:истории историческими источниками';
get('jump-search').onclick();
assert.equal(links(get('command-results'))[0],'#H-01');
get('command-close').onclick();
console.log('Catalogue search: Russian inflections, transposed letters, area filter and exact ranking');

get('timeline-era').value='';
location.hash='#timeline-event-H-36-1991';handlers.hashchange();
assert.equal(get('timeline').hidden,false);
assert.equal(get('timeline-ribbon').children.length,21);
assert(links(get('timeline-events')).includes('#historical-1993'));
location.hash='#historical-1993';handlers.hashchange();
assert(links(get('historical-links')).includes('#timeline-event-H-36-1991'));
console.log('Timeline: date ribbon, exact event links and two-way historical map navigation');

for(const item of env.window.CATALOGUE.debates){
 location.hash='#'+item.chapter;handlers.hashchange();
 const inline=get('reading').children.find(e=>e.className==='inline-debate');
 assert(inline,item.chapter);
 assert(!inline.open);
 inline.open=true;inline.ontoggle();
 assert(inline.children[1].children.some(e=>e.className==='debate-compare'));
 assert(links(inline).includes('#debate-'+item.id));
}
console.log('Reader debates: all editorial comparisons load inline on demand');

location.hash='#E-01';handlers.hashchange();
const mermaidFigure=get('reading').children.find(e=>e.className==='reader-figure');
assert.equal(mermaidFigure.children[0].src,'assets/E-01-mmd1.svg');
assert.equal(env.window.LESSON_FIGURES['E-01']['E-01-mmd1.svg'].mermaid,true);
assert(!env.window.LESSONS['E-01'].includes('flowchart TD'));
assert(fs.readFileSync('site/assets/E-01-mmd1.svg','utf8').startsWith('<!-- mermaid-sha256: '));
console.log('Mermaid: Markdown diagram emits a versioned SVG figure with normal reader controls');

const figureKeys=['assetSizes','mediaPreviews','figureCredits','diagramFigures'];
for(const field of figureKeys)assert(!Object.hasOwn(env.window.CATALOGUE,field));
let testedVariants=0;
for(const [id,file] of Object.entries(env.window.CATALOGUE.chapters)){
 const metaEnv={window:{}};
 vm.runInNewContext(fs.readFileSync('site/'+file,'utf8'),metaEnv);
 for(const [filename,meta] of Object.entries(metaEnv.window.LESSON_FIGURES?.[id]||{})){
  assert(metaEnv.window.LESSONS[id].includes(']('+filename+')'));
  assert(meta.size.every(n=>Number.isFinite(n)&&n>0));
  if(!meta.variants)continue;
  testedVariants++;
  assert.equal(meta.variants.at(-1).width,meta.size[0]);
  for(const variant of meta.variants)assert(fs.existsSync('site/assets/'+variant.file));
 }
}
assert(testedVariants>0);
location.hash='#X-01';handlers.hashchange();
const mapPicture=get('reading').children.find(e=>e.className==='reader-figure'&&e.children[0]?.tag==='picture')?.children[0];
assert(mapPicture,'Expected a responsive map with a PNG fallback');
assert.equal(mapPicture.children[0].type,'image/webp');
assert.equal(mapPicture.children[1].src,'assets/X-01-map.png');
console.log('Responsive images: every screenshot has a full-resolution WebP and a PNG fallback');

const origin='https://niksoul1881.github.io/gumanitar/';
function trail(path){
 const html=fs.readFileSync('site/'+path,'utf8');
 const schema=[...html.matchAll(/<script type="application\/ld\+json">(.*?)<\/script>/g)].map(m=>JSON.parse(m[1]));
 const crumbs=schema.find(s=>s['@type']==='BreadcrumbList');
 assert(crumbs,path);
 assert(crumbs.itemListElement.every((item,i)=>item.position===i+1&&item.name));
 const links=crumbs.itemListElement.map(item=>item.item);
 assert.equal(links.at(-1),origin+path);
 assert(html.includes('rel="canonical" href="'+origin+path+'"'));
 return {schema,links,html};
}
for(const code of Object.keys(env.window.CATALOGUE.areas)){
 const page=trail('area/'+code+'.html');
 assert.deepEqual(page.links,[origin,origin+'area/'+code+'.html']);
 assert(page.schema.some(s=>s['@type']==='CollectionPage'));
}
for(const row of env.window.CATALOGUE.records.filter(r=>env.window.CATALOGUE.chapters[r.id])){
 const page=trail('read/'+row.id+'.html');
 assert.deepEqual(page.links,[origin,origin+'area/'+row.area+'.html',origin+'read/'+row.id+'.html']);
 assert(page.schema.some(s=>s['@type']?.includes('LearningResource')));
 assert(page.html.includes('href="../area/'+row.area+'.html">'));
}
console.log('Metadata: breadcrumbs and canonicals checked on all direct areas and lessons');
