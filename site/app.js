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
function chapter(){
 const r=d.records.find(r=>r.id===location.hash.slice(1));
 if(!r||!d.chapters[r.id]) return;
 active=r.id; mode('chapter');
 $('status').textContent=r.id+' · ПИЛОТНЫЙ ЧЕРНОВИК';
 $('chapter-title').textContent=r.title;
 $('reading').textContent=d.chapters[r.id].replace(/^# .*\n+/, '');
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
for(const [q,a] of [
 ['Чем довод отличается от тезиса?','Тезис — то, что хотят обосновать. Довод — основание, по которому предлагают принять тезис.'],
 ['Что проверить, если довод верен, а вывод всё равно не убедил?','Скрытую предпосылку: почему именно из этого довода должен следовать вывод?'],
 ['Как проверить утверждение «в библиотеке нужны вечерние часы»?','Уточнить, есть ли спрос именно вечером, кто пока не может прийти и сколько будет стоить пробный режим.']
]){const item=el('details','');item.append(el('summary',q),el('p',a));$('cards').append(item);}
document.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>{history.replaceState(null,'',location.pathname);mode(b.dataset.mode);});
$('back').onclick=()=>{history.replaceState(null,'',location.pathname);mode('catalogue');};
$('read').onclick=()=>{read[active]=true;try{localStorage.setItem('eg-read',JSON.stringify(read));}catch{} render();$('read').textContent='Прочитано ✓';};
$('search').addEventListener('input',render);window.addEventListener('hashchange',chapter);render();chapter();
