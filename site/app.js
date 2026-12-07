'use strict';
const d=window.CATALOGUE, $=id=>document.getElementById(id);
let area='', active='';
let read={};
try {read=JSON.parse(localStorage.getItem('eg-read')||'{}')||{};} catch {}
const el=(tag,text)=>Object.assign(document.createElement(tag),{textContent:text});
function mode(name){for(const id of ['catalogue','route','practice','chapter']) $(id).hidden=id!==name; document.querySelectorAll('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mode===name)));}
function render(){
 const q=$('search').value.toLowerCase().trim();
 $('topics').replaceChildren();
 const rows=d.records.filter(r=>(!area||r.area===area)&&[r.title,r.id,d.areas[r.area]].join(' ').toLowerCase().includes(q));
 $('count').textContent=rows.length+' / '+d.records.length+' тем';
 for(const r of rows){
  const card=el('article',''); const title=el('h3',r.title); const meta=el('small',r.id+' · '+d.areas[r.area]+' · '+(d.chapters[r.id]?(read[r.id]?'прочитано':'пилотный черновик'):'в плане'));
  card.append(meta,title,el('p',r.needs.length?'Нужно до: '+r.needs.join(', '):'Можно начать сразу'));
  if(d.chapters[r.id]){const link=el('a','Открыть главу →');link.href='#'+r.id;card.append(link);}
  $('topics').append(card);
 }
}
function renderReading(markdown){
 const out=$('reading'); out.replaceChildren();
 let quote=null, list=null;
 for(const raw of markdown.trim().split('\n')){
  const line=raw.trim();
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
  const im=line.match(/^!\[([^\]]+)\]\(([A-Z]-\d+\.svg)\)$/);
  if(im){const img=el('img','');img.alt=im[1];img.src='assets/'+im[2];out.append(img);continue;}
  if(line.startsWith('### ')){out.append(el('h4',line.slice(4)));continue;}
  if(line.startsWith('## ')){out.append(el('h3',line.slice(3)));continue;}
  if(!line)continue;
  const para=el('p','');
  for(const [i,part] of line.split(/(\[[^\]]+\]\(https:\/\/[^)]+\)|\[\[[A-Z]-\d+\]\])/).entries()){
   if(i%2===0){para.append(document.createTextNode(part));continue;}
   const a=el('a','');const wiki=part.startsWith('[[');
   if(wiki){const id=part.slice(2,-2);a.textContent=id;if(d.chapters[id])a.href='#'+id;else a.title='? ?????';}
   else{const pieces=part.match(/^\[([^\]]+)\]\((https:\/\/[^)]+)\)$/);a.textContent=pieces[1];a.href=pieces[2];}
   para.append(a);
  }
  out.append(para);
 }
}
function chapter(){
 const r=d.records.find(r=>r.id===location.hash.slice(1));
 if(!r||!d.chapters[r.id]) return;
 active=r.id; mode('chapter');
 $('status').textContent=r.id+' · ПИЛОТНЫЙ ЧЕРНОВИК';
 $('chapter-title').textContent=r.title;
 renderReading(d.chapters[r.id]);
 $('read').textContent=read[active]?'Прочитано ✓':'Отметить прочитанным';
 $('chapter').scrollIntoView();
}
for(const [id,title] of [['','Все области'],...Object.entries(d.areas)]){
 const b=el('button',title); b.setAttribute('aria-pressed',String(!id));
 b.onclick=()=>{area=id;for(const x of $('areas').children)x.setAttribute('aria-pressed',String(x===b));render();};$('areas').append(b);
}
for(const w of d.weeks){
 const card=el('article',''); card.append(el('h3','Неделя '+w.week),el('p',w.main),el('small','Параллельно: '+w.parallel),el('p',w.practice));$('weeks').append(card);
}
for(const {chapter,question,answer} of d.cards){
 const item=el('details','');item.append(el('summary',question),el('p',answer));
 const link=el('a','????????? ? '+chapter+' ?');link.href='#'+chapter;item.append(link);
 $('cards').append(item);
}
document.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>{history.replaceState(null,'',location.pathname);mode(b.dataset.mode);});
$('back').onclick=()=>{history.replaceState(null,'',location.pathname);mode('catalogue');};
$('read').onclick=()=>{read[active]=true;try{localStorage.setItem('eg-read',JSON.stringify(read));}catch{} render();$('read').textContent='Прочитано ✓';};
$('search').addEventListener('input',render);window.addEventListener('hashchange',chapter);render();chapter();
