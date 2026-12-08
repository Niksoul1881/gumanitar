'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const dir=process.argv[2];
assert(dir,'Usage: node summarize-lighthouse.cjs PATH_TO_REPORTS');
const median=values=>values.slice().sort((a,b)=>a-b)[Math.floor(values.length/2)];
const score=(r,key)=>Math.round(r.categories[key].score*100);
const metric=(r,key)=>r.audits[key].numericValue;
const details=[];
const checks=[['performance',95],['accessibility',100],['best-practices',95],['seo',95]];
console.log('| Screen | Performance | Median | LCP (s) | Median | Worst CLS | TBT (ms) | All gates on all runs |');
console.log('|---|---|---:|---|---:|---:|---|---|');
for(const name of ['home','area','reader']){
 const reports=[1,2,3].map(i=>JSON.parse(fs.readFileSync(path.join(dir,name+'-'+i+'.json'),'utf8')));
 assert(reports.every(r=>!r.runtimeError&&r.configSettings.formFactor==='mobile'));
 assert.equal(new Set(reports.map(r=>r.finalDisplayedUrl)).size,1);
 assert(reports.every(r=>checks.every(([key])=>Number.isFinite(r.categories[key]?.score))));
 const grade=reports.map(r=>score(r,'performance'));
 const lcp=reports.map(r=>metric(r,'largest-contentful-paint')/1000);
 const cls=reports.map(r=>metric(r,'cumulative-layout-shift'));
 const tbt=reports.map(r=>Math.round(metric(r,'total-blocking-time')));
 const ok=reports.every((r,i)=>checks.every(([key,min])=>score(r,key)>=min)&&lcp[i]<=2&&cls[i]<=.05);
 console.log('| '+name+' | '+grade.join(' / ')+' | '+median(grade)+' | '+lcp.map(n=>n.toFixed(2)).join(' / ')+' | '+median(lcp).toFixed(2)+' | '+Math.max(...cls).toFixed(3)+' | '+tbt.join(' / ')+' | '+(ok?'yes':'no')+' |');
 details.push('- '+name+': '+reports[0].finalDisplayedUrl+'; '+reports.map(r=>r.fetchTime).join(', ')+'; Lighthouse '+reports[0].lighthouseVersion);
}
console.log('\n'+details.join('\n'));
