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
}
const els=new Map();
const get=id=>{if(!els.has(id))els.set(id,new Element('div'));return els.get(id)};
const buttons=['catalogue','route','practice'].map(mode=>Object.assign(new Element('button'),{dataset:{mode}}));
const location={hash:'',pathname:'/gumanitar/'};
const handlers={};
const env={window:{addEventListener:(name,fn)=>handlers[name]=fn},document:{getElementById:get,createElement:t=>new Element(t),createTextNode:t=>t,querySelectorAll:()=>buttons},location,history:{replaceState(){location.hash=''}},localStorage:{getItem(){return null},setItem(){}}};
vm.createContext(env);
for(const name of ['catalogue.js','app.js'])vm.runInContext(fs.readFileSync('site/'+name,'utf8'),env);
const links=e=>typeof e==='string'?[]:[...(e.href?[e.href]:[]),...e.children.flatMap(links)];
assert.equal(get('weeks').children.length,12);
assert(links(get('weeks')).includes('#O-01'));
assert(links(get('weeks')).includes('#O-04'));
buttons[1].onclick();
location.hash='#O-01';handlers.hashchange();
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
