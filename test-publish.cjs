'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const os=require('node:os');
const path=require('node:path');
const {execFileSync,spawnSync}=require('node:child_process');
const scratch=fs.mkdtempSync(path.join(os.tmpdir(),'gumanitar-publish-'));
const remote=path.join(scratch,'remote.git'), repo=path.join(scratch,'repo');
const script=path.join(__dirname,'publish-pages.cjs');
const work=(args,options={})=>execFileSync('git',args,{cwd:repo,encoding:'utf8',stdio:['ignore','pipe','pipe'],...options}).trim();
const release=(...args)=>spawnSync(process.execPath,[script,...args],{cwd:repo,encoding:'utf8'});
try{
 fs.mkdirSync(repo);
 work(['init','--bare',remote]);
 work(['init','--initial-branch=main']);
 work(['config','user.name','Local test']);
 work(['config','user.email','local@example.invalid']);
 work(['remote','add','origin',remote]);
 fs.mkdirSync(path.join(repo,'site'));
 const web=path.join(repo,'site','index.html');
 fs.writeFileSync(web,'first');
 const books='data/books.123456789abc.js', search='pagefind/abcdef123456/pagefind.js';
 const bookFile=path.join(repo,'site',books);
 const searchFile=path.join(repo,'site',search);
 fs.mkdirSync(path.dirname(bookFile),{recursive:true});
 fs.mkdirSync(path.dirname(searchFile),{recursive:true});
 fs.writeFileSync(path.join(repo,'site','catalogue.js'),'window.CATALOGUE = '+JSON.stringify({
  payloads:{books},fullText:search
 })+';');
 fs.writeFileSync(bookFile,'[]');
 fs.writeFileSync(searchFile,'');
 fs.writeFileSync(path.join(repo,'private-not-for-pages.txt'),'repository only');
 work(['add','.']);
 work(['commit','-m','Initial test site']);
 work(['push','origin','main']);
 const first=work(['rev-parse','HEAD']);
 const firstTree=work(['rev-parse','HEAD:site']);
 const oldPage=work(['commit-tree',firstTree,'-m','Previous subtree release']);
 work(['push','origin',oldPage+':refs/heads/gh-pages']);
 assert.match(release().stdout,/Nothing to publish/);
 fs.writeFileSync(web,'next');
 assert.notEqual(release('--publish').status,0);
 work(['add','site']);
 work(['commit','-m','Update test site']);
 const second=work(['rev-parse','HEAD']);
 assert.notEqual(release('--publish').status,0);
 work(['push','origin','main']);
 assert.match(release().stdout,/Dry run/);
 assert.equal(work(['rev-parse','origin/gh-pages']),oldPage);
 const outcome=release('--publish');
 assert.equal(outcome.status,0,outcome.stderr);
 const ref=work(['rev-parse','origin/gh-pages']);
 assert.equal(work(['rev-parse',ref+'^']),oldPage);
 assert.equal(work(['rev-parse',ref+'^{tree}']),work(['rev-parse',second+':site']));
 assert(!work(['ls-tree','--name-only',ref]).includes('private-not-for-pages'));
 assert.match(work(['show','-s','--format=%B',ref]),new RegExp('Source-Main: '+second));
 assert.match(release('--publish').stdout,/Nothing to publish/);
 fs.writeFileSync(web,'third');
 work(['add','site','private-not-for-pages.txt']);
 work(['commit','-m','Second test release']);
 work(['push','origin','main']);
 const next=release('--publish');
 assert.equal(next.status,0,next.stderr);
 assert.equal(work(['rev-parse','origin/gh-pages^']),ref);
 assert.equal(work(['rev-parse','origin/gh-pages^{tree}']),work(['rev-parse','HEAD:site']));
 const healthy=work(['rev-parse','origin/gh-pages']);
 for(const [file,message] of [[bookFile,/Catalogue data file is missing/],[searchFile,/Search entry point is missing/]]){
  fs.unlinkSync(file);
  work(['add','site']);
  work(['commit','-m','Incomplete publication fixture']);
  work(['push','origin','main']);
  const missing=release('--publish');
  assert.notEqual(missing.status,0);
  assert.match(missing.stderr,message);
  assert.equal(work(['rev-parse','origin/gh-pages']),healthy);
  fs.writeFileSync(file, file===bookFile?'[]':'');
  work(['add','site']);
  work(['commit','-m','Restore publication fixture']);
 }
 console.log('Pages publication: no-op, dirty/unpushed refusal, dry run, two fast-forwards and exact public tree and missing data refusal verified');
}finally{
 if(path.dirname(scratch)===path.resolve(os.tmpdir())&&path.basename(scratch).startsWith('gumanitar-publish-')){
  fs.rmSync(scratch,{recursive:true,force:true,maxRetries:3});
 }
}
