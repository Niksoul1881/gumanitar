'use strict';
const d=window.CATALOGUE, $=id=>document.getElementById(id);
const siteRoot=document.currentScript?.src?new URL('.',document.currentScript.src):null;
const sitePath=path=>siteRoot?new URL(path,siteRoot).href:path;
const homePath=()=>siteRoot?.href||location.pathname;
const characterShortcutKey='eg-character-shortcuts';
const personalKeys=['eg-read','eg-reader-v1','eg-position-v1','eg-exercises-v1','eg-review-v1','eg-theme','eg-latest','eg-activity-v1',characterShortcutKey];

const activityKey='eg-activity-v1';
const activityKinds=[[1,'Чтение'],[2,'Повторение'],[4,'Практика']];
let activity={};
try{activity=JSON.parse(localStorage.getItem(activityKey)||'{}')||{};}catch{}
function studyDay(date){
 return [date.getFullYear(),date.getMonth()+1,date.getDate()].map(n=>String(n).padStart(2,'0')).join('-');
}
function activityValues(kind,values){
 const day=studyDay(new Date());
 activity={...activity,[day]:(activity[day]||0)|kind};
 return {...values,[activityKey]:JSON.stringify(activity)};
}
function activityWindow(now=new Date()){
 return Array.from({length:90},(_,i)=>{
  const date=new Date(now.getFullYear(),now.getMonth(),now.getDate()+i-89,12);
  return {date,key:studyDay(date),modes:activityKinds.filter(([bit])=>activity[studyDay(date)]&bit).map(([,label])=>label)};
 });
}
function renderActivity(){
 const days=activityWindow(), active=days.filter(day=>day.modes.length);
 const grid=$('activity-grid'), table=$('activity-table');
 grid.replaceChildren();table.replaceChildren();
 $('activity-summary').textContent=active.length+' из 90 дней с занятиями. Учитываются отметки чтения, оценки карточек и сохранённая практика после появления этого графика.';
 let streak=0;
 for(let i=days.length-(days.at(-1).modes.length?1:2);i>=0&&days[i].modes.length;i--)streak++;
 $('activity-streak').textContent='Текущая серия · '+streak+' дн.';
 for(const day of days){
  const block=el('span','');block.dataset.level=day.modes.length;
  block.title=day.key+' · '+(day.modes.join(', ')||'Нет занятий');grid.append(block);
 }
 $('activity-start').textContent=days[0].date.toLocaleDateString('ru-RU');
 $('activity-end').textContent=days.at(-1).date.toLocaleDateString('ru-RU');
 if(!active.length){table.append(el('p','Записей пока нет.'));return;}
 const list=el('ul','');
 for(const day of active.reverse())list.append(el('li',day.date.toLocaleDateString('ru-RU')+' · '+day.modes.join(', ')));
 table.append(list);
}
const personalClockKey='eg-personal-clock-v1';
let personalDb=null, clock=0;
function readClock(){
 try{const clocks=JSON.parse(localStorage.getItem(personalClockKey)||'{}');return clocks&&typeof clocks==='object'?clocks:{};}
 catch{return {};}
}
function openPersonalDB(){
 return new Promise(resolve=>{
  let req;
  try{req=window.indexedDB.open('gumanitar-personal',1);}catch{resolve(null);return;}
  let finished=false;
  const finish=db=>{if(finished){db?.close();return;}finished=true;resolve(db);};
  req.onupgradeneeded=()=>{req.result.createObjectStore('records',{keyPath:'key'});};
  req.onsuccess=()=>finish(req.result);
  req.onerror=req.onblocked=()=>finish(null);
 });
}
function personalTransaction(db,mode,run){
 return new Promise((resolve,reject)=>{
  try{
   const tx=db.transaction('records',mode);
   const getResult=run(tx.objectStore('records'));
   tx.oncomplete=()=>resolve(getResult?.());
   tx.onabort=tx.onerror=()=>reject(tx.error||new Error('Local database transaction failed'));
  }catch(error){reject(error);}
 });
}
function commitPersonal(db,records){
 return personalTransaction(db,'readwrite',store=>{
  for(const record of records){
   const old=store.get(record.key);
   old.onsuccess=()=>{if(!old.result||old.result.updatedAt<=record.updatedAt)store.put(record);};
  }
 });
}
function writePersonal(values){
 const clocks=readClock(), snapshots={};
 let localOK=true;
 const now=clock=Math.max(Date.now(),clock+1,...Object.values(clocks).filter(Number.isSafeInteger).map(n=>n+1));
 const records=Object.entries(values).map(([key,value])=>({key,value,updatedAt:now}));
 try{
  for(const {key} of records)snapshots[key]=localStorage.getItem(key);
  snapshots[personalClockKey]=localStorage.getItem(personalClockKey);
  for(const {key,value} of records){localStorage.setItem(key,value);clocks[key]=now;}
  localStorage.setItem(personalClockKey,JSON.stringify(clocks));
 }catch(e){
  localOK=false;
  try{for(const [key,value] of Object.entries(snapshots))value===null?localStorage.removeItem(key):localStorage.setItem(key,value);}catch{}
  if(!personalDb)throw e;
 }
 if(personalDb)commitPersonal(personalDb,records).catch(()=>{
  if(!localOK){
   const status=$('personal-storage-status');
   status.hidden=false;status.textContent='Не удалось сохранить данные в браузере. До закрытия страницы скачай копию из раздела «Мой прогресс».';
  }
 });
}
async function initializePersonalState(){
 const db=await openPersonalDB();
 if(!db)return;
 try{
  const stored=await personalTransaction(db,'readonly',store=>{const request=store.getAll();return ()=>request.result;});
  const byKey=new Map(stored.map(record=>[record.key,record]));
  const clocks=readClock(), merged={}, seed=[];
  for(const key of personalKeys){
   let value=null;
   try{value=localStorage.getItem(key);}catch{}
   const localStamp=Number.isSafeInteger(clocks[key])?clocks[key]:0;
   const disk=byKey.get(key);
   if(value!==null&&(!disk||localStamp>disk.updatedAt)){
    seed.push({key,value,updatedAt:localStamp});merged[key]=value;
   }else if(disk){
    merged[key]=disk.value;clock=Math.max(clock,disk.updatedAt);
   }
  }
  if(seed.length)await commitPersonal(db,seed);
  personalDb=db;
  db.onversionchange=()=>{db.close();if(personalDb===db)personalDb=null;};
  hydratePersonal(merged);
 }catch{db.close();}
}
function hydratePersonal(values){
 const obj=(key,current)=>{
  try{const entry=JSON.parse(values[key]);return entry&&typeof entry==='object'&&!Array.isArray(entry)?entry:current;}catch{return current;}
 };
 read=obj('eg-read',read);reader=obj(readerKey,reader);positions=obj(positionKey,positions);
 exerciseAnswers=obj(exerciseKey,exerciseAnswers);reviews=obj(reviewKey,reviews);activity=obj(activityKey,activity);
 if(themeOptions.includes(values['eg-theme']))theme=values['eg-theme'];
 if(['on','off'].includes(values[characterShortcutKey]))characterShortcuts.checked=values[characterShortcutKey]==='on';
 if(d.chapters[values['eg-latest']])latest=values['eg-latest'];
 applyTheme();updateContinue();renderSaved();updateRoute();
}
function setupEvidence(r){
 const label=editorialLabel(r.id), key=editorialKey(r.id);
 const count=r.sourceCount??r.sources?.length??0;
 const badge=$('editorial-badge'), details=$('lesson-evidence'), list=$('lesson-evidence-list');
 badge.textContent=label;badge.setAttribute('data-status',key);
 details.hidden=key==='planned';details.open=false;details.ontoggle=null;list.replaceChildren();
 $('lesson-evidence-summary').textContent='Проверка и источники · '+count;
 const explanation={
  draft:'Глава опубликована как черновик. Ссылки показывают, на какие материалы она опирается, но глава ещё не получила редакционную отметку о проверке.',
  checked:'Глава отмечена редактором как проверенная. Это не означает, что она целиком сверена с первоисточником.',
  compared:'Глава имеет редакционную отметку о сверке с текстом источника. Ниже указано, какие материалы использованы.',
 };
 $('editorial-explanation').textContent=explanation[key]||'';
 const populate=()=>{
  list.replaceChildren();
  const refs=el('ul','');refs.className='lesson-source-entries';
  for(const source of window.ENCYCLOPEDIA_DATA.sources||[]){
   const use=source.coverage[r.id];
   if(!use)continue;
   const item=el('li',''), link=el('a',source.title), coverage=el('a','Карточка источника →');
   link.href=source.url;coverage.href='#source-'+source.id;
   item.append(link,el('small',source.kind));
   const note=use.trim().replace('Ссылка в '+r.id+': ','');
   if(note&&note!==source.title){
    const used=el('small',note);used.className='lesson-source-use';item.append(used);
   }
   item.append(coverage);refs.append(item);
  }
  if(refs.children.length)list.append(refs);else list.append(el('p','Источники пока не связаны с указателем.'));
 };
 if(!count||window.ENCYCLOPEDIA_DATA.sources){populate();return;}
 const requestSources=()=>{
  if(!details.open||active!==r.id)return;
  if(window.ENCYCLOPEDIA_DATA.sources){populate();return;}
  awaitPayload('sources',list,requestSources,()=>active===r.id&&currentMode==='chapter'&&details.open);
 };
 details.ontoggle=requestSources;

}
function directArea(){return location.pathname.match(/\/area\/([A-Z])\.html$/)?.[1]||'';}
function directChapter(){return location.pathname.match(/\/read\/([A-Z]-\d+)\.html$/)?.[1]||'';}
window.LESSONS||={};
const lessonRequests=new Map();
function loadLesson(id){
 if(lessonRequests.has(id))return lessonRequests.get(id);
 const promise=new Promise((resolve,reject)=>{
  const script=el('script','');script.src=sitePath(d.chapters[id]);
  script.onload=()=>{script.remove();if(typeof window.LESSONS[id]==='string')resolve(window.LESSONS[id]);else reject(new Error('Missing lesson'));};
  script.onerror=()=>{script.remove();reject(new Error('Lesson unavailable'));};
  document.head.append(script);
 }).finally(()=>lessonRequests.delete(id));
 lessonRequests.set(id,promise);return promise;
}
let area='', active='';
let read={};
try {read=JSON.parse(localStorage.getItem('eg-read')||'{}')||{};} catch {}
const el=(tag,text)=>Object.assign(document.createElement(tag),{textContent:text});
const byId=new Map(d.records.map(r=>[r.id,r]));
let sourceMap;
function sourcesById(){return sourceMap||=new Map(window.ENCYCLOPEDIA_DATA.sources.map(s=>[s.id,s]));}
const editorialLabels={draft:'Черновик',checked:'Проверен',compared:'Сверен с текстом',planned:'В плане'};
const editorialKey=id=>byId.get(id)?.editorial||'planned';
const editorialLabel=id=>editorialLabels[editorialKey(id)];
window.ENCYCLOPEDIA_DATA||={};
const payloadRequests=new Map();
function rememberUncontrolledPayload(src){
 const workers=typeof navigator!=='undefined'&&navigator.serviceWorker;
 if(!workers)return;
 workers.ready.then(reg=>reg.active?.postMessage({type:'CACHE_STUDY_PAYLOAD',url:src})).catch(()=>{});
}

const retainedPayloadKinds=new Set(['sources','review','glossary','chartData']);
let currentPayloadCatalogue;
function fetchCurrentPayloads(){
 if(!currentPayloadCatalogue){
  currentPayloadCatalogue=fetch(sitePath('catalogue.js?current-data=1'),{cache:'no-store'}).then(async response=>{
   if(!response.ok)throw new Error('Current catalogue unavailable');
   const body=(await response.text()).trim();
   const prefix='window.CATALOGUE = ';
   if(!body.startsWith(prefix)||!body.endsWith(';'))throw new Error('Invalid current catalogue');
   return JSON.parse(body.slice(prefix.length,-1)).payloads;
  }).finally(()=>{currentPayloadCatalogue=null;});
 }
 return currentPayloadCatalogue;
}
function requestPayload(kind,ref){
 return new Promise((resolve,reject)=>{
  const script=el('script','');
  script.src=sitePath(ref);
  const uncontrolled=typeof navigator!=='undefined'&&navigator.serviceWorker&&!navigator.serviceWorker.controller;
  script.onload=()=>{
   const address=script.src;script.remove();
   if(!Array.isArray(window.ENCYCLOPEDIA_DATA[kind])){reject(new Error('Missing study data'));return;}
   if(uncontrolled)rememberUncontrolledPayload(address);
   resolve();
  };
  script.onerror=()=>{script.remove();reject(new Error('Study data unavailable'));};
  document.head.append(script);
 });
}
function loadPayload(kind){
 if(payloadRequests.has(kind))return payloadRequests.get(kind);
 const ref=d.payloads[kind];
 const promise=requestPayload(kind,ref).catch(async error=>{
  if(!retainedPayloadKinds.has(kind))throw error;
  const current=(await fetchCurrentPayloads())?.[kind];
  if(typeof current!=='string'||current===ref||!new RegExp('^data/'+kind+'\\.[0-9a-f]{12}\\.js$').test(current))throw error;
  await requestPayload(kind,current);
  d.payloads[kind]=current;
 }).finally(()=>payloadRequests.delete(kind));
 payloadRequests.set(kind,promise);return promise;
}
function sourceRef(id){
 const ref=el('a',id);ref.href='#source-'+id;
 const setTitle=()=>{ref.textContent=sourcesById().get(id)?.title||id;};
 if(window.ENCYCLOPEDIA_DATA.sources)setTitle();else loadPayload('sources').then(setTitle,()=>{});
 return ref;
}
function awaitPayload(kind, host, resume, stillHere){
 host.replaceChildren(el('p','Загружаю данные…'));
 loadPayload(kind).then(()=>{if(stillHere())resume();},()=>{
  if(!stillHere())return;
  const retry=el('button','Попробовать ещё раз');retry.onclick=resume;
  host.replaceChildren(el('p','Данные не загрузились. Если ты офлайн, сначала открой раздел при подключении к сети.'),retry);
 });
}
let currentMode='catalogue', returnMode='catalogue', lastArea='';
const accent=d.areaPalette;
const themeOptions=['system','light','dark'];
const themeLabels={system:'Системная',light:'Светлая',dark:'Тёмная'};
let theme='system',latest='';
try{theme=localStorage.getItem('eg-theme')||theme;latest=localStorage.getItem('eg-latest')||'';}catch{}
if(!themeOptions.includes(theme))theme='system';
function applyTheme(){if(document.documentElement)document.documentElement.dataset.theme=theme;const toggle=$('theme');toggle.textContent=themeLabels[theme];toggle.setAttribute('aria-label',themeLabels[theme]+' · сменить цветовую тему');}
applyTheme();
$('theme').onclick=()=>{theme=themeOptions[(themeOptions.indexOf(theme)+1)%themeOptions.length];try{writePersonal({'eg-theme':theme});}catch{}applyTheme();};
function updateContinue(){
 const id=d.chapters[latest]?latest:'O-01', c=$('continue-reading');
 c.href=sitePath('read/'+id+'.html');c.textContent=latest&&d.chapters[latest]?'Продолжить · '+id:'Начать читать';
 $('continue-context').textContent=byId.get(id)?.title||'';
}
updateContinue();
$('hero-stats').textContent=d.records.length+' тем · '+Object.keys(d.areas).length+' областей · глав доступно: '+Object.keys(d.chapters).length;
const siteMenu=$('site-menu');
const shortcuts=$('shortcut-dialog'),characterShortcuts=$('character-shortcuts');
try{characterShortcuts.checked=localStorage.getItem(characterShortcutKey)!=='off';}catch{}
const revealAnswerLabel=()=>characterShortcuts.checked?'Показать ответ · пробел':'Показать ответ';
characterShortcuts.onchange=()=>{
 try{writePersonal({[characterShortcutKey]:characterShortcuts.checked?'on':'off'});}catch{}
 const answerButton=$('cards').querySelector('[aria-controls="review-answer"]');
 if(answerButton)answerButton.textContent=revealAnswerLabel();
};
let homePrefixAt=-Infinity;
$('skip-to-main').onclick=e=>{
 e.preventDefault();
 const target=currentMode==='chapter'?$('chapter-title'):$('main');
 target.focus({preventScroll:true});target.scrollIntoView({block:'start'});
};
$('open-shortcuts').onclick=()=>{closeSiteMenu();$('site-menu-toggle').focus({preventScroll:true});shortcuts.showModal();};
window.addEventListener('keydown',e=>{
 const target=e.target;
 const prefixAt=homePrefixAt;homePrefixAt=-Infinity;
 if(!characterShortcuts.checked||e.altKey||e.ctrlKey||e.metaKey||e.shiftKey&&e.key!=='?'||e.isComposing||e.repeat||document.querySelector('dialog[open]')||
  target?.isContentEditable||['INPUT','TEXTAREA','SELECT','BUTTON','A','SUMMARY'].includes(target?.tagName))return;
 const key=e.key.toLowerCase(),now=performance.now();
 if((key==='h'||key==='\u0440')&&now-prefixAt<900){e.preventDefault();$('site-home').click();return;}
 if(key==='g'||key==='\u043f'){homePrefixAt=now;return;}
 if(e.key==='?'){e.preventDefault();shortcuts.showModal();return;}
 if(currentMode!=='chapter'||!['j','k','о','л'].includes(e.key.toLowerCase()))return;
 const headings=[...$('reading').querySelectorAll('h2')], y=readerHeadingCursor(), forward=['j','о'].includes(key);
 const focused=headings.indexOf(document.activeElement);
 const top=focused<0?Infinity:headings[focused].getBoundingClientRect().top;
 const closeToCursor=top>=-24&&top<=y+24;
 const next=closeToCursor?headings[focused+(forward?1:-1)]
  :forward?headings.find(h=>h.getBoundingClientRect().top>y)
  :headings.findLast(h=>h.getBoundingClientRect().top<y-25);
 if(next){e.preventDefault();next.focus({preventScroll:true});next.scrollIntoView({block:'start'});}
});

