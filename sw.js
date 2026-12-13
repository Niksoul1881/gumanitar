'use strict';
importScripts('./offline-version.js');

const PREFIX='eg-offline-';
const CACHE=PREFIX+self.EG_OFFLINE_REV;
const scope=new URL(self.registration.scope);
const url=path=>new URL(path,scope).href;
const shell=['index.html','app.js','style.css','catalogue.js','manifest.webmanifest','icons/atlas.svg','assets/atlas-land.svg','fonts/inter-ru-en.woff2','fonts/literata-ru-en.woff2'];
const shellUrls=new Set(shell.map(url));
const lessonCache='eg-lesson-chunks-v1';
const isLesson=address=>{
 const u=new URL(address,scope);
 return u.origin===scope.origin && u.pathname.startsWith(scope.pathname+'lessons/') && /^[A-Z]-\d+\.[0-9a-f]{12}\.js$/.test(u.pathname.split('/').pop());
};
const isData=address=>{
 const u=new URL(address,scope);
 return u.origin===scope.origin && u.pathname.startsWith(scope.pathname+'data/') && /^(review|sources|glossary|areaChecks|debates|chartData|books|weeklyPractice|people)\.[0-9a-f]{12}\.js$/.test(u.pathname.split('/').pop());
};
const isSearchAsset=address=>{
 const u=new URL(address,scope);
 return u.origin===scope.origin&&u.pathname.startsWith(scope.pathname)&&/^pagefind\/[0-9a-f]{12}\/[A-Za-z0-9_./-]+$/.test(u.pathname.slice(scope.pathname.length));
};
const isImage=address=>{
 const u=new URL(address,scope);
 return u.origin===scope.origin && u.pathname.startsWith(scope.pathname+'assets/') && /\.(svg|png|webp|avif)$/i.test(u.pathname);
};

const previewGroup=address=>{
 const u=new URL(address,scope);
 if(!isImage(address))return null;
 return u.pathname.match(/^(.*-[0-9a-f]{12})-\d+\.webp$/)?.[1]||null;
};
async function imageFallback(address,error){
 const group=previewGroup(address);
 if(!group)throw error;
 const cache=await caches.open(lessonCache);
 const choices=(await cache.keys()).filter(key=>previewGroup(key.url)===group);
 choices.sort((a,b)=>parseInt(b.url.match(/-(\d+)\.webp$/)?.[1]||'0',10)-parseInt(a.url.match(/-(\d+)\.webp$/)?.[1]||'0',10));
 if(choices.length)return cache.match(choices[0]);
 throw error;
}

self.addEventListener('install',event=>{
 event.waitUntil((async()=>{
  const cache=await caches.open(CACHE);
  await cache.addAll(shell.map(path=>new Request(url(path),{cache:'reload'})));
  self.skipWaiting();
 })());
});
self.addEventListener('activate',event=>{
 event.waitUntil((async()=>{
  for(const key of await caches.keys())if(key.startsWith(PREFIX)&&key!==CACHE)await caches.delete(key);
  await self.clients.claim();
 })());
});
async function saveFile(address){
 const cache=await caches.open(isLesson(address)||isData(address)||isSearchAsset(address)||previewGroup(address)?lessonCache:CACHE);
 const existing=await cache.match(address);
 if(existing)return existing;
 const response=await fetch(address);
 if(response.ok)await cache.put(address,response.clone());
 return response;
}
self.addEventListener('message',event=>{
 if(event.data?.type==='CACHE_STUDY_PAYLOAD'){
  const address=event.data.url;
  if(typeof address==='string'&&isData(address))event.waitUntil(saveFile(address).catch(()=>{}));
  return;
 }

 if(event.data?.type!=='CACHE_LESSON_FILES'||!Array.isArray(event.data.urls))return;
 const files=[...new Set(event.data.urls)];
 const job=(async()=>{
  if(!files.length||files.length>256||!files.every(value=>typeof value==='string'&&(isImage(value)||isLesson(value)||isData(value)))){
   event.ports[0]?.postMessage({ok:false});
   return;
  }
  let ok=true;
  for(let offset=0;offset<files.length;offset+=6){
   const results=await Promise.allSettled(files.slice(offset,offset+6).map(value=>saveFile(url(value))));
   if(!results.every(item=>item.status==='fulfilled'&&item.value.ok))ok=false;
  }
  event.ports[0]?.postMessage({ok});
 })();
 event.waitUntil(job);
});
self.addEventListener('fetch',event=>{
 const request=event.request,u=new URL(request.url);
 if(request.method!=='GET'||u.origin!==scope.origin||!u.pathname.startsWith(scope.pathname))return;
 if(request.mode==='navigate'&&(u.pathname===scope.pathname||u.pathname===scope.pathname+'index.html')){
  event.respondWith(caches.open(CACHE).then(async cache=>(await cache.match(url('index.html')))||fetch(request)));
 }else if(request.mode==='navigate'&&/^read\/[A-Z]-\d+\.html$/.test(u.pathname.slice(scope.pathname.length))){
  const id=u.pathname.split('/').pop().slice(0,-5);
  event.respondWith(fetch(request).catch(()=>Response.redirect(url('#'+id),302)));
 }else if(request.mode==='navigate'&&/^area\/[A-Z]\.html$/.test(u.pathname.slice(scope.pathname.length))){
  const code=u.pathname.split('/').pop().slice(0,-5);
  event.respondWith(fetch(request).catch(()=>Response.redirect(url('#area-'+code),302)));
 }else if(shellUrls.has(u.origin+u.pathname)&&u.href!==url('catalogue.js?current-data=1')){
  event.respondWith(caches.open(CACHE).then(async cache=>(await cache.match(u.origin+u.pathname))||fetch(request)));
 }else if(isImage(request.url)||isLesson(request.url)||isData(request.url)||isSearchAsset(request.url)){
  event.respondWith(saveFile(request.url).catch(error=>imageFallback(request.url,error)));
 }
});
