const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
class Element {
 constructor(tag){this.tag=tag;this.children=[];this.attrs={};this.dataset={};this.value='';}
 append(...nodes){this.children.push(...nodes)}
 replaceChildren(...nodes){this.children=nodes}
 setAttribute(k,v){this.attrs[k]=v}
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
const env={window:{addEventListener:(name,fn)=>handlers[name]=fn},document:{getElementById:get,createElement:t=>new Element(t),createTextNode:t=>t,querySelectorAll:()=>buttons},location,history:{replaceState(){location.hash=''}},Date:{now:()=>now},localStorage:{getItem:k=>saved.get(k)||null,setItem:(k,v)=>saved.set(k,v)}};
vm.createContext(env);
for(const name of ['catalogue.js','app.js'])vm.runInContext(fs.readFileSync('site/'+name,'utf8'),env);
const links=e=>typeof e==='string'?[]:[...(e.href?[e.href]:[]),...e.children.flatMap(links)];
assert.equal(get('weeks').children.length,12);
assert.equal(get('route-jumps').children.length,12);
assert.equal(get('route-progress').value,0);
assert.equal(get('route-next').href,'#O-01');
assert.equal(get('area-map').children.length,14);
get('command-query').value='A-02';
get('jump-search').onclick();
assert.equal(get('command-search').open,true);
assert.equal(links(get('command-results'))[0],'#A-02');
get('command-query').value='статус:в-плане A-14';
get('jump-search').onclick();
get('command-close').onclick();
get('jump-search').onclick();
assert.equal(links(get('command-results'))[0],'#A-14');
get('command-close').onclick();
assert.equal(location.hash,'');
get('theme').onclick();
assert.equal(saved.get('eg-theme'),'light');
assert.equal(get('continue-reading').href,'#O-01');
assert(links(get('weeks')).includes('#O-01'));
assert(links(get('weeks')).includes('#O-04'));
get('area-map').children[0].onclick();handlers.hashchange();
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
assert.deepEqual(images(get('reading')),['assets/M-10-wb.png','assets/M-10-owid.png','assets/M-10-fred.png','assets/M-10-rosstat.png']);
for(const asset of images(get('reading'))) assert(fs.existsSync('site/'+asset));
get('back').onclick();
location.hash='#A-01';handlers.hashchange();
assert(get('chapter-outline').children.length>=3);
assert.equal(get('chapter-outline').hidden,false);
assert.equal(get('continue-reading').href,'#A-01');
assert(links(get('chapter-context')).includes('#A-02'));
location.hash='#A-02';handlers.hashchange();
assert.equal(get('chapter-outline').hidden,false);
assert.equal(images(get('reading')).length,1);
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
assert.deepEqual(JSON.parse(saved.get('eg-reader-v1')),{'A-02':{bookmark:true,note:'fieldwork example'}});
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
location.hash='#A-14';handlers.hashchange();
assert.equal(get('reader-tools').hidden,true);
assert.equal(get('chapter-outline').hidden,true);
assert.equal(get('chapter').hidden,false);
assert.equal(get('read').hidden,true);
get('back').onclick();
assert.equal(get('route').hidden,false);
location.hash='#O-04';handlers.hashchange();
assert.equal(get('read').hidden,false);
assert(links(get('reading')).includes('#O-05'));
get('back').onclick();
assert.equal(get('route').hidden,false);
console.log('Route: 12 weeks; planned topic, live chapter, internal link and return passed');

buttons[2].onclick();
const first=get('cards').children[1];
const count=get('cards').children.length;
first.children[2].children[1].onclick();
assert.equal(get('cards').children.length,count-1);
const record=Object.values(JSON.parse(saved.get('eg-review-v1')))[0];
assert.deepEqual(record,{days:1,due:now+86400000});
get('cards').children[1].children[2].children[0].onclick();
assert.equal(get('cards').children.length,count-2);
now+=600000;
buttons[2].onclick();
assert.equal(get('cards').children.length,count-1);
now+=86400000;
buttons[2].onclick();
assert.equal(get('cards').children.length,count);
assert.equal(fs.readFileSync('site/review.tsv','utf8').trim().split('\n').length,1448);
console.log('Review: remembered, ten-minute retry, persisted schedule and TSV passed');
buttons[3].onclick();
assert.equal(get('sources').hidden,false);
assert.equal(get('source-list').children.length,582);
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