function closeSiteMenu(){siteMenu.open=false;}
function showAreas(){
 closeSiteMenu();history.replaceState(null,'',homePath());mode('catalogue');
 $('area-map-title').focus({preventScroll:true});$('area-map-title').scrollIntoView({block:'start'});
}
$('area-back').onclick=e=>{e.preventDefault();showAreas();};
$('open-map').onclick=e=>{e.preventDefault();showAreas();};
$('mobile-areas').onclick=showAreas;
$('site-home').onclick=e=>{
 e.preventDefault();history.replaceState(null,'',homePath());mode('catalogue');
 $('hero-heading').focus({preventScroll:true});$('home-hero').scrollIntoView();
};
window.addEventListener('keydown',e=>{if(e.key==='Escape'&&siteMenu.open){closeSiteMenu();$('site-menu-toggle').focus();}});
window.addEventListener('pointerdown',e=>{if(siteMenu.open&&!siteMenu.contains(e.target))closeSiteMenu();});
const searchDialog=$('command-search'), searchInput=$('command-query');
searchInput.autofocus=true;
let searchOpenGeneration=0;
const norm=s=>s.toLowerCase().replaceAll('ё','е').replace(/[‐‑–—]/g,'-');
// Conservative normalization for Russian catalogue labels, not a lemmatizer.
const ruEndings=/(?:ями|ами|ыми|ими|ого|его|ому|ему|ую|юю|ая|яя|ое|ее|ий|ый|ой|ые|ие|ых|их|ым|им|ей|ом|ем|ах|ях|ов|ев|ам|ям|[аяоыеиеую])$/u;
function ruStem(token){
 if(!/^[а-я]{5,}$/u.test(token))return token;
 const base=token.replace(ruEndings,'');
 return base.length>=4?base:token;
}
const searchLabels=new Map();
function searchRank(text,words){
 if(!words.length)return 0;
 let parts=searchLabels.get(text);
 if(!parts){
  const value=norm(text),tokens=value.split(/[^\p{L}\d]+/u);
  parts={value,tokens,stems:tokens.map(ruStem)};
  if(searchLabels.size>=5000)searchLabels.clear();
  searchLabels.set(text,parts);
 }
 const {value,tokens,stems}=parts;
 let total=0;
 for(const word of words){
  if(tokens.includes(word)){total+=6;continue;}
  if(value.includes(word)){total+=4;continue;}
  const stem=ruStem(word);
  if(stem.length>=4&&stems.includes(stem)){total+=3;continue;}
  if(word.length>=5&&tokens.some(t=>nearWord(t,word))){total+=2;continue;}
  if(stem.length>=6&&stems.some(t=>t.length>=6&&nearWord(t,stem))){total++;continue;}
  return -1;
 }
 return total;
}
function nearWord(a,b){
 if(Math.abs(a.length-b.length)>1)return false;
 let i=0,j=0,errors=0;
 while(i<a.length&&j<b.length){
  if(a[i]===b[j]){i++;j++;continue;}
  if(++errors>1)return false;
  if(a.length===b.length&&a[i]===b[j+1]&&a[i+1]===b[j]){i+=2;j+=2;continue;}
  if(a.length>=b.length)i++;
  if(b.length>=a.length)j++;
 }
 return errors+a.length-i+b.length-j<=1;
}
let searchItems=[], searchAt=-1, searchOrigin=null, fullSearchTimer=0, fullSearchToken=0, pagefindPromise=null;
function commandResult(item){
 const a=el('a','');a.href=item.url;
 a.append(el('strong',item.name),el('small',item.tag));
 if(item.excerpt){
  const preview=el('span','');let marked=false;
  for(const part of item.excerpt.split(/(<mark>|<\/mark>)/g)){
   if(part==='<mark>'){marked=true;continue;}
   if(part==='</mark>'){marked=false;continue;}
   if(part)preview.append(marked?el('mark',part):document.createTextNode(part));
  }
  a.append(preview);
 }
 a.onclick=()=>{searchOrigin=null;searchDialog.close();};
 a.onfocus=()=>selectSearch(searchItems.indexOf(a));
 searchItems.push(a);return a;
}
async function startTextSearch(path){
 const index=await import(sitePath(path));
 await index.init();
 return {index,path};
}
async function recoverTextSearch(error,failedPath){
 const response=await fetch(sitePath('pagefind-current.txt'),{cache:'no-store'});
 if(!response.ok)throw error;
 const revision=(await response.text()).trim();
 if(!/^[a-f0-9]{12}$/.test(revision))throw error;
 const path='pagefind/'+revision+'/pagefind.js';
 if(path===failedPath)throw error;
 return startTextSearch(path);
}
function rememberTextSearch(pending){
 const loading=pending.catch(error=>{
  if(pagefindPromise===loading)pagefindPromise=null;
  throw error;
 });
 pagefindPromise=loading;
 return loading;
}
function loadTextSearch(){
 return pagefindPromise||rememberTextSearch(
  startTextSearch(d.fullText).catch(error=>recoverTextSearch(error,d.fullText))
 );
}
async function queryTextSearch(query,options){
 const pending=loadTextSearch();
 const {index,path}=await pending;
 try{
  return await index.search(query,options);
 }catch(error){
  // A cached module may initialize before requesting its retired index files.
  const recovery=pagefindPromise===pending
   ? rememberTextSearch(recoverTextSearch(error,path))
   : loadTextSearch();
  return (await recovery).index.search(query,options);
 }
}
function fullTextResults(query, filterOptions, eligible, headline, token){
 const status=$('command-text-status'), out=$('command-text-results');
 const current=()=>token===fullSearchToken&&searchDialog.open;
 if(!current())return;
 status.textContent='Ищу по тексту глав…';
 loadTextSearch().then(async ()=>{
  const rows=[];
  const seen=new Set(headline);
  const idFrom=r=>r.url?.match(/\/read\/([A-Z]-\d+)(?:\.html|\/)?(?:$|#)/)?.[1];
  // Pagefind uses double quotes for exact phrases. Keep inflected matches after exact ones.
  const searches=query.includes(' ')&&!query.includes('"')?['"'+query+'"',query]:[query];
  for(const phrase of searches){
   if(!current()||rows.length===6)break;
   const {results}=await queryTextSearch(phrase,filterOptions);
   for(let i=0;i<Math.min(results.length,36)&&rows.length<6;i+=6){
    if(!current())return;
    const batch=await Promise.all(results.slice(i,i+6).map(result=>result.data().catch(()=>null)));
    if(!current())return;
    for(const hit of batch){
     const id=hit&&idFrom(hit), r=id&&byId.get(id);
     if(!r||!eligible.has(id)||seen.has(id))continue;
     seen.add(id);
     rows.push({name:r.title,tag:r.id+' · '+d.areas[r.area],url:'#'+r.id,excerpt:hit.excerpt||''});
     if(rows.length===6)break;
    }
   }
  }
  if(!current())return;
  status.textContent=rows.length?'По тексту глав: '+rows.length:'Дополнительных совпадений по тексту нет.';
  if(rows.length){const section=el('section','');section.append(el('h3','Совпадения в тексте'),...rows.map(commandResult));out.append(section);}
 }).catch(()=>{
  if(current())status.textContent='Поиск по тексту недоступен. Поиск по названиям продолжает работать.';
 });
}

let sourceSearchTimer=0;
function bookSearchMatches(books,words){
 return books.map(b=>({name:b.title,tag:b.author||b.blocks[0],url:'#book-'+b.id,score:searchRank(b.title+' '+b.author,words)}));
}
function appendReferenceMatches(words,token,out,total,shown,needsBooks,needsSources){
 const current=()=>token===fullSearchToken&&searchDialog.open;
 const insert=(label,rows)=>{
  if(!current())return;
  const items=rows.filter(s=>s.score>=0).sort((a,b)=>b.score-a.score);
  if(!items.length)return;
  const section=el('section','');section.append(el('h3',label),...items.slice(0,8).map(commandResult));
  out.append(section);
  shown+=Math.min(items.length,8);total+=items.length;
  $('command-count').textContent='Показано '+shown+' из '+total;
  if(out.querySelectorAll){
   const active=document.activeElement;
   searchItems=[...out.querySelectorAll('a'),...$('command-text-results').querySelectorAll('a')];
   selectSearch(searchItems.indexOf(active));
  }
 };
 if(!current())return;
 if(needsBooks){
  const showBooks=()=>insert('Библиотека',bookSearchMatches(window.ENCYCLOPEDIA_DATA.books,words));
  if(window.ENCYCLOPEDIA_DATA.books)showBooks();else loadPayload('books').then(showBooks,()=>{});
 }
 if(needsSources){
  const showSources=()=>insert('Источники',window.ENCYCLOPEDIA_DATA.sources.map(s=>({name:s.title,tag:s.kind,url:'#source-'+s.id,score:searchRank(s.title,words)})));
  if(window.ENCYCLOPEDIA_DATA.sources)showSources();else loadPayload('sources').then(showSources,()=>{});
 }
}
function paintSearch(){
 const input=norm(searchInput.value.trim()),filters={};
 const words=input.replace(/(область|статус):(?:"([^"]+)"|(\S+))/g,(_,key,q,w)=>{filters[key]=q||w;return '';}).trim().split(/\s+/).filter(Boolean);
 const areaWords=filters.область?.split(/\s+/);
 const areas=areaWords&&Object.keys(d.areas).filter(code=>searchRank(code+' '+d.areas[code],areaWords)>=0);
 const requestedStatus=filters.статус?.replaceAll(' ','-');
 const status=requestedStatus&&Object.keys(editorialLabels).find(key=>norm(editorialLabels[key]).replaceAll(' ','-')===requestedStatus);
 const rows=(input?d.records:d.records.slice(0,8)).filter(r=>(!areas||areas.includes(r.area))&&(!requestedStatus||editorialKey(r.id)===status))
  .map(r=>({name:r.title,tag:r.id+' · '+d.areas[r.area]+(' · '+editorialLabel(r.id)),url:'#'+r.id,score:searchRank(r.id+' '+r.title,words)+(words.join(' ')===norm(r.id)?100:0)}));
 const groups=[['Главы и темы',rows]];
 if(!filters.область&&!filters.статус&&words.length){
  groups.push(['Области',Object.entries(d.areas).map(([code,name])=>({name,tag:code,url:'#area-'+code,score:searchRank(code+' '+name,words)}))]);
  groups.push(['Термины',d.terms.map(t=>({name:t.title,tag:t.en+' · '+t.area,url:'#term-'+t.id,score:searchRank(t.id+' '+t.title+' '+t.en,words)}))]);
  groups.push(['Мыслители',d.people.map(p=>({name:p.name,tag:p.area,url:'#person-'+p.id,score:searchRank(p.name+' '+p.area,words)}))]);
  if(window.ENCYCLOPEDIA_DATA.books)groups.push(['Библиотека',bookSearchMatches(window.ENCYCLOPEDIA_DATA.books,words)]);

 }
 const out=$('command-results');out.replaceChildren();searchItems=[];searchAt=-1;
 $('command-text-results').replaceChildren();$('command-text-status').textContent='';
 if(fullSearchTimer)clearTimeout(fullSearchTimer);
 if(sourceSearchTimer)clearTimeout(sourceSearchTimer);
 const fullToken=++fullSearchToken,headline=new Set();
 let total=input?0:d.records.length-rows.length;
 for(const [label,items] of groups){
  const ranked=items.filter(x=>x.score>=0).sort((a,b)=>b.score-a.score);total+=ranked.length;
  if(!ranked.length)continue;
  const section=el('section','');section.append(el('h3',label));
  for(const item of ranked.slice(0,8)){
   if(label==='Главы и темы')headline.add(item.url.slice(1));
   section.append(commandResult(item));
  }
  out.append(section);
 }
 $('command-count').textContent=total?('Показано '+searchItems.length+' из '+total):'По названиям совпадений нет.';
 const query=words.join(' ');
 if(!filters.область&&!filters.статус&&query&&!/^[a-z]-\d+$/i.test(query)&&typeof setTimeout==='function'){
  const shown=searchItems.length;
  const needsBooks=!window.ENCYCLOPEDIA_DATA.books;
  sourceSearchTimer=setTimeout(()=>appendReferenceMatches(words,fullToken,out,total,shown,needsBooks,query.length>=2),120);
 }

 if(d.fullText&&siteRoot&&query.length>=3&&!/^[a-z]-\d+$/i.test(query)&&status!=='planned'){
  const eligible=new Set(rows.filter(r=>d.chapters[r.url.slice(1)]).map(r=>r.url.slice(1)));
  if(eligible.size){
   // Apply filters before Pagefind ranks and truncates matches, and before downloading fragments.
   const indexFilters={};
   if(areas)indexFilters.any=areas.map(area=>({area}));
   if(status)indexFilters.status=status;
   const options=areas||status?{filters:indexFilters}:undefined;
   fullSearchTimer=setTimeout(()=>fullTextResults(query,options,eligible,headline,fullToken),180);
  }
 }
}
function selectSearch(i){
 searchAt=i;
 searchItems.forEach((a,n)=>a.setAttribute('data-selected',String(n===i)));
}
function jumpSearch(event){
 if(!searchDialog.open){
  searchOrigin=event?.currentTarget||document.activeElement;
  searchDialog.showModal();
  if(siteRoot){
   if(d.fullText&&!pagefindPromise&&!document.getElementById('pagefind-preload')){
    const preload=el('link','');preload.id='pagefind-preload';preload.rel='modulepreload';
    preload.href=sitePath(d.fullText);document.head.append(preload);
   }
   const generation=++searchOpenGeneration,inputVersion=fullSearchToken;
   requestAnimationFrame(()=>requestAnimationFrame(()=>{
    if(!searchDialog.open||generation!==searchOpenGeneration)return;
    if(d.fullText)loadTextSearch().catch(()=>{});
    if(!searchPaintTimer&&inputVersion===fullSearchToken)paintSearch();
   }));
  }else paintSearch();
 }
 if(document.activeElement!==searchInput)searchInput.focus();
}
$('jump-search').onclick=jumpSearch;
$('mobile-search').onclick=jumpSearch;
$('command-close').onclick=()=>searchDialog.close();
searchDialog.addEventListener('close',()=>{searchOrigin?.focus();searchOrigin=null;});
let searchPaintTimer=0;
function flushSearchInput(){
 if(!searchPaintTimer)return;
 clearTimeout(searchPaintTimer);searchPaintTimer=0;paintSearch();
}
searchInput.addEventListener('input',()=>{
 if(searchPaintTimer)clearTimeout(searchPaintTimer);
 if(fullSearchTimer)clearTimeout(fullSearchTimer);
 if(sourceSearchTimer)clearTimeout(sourceSearchTimer);
 fullSearchToken++;
 searchPaintTimer=setTimeout(flushSearchInput,60);
});
searchDialog.addEventListener('close',()=>{if(searchPaintTimer)clearTimeout(searchPaintTimer);searchPaintTimer=0;});
searchDialog.addEventListener('keydown',e=>{
 if(e.key==='Escape'){e.preventDefault();searchDialog.close();return;}
 if(e.target===searchInput&&['Enter','ArrowDown','ArrowUp'].includes(e.key))flushSearchInput();
 if(e.key==='ArrowDown'||e.key==='ArrowUp'){
  if(!searchItems.length)return;
  e.preventDefault();
  const i=searchAt<0?(e.key==='ArrowDown'?0:searchItems.length-1):(searchAt+(e.key==='ArrowDown'?1:-1)+searchItems.length)%searchItems.length;
  selectSearch(i);searchItems[i].focus();
 }
 if(e.key==='Enter'&&e.target===searchInput&&searchItems.length){e.preventDefault();searchItems[Math.max(0,searchAt)].click();}
});
window.addEventListener('keydown',e=>{if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='k'){e.preventDefault();jumpSearch();}});
function topicLink(id, label){
 const r=byId.get(id);
 if(!r)return el('span',id);
 const planned=!d.chapters[id];
 const a=el('a',label||(id+' · '+r.title+(planned?' · в плане':'')));
 a.href='#'+id; a.className=planned?'topic-link planned':'topic-link';
 return a;
}
let previewSerial=0, pinnedLessonPreview=null;
function lessonPreview(id){
 const r=byId.get(id);if(!r)return topicLink(id);
 const wrap=el('span',''), link=topicLink(id), bubble=el('span',''), toggle=el('button','i');
 wrap.className='lesson-preview';bubble.className='lesson-preview-card';
 bubble.id='lesson-preview-'+(++previewSerial);bubble.setAttribute('role','tooltip');
 const facts=el('small','');
 const refresh=()=>{
  const progress=!d.chapters[id]?'Ещё нет текста':read[id]?'Прочитано':readerOffset(positions[id])>0?'Начато':'Не начато';
  facts.textContent=[editorialLabel(id),progress,r.minutes?r.minutes+' мин чтения':''].filter(Boolean).join(' · ');
 };
 refresh();bubble.append(el('strong',r.title),facts);
 link.setAttribute('aria-describedby',bubble.id);
 toggle.type='button';toggle.className='lesson-preview-toggle';toggle.setAttribute('aria-label','Превью главы: '+r.title);
 toggle.setAttribute('aria-controls',bubble.id);toggle.setAttribute('aria-expanded','false');
 wrap.append(link,toggle,bubble);
 const adjust=()=>{
  refresh();
  if(!bubble.getBoundingClientRect)return;
  bubble.style.removeProperty('--preview-shift');
  const box=bubble.getBoundingClientRect();
  const shift=Math.min(window.innerWidth-14-box.right,0);
  if(shift<0)bubble.style.setProperty('--preview-shift',shift+'px');
 };
 const dismiss=()=>{
  delete bubble.dataset.pinned;toggle.setAttribute('aria-expanded','false');
  if(pinnedLessonPreview===dismiss)pinnedLessonPreview=null;
 };
 toggle.onclick=()=>{
  if(pinnedLessonPreview===dismiss){dismiss();return;}
  pinnedLessonPreview?.();bubble.hidden=false;bubble.dataset.pinned='true';
  pinnedLessonPreview=dismiss;toggle.setAttribute('aria-expanded','true');adjust();
 };
 wrap.onpointerenter=adjust;link.onfocus=adjust;link.onclick=()=>pinnedLessonPreview?.();
 wrap.onkeydown=e=>{if(e.key==='Escape'){dismiss();bubble.hidden=true;e.stopPropagation();}};
 wrap.onpointerleave=()=>{bubble.hidden=false;};link.onblur=()=>{bubble.hidden=false;};
 return wrap;
}
function linkedText(text){
 const p=el('p','');
 for(const part of text.split(/([A-Z]-\d+)/))p.append(byId.has(part)?topicLink(part):document.createTextNode(part));
 return p;
}
function mode(name){closeSiteMenu();if(name!=='chapter')dismissTermHint();if(currentMode==='chapter'&&name!=='chapter')savePosition();currentMode=name;if(name==='route'){buildRoute();updateRoute();}if(name==='catalogue')prepareHome();$('home-hero').hidden=name!=='catalogue';for(const id of ['catalogue','route','practice','sources','chapter','area-detail','graph','progress','atlas','timeline','glossary','library','debates','people']) $(id).hidden=id!==name; document.querySelectorAll('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mode===name)));$('mobile-areas').setAttribute('aria-pressed',String(name==='area-detail'));}
const readerKey='eg-reader-v1';
let reader={};
try{reader=JSON.parse(localStorage.getItem(readerKey)||'{}')||{};}catch{}
function renderSaved(){
 const panel=$('saved-lessons');panel.replaceChildren();
 const rows=d.records.filter(r=>reader[r.id]?.bookmark||reader[r.id]?.note);
 panel.hidden=!rows.length;
 if(!rows.length)return;
 panel.append(el('h3','Закладки и заметки'));
 const list=el('ul','');
 for(const r of rows){
  const entry=el('li','');
  entry.append(topicLink(r.id,r.id+' · '+r.title),el('small',reader[r.id].bookmark&&reader[r.id].note?'Закладка и заметка':reader[r.id].bookmark?'Закладка':'Заметка'));
  list.append(entry);
 }
 panel.append(list);
}
function saveReader(change){
 if(!d.chapters[active])return false;
 const record={...reader[active],...change}, next={...reader};
 if(record.bookmark||record.note)next[active]=record;else delete next[active];
 try{writePersonal(change.applied?activityValues(4,{[readerKey]:JSON.stringify(next)}):{[readerKey]:JSON.stringify(next)});}catch{return false;}
 reader=next;renderSaved();return true;
}
function showBookmark(){
 const marked=!!reader[active]?.bookmark;
 for(const id of ['bookmark','dock-bookmark'])$(id).setAttribute('aria-pressed',String(marked));
 $('bookmark').textContent=marked?'Закладка ✓':'В закладки';
}
$('bookmark').onclick=$('dock-bookmark').onclick=()=>{
 if(saveReader({bookmark:!reader[active]?.bookmark})){showBookmark();return;}
 $('bookmark').textContent='Не удалось сохранить';
};

const noteDialog=$('note-dialog');
function setNoteExpanded(open){
 for(const id of ['note-toggle','dock-note'])$(id).setAttribute('aria-expanded',String(open));
 $('note-panel').hidden=!open;
}
function closeNote(){
 setNoteExpanded(false);
 if(noteDialog.open)noteDialog.close();
}
function openNote(event){
 if(noteDialog.open){closeNote();return;}
 event?.currentTarget?.focus({preventScroll:true});
 setNoteExpanded(true);noteDialog.showModal();$('note-text').focus();
}
$('note-toggle').onclick=$('dock-note').onclick=openNote;
noteDialog.addEventListener('close',()=>setNoteExpanded(false));
$('note-save').onclick=()=>{
 const note=$('note-text').value.trim(), applied=$('note-applied').checked===true;
 if(applied&&!note){$('note-status').textContent='Добавь текст работы или опиши, где применил знания.';return;}
 $('note-status').textContent=saveReader({note,applied})?(note?'Заметка сохранена в этом браузере.':'Заметка удалена.'):'Не удалось сохранить. Текст остался в поле.';
};
$('note-text').addEventListener('input',()=>{$('note-status').textContent='Есть несохранённые изменения.';});
renderSaved();
let topicLimit=24;
function render(){
 const words=norm($('search').value.trim()).split(/\s+/).filter(Boolean);
 $('topics').replaceChildren();
 const scope=d.records.filter(r=>!area||r.area===area);
 const rows=words.length?scope.map(r=>({r,score:searchRank([r.title,r.id,d.areas[r.area]].join(' '),words)}))
  .filter(x=>x.score>=0).sort((a,b)=>b.score-a.score).map(x=>x.r):scope;
 $('count').textContent='Показано '+Math.min(rows.length,topicLimit)+' из '+rows.length+' тем';
 $('topics-more').hidden=topicLimit>=rows.length;
 for(const r of rows.slice(0,topicLimit)){
  const card=el('article',''); const title=el('h3',r.title);title.tabIndex=-1; const meta=el('small',r.id+' · '+d.areas[r.area]+' · '+editorialLabel(r.id)+(read[r.id]?' · Прочитано':'')+(r.extra?' · Личная глава':''));
  card.append(meta,title,linkedText(r.needs.length?'Нужно до: '+r.needs.join(', '):'Можно начать сразу'));
  {const link=el('a','Открыть главу →');link.textContent=d.chapters[r.id]?link.textContent:'О теме →';link.href='#'+r.id;card.append(link);}
  $('topics').append(card);
 }
}
$('topics-more').onclick=()=>{
 const index=topicLimit;topicLimit+=24;render();
 $('topics').children[index]?.children[1].focus();
};
function configureTableRegion(wrapper,label){wrapper.className='reading-table';wrapper.tabIndex=0;wrapper.setAttribute('role','region');wrapper.setAttribute('aria-label',label);}
const exerciseKey='eg-exercises-v1';
let exerciseAnswers={};
try{
 const saved=JSON.parse(localStorage.getItem(exerciseKey)||'{}');
 if(saved&&typeof saved==='object'&&!Array.isArray(saved))exerciseAnswers=saved;
}catch{}
function exerciseEditor(id,slot,question){
 const key=JSON.stringify([id,question]), editor=el('details','');
 const value=exerciseAnswers[key]?.text||'';
 const summary=el('summary',value?'Ответ сохранён · изменить':'Записать свой ответ');
 editor.className='exercise-editor';editor.append(summary);
 editor.ontoggle=()=>{
  if(!editor.open)return;
  editor.ontoggle=null;
  mountExerciseForm(editor,summary,key,id,slot,question);
 };
 return editor;
}
function mountExerciseForm(editor,summary,key,id,slot,question){
 const label=el('label','Свой ответ');
 const field=el('textarea',''), save=el('button','Сохранить ответ'), status=el('p','');
 field.rows=3;field.maxLength=12000;field.id='exercise-'+id+'-'+slot;
 label.htmlFor=field.id;
 field.value=exerciseAnswers[key]?.text||'';
 status.setAttribute('role','status');
 status.textContent='Ответ хранится только в этом браузере.';
 save.type='button';
 save.onclick=()=>{
  const text=field.value.trim(), next={...exerciseAnswers};
  if(text)next[key]={id,question,text};else delete next[key];
  try{writePersonal(text?activityValues(4,{[exerciseKey]:JSON.stringify(next)}):{[exerciseKey]:JSON.stringify(next)});}
  catch{status.textContent='Сохранить не удалось. Текст остался в поле.';return;}
  exerciseAnswers=next;
  summary.textContent=text?'Ответ сохранён · изменить':'Записать свой ответ';
  status.textContent=text?'Ответ сохранён.':'Сохранённый ответ удалён.';
 };
 field.addEventListener('input',()=>{status.textContent='Есть несохранённые изменения.';});
 editor.append(label,field,save,status);
}
function addOutlineStop(outline, heading, title){
 const jump=el('button',title);jump.type='button';
 jump.onclick=()=>{foldReaderOutline();heading.focus({preventScroll:true});heading.scrollIntoView({block:'start'});};
 outline.append(jump);outlineStops.push({heading,jump});
}

let webpCapability, webpSupported=false;
function supportsWebp(){
 if(webpCapability)return webpCapability;
 webpCapability=new Promise(resolve=>{
  const sample=new Image();
  sample.onload=()=>resolve(webpSupported=sample.width===1);
  sample.onerror=()=>resolve(false);
  sample.src='data:image/webp;base64,UklGRh4AAABXRUJQVlA4TBEAAAAvAAAAAAfQ//73v/+BiOh/AAA=';
 });
 return webpCapability;
}
function figureFor(filename, alt, number){
 const meta=window.LESSON_FIGURES?.[active]?.[filename];
 // Old catalogues and cached lesson bundles still provide the same data.
 const figure=el('figure',''), img=el('img',''), size=meta?.size||d.assetSizes?.[filename];
 const mermaid=meta?.mermaid||d.diagramFigures?.includes(filename);
 figure.className='reader-figure';
 img.alt=alt;if(size){[img.width,img.height]=size;img.setAttribute('style','aspect-ratio:'+size[0]+'/'+size[1]);}
 img.loading='lazy';img.decoding='async';
 const variants=meta?.variants||d.mediaPreviews?.[filename];
 let illustration=img;
 if(variants?.length){
  const picture=el('picture',''), source=el('source','');
  source.type='image/webp';
  source.srcset=variants.map(v=>sitePath('assets/'+v.file)+' '+v.width+'w').join(', ');
  source.sizes='(max-width: 700px) calc(100vw - 42px), 680px';
  const full=sitePath('assets/'+variants.at(-1).file);
  img.setAttribute('data-webp-full',full);
  picture.append(source,img);illustration=picture;
 }
 img.src=sitePath('assets/'+filename);

 const caption=el('figcaption','Рис. '+number+'. '+alt);

 const evidence=el('div','');evidence.className='figure-evidence';
 const chart=readerChart(filename.replace(/\.svg$/,''));
 if(chart){
  evidence.append(el('span','График энциклопедии по данным из источника.'));
  for(const [i,src] of chart.sources.entries()){
   const link=el('a',chart.sources.length===1?'Источник данных':'Источник данных '+(i+1));
   link.href='#source-'+src;link.onclick=()=>{if($('figure-dialog').open)$('figure-dialog').close();};evidence.append(link);
  }
 }

 if(mermaid){img.className='reader-diagram';evidence.append(el('span','Схема из Mermaid-блока Markdown этой главы.'));}
 const credit=meta?.credit||d.figureCredits?.[filename];
 if(credit){
  const origin=(label,url)=>{
   const link=el('a',label);link.href=url;evidence.append(link);
  };
  const sameLicense=/^https:\/\/creativecommons\.org\/(?:licenses|publicdomain)\//i.test(credit.url);
  if(credit.kind==='capture'||credit.kind==='reproduction'){
   evidence.append(el('span',credit.kind==='capture'?'Снимок интерфейса.':'Цифровая репродукция.'));
   origin(credit.credit,credit.url);
  }else if(credit.kind==='data-figure'){
   if(sameLicense){
    evidence.append(el('span',credit.credit));
   }else{
    evidence.append(el('span','Источник данных для рисунка'));
    origin(credit.credit,credit.url);
   }
  }else{
   evidence.append(el('span',credit.credit));
   if(!sameLicense)origin(credit.kind==='illustrative'&&!credit.license?'Источник или история файла':'Источник иллюстрации',credit.url);
  }
  const rights=credit.license||'';
  const inherited=/как у главы/iu.test(rights);
  const componentRights=inherited&&/natural earth|public domain|общественное достояние|open government licence/iu.test(rights);
  if(rights&&(!inherited||componentRights)){
   const rightsUrl=credit.rightsUrl||(sameLicense?credit.url:'');
   if(rightsUrl)origin(rights,rightsUrl);
   else evidence.append(el('small',rights));
  }
  if(!rights||inherited)evidence.append(el('small','Лицензия не указана отдельно для рисунка.'));
  for(const reference of credit.references||[])origin(reference.label,reference.url);
 }else if(chart||mermaid){
  evidence.append(el('small','Лицензия не указана отдельно для рисунка.'));
 }else{
  const pending=el('small','Происхождение и лицензия рисунка пока не проверены.');pending.className='figure-credit-pending';evidence.append(pending);
 }
 const zoom=el('button','Увеличить рисунок');zoom.type='button';
 zoom.setAttribute('aria-label','Увеличить рисунок '+number);
 zoom.onclick=()=>{
  const modal=$('figure-dialog'), preview=$('figure-dialog-image');
  const full=img.getAttribute('data-webp-full');
  preview.src=full&&(webpSupported||img.currentSrc?.endsWith('.webp'))?full:img.src;preview.alt=img.alt;
  $('figure-dialog-caption').textContent=caption.textContent;
  $('figure-dialog-source').replaceChildren();
  if(evidence.children.length){
   const copy=evidence.cloneNode?.(true)||el('p',evidence.textContent);
   for(const link of copy.querySelectorAll?.('a[href^="#source-"]')||[])link.onclick=()=>modal.close();
   $('figure-dialog-source').append(copy);
  }
  else $('figure-dialog-source').textContent='Сведения о происхождении и лицензии ещё не сверены.';
  zoom.focus({preventScroll:true});
  modal.showModal();
 };
 figure.append(illustration,zoom,caption);if(evidence.children.length)figure.append(evidence);return {figure,caption};
}
$('figure-dialog').addEventListener('close',()=>{$('figure-dialog-image').removeAttribute('src');});



function quizDragBank(group,entry,targets){
 const choices=[...new Set(entry.items.flatMap(([,items])=>items))];
 const bank=el('div',''), pool=el('div','');
 bank.className='quiz-drag-bank';bank.setAttribute('aria-hidden','true');
 pool.className='quiz-drag-options';
 bank.append(el('p','Перетащи вариант к нужной строке или выбери его в списке.'),pool);
 group.append(bank);
 let activeChoice=null;
 const clear=()=>{activeChoice=null;for(const {field} of targets)delete field.dataset.dropReady;};
 for(const text of choices){
  const chip=el('span',text);chip.draggable=true;chip.className='quiz-drag-chip';
  chip.addEventListener('dragstart',e=>{
   activeChoice=text;e.dataTransfer.setData('text/plain',text);e.dataTransfer.effectAllowed='copy';
  });
  chip.addEventListener('dragend',clear);pool.append(chip);
 }
 for(const {field,select,choices:valid} of targets){
  field.addEventListener('dragover',e=>{
   if(activeChoice===null||!valid.includes(activeChoice))return;
   e.preventDefault();e.dataTransfer.dropEffect='copy';field.dataset.dropReady='true';
  });
  field.addEventListener('dragleave',e=>{if(!e.relatedTarget||!field.contains(e.relatedTarget))delete field.dataset.dropReady;});
  field.addEventListener('drop',e=>{
   if(activeChoice===null||!valid.includes(activeChoice))return;
   e.preventDefault();
   select.value=String(valid.indexOf(activeChoice));
   select.dispatchEvent(new Event('change',{bubbles:true}));clear();
  });
 }
}
function chapterQuiz(entry){
 const form=el('form',''), group=el('fieldset',''), feedback=el('p','');
 form.className='chapter-quiz';
 group.append(el('legend',entry.type),el('p',entry.question));
 feedback.className='quiz-feedback';
 feedback.setAttribute('role','status');
 const targets=entry.items.map(([label,choices])=>{
  const field=el('label',label), select=el('select','');
  select.required=true;
  const prompt=el('option','Выбери вариант');prompt.value='';select.append(prompt);
  for(const [i,choice] of choices.entries()){const option=el('option',choice);option.value=String(i);select.append(option);}
  field.append(select);return {field,select,choices};
 });
 if(targets.length>1)quizDragBank(group,entry,targets);
 group.append(...targets.map(t=>t.field));
 const selects=targets.map(t=>t.select);
 const check=el('button','Проверить');
 check.type='submit';
 form.addEventListener('submit',event=>{
  event.preventDefault();
  const correct=selects.every((select,i)=>select.value===String(entry.keys[i]));
  feedback.dataset.correct=String(correct);
  feedback.textContent=correct?'Верно. '+entry.why:'Пока не сошлось. Проверь варианты и попробуй ещё раз.';
 });
 for(const select of selects)select.addEventListener('change',()=>{feedback.textContent='';delete feedback.dataset.correct;});
 group.append(check,feedback);form.append(group);
 return form;
}


let activeTermHint=null;
function dismissTermHint(restore=false){activeTermHint?.close(restore);}
function termHint(term,label,number){
 const holder=el('span',''), toggle=el('button',label), box=el('span','');
 holder.className='inline-term';toggle.type='button';
 box.className='inline-term-card';box.hidden=true;box.id='term-hint-'+number;
 box.setAttribute('popover','manual');
 toggle.setAttribute('aria-controls',box.id);toggle.setAttribute('aria-expanded','false');
 const text=el('span',''), link=el('a','В словарь →'), dismiss=el('button','Закрыть');
 link.href='#term-'+term.id;dismiss.type='button';dismiss.className='term-hint-close';
 box.append(el('strong',term.title),text,link,dismiss);
 let pinned=false, pending=false, suppressFocus=false, hoverTimer=0;
 function place(){
  if(box.hidden||!toggle.getBoundingClientRect||typeof window.innerWidth!=='number'||window.innerWidth<=700)return;
  const r=toggle.getBoundingClientRect(), panel=box.getBoundingClientRect();
  if(!pinned&&(r.bottom<0||r.top>window.innerHeight)){close();return;}
  const above=r.top-panel.height-5, below=r.bottom+5;
  const top=below+panel.height>window.innerHeight-12&&above>=12?above:below;
  const x=Math.max(12,Math.min(r.left,window.innerWidth-panel.width-12));
  const y=Math.max(12,Math.min(top,window.innerHeight-panel.height-12));
  box.style.setProperty('--term-x',x+'px');box.style.setProperty('--term-y',y+'px');
 }
 function close(restore=false){
  if(hoverTimer)clearTimeout(hoverTimer);hoverTimer=0;pinned=false;
  if(!box.hidden){box.hidePopover?.();box.hidden=true;}
  toggle.setAttribute('aria-expanded','false');
  if(activeTermHint===hint)activeTermHint=null;
  if(restore){suppressFocus=true;toggle.focus({preventScroll:true});suppressFocus=false;}
 }
 function open(pin=false){
  if(toggle.isConnected===false||toggle.closest?.('[hidden]'))return;
  if(hoverTimer)clearTimeout(hoverTimer);hoverTimer=0;
  if(activeTermHint&&activeTermHint!==hint)dismissTermHint();
  const wasHidden=box.hidden;
  activeTermHint=hint;pinned=pinned||pin;
  box.hidden=false;toggle.setAttribute('aria-expanded','true');
  if(wasHidden)box.showPopover?.();
  const display=()=>{
   pending=false;
   text.textContent=glossaryDetails().get(term.id)?.definition||'Определение не найдено.';
   place();
  };
  if(window.ENCYCLOPEDIA_DATA.glossary)display();
  else if(!pending){
   pending=true;text.textContent='Загружаю определение…';
   loadPayload('glossary').then(display,()=>{
    pending=false;text.textContent='Определение не загрузилось. Открой карточку снова при подключении к сети.';place();
   });
  }
  place();
 }
 const hint={holder,close,place};
 const cancelHover=()=>{if(hoverTimer)clearTimeout(hoverTimer);hoverTimer=0;};
 const leave=e=>{
  if(e.pointerType!=='mouse'||pinned||holder.contains(e.relatedTarget))return;
  cancelHover();hoverTimer=setTimeout(()=>{if(!pinned&&!holder.contains(document.activeElement))close();},220);
 };
 toggle.addEventListener('pointerenter',e=>{
  if(e.pointerType!=='mouse'||pinned)return;
  cancelHover();hoverTimer=setTimeout(()=>open(),120);
 });
 toggle.addEventListener('pointerleave',leave);
 box.addEventListener('pointerenter',cancelHover);
 box.addEventListener('pointerleave',leave);
 holder.addEventListener('focusout',e=>{if(!pinned&&!holder.contains(e.relatedTarget))close();});
 toggle.addEventListener('focus',()=>{if(!suppressFocus)open();});
 toggle.onclick=()=>pinned?close():open(true);
 dismiss.onclick=()=>close(true);
 holder.append(toggle,box);
 return holder;
}
document.addEventListener?.('pointerdown',e=>{if(activeTermHint&&!activeTermHint.holder.contains(e.target))dismissTermHint();});
window.addEventListener('scroll',()=>activeTermHint?.place(),{passive:true});
window.addEventListener('resize',()=>activeTermHint?.place());
window.addEventListener('keydown',e=>{if(e.key==='Escape'&&activeTermHint){e.preventDefault();dismissTermHint(true);}});
function inlineDebateSection(debate){
 const box=el('details',''), content=el('div','');
 box.className='inline-debate';box.tabIndex=-1;
 box.append(el('summary','Сравнить версии · '+debate.question),content);
 let initialized=false;
 box.ontoggle=()=>{
  if(!box.open||initialized)return;
  const mount=()=>{
   const details=fullDebate(debate);
   if(!details){awaitPayload('debates',content,mount,()=>box.isConnected);return;}
   if(initialized)return;
   initialized=true;
   const more=el('a','Открыть в разделе споров →');more.href='#debate-'+debate.id;
   content.replaceChildren(...debateComparison(details),more);
  };
  mount();
 };
 return box;
}
function appendReadingText(parent,text){
 for(const [i,part] of text.split(/(\*\*[^*]+\*\*|`[^`]+`|\$[\\A-Za-z0-9_{}.,%+*=<>^\s()/−-]+\$)/).entries()){
  if(!part)continue;
  if(i%2===0)parent.append(document.createTextNode(part));
  else if(part.startsWith('**'))parent.append(el('strong',part.slice(2,-2)));
  else if(part.startsWith('$')){
   const formula=el('span','');formula.className='inline-math';
   const source=part.slice(1,-1).replace(/\\tfrac\{(\d+)\}\{(\d+)\}/g,'($1/$2)')
    .replace(/\\times/g,'×').replace(/\\approx/g,'≈').replace(/\\%/g,'%').replace(/\{,\}/g,',');
   for(const [j,token] of source.split(/([_^][A-Za-z0-9]+)/).entries()){
    formula.append(j%2?el(token[0]==='^'?'sup':'sub',token.slice(1)):document.createTextNode(token));
   }
   parent.append(formula);
  }
  else parent.append(el('code',part.slice(1,-1)));
 }
}
function appendBlockReadingText(parent,text,outline){
 const references=/(\[[^\]]+\]\(https:\/\/[^)]+\)|\[\[[A-Z]-\d+\]\]|\[ПРОВЕРИТЬ\])/;
 for(const [i,part] of text.split(references).entries()){
  if(i%2===0){appendReadingText(parent,part);continue;}
  if(part==='[ПРОВЕРИТЬ]'){
   const mark=el('mark','Требует проверки');mark.className='verify-mark';parent.append(mark);continue;
  }
  if(part.startsWith('[[')){
   const id=part.slice(2,-2);parent.append(outline?lessonPreview(id):topicLink(id));continue;
  }
  const link=part.match(/^\[([^\]]+)\]\((https:\/\/[^)]+)\)$/);
  const a=el('a',link[1]);a.href=link[2];parent.append(a);
 }
}

let readingTableCaptionId=0;
function renderReading(markdown,out=$('reading'),outline=null){
 const blocks=readingBlocks(markdown,out,outline);
 while(!blocks.next().done){}
}
async function renderReadingInBatches(markdown,out,outline,current){
 const blocks=readingBlocks(markdown,out,outline);
 let started=performance.now();
 while(!blocks.next().done){
  if(performance.now()-started<7)continue;
  if(window.scheduler?.yield)await window.scheduler.yield();
  else await new Promise(resolve=>setTimeout(resolve,0));
  if(!current())return false;
  started=performance.now();
 }
 return current();
}
function* readingBlocks(markdown,out,outline){
 if(outline)dismissTermHint();
 let termCount=0, openSidenote=null;
 out.replaceChildren();
 const debate=outline&&debateById.get(debateByChapter.get(active));
 let debateInserted=false;
 const insertDebate=()=>{
  if(!debate||debateInserted)return;
  const card=inlineDebateSection(debate);out.append(card);
  addOutlineStop(outline,card,'Сравнить версии');debateInserted=true;
 };
 const notes=new Map(), lines=[], numbering=new Map();
 let definition='';
 for(const raw of markdown.trim().split('\n')){
  const match=raw.match(/^\[\^([\w-]+)\]:\s*(.+)$/);
  if(match){definition=match[1];notes.set(definition,match[2]);continue;}
  if(definition&&/^(?: {4}|\t)\S/.test(raw)){notes.set(definition,notes.get(definition)+' '+raw.trim());continue;}
  definition='';lines.push(raw);
 }
 let quote=null, quoteList=null, list=null, table=null, tableCount=0;
 let quoteListKind='';
 const orderedItem=/^(\d{1,9})([.)])\s+(.+)$/;
 let listKind='', captionTable=null;
 let practice=false, question='', prose='', exerciseCount=0, figureCount=0, pendingFigure=null;
 for(const raw of lines){
  yield;
  let line=raw.trim();
  const isCaption=!!pendingFigure&&/^\*?(?:Рис\.|Рисунок|Схема)\s*\d+/i.test(line);
  if(line&&!isCaption)pendingFigure=null;
  if(isCaption)line=line.replace(/^\*|\*$/g,'');
  if(line.startsWith('|') && line.endsWith('|')){
   const cells=line.slice(1,-1).split('|').map(s=>s.trim());
   if(cells.every(s=>/^:?-{3,}:?$/.test(s)))continue;
   if(!table){
    const wrapper=el('div','');configureTableRegion(wrapper,'Таблица '+(++tableCount));
    table=el('table','');wrapper.append(table);out.append(wrapper);
   }
   const head=table.children.length===0,row=el('tr','');
   for(const cell of cells){
    const item=el(head?'th':'td','');appendBlockReadingText(item,cell,outline);
    if(head)item.setAttribute('scope','col');
    row.append(item);
   }
   if(head){
    const headers=[...row.cells].map(cell=>cell.textContent.trim()).filter(Boolean);
    const label='Таблица '+tableCount+(headers.length?'. '+headers.join(', '):'');
    table.setAttribute('aria-label',label);
   }
   table.append(row);captionTable=table;list=null;continue;
  }
  const labelledTable=captionTable&&/^\*?(?:Таблица|Рис\.|Рисунок|Схема)\s*\d+\.(?:\s|\*?$)/i.test(line)?captionTable:null;
  if(line)captionTable=null;
  const italicTableCaption=labelledTable&&line.startsWith('*')&&line.endsWith('*');
  if(italicTableCaption)line=line.slice(1,-1);
  if(labelledTable)line=line.replace(/^(?:Рис\.|Рисунок|Схема)\s*(\d+)\./i,'Таблица $1.');
  table=null;
  if(line.startsWith('# ') || line.startsWith('- ') && line.includes(' :: ')) continue;
  const call=line.match(/^> \[!([a-z]+)\](-?) (.+)$/i);
  if(call){
   if(practice&&outline&&call[2]&&((question&&call[1].toLowerCase()==='success')||(!question&&prose&&call[1].toLowerCase()==='tip'))){
    out.append(exerciseEditor(active,++exerciseCount,question||prose));question='';prose='';
   }
   quote=el(call[2]?'details':'div','');quoteList=null;
   quote.className='callout';
   quote.append(el(call[2]?'summary':'strong',call[3]));
   out.append(quote);
   if(outline&&call[1].toLowerCase()==='summary'){quote.tabIndex=-1;quote.className+=' callout-summary';addOutlineStop(outline,quote,'Коротко');}
   list=null; continue;
  }
  if(quote && /^>\s*$/.test(line))continue;
  if(line.startsWith('> ')&&quote){
   const quoted=line.slice(2);
   const item=quoted.match(orderedItem);
   if(quoted.startsWith('- ')||item){
    const tag=item?'ol':'ul';
    const marker=item?item[2]:tag;
    if(!quoteList||quoteListKind!==marker){
     quoteList=el(tag,'');quoteListKind=marker;
     if(item&&Number(item[1])!==1)quoteList.setAttribute('start',String(Number(item[1])));
     quote.append(quoteList);
    }
    const entry=el('li','');
    appendBlockReadingText(entry,item?item[3]:quoted.slice(2),outline);
    quoteList.append(entry);
   }else{
    quoteList=null;
    const paragraph=el('p','');
    appendBlockReadingText(paragraph,quoted,outline);
    quote.append(paragraph);
   }
   continue;
  }
  quote=null;quoteList=null;
  const ordered=line.match(orderedItem);
  if(line.startsWith('- ')||ordered){
   const kind=ordered?'ol':'ul';
   const marker=ordered?ordered[2]:kind;
   if(!list||listKind!==marker){
    list=el(kind,'');listKind=marker;
    if(ordered&&Number(ordered[1])!==1)list.setAttribute('start',String(Number(ordered[1])));
    out.append(list);
   }
   const item=el('li','');appendBlockReadingText(item,ordered?ordered[3]:line.slice(2),outline);
   list.append(item);continue;
  }
  list=null;
  const im=line.match(/^!\[([^\]]+)\]\(([A-Z]-\d+(?:(?:-mmd\d+|-fig\d+-[a-z0-9]+(?:-[a-z0-9]+)*(?:-[a-z0-9]+)*(?:-[a-z0-9]+)*(?:-[a-z0-9]+)*)?\.svg|-[a-z0-9]+\.png))\)$/);
  if(im){
   pendingFigure=figureFor(im[2],im[1],++figureCount);out.append(pendingFigure.figure);
   const id=im[2].replace(/\.svg$/,'');
   const chart=readerChart(id);
   if(chart)out.append(chartExplorer(id,im[1],chart));
   continue;
  }
  if(line.startsWith('### ')){
   if(practice&&/^\d+[.)]\s/.test(line.slice(4)))question=line.slice(4);
   out.append(el(outline?'h3':'h4',line.slice(4)));continue;
  }
  if(line.startsWith('## ')){
   practice=/^## (?:Практика|Тренажёр)(?::|\s|$)/.test(line);question='';prose='';
   if(practice)insertDebate();
   const heading=el(outline?'h2':'h3',line.slice(3));
   heading.tabIndex=-1;
   out.append(heading);
   if(outline)addOutlineStop(outline,heading,line.slice(3));
   if(practice&&outline)for(const entry of window.LESSON_QUIZZES?.[active]||[])out.append(chapterQuiz(entry));
   continue;
  }
  if(!line)continue;
  const task=practice&&line.match(/^\*\*Задание \d+\.\*\*\s+(.+)$/);
  if(task)question=line.replaceAll('**','');
  else if(practice&&!question&&!prose)prose=line;
  const para=isCaption?pendingFigure.caption:el('p',''), margin=[];
  if(isCaption)para.replaceChildren();
  if(labelledTable){
   para.id='reading-table-caption-'+(++readingTableCaptionId);
   if(italicTableCaption)para.className='reading-table-caption';
   labelledTable.removeAttribute('aria-label');
   labelledTable.setAttribute('aria-labelledby',para.id);
  }
  for(const [i,part] of (task?question:line).split(/(\[[^\]]+\]\(https:\/\/[^)]+\)|\[\[[A-Z]-\d+\]\]|\[\[Словарь#T-\d+ · [^|\]]+\|[^\]]+\]\]|\[\^[\w-]+\]|\[ПРОВЕРИТЬ\])/).entries()){
   if(i%2===0){appendReadingText(para,part);continue;}
   if(part==='[ПРОВЕРИТЬ]'){const mark=el('mark','Требует проверки');mark.className='verify-mark';para.append(mark);continue;}
   const termRef=part.match(/^\[\[Словарь#(T-\d+) · [^|\]]+\|([^\]]+)\]\]$/);
   if(termRef){
    const t=termsById.get(termRef[1]);
    if(!t){para.append(document.createTextNode(termRef[2]));continue;}
    para.append(termHint(t,termRef[2],++termCount));continue;
   }
   if(part.startsWith('[^')){
    const key=part.slice(2,-1);
    if(!notes.has(key)){para.append(document.createTextNode(part));continue;}
    if(!numbering.has(key))numbering.set(key,numbering.size+1);
    const number=numbering.get(key), marker=el('button',String(number)), note=el('span',number+' · '+notes.get(key));
    marker.type='button';marker.className='sidenote-marker';note.className='sidenote-card';
    note.id='sidenote-'+out.children.length+'-'+margin.length;
    marker.setAttribute('aria-label','Сноска '+number);
    marker.setAttribute('aria-controls',note.id);
    marker.setAttribute('aria-expanded','false');
    note.hidden=true;
    const close=el('button','Закрыть сноску');close.type='button';close.className='sidenote-close';
    const content=el('span',note.textContent);content.id=note.id+'-text';
    close.setAttribute('aria-describedby',content.id);note.replaceChildren(content,close);
    const dismiss=(restore=false)=>{
     if(!openSidenote)return;
     const [other,card]=openSidenote;
     card.hidden=true;other.setAttribute('aria-expanded','false');
     openSidenote=null;
     if(restore)other.focus({preventScroll:true});
    };
    close.onclick=()=>dismiss(true);
    const escape=e=>{if(e.key==='Escape'&&!note.hidden){e.preventDefault();e.stopPropagation();dismiss(true);}};
    marker.addEventListener('keydown',escape);note.addEventListener('keydown',escape);
    marker.onclick=()=>{
     const open=note.hidden;
     dismiss();
     if(!open)return;
     note.hidden=false;marker.setAttribute('aria-expanded','true');
     openSidenote=[marker,note];
     if(window.matchMedia?.('(max-width: 700px)').matches)close.focus({preventScroll:true});
    };
    margin.push([marker,note]);para.append(marker);continue;
   }
   const a=el('a','');const wiki=part.startsWith('[[');
   if(wiki){para.append(outline?lessonPreview(part.slice(2,-2)):topicLink(part.slice(2,-2)));continue;}
   else{const pieces=part.match(/^\[([^\]]+)\]\((https:\/\/[^)]+)\)$/);a.textContent=pieces[1];a.href=pieces[2];}
   para.append(a);
  }
  if(isCaption){pendingFigure=null;continue;}
  if(margin.length){
   const row=el('div',''), rail=el('div','');
   row.className='sidenote-row'; rail.className='sidenote-rail';
   rail.append(...margin.map(([,note])=>note));row.append(para,rail);out.append(row);
  }else out.append(para);
 }
 insertDebate();
}
let offlineAttempt=0;
async function prepareOffline(){
 const attempt=++offlineAttempt;
 const status=$('offline-status'),lesson=active;
 const images=[...$('reading').querySelectorAll('img')];
 if(typeof navigator==='undefined'||!navigator.serviceWorker){
  status.textContent='Офлайн-чтение недоступно в этом режиме.';
  return;
 }
 status.textContent='Подготовка офлайн-копии…';
 const useWebp=images.some(img=>img.hasAttribute('data-webp-full'))&&await supportsWebp();
 if(active!==lesson||$('chapter').hidden)return;
 const files=[sitePath(d.chapters[lesson]),...images.map(img=>useWebp&&img.getAttribute('data-webp-full')||img.src)];
 if(debateByChapter.has(lesson)&&d.payloads.debates)files.push(sitePath(d.payloads.debates));
 const localCharts=Object.values(window.LESSON_FIGURES?.[lesson]||{}).some(figure=>figure.chart);
 if(d.payloads.chartData&&(localCharts||d.charts[lesson]||Object.values(d.charts).some(chart=>chart.chapter===lesson)))files.push(sitePath(d.payloads.chartData));
 const urls=[...new Set(files)];
 const current=()=>attempt===offlineAttempt&&!$('chapter').hidden&&active===lesson;
 let channel,finished=false;
 const finish=message=>{
  if(finished)return;
  finished=true;clearTimeout(timer);channel?.port1.close();
  if(current())status.textContent=message;
 };
 const timer=setTimeout(()=>finish('Офлайн-копия не подтверждена. Открой главу снова при наличии сети.'),12000);
 navigator.serviceWorker.ready.then(reg=>{
  if(finished||!current())return finish('');
  if(!reg.active)return finish('Офлайн-чтение пока недоступно.');
  channel=new MessageChannel();
  channel.port1.onmessage=event=>finish(event.data?.ok?'Глава сохранена для офлайн-чтения':'Не все файлы главы сохранены офлайн');
  reg.active.postMessage({type:'CACHE_LESSON_FILES',urls},[channel.port2]);
 }).catch(()=>finish('Не удалось подготовить офлайн-копию.'));
}
if(typeof navigator!=='undefined'&&navigator.serviceWorker){
 navigator.serviceWorker.register(sitePath('sw.js'),{updateViaCache:'none'}).catch(()=>{
  $('offline-status').textContent='Не удалось подготовить офлайн-копию.';
 });
}
let areaTransition=null;
function openAreaFromTile(code,tile){
 const reduced=window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
 if(!document.startViewTransition||reduced){location.hash='#area-'+code;return;}
 areaTransition?.skipTransition();
 const cover=$('area-detail').querySelector('.area-cover'), name='area-opening';
 tile.style.viewTransitionName=name;
 const transition=document.startViewTransition(()=>{
  tile.style.viewTransitionName='';
  history.pushState(null,'','#area-'+code);
  renderArea(code);
  if(cover)cover.style.viewTransitionName=name;
 });
 areaTransition=transition;
 transition.ready.catch(()=>{});
 const tidy=()=>{
  tile.style.viewTransitionName='';
  if(areaTransition===transition){if(cover)cover.style.viewTransitionName='';areaTransition=null;}
 };
 transition.finished.then(tidy,tidy);
}
let areaLayout='ladder';
function firstAvailablePrerequisite(record,seen=new Set()){
 if(seen.has(record.id))return null;
 seen.add(record.id);
 for(const id of record.needs){
  const required=byId.get(id);
  if(!required||read[id]||seen.has(id))continue;
  const earlier=firstAvailablePrerequisite(required,seen);
  if(earlier)return earlier;
  if(d.chapters[id])return required;
 }
 return null;
}
function renderArea(code,navigation=true){
 const staticArea=$('area-detail').dataset.staticArea!==undefined&&directArea()===code;
 delete $('area-detail').dataset.staticArea;
 lastArea=code;mode('area-detail');
 $('area-permalink').href=sitePath('area/'+code+'.html');$('area-permalink').hidden=false;
 const rows=d.records.filter(r=>r.area===code);
 const ready=rows.filter(r=>d.chapters[r.id]);
 const finished=ready.filter(r=>read[r.id]).length;
 $('area-detail').setAttribute('style','--subject:'+accent[code]);
 $('area-code').textContent='ОБЛАСТЬ · '+code;
 $('area-title').textContent=d.areas[code];
 const areaWhy=$('area-why'), areaWhyText=d.areaGuides[code].why;
 if(areaWhy.textContent!==areaWhyText)areaWhy.textContent=areaWhyText;
 $('area-view-graph').href='#graph-area-'+code;
 $('area-view-ladder').setAttribute('aria-pressed',String(areaLayout==='ladder'));
 $('area-view-list').setAttribute('aria-pressed',String(areaLayout==='list'));
 $('area-progress-label').textContent='Прочитано '+finished+' из '+rows.length+' тем · доступно '+ready.length+' глав';
 $('area-progress').max=rows.length;$('area-progress').value=finished;
 const next=ready.find(r=>!read[r.id])||ready[0]||rows[0];
 const start=$('area-start-info'), needs=next.needs.filter(id=>!read[id]);
 start.replaceChildren(el('strong','С чего начать'),topicLink(next.id,next.id+' · '+next.title));
 start.append(needs.length?linkedText('У этой темы есть ещё не прочитанные пререквизиты: '+needs.join(', ')):el('p',ready.length?'По текущим отметкам дополнительные темы перед ней не нужны.':'В этой области пока нет опубликованных глав.'));
 const reviewed=reviewStatusByChapter();
 const nodeState=id=>{
  if(!d.chapters[id])return 'В плане';
  if(reader[id]?.applied)return 'Применено';
  if(d.reviewCounts[id]&&reviewed.get(id)===d.reviewCounts[id])return 'Повторено';
  if(read[id])return 'Прочитано';
  if(readerOffset(positions[id])>0||latest===id)return 'Начато';
  return 'Не начато';
 };
 const addRows=(list,items)=>{
  for(const r of items){
   const item=el('li',''), meta=el('div',''), state=nodeState(r.id);
   meta.className='area-topic-meta';
   meta.append(el('small',state+(r.editorial?' · '+editorialLabel(r.id):'')+(r.extra?' · Личная глава':'')));
   const needed=r.needs.filter(id=>!read[id]);
   if(needed.length)meta.append(linkedText('Сначала: '+needed.join(', ')));
   item.append(topicLink(r.id,r.id+' · '+r.title),meta);
   list.append(item);
  }
 };
 const required=ready.length&&!read[next.id]?firstAvailablePrerequisite(next):null;
 $('area-start').href='#'+(required?.id||next.id);
 $('area-start').textContent=required?'Сначала база · '+required.id:(!ready.length?'Открыть первую тему':finished&&finished<ready.length?'Продолжить чтение':'Открыть первую главу')+' · '+next.id;
 const skip=$('area-start-skip');skip.hidden=!required;skip.href='#'+next.id;skip.textContent='Сразу к главе · '+next.id;
 const steps=new Map();
 for(const r of rows){
  if(!steps.has(r.step))steps.set(r.step,[]);
  steps.get(r.step).push(r);
 }
 const out=$('area-steps');out.replaceChildren();
 let n=0;
 const checkNodes=new Map();
 if(areaLayout==='list'){
  const sheet=el('section',''), list=el('ol','');sheet.className='area-step area-flat';
  sheet.append(el('h2','Все темы'));addRows(list,rows);sheet.append(list);out.append(sheet);
 }else for(const [name,items] of steps){
  const step=el('section',''),h=el('h2',name||'Темы'),list=el('ol','');
  step.className='area-step';
  const index=el('span',String(++n).padStart(2,'0'));index.className='step-index';index.setAttribute('aria-hidden','true');
  addRows(list,items);
  const check=el('p','');check.className='area-check';check.hidden=true;checkNodes.set(name,check);
  step.append(index,h,el('p',items.filter(r=>d.chapters[r.id]&&read[r.id]).length+' / '+items.length+' прочитано'),check,list);out.append(step);
 }
 if(checkNodes.size){
  const mountChecks=()=>{
   if(currentMode!=='area-detail'||lastArea!==code)return;
   const checks=window.ENCYCLOPEDIA_DATA.areaChecks?.find(([key])=>key===code)?.[1];
   if(!checks)return;
   for(const [name,node] of checkNodes){
    if(!checks[name])continue;
    node.textContent='Этап освоен, если '+checks[name]+'.';node.hidden=false;
   }
  };
  if(window.ENCYCLOPEDIA_DATA.areaChecks)mountChecks();
  else loadPayload('areaChecks').then(mountChecks,()=>{});
 }
 if(navigation&&!staticArea){$('area-title').focus({preventScroll:true});$('area-detail').scrollIntoView();}
}
for(const [id,layout] of [['area-view-ladder','ladder'],['area-view-list','list']]){
 $(id).onclick=()=>{areaLayout=layout;if(lastArea)renderArea(lastArea,false);};
}
const positionKey='eg-position-v1';
let positions={}, currentPosition=null, motionFrame=0, focusMode=false, lessonView=0, renderedLesson='';
let focusBlocks=[], focusedBlock=null, outlineStops=[], outlineCurrent=null;
const readerHeadingCursor=()=>Math.min(170,window.innerHeight*.26);
const readerOffset=value=>typeof value==='number'?value:value?.offset||0;
function readerSectionOffset(box){
 const cursor=readerHeadingCursor();
 const headings=outlineStops.map(stop=>stop.heading).filter(heading=>heading.tagName==='H2');
 let section=null,next=null;
 for(const heading of headings){
  if(heading.getBoundingClientRect().top<=cursor)section=heading;
  else{next=heading;break;}
 }
 if(!section)return null;
 const top=section.getBoundingClientRect().top;
 const span=Math.max(1,(next?.getBoundingClientRect().top??box.bottom)-top);
 return {heading:section.textContent.trim().slice(0,240),fraction:Math.max(0,Math.min(1,(cursor-top)/span))};
}
function restoreReaderPosition(reading,value){
 if(readerOffset(value)<1||!window.scrollTo)return;
 const box=reading.getBoundingClientRect();
 const headings=outlineStops.map(stop=>stop.heading).filter(heading=>heading.tagName==='H2');
 const index=value?.heading?headings.findIndex(heading=>heading.textContent.trim().slice(0,240)===value.heading):-1;
 if(index>=0){
  const top=headings[index].getBoundingClientRect().top;
  const bottom=headings[index+1]?.getBoundingClientRect().top??box.bottom;
  window.scrollTo(0,window.scrollY+top+(bottom-top)*value.fraction-readerHeadingCursor());
 }else window.scrollTo(0,window.scrollY+box.top+Math.min(readerOffset(value),box.height)-100);
}

function markOutlineStop(){
 if(!outlineStops.length)return;
 const cursor=readerHeadingCursor();
 let left=0,right=outlineStops.length;
 while(left<right){
  const mid=(left+right)>>1;
  if(outlineStops[mid].heading.getBoundingClientRect().top<=cursor)left=mid+1;else right=mid;
 }
 const next=outlineStops[Math.max(0,left-1)].jump;
 if(next===outlineCurrent)return;
 outlineCurrent?.removeAttribute('aria-current');
 outlineCurrent=next;outlineCurrent.setAttribute('aria-current','location');
}

const outlineSheet=$('reader-outline-sheet');
function foldReaderOutline(open=false){
 const toggle=$('reader-outline-toggle');
 toggle.setAttribute('aria-expanded',String(open));
 if(!open){if(outlineSheet.open)outlineSheet.close();return;}
 const list=$('reader-outline-sheet-stops');
 list.replaceChildren();
 let current=null;
 for(const {jump} of outlineStops){
  const button=el('button',jump.textContent);
  button.type='button';button.onclick=jump.onclick;
  if(jump===outlineCurrent){button.setAttribute('aria-current','location');current=button;}
  list.append(button);
 }
 if(!outlineSheet.open){toggle.focus({preventScroll:true});outlineSheet.showModal();}
 (current||list.children[0])?.focus();
}
outlineSheet.addEventListener('close',()=>$('reader-outline-toggle').setAttribute('aria-expanded','false'));
$('reader-outline-toggle').onclick=()=>foldReaderOutline(!outlineSheet.open);
function markFocusBlock(){
 let next=null;
 if(focusMode&&focusBlocks.length&&typeof window.innerHeight==='number'){
  const cursor=window.innerHeight*.42;
  let left=0,right=focusBlocks.length;
  while(left<right){
   const mid=(left+right)>>1;
   if(focusBlocks[mid].getBoundingClientRect().bottom>=cursor)right=mid;
   else left=mid+1;
  }
  const candidate=focusBlocks[left];
  if(candidate&&candidate.getBoundingClientRect().top<=window.innerHeight)next=candidate;
 }
 if(next===focusedBlock)return;
 focusedBlock?.removeAttribute('data-reading-focus');
 focusedBlock=next;
 focusedBlock?.setAttribute('data-reading-focus','true');
}
try{positions=JSON.parse(localStorage.getItem(positionKey)||'{}')||{};}catch{}
function savePosition(){
 if(currentMode!=='chapter'||renderedLesson!==active||!currentPosition||currentPosition.id!==active||!d.chapters[active])return;
 const anchor=currentPosition.offset>0?readerSectionOffset($('reading').getBoundingClientRect()):null;
 if(currentPosition.offset<1)delete positions[active];else positions[active]=anchor?{offset:currentPosition.offset,...anchor}:currentPosition.offset;
 try{writePersonal({[positionKey]:JSON.stringify(positions)});}catch{}
}
function measureReader(){
 motionFrame=0;
 if(currentMode!=='chapter'||renderedLesson!==active||!d.chapters[active]||typeof window.scrollY!=='number')return;
 const box=$('reading').getBoundingClientRect();
 const offset=Math.max(0,Math.min(box.height,-box.top+100));
 currentPosition={id:active,offset:Math.round(offset)};
 $('reader-progress').value=Math.min(100,Math.round(offset/Math.max(1,box.height-window.innerHeight+100)*100));
 markFocusBlock();markOutlineStop();
}
function scheduleMeasure(){
 if(!motionFrame&&window.requestAnimationFrame)motionFrame=window.requestAnimationFrame(measureReader);
}
window.addEventListener('scroll',scheduleMeasure,{passive:true});
window.addEventListener('resize',scheduleMeasure);
window.addEventListener('pagehide',()=>{measureReader();savePosition();});
function applyFocus(){
 $('chapter').setAttribute('data-focus',String(focusMode));
 $('lesson-focus').textContent='Фокус';
 $('lesson-focus').setAttribute('aria-pressed',String(focusMode));
}
let focusReturnAnchor;
function focusAnchor(reading){
 const line=window.innerHeight*.42;
 const anchor=Array.from(reading.children).find(block=>{
  const box=block.getBoundingClientRect();
  return box.height>0&&box.bottom>=line&&box.top<window.innerHeight;
 })||reading;
 const bounds=anchor.getBoundingClientRect();
 const x=bounds.left+Math.min(bounds.width*.4,140);
 let textAnchor;
 if(anchor!==reading&&bounds.top<line&&bounds.bottom>line){
  textAnchor=document.caretRangeFromPoint?.(x,line);
  if(!textAnchor&&document.caretPositionFromPoint){
   const caret=document.caretPositionFromPoint(x,line);
   if(caret){
    textAnchor=document.createRange();
    textAnchor.setStart(caret.offsetNode,caret.offset);
    textAnchor.collapse(true);
   }
  }
  if(textAnchor&&(!anchor.contains(textAnchor.startContainer)||!textAnchor.getClientRects().length))textAnchor=null;
 }
 return textAnchor||anchor;
}
$('lesson-focus').onclick=()=>{
 const reading=$('reading');
 const retained=focusReturnAnchor;
 const attached=retained&&reading.contains(retained.target.startContainer||retained.target);
 const unchanged=attached&&Math.abs(retained.scrollY-window.scrollY)<=1&&
  retained.width===window.innerWidth&&retained.height===window.innerHeight;
 const target=focusMode&&unchanged?retained.target:focusAnchor(reading);
 const before=target.getBoundingClientRect().top;
 focusMode=!focusMode;applyFocus();
 window.scrollBy({top:target.getBoundingClientRect().top-before,behavior:'instant'});
 focusReturnAnchor=focusMode?{target,scrollY:window.scrollY,width:window.innerWidth,height:window.innerHeight}:null;
 markFocusBlock();scheduleMeasure();
};
const opens=new Map(d.records.map(r=>[r.id,[]]));
for(const r of d.records)for(const dep of r.needs)opens.get(dep).push(r.id);
let graphId='';
function svgNode(tag,attrs,value){
 const e=document.createElementNS('http://www.w3.org/2000/svg',tag);
 for(const [k,v] of Object.entries(attrs))e.setAttribute(k,String(v));
 if(value)e.textContent=value;
 return e;
}
function readerChart(id){
 return window.LESSON_FIGURES?.[active]?.[id+'.svg']?.chart||d.charts[id];
}
const parsedChartRows=new WeakMap(), chartsWithData=new WeakMap();
function fullChart(id,chart=d.charts[id]){
 if(!chart||chart.raw||chart.rows)return chart;
 if(chartsWithData.has(chart))return chartsWithData.get(chart);
 const row=window.ENCYCLOPEDIA_DATA.chartData?.find(([key])=>key===id);
 if(!row)return;
 const complete={...chart,raw:row[1],snapshot:row[2],sourceTitles:row[3]};chartsWithData.set(chart,complete);return complete;
}
function chartRows(chart){
 if(chart.rows)return chart.rows; // reader cached with older catalogue
 const cached=parsedChartRows.get(chart);if(cached)return cached;
 const values=chart.raw.trim().split(/\r?\n/).slice(1).map(line=>
  Array.from(line.matchAll(/(?:^|,)("(?:[^"]|"")*"|[^,]*)/g),([,cell])=>
   cell.startsWith('"')?cell.slice(1,-1).replaceAll('""','"'):cell));
 let rows;
 if(chart.series){
  const grid=new Map();
  for(const [country,year,value] of values){
   const y=Number(year);
   if(!grid.has(y))grid.set(y,new Map());
   grid.get(y).set(country,Number(value));
  }
  rows=[...grid].sort(([a],[b])=>a-b).map(([y,points])=>[y,...chart.series.map(country=>points.get(country))]);
 }else if(chart.period==='month'||chart.period==='day'||chart.period==='category'){
  rows=values.map((row,index)=>{
   if(chart.period==='category')return [index,...chart.columnIndices.map(i=>row[i].trim()===''?null:Number(row[i]))];
   const [y,m]=row[0].split('-').map(Number);
   const period=chart.period==='month'?y*12+m-1:Date.parse(row[0]+'T00:00:00Z')/864e5;
   return [period,...chart.columnIndices.map(i=>row[i].trim()===''?null:Number(row[i]))];
  });
 }else rows=values.map(row=>row.map(cell=>cell.trim()===''?null:Number(cell)));
 parsedChartRows.set(chart,rows);
 return rows;
}
function chartExplorer(id,title,chart){
 const group=el('details','');group.className='chart-explorer';
 group.append(el('summary','Исследовать данные графика'));
 let mounted=false;
 const status=el('div','');
 const mount=()=>{
  if(mounted)return;
  const complete=fullChart(id,chart);
  if(!complete){
   if(!status.isConnected)group.append(status);
   awaitPayload('chartData',status,mount,()=>group.isConnected);return;
  }
  status.remove?.();mounted=true;mountChart(group,id,title,complete);
 };
 group.ontoggle=()=>{if(group.open)mount();};
 return group;
}
function mountChart(group,id,title,chart){
 const {labels}=chart, rows=chartRows(chart), first=rows[0][0], last=rows.at(-1)[0], all=rows.flatMap(row=>row.slice(1)).filter(Number.isFinite);
 const monthly=chart.period==='month', daily=chart.period==='day', categorical=chart.period==='category';
 const dateFmt=monthly||daily?new Intl.DateTimeFormat('ru-RU',{year:'numeric',month:'short',...(daily?{day:'numeric'}:{}),timeZone:'UTC'}):null;
 const dateText=n=>categorical?chart.categories[n]:dateFmt?dateFmt.format(new Date(daily?n*864e5:Date.UTC(Math.floor(n/12),n%12,1))):String(n);
 const periodLabel=categorical?chart.axisLabel:daily?'Дата':monthly?'Месяц':'Год';
 const [min,max]=chart.bounds||[Math.min(0,...all),Math.max(0,...all)], span=max-min||1;
 const x=key=>70+(categorical?(key+.5)/rows.length:(key-first)/(last-first))*510, y=v=>207-(v-min)/span*166;
 const fmt=new Intl.NumberFormat('ru-RU',{maximumFractionDigits:3});
 const overview=el('ul','');overview.className='data-overview';
 const overviewItems=labels.map((name,i)=>{
  const observed=rows.filter(row=>Number.isFinite(row[i+1]));
  const values=observed.map(row=>row[i+1]), low=Math.min(...values), high=Math.max(...values);
  const describe=row=>dateText(row[0])+' — '+fmt.format(row[i+1]);
  const endpoints=observed.length===1?[observed[0]]:[observed[0],observed.at(-1)];
  const range='Диапазон от '+fmt.format(low)+' до '+fmt.format(high)+'.';
  const span=categorical?'':endpoints.map(describe).join('. ')+'. ';
  return el('li',name+'. '+span+range+' Наблюдений: '+observed.length+' из '+rows.length+'.');
 });
 overview.append(...overviewItems);
 const overviewHeading=el('p','');overviewHeading.append(el('strong','Кратко о данных'));
 const chartSvg=svgNode('svg',{viewBox:'0 0 640 244',class:'data-plot','aria-hidden':'true'});
 group.append(el('h4',title),el('p',chart.unit+(categorical?' · номера под столбцами указывают порядок категорий в списке.':' · линии соединяют имеющиеся наблюдения.')),overviewHeading,overview,chartSvg);
 for(let i=0;i<=4;i++){
  const n=min+span*i/4, cy=y(n);
  chartSvg.append(svgNode('line',{x1:70,x2:580,y1:cy,y2:cy,class:'data-grid'}),svgNode('text',{x:63,y:cy+4,'text-anchor':'end'},fmt.format(n)));
 }
 for(const i of (categorical&&rows.length<=12?rows.map((_,i)=>i):[0,Math.floor((rows.length-1)/2),rows.length-1].filter((n,i,a)=>a.indexOf(n)===i))){
  chartSvg.append(svgNode('text',{x:x(rows[i][0]),y:228,'text-anchor':'middle'},categorical?String(i+1):dateText(rows[i][0])));
 }
 const breaks=new Set(chart.breaks||[]);
 if(breaks.size){
  for(const date of breaks){
   const prev=rows[rows.findIndex(row=>row[0]===date)-1]?.[0]??date;
   const cx=x((prev+date)/2);
   chartSvg.append(svgNode('line',{x1:cx,x2:cx,y1:41,y2:207,class:'data-break'}));
  }
  group.append(el('p','Изменения методики: '+[...breaks].join(', ')+'. Значения опубликованы, но линия не соединяет разные методы.'));
 }
 const guide=svgNode('line',{y1:41,y2:207,class:'data-guide'});chartSvg.append(guide);
 const dots=[], lines=[], filters=[];
 const legends=el('fieldset','');legends.className='data-legend';
 legends.append(el('legend','Ряды на графике'));
 for(const [i,name] of labels.entries()){
  let connected=false;
  const path=categorical?'':rows.map(r=>{
   if(!Number.isFinite(r[i+1])){connected=false;return '';}
   if(breaks.has(r[0]))connected=false;
   const point=(connected?'L':'M')+x(r[0])+','+y(r[i+1]);connected=true;return point;
  }).join(' ');
  let line;
  if(categorical){
   line=svgNode('g',{class:'data-bars series-'+i});
   const width=Math.min(34,510/rows.length*.72/labels.length);
   for(const [key,...values] of rows){
    if(!Number.isFinite(values[i]))continue;
    const value=y(values[i]), zero=y(0);
    line.append(svgNode('rect',{x:x(key)+(i-labels.length/2)*width+1,y:Math.min(value,zero),
     width:Math.max(1,width-2),height:Math.abs(value-zero),class:'data-bar data-dot series-'+i,'data-category':key}));
   }
  }else{
   line=svgNode('path',{d:path,class:'data-series series-'+i});
   dots.push(svgNode('circle',{r:5,class:'data-dot series-'+i}));
  }
  lines.push(line);chartSvg.append(line);
  const legend=el('label',''), check=el('input',''), swatch=el('span','');
  check.type='checkbox';check.checked=true;
  swatch.className='data-swatch series-'+i;swatch.setAttribute('aria-hidden','true');
  legend.append(check,swatch,el('span',name));legends.append(legend);filters.push(check);
 }
 chartSvg.append(...dots);
 if(labels.length>1)group.append(legends);
 const label=el('label',categorical?periodLabel:periodLabel+' наблюдения'), range=el(categorical?'select':'input',''), year=el('output',''), values=el('ul','');
 if(categorical){
  chart.categories.forEach((name,i)=>{const option=el('option',(i+1)+'. '+name);option.value=String(i);range.append(option);});
  range.value='0';
 }else{range.type='range';range.min='0';range.max=String(rows.length-1);range.step='1';range.value=range.max;}
 label.append(range); values.className='data-values';
 values.setAttribute('aria-live','polite');
 const update=()=>{
  const row=rows[Number(range.value)]; if(!row)return;
  const px=x(row[0]);guide.setAttribute('x1',px);guide.setAttribute('x2',px);
  year.textContent=dateText(row[0]);if(!categorical)range.setAttribute('aria-valuetext',year.textContent);values.replaceChildren();
  const selected=filters.filter(check=>check.checked).length;
  for(const [i,name] of labels.entries()){
   const shown=filters[i].checked;
   overviewItems[i].hidden=!shown;
   filters[i].disabled=shown&&selected===1&&filters.length>1;
   const observed=Number.isFinite(row[i+1]);
   if(shown)lines[i].removeAttribute?.('hidden');else lines[i].setAttribute('hidden','');
   if(!categorical){
    if(shown&&observed){
     dots[i].removeAttribute?.('hidden');dots[i].setAttribute('cx',px);dots[i].setAttribute('cy',y(row[i+1]));
    }else dots[i].setAttribute('hidden','');
   }
   if(shown)values.append(el('li',name+' · '+(observed?fmt.format(row[i+1])+' '+chart.unit:'нет данных')));
  }
 };
 for(const filter of filters)filter.addEventListener('change',update);
 range.addEventListener(categorical?'change':'input',update);update();group.append(label,year,values);
 const links=el('div','');links.className='data-links';
 for(const [i,src] of chart.sources.entries()){
  const label=chart.sourceTitles?.[i];
  const link=el('a',label?'Источник · '+label:chart.sources.length===1?'Источник':'Источник '+(i+1));
  link.href='#source-'+src;links.append(link);
 }
 const csv=el('button','Скачать CSV');
 csv.onclick=()=>{
  const url=URL.createObjectURL(new Blob([chart.raw],{type:'text/csv;charset=utf-8'}));
  const link=el('a','');link.href=url;link.download=chart.file;link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
 };
 links.append(csv);group.append(links);
 const snapshot=chart.snapshot;
 const copied=el('p','');copied.className='data-snapshot';
 if(snapshot){
  const archive=el('a','Версия CSV в репозитории');archive.href=snapshot.url;
  const localDate=s=>s.split('-').reverse().join('.');
  copied.append(archive,document.createTextNode(' · '+localDate(snapshot.recorded)+'. '+
   (snapshot.retrieved?'Выгружено у поставщика '+localDate(snapshot.retrieved)+'.':'Дата выгрузки у поставщика не зафиксирована.')));
 }else copied.textContent='Дата сохранения этой версии CSV не подтверждена.';
 group.append(copied);
 const details=el('details',''), wrap=el('div',''), table=el('table',''), header=el('tr','');
 details.append(el('summary','Таблица всех значений'));configureTableRegion(wrap,'Числа для графика: '+title);
 table.append(el('caption',chart.unit));
 for(const name of [periodLabel,...labels]){const cell=el('th',name);cell.setAttribute('scope','col');header.append(cell);}
 table.append(header);
 for(const values of rows){
  const row=el('tr','');
  const axis=el('th',dateText(values[0]));axis.setAttribute('scope','row');row.append(axis);
  for(const value of values.slice(1))row.append(el('td',Number.isFinite(value)?fmt.format(value):'нет данных'));
  table.append(row);
 }
 wrap.append(table);details.append(wrap);group.append(details);
}
function renderConstellation(){
 if($('hero-constellation').querySelector?.('svg'))return;
 const names=Object.keys(d.areas), index=new Map(names.map((id,i)=>[id,i]));
 const center=205;
 const nodes=names.map((id,i)=>{
  const angle=(i/names.length)*Math.PI*2-Math.PI/2;
  return {id,x:center+146*Math.cos(angle),y:center+146*Math.sin(angle)};
 });
 const svg=svgNode('svg',{viewBox:'0 0 410 410',class:'hero-constellation',role:'group','aria-label':'Карта областей'});
 for(const r of [62,108,146,178]){
  svg.append(svgNode('circle',{cx:center,cy:center,r,class:'constellation-orbit'}));
 }
 const weights=new Map();
 for(const r of d.records)for(const dep of r.needs){
  const area=byId.get(dep).area;
  if(area===r.area)continue;
  const key=[r.area,area].sort().join('');
  weights.set(key,(weights.get(key)||0)+1);
 }
 for(const [key,n] of [...weights].sort((a,b)=>a[1]-b[1])){
  const [a,b]=[...key].map(id=>nodes[index.get(id)]);
  svg.append(svgNode('line',{x1:a.x,y1:a.y,x2:b.x,y2:b.y,class:'constellation-line','stroke-width':Math.min(3,.45+n*.24)}));
 }
 for(const {id,x,y} of nodes){
  const title=d.areas[id];
  const link=svgNode('a',{href:sitePath('area/'+id+'.html'),class:'constellation-link','aria-label':title});
  link.append(svgNode('title',{},title),svgNode('circle',{cx:x,cy:y,r:22,class:'constellation-target'}));
  link.append(svgNode('circle',{cx:x,cy:y,r:12,fill:accent[id],class:'constellation-node'}));
  link.append(svgNode('text',{x,y:y+3.5,'text-anchor':'middle'},id));
  svg.append(link);
 }
 $('hero-constellation').append(svg);
}
const drawGraph=(row,left,right)=>{
 const svg=svgNode('svg',{viewBox:'0 0 640 290',class:'graph-svg','aria-hidden':'true'});
 const points=(ids,x)=>ids.slice(0,8).map((id,i,arr)=>({id,x,y:145+(i-(arr.length-1)/2)*33}));
 const before=points(left,115),after=points(right,525);
 for(const p of [...before,...after])svg.append(svgNode('line',{x1:p.x,y1:p.y,x2:320,y2:145,class:'graph-edge'}));
 for(const p of [...before,{id:row.id,x:320,y:145},...after]){
  const center=p.id===row.id,a=svgNode('a',{href:'#graph-'+p.id,tabindex:-1});
  a.append(svgNode('circle',{cx:p.x,cy:p.y,r:center?29:12,fill:accent[byId.get(p.id).area]}));
  a.append(svgNode('text',{x:p.x+(center?0:p.x<320?-19:19),y:p.y+4,'text-anchor':center?'middle':p.x<320?'end':'start',class:center?'graph-center':''},p.id));
  svg.append(a);
 }
 return svg;
};
function graphChain(id){
 const order=[], visiting=new Set(), seen=new Set();
 function visit(key){
  if(seen.has(key)||visiting.has(key))return;
  visiting.add(key);
  for(const dep of byId.get(key).needs)visit(dep);
  visiting.delete(key);seen.add(key);order.push(key);
 }
 visit(id);return order.filter(key=>key!==id&&!read[key]);
}
const stepOf=r=>r.step.match(/^ступень\s+(\d+)/i)?.[1]||'none';
let graphView='neighbors';
function shortestBranch(id){
 const queue=[[id]],seen=new Set([id]);
 let rootPath=null;
 for(let i=0;i<queue.length;i++){
  const path=queue[i], current=path.at(-1), deps=byId.get(current).needs;
  if(current!==id&&read[current])return {nodes:path.slice().reverse(),fromRead:true};
  if(!deps.length&&!rootPath)rootPath=path;
  for(const key of deps)if(!seen.has(key)){seen.add(key);queue.push([...path,key]);}
 }
 return {nodes:(rootPath||[id]).slice().reverse(),fromRead:false};
}
function drawGraphOverview(rows, selected, route){
 const svg=svgNode('svg',{viewBox:'0 0 1000 480',class:'graph-svg graph-overview','aria-hidden':'true'});
 const points=new Map(), codes=[...new Set(rows.map(r=>r.area))], cells=[];
 const cols=Math.min(5,codes.length), cellWidth=1000/cols, cellHeight=480/Math.ceil(codes.length/cols);
 for(const [i,code] of codes.entries()){
  const x=i%cols*cellWidth,y=Math.floor(i/cols)*cellHeight;
  const items=rows.filter(r=>r.area===code);
  const perRow=Math.max(2,Math.ceil(Math.sqrt(items.length*cellWidth/cellHeight)));
  const lineCount=Math.ceil(items.length/perRow);
  for(const [n,r] of items.entries()){
   const col=n%perRow,line=Math.floor(n/perRow);
   const cx=x+(col+1)/(perRow+1)*cellWidth,cy=y+24+(line+1)/(lineCount+1)*(cellHeight-30);
   points.set(r.id,{x:cx,y:cy});
  }
  cells.push([code,x,y]);
  svg.append(svgNode('rect',{x:x+2,y:y+2,width:cellWidth-4,height:cellHeight-4,rx:11,class:'graph-cell'}));
 }
 const routeEdges=new Set(route.slice(1).map((id,n)=>route[n]+'>'+id));
 const direct=new Set([...selected.needs,...opens.get(selected.id)]);
 const edges=[[],[],[]];
 for(const r of rows)for(const dep of r.needs){
  if(!points.has(dep))continue;
  const a=points.get(dep), b=points.get(r.id);
  const level=routeEdges.has(dep+'>'+r.id)?2:dep===selected.id||r.id===selected.id?1:0;
  edges[level].push('M'+a.x.toFixed(2)+','+a.y.toFixed(2)+'L'+b.x.toFixed(2)+','+b.y.toFixed(2));
 }
 for(const [level,segments] of edges.entries()){
  if(segments.length)svg.append(svgNode('path',{d:segments.join(' '),fill:'none',class:'graph-overview-edge level-'+level,'data-edges':segments.length}));
 }
 for(const [code,x,y] of cells){
  const caption=svgNode('text',{x:x+12,y:y+19,class:'graph-cell-name'},code);
  caption.append(svgNode('title',{},d.areas[code]));svg.append(caption);
 }
 const routeSet=new Set(route);
 for(const r of rows){
  const {x,y}=points.get(r.id), active=r.id===selected.id;
  const link=svgNode('a',{href:'#graph-'+r.id,tabindex:-1});
  const links=r.needs.length+opens.get(r.id).length;
  const c=svgNode('circle',{cx:x,cy:y,r:active?9:Math.min(7,3.8+Math.sqrt(links)*.85),
   class:'graph-overview-node'+(active?' selected':routeSet.has(r.id)?' route-node':direct.has(r.id)?' related':''),fill:accent[r.area]});
  c.append(svgNode('title',{},r.id+' · '+r.title));link.append(c);svg.append(link);
 }
 return svg;
}
const graphSmallScreen=window.matchMedia?.('(max-width: 600px)');
let graphOptionsKey='';
function matchesGraphState(record,filter){
 const id=record.id,published=!!d.chapters[id];
 return !filter||filter==='ready'&&published||filter==='read'&&!!read[id]||
  filter==='unread'&&published&&!read[id]||filter==='planned'&&!published;
}
function renderGraph(preferred=graphId){
 const opts=$('graph-topic'), panel=$('graph-panel'), filter=$('graph-state').value, areaCode=$('graph-area').value, step=$('graph-step').value;
 const showRoute=$('graph-route-mode').checked;
 const rows=d.records.filter(r=>(!areaCode||r.area===areaCode)&&(!step||stepOf(r)===step)&&matchesGraphState(r,filter));
 panel.replaceChildren();
 const key=rows.map(r=>r.id).join(',');
 if(key!==graphOptionsKey){
  graphOptionsKey=key;opts.replaceChildren();
  for(const r of rows){const o=el('option',r.id+' · '+r.title);o.value=r.id;opts.append(o);}
 }
 const row=rows.find(r=>r.id===preferred)||rows[0];graphId=row?.id||'';
 opts.disabled=!row;
 if(!row){panel.append(el('p','Для этих фильтров тем пока нет.'));return;}
 opts.value=row.id;
 const title=el('h2',row.id+' · '+row.title), left=row.needs, right=opens.get(row.id);
 const meta=el('p',d.areas[row.area]+' · '+editorialLabel(row.id)+(read[row.id]?' · Прочитано':''));
 panel.append(meta,title,topicLink(row.id,d.chapters[row.id]?'Открыть главу →':'Открыть карточку темы →'));
 const route=showRoute?shortestBranch(row.id):null;
 if(!graphSmallScreen?.matches){
  if(graphView==='all'||showRoute)panel.append(drawGraphOverview(rows,row,route?.nodes||[]));
  else panel.append(drawGraph(row,left,right));
 }
 if(route){
  const box=el('section',''), text=el('p',route.fromRead?'От ближайшей прочитанной главы.':'От ближайшей темы без пререквизитов.');
  box.className='graph-route-path';box.append(el('h4','Кратчайшая цепочка'),text);
  const list=el('ol','');
  for(const id of route.nodes){const item=el('li','');item.append(topicLink(id,id+' · '+byId.get(id).title));list.append(item);}
  box.append(list,el('p','Это одна ветвь графа. Другие обязательные темы перечислены ниже.'));
  if(route.nodes.some(id=>!rows.some(r=>r.id===id)))box.append(el('p','Фильтры скрывают часть узлов на схеме. В списке цепочка приведена целиком.'));
  panel.append(box);
 }
 if(!graphSmallScreen?.matches&&graphView!=='all'&&!showRoute&&(left.length>8||right.length>8))panel.append(el('p','На схеме показано до восьми тем с каждой стороны. Полные списки ниже.'));
 const lists=el('div','');lists.className='graph-lists';
 for(const [label,keys] of [['Сначала прочитай',left],['Открывает темы',right]]){
  const block=el('section','');block.append(el('h3',label));
  if(!keys.length)block.append(el('p','Нет прямых связей.'));
  else {const list=el('ul','');for(const key of keys){
   const item=el('li',''), related=byId.get(key), link=el('a',key+' · '+related.title);link.href='#graph-'+key;
   const progress=!d.chapters[key]?'В плане':read[key]?'Прочитано':readerOffset(positions[key])>0?'Начато':'Не начато';
   item.append(link,el('small',d.areas[related.area]+' · '+progress));list.append(item);
  }block.append(list);}
  lists.append(block);
 }
 panel.append(lists);
 const chain=graphChain(row.id);
 if(chain.length){
  const details=el('details',''), list=el('ol','');
  for(const id of chain){const li=el('li','');li.append(topicLink(id,id+' · '+byId.get(id).title));list.append(li);}
  details.append(el('summary','Непрочитанные пререквизиты · '+chain.length),list);panel.append(details);
 }
}
graphSmallScreen?.addEventListener?.('change',()=>{if(currentMode==='graph')renderGraph();});
for(const [id,label] of [['','Все области'],...Object.entries(d.areas)]){
 const o=el('option',label);o.value=id;$('graph-area').append(o);
}
for(const step of ['',...[...new Set(d.records.map(stepOf).filter(x=>x!=='none'))].sort((a,b)=>Number(a)-Number(b)),'none']){
 const option=el('option',step==='none'?'Без номера':step?'Ступень '+step:'Любая ступень');option.value=step;$('graph-step').append(option);
}
for(const id of ['graph-area','graph-state','graph-step','graph-route-mode'])$(id).onchange=()=>renderGraph();
for(const [id,value] of [['graph-neighborhood','neighbors'],['graph-overview','all']]){
 $(id).onclick=()=>{
  graphView=value;$('graph-neighborhood').setAttribute('aria-pressed',String(value==='neighbors'));
  $('graph-overview').setAttribute('aria-pressed',String(value==='all'));renderGraph();
 };
}
$('graph-topic').onchange=()=>{graphId=$('graph-topic').value;location.hash='#graph-'+graphId;};
const regionSpecs=[
 ['russia','Россия',88,62,1,6],['china','Китай',105,35,7,11],['europe','Европа',16,51,12,15],
 ['middle-east','Ближний Восток',44,30,16,19],['usa','США',-99,39,20,22],
 ['south-asia','Индия и Южная Азия',78,19,23,24],['africa','Африка',21,3,25,25],
 ['latin-america','Латинская Америка',-61,-13,26,26],
];
let activeRegion=regionSpecs[0][0], atlasReturnHash='#atlas-'+activeRegion;
for(const [i,[slug,title,lon,lat]] of regionSpecs.entries()){
 const pin=el('a',String(i+1)), tab=el('a',title);
 pin.href=tab.href='#atlas-'+slug;pin.setAttribute('aria-label',title);
 pin.setAttribute('style','--x:'+((lon+180)/360*100)+'%;--y:'+((90-lat)/180*100)+'%');
 $('atlas-markers').append(pin);$('atlas-regions').append(tab);
}


const atlasIndicators=[
 {id:'D-09',label:'Доля городского населения',points:[['Бразилия',-53,-10],['Индия',78,22]]},
 {id:'D-08',label:'Доля населения в возрасте 65+',points:[['Япония',138,37],['Италия',12.6,42.5]]},
 {id:'E-29',label:'Годовой прирост реального ВВП',points:[['Россия',89,60]]}
];
const atlasIndicator=$('atlas-indicator'), atlasObservationYear=$('atlas-observation-year');
let mountedAtlasData=false;
function mountAtlasData(){
 if(mountedAtlasData)return;
 mountedAtlasData=true;
 const none=el('option','Без показателя · только регионы');none.value='';atlasIndicator.append(none);
 for(const entry of atlasIndicators){
  const option=el('option',entry.label);option.value=entry.id;atlasIndicator.append(option);
 }
 atlasIndicator.value='';
 atlasIndicator.onchange=()=>{
  const id=atlasIndicator.value;
  const show=()=>{
   const chart=fullChart(id);
   if(id&&d.charts[id]&&!chart){
    paintAtlasData();
    awaitPayload('chartData',$('atlas-observation-source'),show,()=>currentMode==='atlas'&&atlasIndicator.value===id);
    return;
   }
   if(chart){atlasObservationYear.max=String(chartRows(chart).length-1);atlasObservationYear.value=atlasObservationYear.max;}
   paintAtlasData();
  };
  show();
 };
 atlasObservationYear.addEventListener('input',paintAtlasData);
 paintAtlasData();
}
function paintAtlasData(){
 const spec=atlasIndicators.find(i=>i.id===atlasIndicator.value);
 const map=$('atlas-data-points'), list=$('atlas-observation-values'), links=$('atlas-observation-source');
 map.replaceChildren();list.replaceChildren();links.replaceChildren();
 $('atlas-observation-control').hidden=!spec;
 if(!spec){$('atlas-observation').textContent='Выбери показатель, чтобы показать наблюдения.';return;}
 const chart=fullChart(spec.id);
 if(!chart){$('atlas-observation-control').hidden=true;$('atlas-observation').textContent='Загружаю наблюдения…';return;}
 const row=chartRows(chart)[Number(atlasObservationYear.value)];
 if(!row)return;
 const year=String(row[0]), fmt=new Intl.NumberFormat('ru-RU',{maximumFractionDigits:2});
 $('atlas-observation').textContent=year+' · '+chart.unit;
 atlasObservationYear.setAttribute('aria-valuetext',year);
 for(const [i,[name,lon,lat]] of spec.points.entries()){
  const value=fmt.format(row[i+1]), pin=el('span',value);
  pin.title=name+' · '+value+' '+chart.unit;
  pin.setAttribute('style','--x:'+((lon+180)/360*100)+'%;--y:'+((90-lat)/180*100)+'%');
  map.append(pin);list.append(el('li',name+' · '+value+' '+chart.unit));
 }
 for(const src of chart.sources){const link=el('a','Источник данных');link.href='#source-'+src;links.append(link);}
 links.append(topicLink(spec.id,'Как читать показатель · '+spec.id));
}
const atlasLayers=[
 ['history','История'],['economy','Экономика'],['population','Демография'],['state','Государство']
];
const regionPaths={
 russia:[['Как менялась система от империи к СССР и после его распада?','H-27','H-35','H-36'],['Как переход к рынку и экспорт сырья влияли на экономику?','E-29','E-26'],['Как читать возрастную структуру и не путать численность с расселением?','D-07','D-16'],['Какие решения зависят от отношений центра и регионов?','P-20','P-23']],
 china:[['Что изменилось между 1949 годом и реформами Дэна?','H-37','H-08'],['Как отличить промышленную политику от действия торговых стимулов?','E-18','E-20'],['Что возрастная структура говорит и не говорит о будущем роста?','D-06','D-07','D-17'],['По каким признакам сравнивать государственное управление и политический режим?','P-17','P-23']],
 europe:[['Как индустриализация и мировые войны изменили европейский порядок?','H-24','H-29','H-32'],['Как различать интеграцию рынков и работу общего валютного режима?','E-20','E-22','G-11'],['Как старение и миграция меняют состав населения?','D-08','D-05'],['Чем различаются политические системы Великобритании, Франции и Германии?','P-22','G-11']],
 'middle-east':[['Как менялись империи и государства региона?','H-11','H-20','H-33'],['Когда нефть и транспортные маршруты дают рычаг влияния?','E-30','D-12'],['Как различить миграцию населения и рост городов?','D-05','D-09','D-17'],['Что можно узнать из сравнения Ирана и Турции, а что нельзя переносить на весь регион?','P-23','P-21']],
 usa:[['Как связать образование государства, Великую депрессию и послевоенный порядок?','H-23','H-31','H-34'],['Как соотносятся денежная политика, роль доллара и финансовые кризисы?','E-08','G-15','H-39'],['Как отличать эффект миграции от изменений рождаемости и возраста?','D-05','D-06','D-17'],['Что в американской системе определяют федерализм и разделение властей?','P-07','P-20','P-22']],
 'south-asia':[['Что связывает ранние государства, империю Моголов и деколонизацию?','H-08','H-20','H-33'],['Как торговля Индийского океана помогает понять современную роль связности?','H-14','E-20','D-12'],['При каких условиях молодое население становится преимуществом?','D-06','D-07','D-09'],['Как сравнивать государства региона по одним критериям?','P-04','P-21']],
 africa:[['Как колониальная история и деколонизация повлияли на политические границы?','H-28','H-33'],['Какие вопросы проверить, прежде чем объяснять доходы ресурсами?','E-25','E-26'],['Почему демографический переход нужно смотреть по странам, а не лишь по континенту?','D-06','D-07','D-17'],['Как сравнивать институты, не превращая весь континент в один пример?','P-21','P-25']],
 'latin-america':[['Что изменили колумбов обмен и атлантическая торговля?','H-17','H-21'],['Как отличить валютный кризис от проблемы внешнего долга и сырьевой зависимости?','E-24','E-26'],['Как проверять данные о миграции и урбанизации?','D-05','D-09','D-17'],['Как сравнивать федерализм и демократические откаты?','P-16','P-20','P-21']]
};
let activeAtlasLayer='history';
function atlasReadingStart(id){
 const box=el('section',''), options=el('div',''), target=el('div','');
 box.className='atlas-reading-start';options.className='atlas-layer-options';
 options.setAttribute('role','group');options.setAttribute('aria-label','Тематический слой');
 const buttons=[];
 const show=()=>{
  const idx=atlasLayers.findIndex(([key])=>key===activeAtlasLayer);
  const [question,...keys]=regionPaths[id][idx], list=el('ul','');
  for(const key of keys){
   const item=el('li',''), r=byId.get(key);
   if(!r||!d.chapters[key])continue;
   item.append(topicLink(key,key+' · '+r.title),el('small',d.areas[r.area]));list.append(item);
  }
  for(const [key,button] of buttons)button.setAttribute('aria-pressed',String(key===activeAtlasLayer));
  target.replaceChildren(el('h4',question),list);
  if(activeAtlasLayer==='history'&&id==='europe'){
   const historical=el('a','Сравнить европейские границы в разные годы →');historical.href='#historical-1914';target.append(historical);
  }
 };
 for(const [key,label] of atlasLayers){
  const button=el('button',label);button.type='button';
  button.onclick=()=>{activeAtlasLayer=key;show();};buttons.push([key,button]);options.append(button);
 }
 target.setAttribute('aria-live','polite');
 box.append(el('h3','Что посмотреть за 10 минут'),el('p','Выбери вопрос и начни с одной главы. Некоторые ссылки ведут к общим методам сравнения, а не к обзору региона.'),options,target);show();
 return box;
}
function renderAtlas(slug=activeRegion){
 const [id,title,,,start,end]=regionSpecs.find(r=>r[0]===slug)||regionSpecs[0];
 mountAtlasData();
 activeRegion=id;atlasReturnHash='#atlas-'+id;
 for(const node of [...$('atlas-markers').children,...$('atlas-regions').children]){
  node.setAttribute('aria-current',node.href.endsWith('#atlas-'+id)?'true':'false');
 }
 const panel=$('atlas-panel'), heading=el('h2',title), topics=el('ul',''), prereqs=el('ul','');
 heading.tabIndex=-1;
 const needed=new Set();
 for(let n=start;n<=end;n++){
  const r=byId.get('X-'+String(n).padStart(2,'0')),item=el('li','');
  item.append(topicLink(r.id,r.id+' · '+r.title),el('small',editorialLabel(r.id)));
  topics.append(item);
  for(const key of r.needs)if(d.chapters[key]&&byId.get(key).area!=='X')needed.add(key);
 }
 for(const key of needed){
  const r=byId.get(key),item=el('li','');item.append(topicLink(key,key+' · '+r.title),el('small',d.areas[r.area]));prereqs.append(item);
 }
 panel.replaceChildren(heading,atlasReadingStart(id),el('h3','Темы региона'),topics,el('h3','Что можно читать уже сейчас'),needed.size?prereqs:el('p','Связанные главы пока готовятся.'));
 return heading;
}
const eraNames={ancient:'Древние общества',medieval:'Средневековье',early:'Раннее Новое время',industrial:'Революции и индустриализация',wars:'Мировые войны и межвоенный период',modern:'Мир после 1945 года'};
const timelineSelect=$('timeline-era');
for(const [id,title] of [['','Все эпохи'],...Object.entries(eraNames)]){
 const o=el('option',title);o.value=id;timelineSelect.append(o);
}
timelineSelect.onchange=()=>renderTimeline();

let timelineReturnHash='#timeline';
const timelineHeadings=new Map(),timelineTicks=new Map(),timelineFrames=new Map();
let timelinePreview=null,timelinePreviewKey='';
function updateTimelinePreview(years=[]){
 if(!timelinePreview||!window.matchMedia?.('(min-width: 1000px)').matches)return;
 const key=years.join(',');
 if(timelinePreviewKey===key&&timelinePreview.children.length)return;
 timelinePreviewKey=key;
 timelinePreview.replaceChildren(el('h2','Карта рядом с лентой'));
 if(!years.length){
  timelinePreview.append(el('p','Для выбранного события нет привязанного картографического среза.'));
  return;
 }
 timelinePreview.append(makeHistoricalMap(years[0]));
 timelinePreview.append(el('p','Срез для контекста, а не реконструкция границ на дату события.'));
 const link=el('a',years.length>1?'Сравнить срезы в атласе':'Открыть срез в атласе');
 link.href=years.length>1?'#historical-'+years[1]+'-vs-'+years[0]:'#historical-'+years[0];
 const source=el('a','Источник данных · CShapes 2.0');source.href='https://icr.ethz.ch/data/cshapes/';
 timelinePreview.append(link,source);
}
let timelineCurrent=null,timelineFrame=0;
function selectTimelineDate(key){
 const tick=timelineTicks.get(key);
 if(!tick)return;
 updateTimelinePreview(timelineFrames.get(key));
 if(tick===timelineCurrent)return;
 timelineCurrent?.setAttribute('aria-current','false');
 timelineCurrent=tick;tick.setAttribute('aria-current','date');
 const ribbon=$('timeline-ribbon');
 if(!ribbon.getBoundingClientRect)return;
 const r=ribbon.getBoundingClientRect(),t=tick.getBoundingClientRect();
 if(t.left<r.left||t.right>r.right)ribbon.scrollLeft+=t.left-r.left-(r.width-t.width)/2;
}
function updateTimelineCursor(){
 timelineFrame=0;
 if($('timeline').hidden||!timelineHeadings.size||typeof getComputedStyle!=='function')return;
 const header=$('site-header'), ribbon=$('timeline-ribbon');
 const h=getComputedStyle(header).position==='sticky'?Math.ceil(header.getBoundingClientRect().height):0;
 const top=h+'px';
 if(ribbon.style.getPropertyValue('--timeline-top')!==top)ribbon.style.setProperty('--timeline-top',top);
 const height=Math.ceil(ribbon.getBoundingClientRect().height)+'px';
 if($('timeline').style.getPropertyValue('--timeline-offset')!=='calc('+top+' + '+height+')')$('timeline').style.setProperty('--timeline-offset','calc('+top+' + '+height+')');
 let last;
 const probe=Math.max(h,ribbon.getBoundingClientRect().bottom)+22;
 for(const [key,heading] of timelineHeadings){
  if(last&&heading.getBoundingClientRect().top>probe)break;
  last=key;
 }
 if(last)selectTimelineDate(last);
}
function scheduleTimelineCursor(){
 if(!$('timeline').hidden&&!timelineFrame&&typeof requestAnimationFrame==='function')timelineFrame=requestAnimationFrame(updateTimelineCursor);
}
window.addEventListener('scroll',scheduleTimelineCursor,{passive:true});
window.addEventListener('resize',scheduleTimelineCursor);
function timelineKey(event){return event.chapter+'-'+String(event.year).replace(/^-/,'m');}
function mapFramesFor(event){
 if(event.chapter==='H-29')return [1914,1924];
 if(event.chapter==='H-32')return [1950];
 if(event.chapter==='H-34'&&event.year===1955)return [1950];
 if(event.chapter==='H-36')return [1993];
 return [];
}
function focusTimelineEvent(event){
 const heading=timelineHeadings.get(timelineKey(event));
 selectTimelineDate(timelineKey(event));heading?.focus({preventScroll:true});heading?.scrollIntoView({block:'start'});
}
function renderTimeline(){
 const events=d.timeline.filter(e=>!timelineSelect.value||e.era===timelineSelect.value);
 const list=$('timeline-events'), ribbon=$('timeline-ribbon');
 if(!timelinePreview&&list.before){
  const grid=el('div',''), aside=el('aside','');
  grid.className='timeline-layout';aside.className='timeline-preview';aside.setAttribute('aria-label','Историческая карта');
  list.before(grid);grid.append(list,aside);timelinePreview=aside;
 }
 list.replaceChildren();ribbon.replaceChildren();timelineHeadings.clear();timelineTicks.clear();timelineFrames.clear();timelineCurrent=null;ribbon.scrollLeft=0;
 $('timeline-count').textContent='Событий: '+events.length;
 for(const e of events){
  const item=el('li',''), meta=el('span',e.date), body=el('div',''), nav=el('div','');
  const id='timeline-event-'+timelineKey(e), heading=el('h2',e.event);
  heading.tabIndex=-1;item.id=id;timelineHeadings.set(timelineKey(e),heading);
  const jump=el('button',e.date);jump.type='button';jump.setAttribute('aria-label',e.date+' · '+e.event);
  jump.onclick=()=>focusTimelineEvent(e);ribbon.append(jump);timelineTicks.set(timelineKey(e),jump);
  meta.className='timeline-date';nav.className='timeline-links';
  const ref=el('a','Источник');ref.href='#source-'+e.source;
  const chapter=topicLink(e.chapter,'Читать '+e.chapter);
  chapter.onclick=()=>{timelineReturnHash='#'+id;};
  nav.append(chapter,ref);
  const frames=mapFramesFor(e);timelineFrames.set(timelineKey(e),frames);
  for(const year of frames){
   const map=el('a','Карта для контекста · 1 января '+year);
   map.className='timeline-map-link';map.href='#historical-'+year;nav.append(map);
  }
  body.append(el('small',eraNames[e.era]),heading,nav);
  item.append(meta,body);list.append(item);
 }
 if(events.length)selectTimelineDate(timelineKey(events[0]));
 scheduleTimelineCursor();
}
const termsById=new Map(d.terms.map(t=>[t.id,t]));
let glossaryDetailMap=null, glossaryView=0;
function glossaryDetails(){
 if(!glossaryDetailMap)glossaryDetailMap=new Map((window.ENCYCLOPEDIA_DATA.glossary||[]).map(t=>[t.id,t]));
 return glossaryDetailMap;
}
const glossarySearch=$('glossary-query'), glossaryArea=$('glossary-area');
let glossaryLimit=24;
for(const name of ['',...new Set(d.terms.map(t=>t.area))]){
 const o=el('option',name||'Все области');o.value=name;glossaryArea.append(o);
}
function glossaryCard(t){
 const card=el('article',''), heading=el('h2',t.title);
 const link=el('a','Ссылка на термин');link.href='#term-'+t.id;
 card.id='term-'+t.id;card.className='glossary-card';heading.tabIndex=-1;
 card.append(el('small',t.id+' · '+t.area+' · Черновик'),heading,el('p',t.en),el('p',t.definition),el('strong','Пример употребления'),el('p',t.example),link);
 for(const id of t.chapters)card.append(topicLink(id));
 return {card,heading};
}
function renderGlossary(id){
 const list=$('glossary-list'), selected=termsById.get(id), view=++glossaryView;
 list.replaceChildren();
 if(!window.ENCYCLOPEDIA_DATA.glossary){
  $('glossary-more').hidden=true;$('glossary-count').textContent='';
  awaitPayload('glossary',list,()=>renderGlossary(id),()=>currentMode==='glossary'&&view===glossaryView);
  return;
 }
 const details=glossaryDetails();
 if(selected){
  const back=el('a','← Все термины');back.href='#glossary';
  const {card,heading}=glossaryCard(details.get(selected.id));
  list.append(back,card);$('glossary-more').hidden=true;$('glossary-count').textContent='Карточка термина';
  heading.focus();return;
 }
 const words=norm(glossarySearch.value.trim()).split(/\s+/).filter(Boolean);
 const matches=d.terms.filter(t=>(!glossaryArea.value||t.area===glossaryArea.value)&&searchRank(t.id+' '+t.title+' '+t.en,words)>=0);
 const start=list.children.length;
 for(const t of matches.slice(0,glossaryLimit))list.append(glossaryCard(details.get(t.id)).card);
 $('glossary-count').textContent='Показано '+Math.min(glossaryLimit,matches.length)+' из '+matches.length;
 $('glossary-more').hidden=glossaryLimit>=matches.length;
}
function resetGlossaryResults(){
 if(location.hash.startsWith('#term-'))history.replaceState(null,'','#glossary');
 glossaryLimit=24;renderGlossary();
}
glossarySearch.addEventListener('input',resetGlossaryResults);
glossaryArea.onchange=resetGlossaryResults;
$('glossary-more').onclick=()=>{
 const index=glossaryLimit;glossaryLimit+=24;renderGlossary();
 $('glossary-list').children[index]?.children[1].focus();
};
const libraryQuery=$('library-query'), libraryBlock=$('library-block');
let libraryLimit=24, currentBook='', libraryFiltersReady=false;
function prepareLibraryFilters(books){
 if(libraryFiltersReady)return;
 for(const name of ['',...new Set(books.flatMap(b=>b.blocks))]){
  const option=el('option',name||'Все области');option.value=name;libraryBlock.append(option);
 }
 libraryFiltersReady=true;
}
function bookCard(b, full){
 const card=el('article',''), heading=el('h2',''), open=el('a',b.title);
 card.className='library-card';heading.tabIndex=-1;
 open.href='#book-'+b.id;heading.append(open);
 card.append(el('small',b.blocks.join(' · ')),heading);
 if(b.author)card.append(el('p',b.author));
 card.append(el('p',b.chapters.length?'Связано с главами: '+b.chapters.length:'Связи пока не размечены'));
 if(full){
  for(const note of b.notes)card.append(el('p',note));
  if(b.chapters.length){
   const chapters=el('ul',''), sources=el('ul','');
   for(const id of b.chapters){const li=el('li','');li.append(topicLink(id,id+' · '+byId.get(id).title));chapters.append(li);}
   for(const id of b.sources){
    const item=el('li','');
    item.append(sourceRef(id));
    const notes=Object.entries(b.coverage?.[id]||{});
    if(notes.length){
     const passages=el('ul','');
     for(const [chapter,note] of notes){
      const passage=el('li','');
      passage.append(topicLink(chapter,chapter),document.createTextNode(' · '+note));
      passages.append(passage);
     }
     item.append(passages);
    }
    sources.append(item);
   }
   card.append(el('h3','Где разобраны фрагменты'),chapters,el('h3','Какие издания и фрагменты использованы'),sources);
  }else card.append(el('p','Запись перенесена из программы чтения. Прямых связей с главами пока нет.'));
  const more=window.ENCYCLOPEDIA_DATA.books.filter(x=>x.author&&x.author===b.author&&x.id!==b.id);
  if(more.length){
   const list=el('ul','');
   for(const x of more){const a=el('a',x.title),li=el('li','');a.href='#book-'+x.id;li.append(a);list.append(li);}
   card.append(el('h3','Другие процитированные тексты автора'),list);
  }
 }
 return {card,heading};
}
function renderLibrary(id){
 currentBook=id||'';
 const list=$('library-list'), books=window.ENCYCLOPEDIA_DATA.books;
 if(!books){
  $('library-more').hidden=true;
  const requested=currentBook;
  awaitPayload('books',list,()=>renderLibrary(id),()=>currentMode==='library'&&currentBook===requested);
  return;
 }
 prepareLibraryFilters(books);
 const book=books.find(b=>b.id===id);
 list.replaceChildren();
 if(book){
  const back=el('a','← К списку книг');back.href='#library';
  const {card,heading}=bookCard(book,true);
  list.append(back,card);$('library-more').hidden=true;$('library-count').textContent='Карточка книги';heading.focus();return;
 }
 const words=norm(libraryQuery.value.trim()).split(/\s+/).filter(Boolean);
 const matches=books.filter(b=>(!libraryBlock.value||b.blocks.includes(libraryBlock.value))&&searchRank(b.title+' '+b.author,words)>=0);
 for(const b of matches.slice(0,libraryLimit))list.append(bookCard(b,false).card);
 $('library-count').textContent='Показано '+Math.min(libraryLimit,matches.length)+' из '+matches.length;
 const readingPlan=el('a','Исходный список чтения');
 readingPlan.href=sitePath('reading-plan.html');
 $('library-count').append(' · ',readingPlan);
 $('library-more').hidden=libraryLimit>=matches.length;
}
function resetLibrary(){
 if(location.hash.startsWith('#book-'))history.replaceState(null,'','#library');
 libraryLimit=24;renderLibrary();
}
libraryQuery.addEventListener('input',resetLibrary);
libraryBlock.onchange=resetLibrary;
$('library-more').onclick=()=>{const index=libraryLimit;libraryLimit+=24;renderLibrary();$('library-list').children[index]?.children[1].focus();};
const debateById=new Map(d.debates.map(x=>[x.id,x]));
const debateByChapter=new Map(d.debates.map(x=>[x.chapter,x.id]));
let currentDebate=d.debates[0].id;
const debateChoices=new Map();
for(const d of debateById.values()){
 const a=el('a',d.question);a.href='#debate-'+d.id;$('debate-list').append(a);
}
function fullDebate(index){
 return index.versions?index:window.ENCYCLOPEDIA_DATA.debates?.find(debate=>debate.id===index.id);
}
function renderDebate(id=currentDebate){
 const debate=debateById.get(id)||d.debates[0];
 currentDebate=debate.id;
 for(const a of $('debate-list').children)a.setAttribute('aria-current',a.href.endsWith('#debate-'+currentDebate)?'true':'false');
 const host=$('debate-panel'), title=el('h2',debate.question);
 title.tabIndex=-1;
 const body=el('div',''), lesson=topicLink(debate.chapter,'Читать главу '+debate.chapter+' →');
 host.replaceChildren(title,lesson,body);
 const mount=()=>{
  const details=fullDebate(debate);
  if(!details){awaitPayload('debates',body,mount,()=>currentMode==='debates'&&currentDebate===debate.id&&body.isConnected);return;}
  host.replaceChildren(title,lesson,...debateComparison(details));
 };
 mount();
 return title;
}
function debateComparison(debate){
 const controls=el('div',''), compare=el('div','');
 controls.className='debate-controls';compare.className='debate-compare';
 const current=debateChoices.get(debate.id)||[0,1];
 debateChoices.set(debate.id,current);
 const selects=['Первая версия','Вторая версия'].map((name,col)=>{
  const label=el('label',name), select=el('select','');
  for(const [i,v] of debate.versions.entries()){const o=el('option',v.name);o.value=String(i);select.append(o);}
  select.value=String(current[col]);
  label.append(select);controls.append(label);return select;
 });
 function update(){
  compare.replaceChildren();
  for(const index of current){
   const v=debate.versions[index], card=el('article','');
   card.className='debate-version';
   card.append(el('h3',v.name),el('p',v.claim),el('h4','Что объясняет'),el('p',v.helps),el('h4','Границы объяснения'),el('p',v.limit));
   for(const id of v.sources){
    card.append(sourceRef(id));
   }
   compare.append(card);
  }
 }
 for(const [col,select] of selects.entries())select.onchange=()=>{
  const next=Number(select.value), other=1-col;
  if(next===current[other]){current[other]=current[col];selects[other].value=String(current[other]);}
  current[col]=next;update();
 };
 const practice=el('details','');practice.className='lesson-evidence debate-practice';
 practice.append(el('summary','Сверить своё рассуждение'),el('p',debate.hint));
 update();
 return [controls,compare,el('h3','Проверь на примере'),el('p',debate.test),practice];
}
const historicalYears=[
 {year:1914,id:'H-29',note:'До начала Первой мировой войны. Сравни, где проходят границы Австро-Венгрии и Германии.'},
 {year:1924,id:'H-29',note:'После войны на карте уже видны Польша и Чехословакия, а Австро-Венгрии больше нет.'},
 {year:1950,id:'H-34',note:'На карте видны два немецких государства. Сравни с картой до мировых войн.'},
 {year:1993,id:'H-36',note:'После распада СССР на карте появились отдельные государства на территории бывшего Союза. Чехия и Словакия показаны отдельными территориями.'},
];
const historicalDetails=$('historical-atlas'), historicalInput=$('historical-year');
function makeHistoricalMap(year){
 const figure=el('figure',''), img=el('img','');
 img.src=sitePath('assets/atlas-europe-'+year+'.svg');img.width=744;img.height=468;
 img.alt='Карта границ Европы на 1 января '+year+' года по набору CShapes 2.0';
 figure.append(img,el('figcaption','1 января '+year));return figure;
}
function renderHistorical(){
 const frame=historicalYears[Number(historicalInput.value)]||historicalYears[0], maps=$('historical-maps');
 $('historical-date').textContent='1 января '+frame.year;
 historicalInput.setAttribute('aria-valuetext','1 января '+frame.year);
 maps.replaceChildren();
 const enabled=$('historical-compare').checked, choice=$('historical-compare-year');
 const alternatives=historicalYears.filter(f=>f.year!==frame.year);
 const baseline=alternatives.find(f=>f.year===Number(choice.value))||alternatives[0];
 choice.replaceChildren(...alternatives.map(f=>{const option=el('option',String(f.year));option.value=String(f.year);return option;}));
 choice.value=String(baseline.year);$('historical-compare-label').hidden=!enabled;
 if(enabled)maps.append(makeHistoricalMap(baseline.year));
 maps.append(makeHistoricalMap(frame.year));
 $('historical-note').textContent=frame.year+' · '+frame.note;
 const prior=$('historical-compare-note');prior.hidden=!enabled;prior.textContent=baseline.year+' · '+baseline.note;
 const a=el('a',enabled?'Ссылка на это сравнение':'Ссылка на этот срез');a.href='#historical-'+frame.year+(enabled?'-vs-'+baseline.year:'');
 const lesson=topicLink(frame.id,'Связанная глава '+frame.id+' →');lesson.onclick=()=>{atlasReturnHash=a.hash||'#historical-'+frame.year;};
 $('historical-links').replaceChildren(lesson,a);
 const matches=d.timeline.filter(event=>mapFramesFor(event).includes(frame.year));
 for(const matching of matches){
  const onTimeline=el('a','Событие для контекста · '+matching.date);onTimeline.href='#timeline-event-'+timelineKey(matching);
  $('historical-links').append(onTimeline);
 }

}
historicalDetails.ontoggle=()=>{if(historicalDetails.open)renderHistorical();};
historicalInput.addEventListener('input',renderHistorical);
$('historical-compare').onchange=renderHistorical;
$('historical-compare-year').onchange=renderHistorical;
const peopleById=new Map(d.people.map(p=>[p.id,p]));
const peopleLink=p=>{const a=el('a',p.name);a.href='#person-'+p.id;return a;};
let selectedPerson='';
function renderPeople(id){
 const host=$('people-list'), requested=peopleById.get(id)?.id||'';
 selectedPerson=requested;
 const details=window.ENCYCLOPEDIA_DATA.people;
 if(d.payloads.people&&!details){
  awaitPayload('people',host,()=>renderPeople(id),()=>currentMode==='people'&&selectedPerson===requested);
  return;
 }
 const people=details||d.people;
 const p=people.find(person=>person.id===requested);
 host.replaceChildren();
 if(!p){
  const grid=el('div','');grid.className='people-grid';
  for(const person of people){
   const card=el('article',''), heading=el('h2','');heading.append(peopleLink(person));
   card.append(el('small',person.area),heading,el('p',person.idea));grid.append(card);
  }
  host.append(grid);return;
 }
 const back=el('a','← Все мыслители');back.href='#people';
 const card=el('article',''), heading=el('h2',p.name);heading.tabIndex=-1;
 card.className='person-card';card.append(el('small',p.area),heading,el('p',p.idea),el('h3','Важное различие'),el('p',p.distinction));
 const chapters=el('ul',''), refs=el('ul','');
 for(const id of p.chapters){const item=el('li','');item.append(topicLink(id,id+' · '+byId.get(id).title));chapters.append(item);}
 for(const key of p.sources){
  const li=el('li','');li.append(sourceRef(key));refs.append(li);
 }
 card.append(el('h3','В каких главах читать'),chapters,el('h3','Источники'),refs);
 const bookLinks=el('div','');
 card.append(bookLinks);
 const showBooks=()=>{
  const books=window.ENCYCLOPEDIA_DATA.books.filter(b=>b.author===p.name);
  if(!books.length)return;
  const list=el('ul','');
  for(const b of books){const li=el('li',''),a=el('a',b.title);a.href='#book-'+b.id;li.append(a);list.append(li);}
  bookLinks.append(el('h3','Тексты в библиотеке'),list);
 };
 if(window.ENCYCLOPEDIA_DATA.books)showBooks();else loadPayload('books').then(showBooks,()=>{});
 if(p.debate){const debate=el('a','Сравнить с другими подходами →');debate.href='#debate-'+p.debate;card.append(debate);}
 host.append(back,card);heading.focus();
}
function chapter(initial=false){
 const personMatch=location.hash.match(/^#person-([a-z-]+)$/);
 if(personMatch&&peopleById.has(personMatch[1])){mode('people');renderPeople(personMatch[1]);return;}
 if(location.hash==='#people'){mode('people');renderPeople();$('people-title').focus();return;}
 const historyMap=location.hash.match(/^#historical-(1914|1924|1950|1993)(?:-vs-(1914|1924|1950|1993))?$/);
 if(historyMap){
  mode('atlas');renderAtlas();
  historicalInput.value=String(historicalYears.findIndex(f=>f.year===Number(historyMap[1])));
  $('historical-compare').checked=!!historyMap[2]&&historyMap[2]!==historyMap[1];
  if(historyMap[2]){const select=$('historical-compare-year');const option=el('option',historyMap[2]);option.value=historyMap[2];select.replaceChildren(option);select.value=historyMap[2];}
  historicalDetails.open=true;renderHistorical();historicalDetails.scrollIntoView();
  historicalDetails.children[0]?.focus({preventScroll:true});return;
 }
 const debateMatch=location.hash.match(/^#debate-([a-z-]+)$/);
 if(debateMatch&&debateById.has(debateMatch[1])){mode('debates');renderDebate(debateMatch[1]).focus();return;}
 if(location.hash==='#debates'){mode('debates');renderDebate();$('debates-title').focus();return;}
 const bookMatch=location.hash.match(/^#book-([0-9a-f]{12})$/);
 if(bookMatch){mode('library');renderLibrary(bookMatch[1]);return;}
 if(location.hash==='#library'){mode('library');renderLibrary();$('library-title').focus();return;}
 const termMatch=location.hash.match(/^#term-(T-\d+)$/);
 if(termMatch&&termsById.has(termMatch[1])){mode('glossary');renderGlossary(termMatch[1]);return;}
 if(location.hash==='#glossary'){mode('glossary');renderGlossary();$('glossary-title').focus();return;}
 const timelineEvent=location.hash.startsWith('#timeline-event-')&&d.timeline.find(event=>'#timeline-event-'+timelineKey(event)===location.hash);
 if(location.hash==='#timeline'||timelineEvent){
  if(timelineEvent&&timelineSelect.value&&timelineSelect.value!==timelineEvent.era)timelineSelect.value='';
  timelineReturnHash=location.hash;mode('timeline');renderTimeline();
  if(timelineEvent)focusTimelineEvent(timelineEvent);else $('timeline-title').focus();
  return;
 }
 const atlasMatch=location.hash.match(/^#atlas(?:-([a-z-]+))?$/);
 if(atlasMatch){mode('atlas');const heading=renderAtlas(atlasMatch[1]);const target=atlasMatch[1]?heading:$('atlas-title');target.focus({preventScroll:true});target.scrollIntoView();return;}
 if(location.hash==='#progress'){mode('progress');renderProgress();$('progress-title').focus();return;}
 const shortPractice=location.hash==='#practice-today';
 const reviewChapter=location.hash.match(/^#practice-([A-Z]-\d+)$/)?.[1];
 if(shortPractice||location.hash==='#practice'||reviewChapter&&cardChapters.has(reviewChapter)){
  reviewSession=shortPractice?(reviewSession||new Set()):null;
  prepareReviewSelect();reviewSelect.value=reviewChapter||'';mode('practice');renderPractice();$('practice-title').focus();return;
 }
 const areaGraph=location.hash.match(/^#graph-area-([A-Z])$/)?.[1];
 if(areaGraph&&Object.hasOwn(d.areas,areaGraph)){
  $('graph-area').value=areaGraph;$('graph-state').value='';$('graph-step').value='';
  mode('graph');$('graph-overview').onclick();$('graph-title').focus({preventScroll:true});$('graph').scrollIntoView();return;
 }
 const graphMatch=location.hash.match(/^#graph(?:-([A-Z]-\d+))?$/);
 if(graphMatch){
  const id=graphMatch[1];
  if(id&&byId.has(id)&&id!==graphId){
   const target=byId.get(id), area=$('graph-area'), state=$('graph-state'), step=$('graph-step');
   if(area.value&&area.value!==target.area)area.value='';
   if(state.value&&!matchesGraphState(target,state.value))state.value='';
   if(step.value&&step.value!==stepOf(target))step.value='';
  }
  mode('graph');renderGraph(id);$('graph-title').focus({preventScroll:true});$('graph').scrollIntoView();return;
 }
 if(location.hash==='#sources'){sourceLimit=24;$('source-query').value='';mode('sources');renderSources();$('sources-title').focus();return;}
 if(location.hash.startsWith('#source-')){
  const id=location.hash.slice('#source-'.length);
  mode('sources');renderSources(id);return;
 }
 const code=location.hash.match(/^#area-([A-Z])$/)?.[1]||(!location.hash&&directArea());
 if(code&&Object.hasOwn(d.areas,code)){renderArea(code,initial!==true);return;}
 if(!location.hash&&currentMode==='area-detail'){mode('catalogue');$('area-map').scrollIntoView();return;}
 const week=location.hash.match(/^#week-([1-9]|1[0-2])$/)?.[1];
 if(week){mode('route');lastWeek=Number(week);const target=weekRows.get(lastWeek).card;target.focus({preventScroll:true});target.scrollIntoView();return;}
 if(location.hash==='#route'){mode('route');lastWeek=0;$('route-title').focus({preventScroll:true});$('route').scrollIntoView();return;}
 const r=byId.get(location.hash.slice(1)||directChapter());
 if(!r){if(currentMode==='chapter')mode(returnMode);return;}
 if(currentMode!=='chapter')returnMode=currentMode;
 const ready=!!d.chapters[r.id], view=++lessonView;
 savePosition();currentPosition=null;renderedLesson='';focusBlocks=[];focusedBlock=null;outlineStops=[];outlineCurrent=null;
 const staticReader=$('chapter').dataset.staticReader!==undefined&&directChapter()===r.id;
 foldReaderOutline();
 $('reader-outline-toggle').disabled=true;
 if(!staticReader)$('reader-outline-toggle').hidden=true;
 active=r.id; mode('chapter');applyFocus();
 if(ready){latest=r.id;try{writePersonal({'eg-latest':latest});}catch{}updateContinue();}
 $('status').textContent=[r.id,d.areas[r.area],r.step,r.extra?'Личная глава':''].filter(Boolean).join(' · ');
 setupEvidence(r);
 $('chapter').setAttribute('style','--subject:'+accent[r.area]);
 const context=$('chapter-context');
 const graphLink=el('a','Связи на графе');graphLink.href='#graph-'+r.id;
 context.replaceChildren(el('strong','В маршруте'),linkedText(r.needs.length?'Нужно до: '+r.needs.join(', '):'Можно начать сразу'));
 const areaRows=d.records.filter(item=>item.area===r.area),i=areaRows.findIndex(item=>item.id===r.id);
 const following=Object.hasOwn(r,'readerNext')?byId.get(r.readerNext):areaRows[i+1];
 for(const [label,neighbor,key] of [['Предыдущая тема в области',areaRows[i-1],'lesson-prev'],['Следующий урок по маршруту',following,'lesson-next']]){
  const link=$(key);
  link.hidden=!neighbor;
  if(neighbor){context.append(el('small',label),topicLink(neighbor.id));link.href='#'+neighbor.id;link.setAttribute('aria-label',label+' · '+neighbor.title);}
 }
 context.append(graphLink);
 const people=d.people.filter(p=>p.chapters.includes(r.id));
 if(people.length){
  const panel=el('details',''), list=el('ul','');panel.className='chapter-people';
  for(const person of people){const li=el('li','');li.append(peopleLink(person));list.append(li);}
  panel.append(el('summary','Мыслители · '+people.length),list);context.append(panel);
 }
 if(debateByChapter.has(r.id)){
  const debateLink=el('a','Сравнить объяснения →');debateLink.href='#debate-'+debateByChapter.get(r.id);context.append(debateLink);
 }
 $('chapter-title').textContent=r.title;
 $('reader-home-breadcrumb').href=sitePath('./');
 const areaCrumb=$('reader-area-breadcrumb');
 areaCrumb.href=sitePath('area/'+r.area+'.html');
 areaCrumb.hidden=false;areaCrumb.textContent=d.areas[r.area];

 const readingTime=$('lesson-reading-time');
 readingTime.hidden=!r.minutes;
 readingTime.textContent=r.minutes?'около '+r.minutes+' мин без практики':'';
 $('lesson-permalink').href=sitePath('read/'+r.id+'.html');
 $('read').hidden=!ready;
 $('reader-tools').hidden=!ready;
 $('reader-dock').hidden=!ready;
 const reviewCount=d.reviewCounts[r.id]||0;
 $('lesson-review').hidden=!ready||!reviewCount;
 $('lesson-review-count').textContent='Карточек в главе: '+reviewCount+'. Тренажёр покажет те, чей срок повторения уже наступил.';
 $('lesson-review-link').href='#practice-'+r.id;
 $('reader-progress').hidden=!ready;
 $('reader-progress').value=0;
 closeNote();
 showBookmark();
 $('note-text').value=reader[active]?.note||'';
 $('note-applied').checked=!!reader[active]?.applied;
 $('note-status').textContent='Хранится только в этом браузере.';
 const outline=$('chapter-outline');
 outline.replaceChildren();
 $('offline-status').textContent='';
 outline.hidden=true;
 $('back').textContent='← Назад';
 $('read').textContent=read[active]?'Прочитано ✓':'Отметить прочитанным';
 delete $('chapter').dataset.staticReader;
 if(!staticReader)$('chapter').scrollIntoView();
 const reading=$('reading');
 if(!ready){
  $('status').textContent=r.id+' · В ПЛАНЕ';
  reading.replaceChildren(el('p','Эта глава ещё не написана.'));
  if(r.needs.length)reading.append(linkedText('Нужно до: '+r.needs.join(', ')));
  return;
 }
 const current=()=>view===lessonView&&currentMode==='chapter'&&active===r.id;
 const show=async text=>{
  if(!current())return;
  const retryFocused=retry&&document.activeElement===retry;
  // The direct page already painted its opening paragraph. Keep that node
  // when its rendered content is identical, and hydrate the rest around it.
  const openingNode=staticReader?reading.firstElementChild:null;
  if(openingNode?.tagName==='P'){
   const content=document.createDocumentFragment();
   if(!await renderReadingInBatches(text,content,outline,current))return;
   const fullOpening=content.firstElementChild;
   if(fullOpening?.tagName==='P'&&openingNode.isEqualNode(fullOpening)){
    fullOpening.remove();
    while(openingNode.nextSibling)openingNode.nextSibling.remove();
    reading.append(content);
   }else reading.replaceChildren(content);
  }else renderReading(text,reading,outline);
  renderedLesson=r.id;
  if(retryFocused)$('chapter-title').focus({preventScroll:true});
  focusBlocks=reading.querySelectorAll?[...reading.querySelectorAll(':scope > p,:scope > .sidenote-row > p')]:[];
  outline.hidden=outline.children.length<2;
  $('reader-outline-toggle').hidden=outline.hidden;$('reader-outline-toggle').disabled=outline.hidden;
  $('read').hidden=false;
  restoreReaderPosition(reading,positions[r.id]);
  scheduleMeasure();
  if(typeof navigator!=='undefined')prepareOffline();
 };
 let notice=null, message=null, retry=null, retrying=false;
 const start=()=>{
  if(retrying)return;
  retrying=true;
  if(notice){
   message.textContent='Загружаю полную главу…';
   retry.setAttribute('aria-disabled','true');
  }else if(!staticReader)reading.replaceChildren(el('p','Загружаю главу…'));
  loadLesson(r.id).then(show,()=>{
   retrying=false;
   if(!current())return;
   if(!notice){
    notice=el('div','');notice.className='reader-load-notice';
    message=el('p','');message.setAttribute('role','status');
    retry=el('button','Попробовать ещё раз');retry.type='button';retry.onclick=start;
    const reopen=el('a','Открыть страницу главы заново');
    reopen.href=sitePath('read/'+r.id+'.html?reopen='+Date.now());
    notice.append(message,retry,reopen);
    if(staticReader)reading.append(notice);else reading.replaceChildren(notice);
   }
   message.textContent='Полная глава не загрузилась. Попробуй снова, когда появится соединение.';
   retry.removeAttribute('aria-disabled');
  });
 };
 if(typeof window.LESSONS[r.id]==='string')show(window.LESSONS[r.id]);
 else{$('read').hidden=true;start();}
}
function buildCatalogueNavigation(){
 for(const [id,title] of [['','Все области'],...Object.entries(d.areas)]){
  const b=el('button',title); b.setAttribute('aria-pressed',String(!id));
  b.onclick=()=>{area=id;topicLimit=24;for(const x of $('areas').children)x.setAttribute('aria-pressed',String(x===b));render();};$('areas').append(b);
 }
 const map=$('area-map');
 if(!map.children.length){
  for(const [id,title] of Object.entries(d.areas)){
   const rows=d.records.filter(r=>r.area===id);
   const tile=el('a','');tile.className='area-tile';tile.dataset.area=id;
   tile.style.setProperty('--subject',accent[id]);
   tile.append(el('span',id),el('strong',title),el('small',rows.filter(r=>d.chapters[r.id]).length+' / '+rows.length+' глав'));
   map.append(tile);
  }
 }
 for(const tile of map.children){
  tile.href=sitePath('area/'+tile.dataset.area+'.html');
  tile.onclick=e=>{
   if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
   e.preventDefault();openAreaFromTile(tile.dataset.area,tile);
  };
 }
}
const routeIds=text=>[...new Set(text.match(/[A-Z]-\d+/g)||[])].filter(id=>byId.has(id));
const routeWeeks=d.weeks.map(w=>({...w,mainIds:routeIds(w.main),optionalIds:routeIds(w.parallel)}));
const coreRoute=[...new Set(routeWeeks.flatMap(w=>w.mainIds))];
const weekRows=new Map();
let lastWeek=0;
function buildRoute(){
 if(weekRows.size)return;
 for(const w of routeWeeks){
 const card=el('article',''), number=el('a',String(w.week)), badge=el('small','');
 const main=w.mainIds, optional=w.optionalIds;
 card.id='week-'+w.week;card.tabIndex=-1;card.className='route-week';
 number.href='#'+card.id;number.setAttribute('aria-label','Неделя '+w.week);
 $('route-jumps').append(number);
 const heading=el('h2',w.week===12?'Неделя 12 · Итоговая работа':'Неделя '+w.week);
 const title=el('div','');title.className='route-week-head';title.append(heading,badge);card.append(title);
 const links=[];
 for(const [label,ids] of [['Основные главы',main],['Дополнительные главы',optional]]){
  if(!ids.length)continue;
  const list=el('ul','');list.className='route-lessons';
  for(const id of ids){
   const li=el('li',''), link=topicLink(id,id+' · '+byId.get(id).title), status=el('small','');
   link.onclick=()=>{lastWeek=w.week;};
   li.append(link,status);list.append(li);links.push({id,status});
  }
  card.append(el('h3',label),list);
 }
 if(w.week===10){
  card.append(linkedText('Порядок чтения: P-01 → F-15 → P-02.'));
 }else if(w.week===11){
  const preparation=el('details','');
  preparation.className='callout';
  preparation.append(el('summary','Историческая подготовка к G-01'));
  preparation.append(linkedText('Перед G-01 проверь, можешь ли объяснить связь между военными расходами, налогами и устройством государства. Если нужно, пройди главы H-06 → H-07 → H-08 → H-09 → H-10 → H-12 → H-19 в своём темпе.'));
  card.append(preparation);
 }
 card.append(el('h3','Практика'),el('p',w.practice));
 if(w.week===12){
  card.append(linkedText(w.main));
  const assessment=el('div','');assessment.className='reading-content';
  renderReading(d.assessment,assessment);card.append(assessment);
 }else if(d.payloads.weeklyPractice){
  const task=el('details',''),body=el('div','');
  task.className='callout';body.className='reading-content';
  task.append(el('summary','Открыть задание'),body);card.append(task);
  const show=()=>{
   const page=window.ENCYCLOPEDIA_DATA.weeklyPractice?.[w.week-1];
   if(typeof page==='string'){
    renderReading(page,body);task.ontoggle=null;
   }else awaitPayload('weeklyPractice',body,show,()=>task.open);
  };
  task.ontoggle=()=>{if(task.open)show();};
 }
 $('weeks').append(card);weekRows.set(w.week,{card,number,badge,main,links});
}
}
function updateRoute(){
 const core=coreRoute, done=core.filter(id=>read[id]).length;
 const current=routeWeeks.find(w=>w.mainIds.some(id=>!read[id]))||routeWeeks.at(-1);
 const activeWeek=current.week, next=current.mainIds.find(id=>!read[id]&&d.chapters[id]);
 $('today-week').textContent='Неделя '+activeWeek+' из 12';
 $('today-route-progress').textContent=done+' из '+core.length+' основных глав прочитано';
 $('today-route-next').href='#week-'+activeWeek;
 $('route-label').textContent=done+' из '+core.length+' основных глав прочитано';
 $('route-progress').max=core.length;$('route-progress').value=done;
 $('route-next').href=next?'#'+next:'#week-'+activeWeek;
 $('route-next').onclick=()=>{lastWeek=activeWeek;};
 $('route-next').textContent=next?'Читать дальше · '+next:activeWeek===12?'К итоговой работе':'К текущей неделе';
 for(const [n,w] of weekRows){
  const count=w.main.filter(id=>read[id]).length;
  w.badge.textContent=n===12?'Итоговая практика':count+' / '+w.main.length+' прочитано';
  w.card.setAttribute('data-current',String(n===activeWeek));
  w.number.setAttribute('aria-current',n===activeWeek?'step':'false');
  for(const {id,status} of w.links)status.textContent=read[id]?'Прочитано':d.chapters[id]?'К чтению':'В плане';
 }
}
updateRoute();
let sourceLimit=24;
function renderSources(selected){
 const host=$('source-list'), sources=window.ENCYCLOPEDIA_DATA.sources;
 const query=$('source-query'), count=$('source-count'), more=$('source-more');
 $('source-all').hidden=!selected;
 if(!sources){
  count.textContent='';more.hidden=true;
  awaitPayload('sources',host,()=>renderSources(selected),()=>currentMode==='sources'&&(!selected||location.hash==='#source-'+selected));
  return;
 }
 const words=norm((query.value||'').trim()).split(/\s+/).filter(Boolean);
 const exactChapter=words.length===1&&/^[a-z]-\d+$/.test(words[0])?words[0].toUpperCase():'';
 const matching=selected?[sourcesById().get(selected)].filter(Boolean):sources.filter(source=>exactChapter
  ?Object.hasOwn(source.coverage,exactChapter)
  :!words.length||searchRank([source.title,source.id,source.kind,...Object.keys(source.coverage)].join(' '),words)>=0);
 const visible=matching.slice(0,sourceLimit);
 host.replaceChildren();
 for(const source of visible){
  const row=el('article','');row.id='source-'+source.id;row.tabIndex=-1;
  const link=el('a',source.title);link.href=source.url;
  const heading=el('h2','');heading.append(link);
  row.append(el('small',source.kind),heading);
  for(const [chapter,note] of Object.entries(source.coverage)){
   const use=el('p','');use.append(topicLink(chapter),document.createTextNode(' · '+note));row.append(use);
  }
  host.append(row);
  if(selected){row.focus({preventScroll:true});row.scrollIntoView();}
 }
 count.textContent=matching.length?'Показано '+visible.length+' из '+matching.length:selected?'Источник не найден.':'Совпадений нет.';
 more.hidden=visible.length>=matching.length;
}
$('source-query').oninput=()=>{
 sourceLimit=24;
 history.replaceState(null,'',homePath()+'#sources');
 renderSources();
};
$('source-more').onclick=()=>{sourceLimit+=24;renderSources();};
const DAY=86400000, RETRY=600000, MAX_REVIEW_DAYS=36500;
const gradeValues=[2,3,4,5];
function gradeReview(previous, grade, now){
 // The original SM-2 repeats grades below four in the same session.
 // Here they re-enter the queue after ten minutes so other due cards can come first.
 const oldEase=Number.isFinite(previous?.ease)?previous.ease:2.5;
 const oldDays=Number.isInteger(previous?.days)?previous.days:0;
 const oldReps=Number.isInteger(previous?.reps)?previous.reps:oldDays>=6?2:oldDays>0?1:0;
 if(grade<3)return {days:0,due:now+RETRY,reps:0,ease:oldEase,pending:true};
 const ease=Math.max(1.3,Math.round((oldEase+.1-(5-grade)*(.08+(5-grade)*.02))*100)/100);
 const stays=previous?.pending&&oldDays>0&&oldReps>0;
 const reps=stays?oldReps:oldReps+1;
 const days=stays?oldDays:reps===1?1:reps===2?6:Math.min(MAX_REVIEW_DAYS,Math.ceil(oldDays*ease));
 const pending=grade===3;
 return {days,due:now+(pending?RETRY:days*DAY),reps,ease,pending};
}
const reviewKey='eg-review-v1';
let reviews={};
try {const saved=JSON.parse(localStorage.getItem(reviewKey)||'{}'); if(saved && typeof saved==='object' && !Array.isArray(saved))reviews=saved;} catch {}
const keyFor=card=>JSON.stringify([card.chapter,card.question]);
function unpackReviewHashes(encoded){
 if(Array.isArray(encoded))return encoded; // Older offline catalogues.
 if(!encoded)return [];
 let value=0;
 return encoded.split('.').map(delta=>value+=parseInt(delta,36));
}
const currentCardHashes=new Set(unpackReviewHashes(d.reviewHashes));
function hashReviewKey(key){
 let n=2166136261;
 for(let i=0;i<key.length;i++)n=Math.imul(n^key.charCodeAt(i),16777619);
 return n>>>0;
}
function reviewStatusByChapter(){
 const counts=new Map();
 for(const [key,review] of Object.entries(reviews)){
  if(!(review?.days>0)||review.pending||!currentCardHashes.has(hashReviewKey(key)))continue;
  try{const [id]=JSON.parse(key);counts.set(id,(counts.get(id)||0)+1);}catch{}
 }
 return counts;
}
function updateToday(){
 const now=Date.now();
 let learned=0,count=0;
 for(const [key,score] of Object.entries(reviews)){
  if(!score||!currentCardHashes.has(hashReviewKey(key)))continue;
  learned++;if(score.due<=now)count++;
 }
 const available=Math.max(0,currentCardHashes.size-learned),tail=count%100,n=count%10;
 const noun=tail>=11&&tail<=14?'карточек':n===1?'карточка':n>=2&&n<=4?'карточки':'карточек';
 $('today-review-count').textContent=count?count+' '+noun+' к повторению':available?'Начни с нескольких карточек':'На сегодня всё';
 $('today-review-detail').textContent=count?'Сначала вспомни, потом сверь ответ.':available?'Новые карточки можно изучать в своём темпе.':'Тренажёр покажет карточки, когда наступит срок повторения.';
 const offset=typeof Date==='function'?new Date(now).getTimezoneOffset()*60000:0;
 const index=Math.floor((now-offset)/DAY)%d.dailyCards.length;
 const prompt=d.dailyCards[index];
 $('today-question').textContent=prompt.question;$('today-answer').textContent=prompt.answer;
 const link=$('today-question-link');link.href='#'+prompt.chapter;link.textContent='К главе '+prompt.chapter+' →';
}
document.addEventListener?.('visibilitychange',()=>{if(!document.hidden)updateToday();});
const reviewSelect=$('review-chapter');
const cardChapters=new Set(Object.keys(d.reviewCounts));
$('review-export').onclick=e=>{
 const cards=window.ENCYCLOPEDIA_DATA.review;
 if(!cards)return;
 e.preventDefault();
 const cell=text=>/[\t\n\r"]/.test(text)?'"'+text.replaceAll('"','""')+'"':text;
 const headers='#separator:Tab\n#html:false\n#columns:Front\tBack\tTags\n#tags column:3\n';
 const output=headers+[...cards].sort((a,b)=>a.chapter.localeCompare(b.chapter)||a.question.localeCompare(b.question))
  .map(c=>['['+c.chapter+'] '+c.question,c.answer,'Элитный-гуманитарий::'+c.chapter].map(cell).join('\t')).join('\n')+'\n';
 const url=URL.createObjectURL(new Blob([output],{type:'text/tab-separated-values;charset=utf-8'}));
 const link=el('a','');link.href=url;link.download='review.tsv';link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
};
function prepareReviewSelect(){
 if(reviewSelect.children.length)return;
 for(const [id,title] of [['','Все главы'],...d.records.filter(r=>cardChapters.has(r.id)).map(r=>[r.id,r.id+' · '+r.title])]){
  const o=el('option',title);o.value=id;reviewSelect.append(o);
 }
}
const reviewSessionLimit=5;
let reviewSession=null;
reviewSelect.onchange=()=>{reviewSession=null;history.replaceState(null,'',homePath()+(reviewSelect.value?'#practice-'+reviewSelect.value:'#practice'));renderPractice();};
let lastReviewChapter='', showAnswer=null, marks=[], activeAnswer=null;
let reviewMode='recall', reviewDraft='', draftKey='';
for(const choice of ['recall','explain','choose'])$('review-'+choice).onchange=()=>{
 if(!$('review-'+choice).checked)return;
 reviewMode=choice;renderPractice();
};


function answerChoices(card,cards){
 const root=card.answer.trim(), seen=new Set([norm(root)]), alternatives=[];
 for(const candidate of cards){
  if(candidate.chapter!==card.chapter)continue;
  const text=candidate.answer.trim(), key=norm(text);
  if(!text||seen.has(key))continue;
  seen.add(key);alternatives.push(text);
 }
 if(!alternatives.length)return [];
 const hash=[...card.question].reduce((n,c)=>(Math.imul(n,31)+c.codePointAt(0))>>>0,0);
 const choices=[root];
 for(let i=0;i<Math.min(2,alternatives.length);i++)choices.push(alternatives[(hash+i)%alternatives.length]);
 if(hash%choices.length){const cut=hash%choices.length;return [...choices.slice(cut),...choices.slice(0,cut)];}
 return choices;
}
function reviewSwipe(face,answer,controls){
 let start=null;
 face.addEventListener('pointerdown',e=>{
  if(e.pointerType!=='touch'||!e.isPrimary||answer.hidden||e.target.closest?.('button,a,input,textarea,select,label,summary'))return;
  start={id:e.pointerId,x:e.clientX,y:e.clientY};
 });
 face.addEventListener('pointercancel',()=>{start=null;});
 face.addEventListener('pointerup',e=>{
  const origin=start;start=null;
  if(!origin||origin.id!==e.pointerId||answer.hidden)return;
  const dx=e.clientX-origin.x,dy=e.clientY-origin.y;
  if(Math.abs(dx)<64||Math.abs(dx)<Math.abs(dy)*1.6)return;
  controls.children[dx>0?2:0]?.click();
 });
}
function renderPractice(advance=false){
 prepareReviewSelect();
 lastReviewChapter=reviewSelect.value;
 $('review-scope-note').hidden=!lastReviewChapter;
 $('review-back-to-chapter').href=lastReviewChapter?'#'+lastReviewChapter:'#practice';
 const cards=window.ENCYCLOPEDIA_DATA.review;
 if(!cards){
  $('review-count').textContent='';$('review-strength').textContent='';showAnswer=null;marks=[];activeAnswer=null;
  awaitPayload('review',$('cards'),()=>renderPractice(advance),()=>currentMode==='practice');
  return;
 }
 const now=Date.now(), chapter=reviewSelect.value;
 const scope=cards.filter(c=>!chapter||c.chapter===chapter);
 const due=scope.filter(c=>!(reviews[keyFor(c)]?.due>now));
 // Overdue reviews take priority over new material.
 due.sort((a,b)=>(reviews[keyFor(a)]?.due??Infinity)-(reviews[keyFor(b)]?.due??Infinity));
 const studied=scope.filter(c=>Object.hasOwn(reviews,keyFor(c))).length;
 const solid=scope.filter(c=>reviews[keyFor(c)]?.days>=15&&!reviews[keyFor(c)].pending&&reviews[keyFor(c)].due>now).length;
 const retry=scope.filter(c=>reviews[keyFor(c)]?.pending).length;
 $('review-strength').textContent='Устойчиво (интервал от 15 дней, срок не наступил): '+solid+' · На быстром повторе: '+retry;

 const dueNew=due.filter(c=>!Object.hasOwn(reviews,keyFor(c))).length;
 const counter=$('review-count');
 counter.dataset.due=String(due.length);
 counter.textContent='Пора повторить: '+(due.length-dueNew)+' · Новых в очереди: '+dueNew+' · Уже оценено: '+studied+' / '+scope.length;
 const out=$('cards');out.replaceChildren();showAnswer=null;marks=[];activeAnswer=null;
 const sessionStatus=$('review-session-status');
 sessionStatus.hidden=!reviewSession;
 sessionStatus.textContent=reviewSession?'Короткий сеанс · '+reviewSession.size+' / '+reviewSessionLimit:'';
 const card=reviewSession?due.find(c=>!reviewSession.has(keyFor(c))):due[0];
 if(reviewSession&&(reviewSession.size>=reviewSessionLimit||!card&&reviewSession.size)){
  const finished=el('h2','Короткий сеанс завершён');finished.tabIndex=-1;
  const detail=el('p','Оценки сохранены. Можно вернуться позже или открыть полную очередь.');
  const continueLink=el('a','Открыть полную очередь →');continueLink.href='#practice';
  out.append(finished,detail,continueLink);
  if(advance)finished.focus();
  return;
 }
 if(!card){
  const next=scope.reduce((min,c)=>Math.min(min,reviews[keyFor(c)]?.due??Infinity),Infinity);
  const empty=el('p',Number.isFinite(next)?'На сейчас всё. Следующая карточка: '+new Date(next).toLocaleString('ru-RU')+'.':'Нет карточек для выбранной главы.');
  empty.tabIndex=-1;out.append(empty);if(advance)empty.focus();return;
 }
 const face=el('article','');face.className='review-flashcard';
 const question=el('h2',card.question);question.tabIndex=-1;
 const flip=el('button',revealAnswerLabel());flip.type='button';
 flip.setAttribute('aria-controls','review-answer');flip.setAttribute('aria-expanded','false');
 const answer=el('div','');answer.id='review-answer';answer.hidden=true;activeAnswer=answer;
 const controls=el('div','');controls.className='review-actions';
 let choiceGroup=null;
 showAnswer=()=>{if(choiceGroup)choiceGroup.hidden=true;answer.hidden=false;flip.setAttribute('aria-expanded','true');flip.hidden=true;controls.children[0].focus();};
 flip.onclick=showAnswer;
 for(const [index,label] of ['Не помню','С трудом','Помню','Легко'].entries()){
  const b=el('button',(index+1)+' · '+label);b.type='button';
  const next=gradeReview(reviews[keyFor(card)],gradeValues[index],now);
  const hint=el('small',next.pending?'через 10 мин':next.days===1?'через день':'через '+next.days+' дн.');
  b.append(hint);
  b.onclick=()=>{
   if(answer.hidden)return;
   const k=keyFor(card);
   draftKey='';reviewDraft='';
   reviewSession?.add(k);
   reviews[k]=gradeReview(reviews[k],gradeValues[index],Date.now());
   try {writePersonal(activityValues(2,{[reviewKey]:JSON.stringify(reviews)}));}catch{}
   updateToday();renderPractice(true);
  };
  marks.push(b);controls.append(b);
 }
 answer.append(el('h3','Пример ответа'),el('p',card.answer),controls);
 face.append(topicLink(card.chapter,'Из главы '+card.chapter+' →'),question);
 const cardKey=keyFor(card);
 let own=null;
 if(reviewMode==='explain'){
  const label=el('label','Твой ответ');
  label.className='review-own-answer';
  own=el('textarea','');own.rows=4;own.maxLength=4000;
  own.value=draftKey===cardKey?reviewDraft:'';
  own.addEventListener('input',()=>{draftKey=cardKey;reviewDraft=own.value;});
  label.append(own,el('small','Черновик не оценивается автоматически и исчезнет после оценки карточки.'));
  face.append(label);
 }

 if(reviewMode==='choose'){
  const choices=answerChoices(card,cards);
  if(choices.length){
   const group=el('fieldset',''), check=el('p','');
   group.className='review-choices';choiceGroup=group;
   group.append(el('legend','Какой ответ относится к этой карточке?'));
   check.className='review-choice-result';
   for(const text of choices){
    const button=el('button',text);button.type='button';
    button.onclick=()=>{
     check.textContent='Ты выбрал: '+text;
     group.hidden=true;showAnswer();
    };
    group.append(button);
   }
   answer.replaceChildren(check,...answer.children);face.append(group);
  }
 }
 const swipeHint=el('p','Свайп по карточке влево — «Не помню», вправо — «Помню».');
 swipeHint.className='review-swipe-hint';answer.append(swipeHint);
 reviewSwipe(face,answer,controls);
 face.append(flip,answer);

 out.append(face);if(advance)question.focus();
}
window.addEventListener('keydown',e=>{
 if(currentMode!=='practice'||!characterShortcuts.checked||document.querySelector('dialog[open]')||e.altKey||e.ctrlKey||e.metaKey||e.isComposing||e.repeat)return;
 const target=e.target;
 if(target?.isContentEditable||['INPUT','TEXTAREA','SELECT'].includes(target?.tagName))return;
 if(e.code==='Space'&&showAnswer&&!activeAnswer.hidden)return;
 if(e.code==='Space'&&showAnswer&&target?.tagName!=='A'&&target?.tagName!=='BUTTON'){e.preventDefault();showAnswer();}
 if(/^[1-4]$/.test(e.key)&&marks.length&&!activeAnswer.hidden){e.preventDefault();marks[Number(e.key)-1].click();}
});

const backupKeys={read:'eg-read',notes:readerKey,positions:positionKey,exercises:exerciseKey,reviews:reviewKey};
function makeStudyBackup(){
 return {format:'gumanitar-study',version:1,exportedAt:Date.now(),
  data:{read,notes:reader,positions,exercises:exerciseAnswers,reviews,activity}};
}
function restoreStudyBackup(backup){
 const object=o=>!!o&&typeof o==='object'&&!Array.isArray(o);
 const id=s=>typeof s==='string'&&byId.has(s);
 const text=(s,max=12000)=>typeof s==='string'&&s.length<=max;
 const exact=(value,keys)=>object(value)&&Object.keys(value).every(key=>keys.includes(key));
 const pair=(key,kind)=>{
  try{
   const p=JSON.parse(key);
   if(Array.isArray(p)&&p.length===2&&id(p[0])&&text(p[1])&&p[1].length&&JSON.stringify(p)===key)return p;
  }catch{}
  throw new Error('Некорректный ключ '+kind+'.');
 };
 if(!object(backup)||backup.format!=='gumanitar-study'||backup.version!==1||!object(backup.data)){
  throw new Error('Это не совместимая копия «Элитного гуманитария».');
 }
 const {data}=backup;
 const next={};
 const current=makeStudyBackup().data;
 let added=0, kept=0;
 for(const k of Object.keys(backupKeys)){
  if(!object(data[k]))throw new Error('Не хватает раздела данных: '+k+'.');
  next[k]={...current[k]};
  for(const [key,value] of Object.entries(data[k])){
   let valid=false;
   if(k==='read')valid=id(key)&&value===true;
   if(k==='notes')valid=id(key)&&exact(value,['note','bookmark','applied'])&&
    (value.note===undefined||text(value.note))&&(value.bookmark===undefined||typeof value.bookmark==='boolean')&&
    (value.applied===undefined||typeof value.applied==='boolean')&&(!value.applied||!!value.note?.trim());
   if(k==='positions')valid=id(key)&&((Number.isSafeInteger(value)&&value>=0)||
    (object(value)&&Number.isSafeInteger(value.offset)&&value.offset>=0&&typeof value.heading==='string'&&value.heading.length<=240&&Number.isFinite(value.fraction)&&value.fraction>=0&&value.fraction<=1));
   if(k==='exercises'){
    const [chapter,question]=pair(key,'упражнения');
    valid=exact(value,['id','question','text'])&&value.id===chapter&&value.question===question&&text(value.text)&&!!value.text.trim();
   }
   if(k==='reviews'){
    pair(key,'карточки');
    valid=exact(value,['days','due','reps','ease','pending'])&&Number.isInteger(value.days)&&value.days>=0&&value.days<=MAX_REVIEW_DAYS&&
     Number.isSafeInteger(value.due)&&value.due>=0&&(value.reps===undefined||Number.isSafeInteger(value.reps)&&value.reps>=0)&&
     (value.ease===undefined||Number.isFinite(value.ease)&&value.ease>=1.3&&value.ease<=100)&&
     (value.pending===undefined||typeof value.pending==='boolean');
   }
   if(!valid)throw new Error('Файл содержит недопустимую запись в разделе '+k+'.');
   if(Object.hasOwn(next[k],key)){kept++;continue;}
   next[k][key]=value;added++;
  }
 }
 const nextActivity={...activity};
 if(data.activity!==undefined){
  if(!object(data.activity))throw new Error('Некорректные данные журнала занятий.');
  for(const [day,bits] of Object.entries(data.activity)){
   if(!/^\d{4}-\d{2}-\d{2}$/.test(day)||!Number.isInteger(bits)||bits<1||bits>7)throw new Error('Некорректные данные журнала занятий.');
   nextActivity[day]=(nextActivity[day]||0)|bits;
  }
 }
 try{writePersonal({...Object.fromEntries(Object.entries(backupKeys).map(([kind,key])=>[key,JSON.stringify(next[kind])])),[activityKey]:JSON.stringify(nextActivity)});}
 catch{throw new Error('Браузер не смог сохранить импорт. Проверь доступное место и настройки хранения.');}
 read=next.read;reader=next.notes;positions=next.positions;exerciseAnswers=next.exercises;reviews=next.reviews;activity=nextActivity;
 render();renderSaved();updateRoute();updateToday();
 if(currentMode==='progress')renderProgress();
 return {added,kept};
}
$('backup-export').onclick=()=>{
 const json=JSON.stringify(makeStudyBackup(),null,2);
 const url=URL.createObjectURL(new Blob([json],{type:'application/json'}));
 const a=el('a','');a.href=url;a.download='gumanitar-progress.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
 $('backup-status').textContent='Копия подготовлена к скачиванию.';
};
$('backup-import').onclick=()=>$('backup-file').click();
$('backup-file').onchange=async()=>{
 const input=$('backup-file'), file=input.files?.[0], status=$('backup-status');
 if(!file)return;
 try{
  if(file.size>5*1024*1024)throw new Error('Файл больше 5 МБ и не может быть импортирован.');
  let backup;
  try{backup=JSON.parse(await file.text());}catch{throw new Error('Не удалось прочитать JSON. Выбери файл копии.');}
  const outcome=restoreStudyBackup(backup);
  status.textContent='Добавлено записей: '+outcome.added+'. Уже существовали и сохранены без замены: '+outcome.kept+'.';
 }catch(e){status.textContent=e.message;}finally{input.value='';}
};
function renderProgress(){
 renderActivity();
 const cards=window.ENCYCLOPEDIA_DATA.review;
 if(!cards){
  awaitPayload('review',$('progress-summary'),renderProgress,()=>currentMode==='progress');
  return;
 }
 const rated=new Set(), applied=new Set(), successes=new Map(), needed=new Map();
 for(const c of cards){
  const key=keyFor(c), review=reviews[key];
  needed.set(c.chapter,(needed.get(c.chapter)||0)+1);
  if(review)rated.add(c.chapter);
  if(review?.days>0&&!review.pending)successes.set(c.chapter,(successes.get(c.chapter)||0)+1);
 }
 for(const r of d.records)if(reader[r.id]?.applied&&reader[r.id]?.note)applied.add(r.id);
 const repeated=new Set([...needed].filter(([id,n])=>successes.get(id)===n).map(([id])=>id));
 const facts=rows=>[rows.filter(r=>read[r.id]).length,rows.filter(r=>repeated.has(r.id)).length,rows.filter(r=>applied.has(r.id)).length];
 const labels=['Прочитано','Повторено','Применено'];
 const summary=$('progress-summary');summary.replaceChildren();
 const totals=facts(d.records);
 const hints=['Отмеченные в уроках главы.','Все карточки главы получили положительную оценку. Начато повторение в '+rated.size+' главах.','Сохранённые в заметках работы.'];
 for(const [i,label] of labels.entries()){
  const item=el('section','');item.append(el('h2',label),el('strong',String(totals[i])),el('p',hints[i]));summary.append(item);
 }
 const areas=$('progress-areas');areas.replaceChildren();
 for(const [code,label] of Object.entries(d.areas)){
  const rows=d.records.filter(r=>r.area===code), [r,c,a]=facts(rows), item=el('section',''), link=el('a',label), bar=el('progress','');
  link.href='#area-'+code;bar.max=rows.length;bar.value=r;
  bar.setAttribute('aria-label',label+': прочитано '+r+' из '+rows.length);
  item.setAttribute('style','--subject:'+accent[code]);
  const ring=el('span',Math.round(r/rows.length*100)+'%');
  ring.className='area-progress-ring';ring.setAttribute('aria-hidden','true');
  ring.setAttribute('style','--completion:'+Math.round(r/rows.length*100)+'%');
  item.className='area-progress-tile';bar.className='sr';
  item.append(ring,link,bar,el('small',r+' / '+rows.length+' прочитано · '+c+' повторено · '+a+' применено'));areas.append(item);
 }
 const journal=$('progress-journal');journal.replaceChildren();
 const answerRows=Object.values(exerciseAnswers).filter(a=>a&&d.chapters[a.id]&&typeof a.text==='string'&&typeof a.question==='string');
 if(applied.size)journal.append(el('h3','Работы по главам'));
 for(const r of d.records.filter(r=>applied.has(r.id))){
  const item=el('article',''), excerpt=reader[r.id].note;
  item.append(topicLink(r.id,r.id+' · '+r.title),el('p',excerpt.length>260?excerpt.slice(0,260)+'…':excerpt));journal.append(item);
 }
 if(answerRows.length){
  const answers=el('details','');answers.className='journal-exercises';
  answers.append(el('summary','Ответы к упражнениям · '+answerRows.length));
  for(const row of answerRows){
   const item=el('article',''), r=byId.get(row.id);
   item.append(topicLink(r.id,r.id+' · '+r.title),el('p',row.question),el('p',row.text));answers.append(item);
  }
  journal.append(answers);
 }
 if(!applied.size&&!answerRows.length)journal.append(el('p','Здесь появятся ответы к упражнениям и заметки, отмеченные как практические работы.'));
}
document.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>{history.replaceState(null,'',homePath());mode(b.dataset.mode);if(b.dataset.mode==='catalogue'){$('hero-heading').focus({preventScroll:true});$('home-hero').scrollIntoView();}if(b.dataset.mode==='route'){lastWeek=0;updateRoute();$('route-title').focus();}if(b.dataset.mode==='practice'){reviewSession=null;renderPractice();$('practice-title').focus();}if(b.dataset.mode==='sources'){renderSources();$('sources-title').focus();}if(b.dataset.mode==='graph'){renderGraph();$('graph-title').focus();}if(b.dataset.mode==='progress'){renderProgress();$('progress-title').focus();}if(b.dataset.mode==='atlas'){renderAtlas();$('atlas-title').focus();}if(b.dataset.mode==='timeline'){renderTimeline();$('timeline-title').focus();}if(b.dataset.mode==='glossary'){renderGlossary();$('glossary-title').focus();}if(b.dataset.mode==='library'){renderLibrary();$('library-title').focus();}if(b.dataset.mode==='debates'){renderDebate();$('debates-title').focus();}if(b.dataset.mode==='people'){renderPeople();$('people-title').focus();}});
$('back').onclick=()=>{
 if(returnMode==='area-detail'&&lastArea){location.hash='#area-'+lastArea;renderArea(lastArea);return;}
 if(returnMode==='people'){location.hash=selectedPerson?'#person-'+selectedPerson:'#people';chapter();return;}
 if(returnMode==='debates'){location.hash='#debate-'+currentDebate;chapter();return;}
 if(returnMode==='library'){location.hash=currentBook?'#book-'+currentBook:'#library';chapter();return;}
 if(returnMode==='glossary'){location.hash='#glossary';chapter();return;}
 if(returnMode==='timeline'){location.hash=timelineReturnHash;chapter();return;}
 if(returnMode==='atlas'){
  location.hash=atlasReturnHash;
  chapter();return;
 }
 if(returnMode==='practice'){location.hash=reviewSession?'#practice-today':lastReviewChapter?'#practice-'+lastReviewChapter:'#practice';chapter();return;}
 if(returnMode==='progress'){location.hash='#progress';chapter();return;}
 if(returnMode==='graph'){location.hash=graphId?'#graph-'+graphId:'#graph';chapter();return;}
 if(returnMode==='route'){location.hash=lastWeek?'#week-'+lastWeek:'#route';chapter();return;}
 history.replaceState(null,'',homePath());mode(returnMode);
};
$('read').onclick=()=>{read[active]=true;try{writePersonal(activityValues(1,{'eg-read':JSON.stringify(read)}));}catch{} render();updateRoute();$('read').textContent='Прочитано ✓';};
$('search').addEventListener('input',()=>{topicLimit=24;render();});window.addEventListener('hashchange',chapter);
let homePrepared=false;
function prepareHome(){
 if(homePrepared)return;
 homePrepared=true;buildCatalogueNavigation();renderConstellation();updateToday();
 // Let the already available hero paint before laying out the topic cards.
 if(typeof requestAnimationFrame==='function')requestAnimationFrame(()=>requestAnimationFrame(render));
 else render();
}
const boot=()=>{
 const run=()=>{
  chapter(true);
  if(currentMode==='catalogue')prepareHome();
  document.dispatchEvent?.(new Event('encyclopedia-ready'));
 };
 if(directChapter()&&!location.hash&&$('chapter').dataset.staticReader!==undefined&&typeof requestAnimationFrame==='function'){
  requestAnimationFrame(()=>requestAnimationFrame(run));
 }else run();
};
if(window.indexedDB)initializePersonalState().then(boot,boot);else boot();
