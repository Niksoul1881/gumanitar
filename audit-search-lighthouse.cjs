'use strict';
const fs=require('node:fs/promises');
const path=require('node:path');
const os=require('node:os');
const {pathToFileURL}=require('node:url');
(async()=>{
 const deps=process.env.LIGHTHOUSE_DEPS;
 const chrome=process.env.CHROME_PATH;
 const openOnly=process.env.SEARCH_AUDIT_OPEN_ONLY==='1';
 const touch=process.env.SEARCH_AUDIT_TOUCH==='1';
 const compareContainment=process.env.SEARCH_AUDIT_CONTAINMENT_AB==='1';
 if(!deps||!chrome)throw Error('Set LIGHTHOUSE_DEPS to the Lighthouse node_modules directory and CHROME_PATH to Chrome.');
 const {startFlow}=await import(pathToFileURL(path.join(deps,'lighthouse','core','index.js')).href);
 const puppeteer=require(path.join(deps,'puppeteer-core'));
 const output=await fs.mkdtemp(path.join(os.tmpdir(),'gumanitar-search-audit-'));
 console.log(output);
 for(let i=1;i<=(compareContainment?6:3);i++){
  const browser=await puppeteer.launch({executablePath:chrome,headless:true});
  try{
   const page=await browser.newPage();
   await page.setViewport({width:390,height:844,isMobile:true,hasTouch:true,deviceScaleFactor:1});
   await page.goto('https://niksoul1881.github.io/gumanitar/',{waitUntil:'domcontentloaded'});
   await page.waitForSelector('#topics article');
   const contained=compareContainment?(i%4===2||i%4===3):null;
   if(compareContainment){
    await page.addStyleTag({content:'#command-search,#command-results,#command-text-results{contain:'+
     (contained?'layout style':'none')+'!important}'});
   }
   const flow=await startFlow(page,{name:'Encyclopedia search',flags:{logLevel:'error',throttlingMethod:'devtools',disableScreenEmulation:true}});
   await flow.startTimespan({name:openOnly?'Open search only':'Open search and find E-01'});
   if(touch)await page.tap('#mobile-search');else await page.click('#mobile-search');
   await page.waitForSelector('#command-search[open]');
   if(openOnly)await new Promise(resolve=>setTimeout(resolve,750));
   else{
    await page.keyboard.type('E-01',{delay:50});
    await page.waitForSelector('#command-results a[href="#E-01"]');
   }
   await flow.endTimespan();
   await flow.snapshot({name:openOnly?'Open search without typing':'Open search with a result'});
   const result=await flow.createFlowResult();
   await fs.writeFile(path.join(output,'search-'+i+'.json'),JSON.stringify(result));
   const [span,snapshot]=result.steps.map(s=>s.lhr);
   const failing=Object.values(snapshot.audits).filter(a=>a.score===0).map(a=>a.id);
   console.log(JSON.stringify({i,openOnly,touch,contained,span:Object.keys(span.categories),tbt:span.audits['total-blocking-time']?.numericValue,inp:span.audits['interaction-to-next-paint']?.numericValue,target:span.audits['inp-breakdown-insight']?.details?.items?.find(x=>x.type==='node')?.selector,a11y:snapshot.categories.accessibility?.score,failing}));
  }finally{await browser.close();}
 }
})().catch(e=>{console.error(e);process.exitCode=1;});
