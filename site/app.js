'use strict';
const d=window.CATALOGUE, $=id=>document.getElementById(id);
let area='', active='';
let read={};
try {read=JSON.parse(localStorage.getItem('eg-read')||'{}')||{};} catch {}
const el=(tag,text)=>Object.assign(document.createElement(tag),{textContent:text});
const byId=new Map(d.records.map(r=>[r.id,r]));
let currentMode='catalogue', returnMode='catalogue';
function topicLink(id, label){
 const r=byId.get(id);
 if(!r)return el('span',id);
 const planned=!d.chapters[id];
 const a=el('a',label||(id+' ? '+r.title+(planned?' ? в плане':'')));
 a.href='#'+id; a.className=planned?'topic-link planned':'topic-link';
 return a;
}
function linkedText(text){
 const p=el('p','');
 for(const part of text.split(/([A-Z]-\d+)/))p.append(byId.has(part)?topicLink(part):document.createTextNode(part));
 return p;
}
function mode(name){currentMode=name;for(const id of ['catalogue','route','practice','sources','chapter']) $(id).hidden=id!==name; document.querySelectorAll('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mode===name)));}
function render(){
 const q=$('search').value.toLowerCase().trim();
 $('topics').replaceChildren();
 const rows=d.records.filter(r=>(!area||r.area===area)&&[r.title,r.id,d.areas[r.area]].join(' ').toLowerCase().includes(q));
 $('count').textContent=rows.length+' / '+d.records.length+' тем';
 for(const r of rows){
  const card=el('article',''); const title=el('h3',r.title); const meta=el('small',r.id+' · '+d.areas[r.area]+' · '+(d.chapters[r.id]?(read[r.id]?'прочитано':'пилотный черновик'):'в плане'));
  card.append(meta,title,linkedText(r.needs.length?'Нужно до: '+r.needs.join(', '):'Можно начать сразу'));
  {const link=el('a','Открыть главу →');link.textContent=d.chapters[r.id]?link.textContent:'О теме →';link.href='#'+r.id;card.append(link);}
  $('topics').append(card);
 }
}
function renderReading(markdown, out=$('reading'), outline=null){
 out.replaceChildren();
 let quote=null, list=null, table=null;
 for(const raw of markdown.trim().split('\n')){
  const line=raw.trim();
  if(line.startsWith('|') && line.endsWith('|')){
   const cells=line.slice(1,-1).split('|').map(s=>s.trim());
   if(cells.every(s=>/^:?-{3,}:?$/.test(s)))continue;
   if(!table){
    const wrapper=el('div','');wrapper.className='reading-table';
    table=el('table','');wrapper.append(table);out.append(wrapper);
   }
   const head=table.children.length===0,row=el('tr','');
   for(const cell of cells){
    const item=el(head?'th':'td',cell);
    if(head)item.setAttribute('scope','col');
    row.append(item);
   }
   table.append(row);list=null;continue;
  }
  table=null;
  if(line.startsWith('# ') || line.startsWith('- ') && line.includes(' :: ')) continue;
  const call=line.match(/^> \[!([a-z]+)\](-?) (.+)$/i);
  if(call){
   quote=el(call[2]?'details':'aside','');
   quote.className='callout';
   quote.append(el(call[2]?'summary':'strong',call[3]));
   out.append(quote); list=null; continue;
  }
  if(line.startsWith('> ') && quote){quote.append(el('p',line.slice(2)));continue;}
  quote=null;
  if(line.startsWith('- ')){
   if(!list){list=el('ul','');out.append(list);}
   list.append(el('li',line.slice(2)));continue;
  }
  list=null;
  const im=line.match(/^!\[([^\]]+)\]\(([A-Z]-\d+(?:\.svg|-[a-z0-9]+\.png))\)$/);
  if(im){const img=el('img','');img.alt=im[1];img.src='assets/'+im[2];out.append(img);continue;}
  if(line.startsWith('### ')){out.append(el('h4',line.slice(4)));continue;}
  if(line.startsWith('## ')){
   const heading=el('h3',line.slice(3));
   heading.tabIndex=-1;
   out.append(heading);
   if(outline){
    const jump=el('button',line.slice(3));
    jump.type='button';
    jump.onclick=()=>{heading.focus({preventScroll:true});heading.scrollIntoView({block:'start'});};
    outline.append(jump);
   }
   continue;
  }
  if(!line)continue;
  const para=el('p','');
  for(const [i,part] of line.split(/(\[[^\]]+\]\(https:\/\/[^)]+\)|\[\[[A-Z]-\d+\]\])/).entries()){
   if(i%2===0){para.append(document.createTextNode(part));continue;}
   const a=el('a','');const wiki=part.startsWith('[[');
   if(wiki){para.append(topicLink(part.slice(2,-2)));continue;}
   else{const pieces=part.match(/^\[([^\]]+)\]\((https:\/\/[^)]+)\)$/);a.textContent=pieces[1];a.href=pieces[2];}
   para.append(a);
  }
  out.append(para);
 }
}
function chapter(){
 if(location.hash==='#week-12'){mode('route');$('week-12').scrollIntoView();return;}
 const r=d.records.find(r=>r.id===location.hash.slice(1));
 if(!r){if(currentMode==='chapter')mode(returnMode);return;}
 if(currentMode!=='chapter')returnMode=currentMode;
 const ready=!!d.chapters[r.id];
 active=r.id; mode('chapter');
 $('status').textContent=r.id+' · ПИЛОТНЫЙ ЧЕРНОВИК';
 $('chapter-title').textContent=r.title;
 $('read').hidden=!ready;
 const outline=$('chapter-outline');
 outline.replaceChildren();
 if(ready){renderReading(d.chapters[r.id], $('reading'), outline);}
 else{
  $('status').textContent=r.id+' ? В ПЛАНЕ';
  $('reading').replaceChildren(el('p','Эта глава ещё не написана.'));
  if(r.needs.length)$('reading').append(linkedText('Нужно до: '+r.needs.join(', ')));
 }
 outline.hidden=outline.children.length<2;
 $('back').textContent='← Назад';
 $('read').textContent=read[active]?'Прочитано ✓':'Отметить прочитанным';
 $('chapter').scrollIntoView();
}
for(const [id,title] of [['','Все области'],...Object.entries(d.areas)]){
 const b=el('button',title); b.setAttribute('aria-pressed',String(!id));
 b.onclick=()=>{area=id;for(const x of $('areas').children)x.setAttribute('aria-pressed',String(x===b));render();};$('areas').append(b);
}
for(const w of d.weeks){
 const card=el('article',''); card.append(el('h3','Неделя '+w.week),linkedText(w.main),linkedText('Параллельно: '+w.parallel),el('p',w.practice));
 if(w.week===12){
  card.id='week-12';
  const link=el('a','Ссылка на контрольную');link.href='#week-12';card.append(link);
  const assessment=el('div','');assessment.className='reading-content';
  renderReading(d.assessment,assessment);
  card.append(assessment);
 }
 $('weeks').append(card);
}
for(const source of d.sources){
 const row=el('article','');
 const link=el('a',source.title);
 link.href=source.url;
 const heading=el('h3','');heading.append(link);
 row.append(el('small',source.kind),heading);
 for(const [chapter,note] of Object.entries(source.coverage)){
  const use=el('p','');use.append(topicLink(chapter),document.createTextNode(' — '+note));row.append(use);
 }
 $('source-list').append(row);
}
const DAY=86400000;
const reviewKey='eg-review-v1';
let reviews={};
try {const saved=JSON.parse(localStorage.getItem(reviewKey)||'{}'); if(saved && typeof saved==='object' && !Array.isArray(saved))reviews=saved;} catch {}
const keyFor=card=>JSON.stringify([card.chapter,card.question]);
function renderPractice(){
 const now=Date.now();
 const due=d.cards.filter(c=>!(reviews[keyFor(c)]?.due>now));
 $('cards').replaceChildren(el('p',due.length+' / '+d.cards.length+' карточек к повторению'));
 if(!due.length)$('cards').append(el('p','На сейчас всё. Загляни сюда позже.'));
 for(const card of due){
  const item=el('details','');
  item.append(el('summary',card.question),el('p',card.answer));
  const controls=el('div','');
  controls.className='review-actions';
  for(const [label,remembered] of [['Повторить через 10 мин',false],['Помню',true]]){
   const b=el('button',label);
   b.onclick=()=>{
    const k=keyFor(card);
    const previous=reviews[k]?.days;
    const days=remembered?Math.min(30,Number.isInteger(previous)&&previous>0?previous*2:1):0;
    reviews[k]={days,due:Date.now()+(remembered?days*DAY:600000)};
    try {localStorage.setItem(reviewKey,JSON.stringify(reviews));}catch{}
    renderPractice();
   };
   controls.append(b);
  }
  item.append(controls,topicLink(card.chapter,'К главе '+card.chapter+' →'));
  $('cards').append(item);
 }
}
renderPractice();
document.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>{history.replaceState(null,'',location.pathname);mode(b.dataset.mode);if(b.dataset.mode==='practice')renderPractice();});
$('back').onclick=()=>{history.replaceState(null,'',location.pathname);mode(returnMode);};
$('read').onclick=()=>{read[active]=true;try{localStorage.setItem('eg-read',JSON.stringify(read));}catch{} render();$('read').textContent='Прочитано ✓';};
$('search').addEventListener('input',render);window.addEventListener('hashchange',chapter);render();chapter();
