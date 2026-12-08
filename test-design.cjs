'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs/promises');
const http=require('node:http');
const os=require('node:os');
const path=require('node:path');
const {spawn}=require('node:child_process');
const root=path.resolve(__dirname,'site');
const mime={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.svg':'image/svg+xml','.woff2':'font/woff2','.png':'image/png','.jpg':'image/jpeg','.webmanifest':'application/manifest+json'};
const screens=[
 ['home','/','!!document.querySelector("#topics article")'],
 ['area','/area/E.html','document.querySelector("#area-steps").children.length>0'],
 ['reader','/read/E-01.html','document.querySelectorAll(".chapter-quiz").length===3'],
 ['review','/#practice-E-01','!!document.querySelector(".review-flashcard")'],
 ['progress','/#progress','document.querySelectorAll(".area-progress-ring").length===14'],
 ['atlas','/#atlas','document.querySelectorAll("#atlas-indicator option").length===4'],
 ['graph','/#graph','!document.querySelector("#graph").hidden'],
 ['route','/#week-12','document.querySelectorAll(".route-week").length===12'],
 ['search','/','!!document.querySelector("#topics article")']
];
const delay=ms=>new Promise(resolve=>setTimeout(resolve,ms));
async function main(){
 const chromePath=process.env.CHROME_PATH;
 assert(chromePath,'Set CHROME_PATH to a local Chrome executable (Node.js 22+).');
 const profile=await fs.mkdtemp(path.join(os.tmpdir(),'gumanitar-design-'));
 const server=http.createServer(async(req,res)=>{
  try{
   const url=new URL(req.url,'http://127.0.0.1');
   const file=path.resolve(root,'.'+decodeURIComponent(url.pathname==='/'
    ?'/index.html':url.pathname));
   assert(file.startsWith(root+path.sep));
   const bytes=await fs.readFile(file);
   res.writeHead(200,{'Content-Type':mime[path.extname(file)]||'application/octet-stream'}).end(bytes);
  }catch{res.writeHead(404).end();}
 });
 await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
 const origin='http://127.0.0.1:'+server.address().port;
 const chrome=spawn(chromePath,['--headless=new','--remote-debugging-port=0','--user-data-dir='+profile,'about:blank'],{stdio:'ignore',windowsHide:true});
 let socket;
 try{
  let port;
  for(let i=0;i<80;i++){
   try{port=(await fs.readFile(path.join(profile,'DevToolsActivePort'),'utf8')).split('\n')[0];if(port)break;}catch{}
   await delay(150);
  }
  assert(port,'Chrome DevTools port not available.');
  const [page]=await (await fetch('http://127.0.0.1:'+port+'/json/list')).json();
  socket=new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((ok,no)=>{socket.onopen=ok;socket.onerror=no;});
  let id=0;const calls=new Map();
  socket.onmessage=e=>{
   const m=JSON.parse(e.data), cb=calls.get(m.id);if(!cb)return;
   calls.delete(m.id);m.error?cb[1](Error(m.error.message)):cb[0](m.result);
  };
  const send=(method,params={})=>new Promise((resolve,reject)=>{
   calls.set(++id,[resolve,reject]);socket.send(JSON.stringify({id,method,params}));
  });
  const evaluate=async(expression,awaitPromise=false)=>{
   const reply=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise});
   if(reply.exceptionDetails)throw Error(reply.exceptionDetails.exception?.description||expression);
   return reply.result.value;
  };
  const until=async expr=>{
   for(let i=0;i<100;i++){if(await evaluate(expr))return;await delay(60);}
   throw Error(expr);
  };
  const axe=process.env.AXE_PATH?await fs.readFile(process.env.AXE_PATH,'utf8'):null;
  for(const width of [360,768,1024,1440,1920]){
   await send('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:false});
   for(const [name,route,ready] of screens){
    await send('Page.navigate',{url:origin+route});
    await until(ready);
    if(name==='search'){
     const key={key:'k',code:'KeyK',modifiers:2,windowsVirtualKeyCode:75};
     await send('Input.dispatchKeyEvent',{type:'keyDown',...key});
     await send('Input.dispatchKeyEvent',{type:'keyUp',...key});
     await until('document.querySelector("#command-search").open');
    }
    assert(await evaluate('document.documentElement.scrollWidth<=innerWidth'),name+' overflows at '+width+'px');
    if(width!==360)continue;
    assert(await evaluate('[...document.querySelectorAll("#mobile-nav button")].every(b=>b.offsetWidth>=44&&b.offsetHeight>=44)'));
    if(!axe)continue;
    if(name==='reader')await evaluate('document.querySelector("#reader-outline-toggle").click()');
    if(name==='review')await evaluate('document.querySelector("#review-choose").click()');
    if(name==='atlas')await evaluate('const sel=document.querySelector("#atlas-indicator");sel.value="D-09";sel.dispatchEvent(new Event("change"))');
    await send('Runtime.evaluate',{expression:axe});
    for(const theme of ['light','dark']){
     await evaluate('document.documentElement.dataset.theme='+JSON.stringify(theme));
     const errors=await evaluate("axe.run({runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}}).then(r=>r.violations.map(v=>[v.id,v.nodes.map(n=>n.target)]))",true);
     assert.deepEqual(errors,[],name+' '+theme+' '+JSON.stringify(errors));
    }
   }
   console.log(width+'px: '+screens.length+' screens without horizontal overflow'+(width===360&&axe?'; both themes passed axe':''));
  }
  if(!axe)console.log('Accessibility scan skipped: set AXE_PATH to axe.min.js.');
 }finally{socket?.close();chrome.kill();server.close();}
}
main().catch(e=>{console.error(e);process.exitCode=1;});
