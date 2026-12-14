'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const {gzipSync}=require('node:zlib');

function checkReaderBudget(root=path.join(__dirname,'site')){
 const budget=150_000;
 const env={window:{}};
 vm.runInNewContext(fs.readFileSync(path.join(root,'catalogue.js'),'utf8'),env,{timeout:1000});
 const chapters=Object.entries(env.window.CATALOGUE.chapters);
 assert(chapters.length>0,'Expected at least one published lesson');
 const sizes=new Map();
 function size(file){
  assert(file.startsWith(root+path.sep),'Reader script must be in the published site: '+file);
  if(!sizes.has(file))sizes.set(file,gzipSync(fs.readFileSync(file)).length);
  return sizes.get(file);
 }
 let worst={id:null,bytes:0};
 for(const [id,payload] of chapters){
  assert(/^[A-Z]-\d+$/.test(id));
  assert(/^lessons\/[A-Z]-\d+\.[0-9a-f]{12}\.js$/.test(payload));
  const htmlFile=path.join(root,'read',id+'.html');
  const html=fs.readFileSync(htmlFile,'utf8');
  const scripts=[...html.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script\s*>/gi)];
  const files=new Set([path.resolve(root,payload)]);
  let inline=0;
  let external=0;
  for(const [tag,body] of scripts){
   const attrs=tag.slice(0,tag.indexOf('>'));
   if(/\btype=["']application\/ld\+json["']/i.test(attrs))continue;
   const src=attrs.match(/\bsrc\s*=\s*["']([^"']+)["']/i)?.[1];
   const entries=attrs.match(/\bdata-scripts="([^"]+)"/)?.[1];
   if(entries)assert.equal(entries,'../catalogue.js ../app.js');
   for(const script of src?[src]:entries?.split(' ')||[]){
    assert(!/^(?:[a-z][a-z\d+.-]*:|\/)/i.test(script),'Unbudgeted external script: '+script);
    files.add(path.resolve(path.dirname(htmlFile),script.split(/[?#]/,1)[0]));
    external++;
   }
   if(!src&&body.trim())inline+=gzipSync(body).length;
  }
  assert(external>0,'Missing reader entry scripts: '+id);
  const bytes=[...files].reduce((n,f)=>n+size(f),inline);
  assert(bytes<=budget,id+' initial JS: '+bytes+' gzip bytes exceeds '+budget);
  if(bytes>worst.bytes)worst={id,bytes};
 }
 return {...worst,count:chapters.length,budget};
}

if(require.main===module){
 const {id,bytes,count,budget}=checkReaderBudget();
 console.log('Reader JS budget: '+count+' lessons; '+id+' heaviest at '+bytes+' / '+budget+' gzip bytes');
}
module.exports={checkReaderBudget};
