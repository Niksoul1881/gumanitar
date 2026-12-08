'use strict';
const fs=require('node:fs/promises');
const os=require('node:os');
const path=require('node:path');
const http=require('node:http');
const {spawn}=require('node:child_process');
const {createHash}=require('node:crypto');
const root=__dirname, site=path.join(root,'site');
const theme={
 H:'#874b14',F:'#4144a0',E:'#116748',P:'#8f3046',G:'#234e94',S:'#9a3e26',
 A:'#784c32',D:'#4d6820',R:'#7430a8',L:'#9f3168',M:'#485568',K:'#086873',
 X:'#7b5b13',O:'#665943'
};
function raster(card){
 const sheet=document.createElement('canvas');sheet.width=1200;sheet.height=630;
 const ctx=sheet.getContext('2d');
 const ink='#14110f',paper='#f7f4ee',areaColor=card.color, soft='#ded6c9';
 const line=(x,y,x2,y2)=>{ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(x2,y2);ctx.stroke();};
 const label=(txt,size,w,x,y,color=ink)=>{
  ctx.font=w+' '+size+'px Inter';ctx.fillStyle=color;ctx.fillText(txt,x,y);
 };
 ctx.fillStyle=paper;ctx.fillRect(0,0,1200,630);
 ctx.strokeStyle=soft;ctx.lineWidth=1;
 for(let x=846;x<=1158;x+=26)line(x,40,x,590);
 for(let y=42;y<=590;y+=26)line(846,y,1158,y);
 ctx.fillStyle='#efe9dd';ctx.fillRect(48,48,1104,534);
 ctx.strokeStyle=soft;ctx.strokeRect(48,48,1104,534);
 ctx.fillStyle=areaColor;ctx.fillRect(48,48,14,534);
 ctx.fillStyle='#faf7f0';ctx.fillRect(85,101,1030,421);
 ctx.strokeStyle=soft;line(102,141,1097,141);line(102,480,1097,480);
 label('ЭЛИТНЫЙ ГУМАНИТАРИЙ',20,750,111,125,areaColor);
 ctx.font='750 22px Inter';label(card.id,22,750,1097-ctx.measureText(card.id).width,125,areaColor);
 let size=66, lines=[];
 const measure=(text)=>ctx.measureText(text).width;
 for(;size>=42;size-=2){
  ctx.font='720 '+size+'px Inter';lines=[];
  let row='';
  for(const word of card.title.split(/\s+/)){
   const combined=row?row+' '+word:word;
   if(row&&measure(combined)>969){lines.push(row);row=word;}else row=combined;
  }
  if(row)lines.push(row);
  if(lines.length<=3&&lines.every(l=>measure(l)<=969))break;
 }
 if(lines.length>3||lines.some(l=>measure(l)>969))throw Error('Title does not fit '+card.id);
 const leading=size*1.12, y=315-(lines.length-1)*leading/2+size*.3;
 lines.forEach((value,i)=>label(value,size,720,111,y+i*leading));
 ctx.fillStyle=areaColor;ctx.beginPath();ctx.arc(119,502,5,0,Math.PI*2);ctx.fill();
 label(card.area,19,650,135,509);
 label('УЧЕБНОЕ ИЗДАНИЕ',16,650,909,509,areaColor);
 return sheet.toDataURL('image/jpeg',.86).split(',')[1];
}
async function run(){
 const catalog=await fs.readFile(path.join(site,'catalogue.js'),'utf8');
 const data=JSON.parse(catalog.slice('window.CATALOGUE = '.length).trim().replace(/;$/,''));
 const cards=data.records.filter(r=>data.chapters[r.id]).map(r=>({id:r.id,title:r.title,area:data.areas[r.area],color:theme[r.area]}));
 cards.unshift({id:'atlas',title:'Пойми, как устроен мир',area:'Энциклопедия гуманитарных наук',color:theme.O});
 for(const c of cards){
  const revision=createHash('sha256').update(['paper-og-v1',c.id,c.title,c.area].join('\n')).digest('hex').slice(0,12);
  c.name=c.id+'.'+revision+'.jpg';
 }
 const out=path.join(site,'og');
 await fs.mkdir(out,{recursive:true});
 const existing=new Set(await fs.readdir(out));
 const pending=cards.filter(c=>!existing.has(c.name));
 if(!pending.length){console.log('All '+cards.length+' share covers already exist');return;}
 const chromePath=process.env.CHROME_PATH||'C:/Program Files/Google/Chrome/Application/chrome.exe';
 const profile=await fs.mkdtemp(path.join(os.tmpdir(),'gumanitar-covers-'));
 const chrome=spawn(chromePath,['--headless=new','--remote-debugging-port=0','--user-data-dir='+profile,'about:blank'],{windowsHide:true,stdio:'ignore'});
 chrome.on('error',()=>{});
 const server=http.createServer(async(req,res)=>{
  if(req.url==='/'){res.setHeader('content-type','text/html');res.end('<!doctype html><meta charset="utf-8"><title>Cover renderer</title>');return;}
  if(req.url!=='/inter.woff2'){res.statusCode=404;res.end();return;}
  try{res.setHeader('content-type','font/woff2');res.end(await fs.readFile(path.join(site,'fonts/inter-ru-en.woff2')));}
  catch{res.statusCode=500;res.end();}
 });
 let ws;
 try{
  await new Promise(ok=>server.listen(0,'127.0.0.1',ok));
  let port;for(let i=0;i<60;i++){
   try{port=(await fs.readFile(path.join(profile,'DevToolsActivePort'),'utf8')).split('\n')[0];if(port)break;}catch{}
   await new Promise(ok=>setTimeout(ok,100));
  }
  if(!port)throw Error('Chrome did not start. Set CHROME_PATH to a Chromium executable.');
  const [page]=await (await fetch('http://127.0.0.1:'+port+'/json/list')).json();
  ws=new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((ok,no)=>{ws.onopen=ok;ws.onerror=no;});
  let id=0;const calls=new Map();
  ws.onmessage=e=>{const m=JSON.parse(e.data);if(calls.has(m.id)){const [ok,no]=calls.get(m.id);calls.delete(m.id);m.error?no(m.error):ok(m.result);}};
  const c=(method,params={})=>new Promise((ok,no)=>{calls.set(++id,[ok,no]);ws.send(JSON.stringify({id,method,params}));});
  const evalJs=async expression=>{
   const r=await c('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
   if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);
   return r.result.value;
  };
  const addr='http://127.0.0.1:'+server.address().port+'/';
  await c('Page.navigate',{url:addr});
  for(let i=0;i<60;i++){
   if(await evalJs('location.href==='+JSON.stringify(addr)))break;
   await new Promise(ok=>setTimeout(ok,100));
  }
  await evalJs("new FontFace('Inter','url(/inter.woff2)',{weight:'400 800'}).load().then(f=>{document.fonts.add(f);return true;})");
  for(let i=0;i<pending.length;i+=8){
   const batch=pending.slice(i,i+8), results=await evalJs('('+JSON.stringify(batch)+').map('+raster.toString()+')');
   for(const [j,base64] of results.entries()){
    const jpeg=Buffer.from(base64,'base64');
    if(jpeg[0]!==255||jpeg[1]!==216)throw Error('Invalid cover: '+batch[j].id);
    await fs.writeFile(path.join(out,batch[j].name),jpeg);
   }
  }
  console.log('Generated '+pending.length+' of '+cards.length+' share covers');
 }finally{ws?.close();chrome.kill();server.closeAllConnections();server.close();}
}
run().catch(e=>{console.error(e);process.exitCode=1;});
