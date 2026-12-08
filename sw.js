'use strict';
importScripts('./offline-version.js');

const PREFIX='eg-offline-';
const CACHE=PREFIX+self.EG_OFFLINE_REV;
const scope=new URL(self.registration.scope);
const url=path=>new URL(path,scope).href;
const shell=['index.html','app.js','style.css','catalogue.js','review.tsv','manifest.webmanifest','icons/atlas.svg','assets/atlas-land.svg'];
const shellUrls=new Set(shell.map(url));
const isImage=address=>{
 const u=new URL(address,scope);
 return u.origin===scope.origin && u.pathname.startsWith(scope.pathname+'assets/') && /\.(svg|png|webp|avif)$/i.test(u.pathname);
};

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
async function saveImage(address){
 const cache=await caches.open(CACHE);
 const existing=await cache.match(address);
 if(existing)return existing;
 const response=await fetch(address);
 if(response.ok)await cache.put(address,response.clone());
 return response;
}
self.addEventListener('message',event=>{
 if(event.data?.type!=='CACHE_LESSON_IMAGES'||!Array.isArray(event.data.urls))return;
 const images=event.data.urls.slice(0,20).filter(value=>typeof value==='string'&&isImage(value));
 const job=Promise.allSettled(images.map(value=>saveImage(url(value)))).then(results=>{
  event.ports[0]?.postMessage({ok:results.every(item=>item.status==='fulfilled'&&item.value.ok)});
 });
 event.waitUntil(job);
});
self.addEventListener('fetch',event=>{
 const request=event.request,u=new URL(request.url);
 if(request.method!=='GET'||u.origin!==scope.origin||!u.pathname.startsWith(scope.pathname))return;
 if(request.mode==='navigate'&&(u.pathname===scope.pathname||u.pathname===scope.pathname+'index.html')){
  event.respondWith(caches.open(CACHE).then(async cache=>(await cache.match(url('index.html')))||fetch(request)));
 }else if(shellUrls.has(u.origin+u.pathname)){
  event.respondWith(caches.open(CACHE).then(async cache=>(await cache.match(u.origin+u.pathname))||fetch(request)));
 }else if(isImage(request.url)){
  event.respondWith(saveImage(request.url));
 }
});
