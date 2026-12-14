'use strict';
const {execFileSync}=require('node:child_process');

function git(args, options={}){
 return execFileSync('git', args, {encoding:'utf8', ...options}).trimEnd();
}
const oid=/^[a-f0-9]{40,64}$/;
function tip(name){
 const ref='refs/heads/'+name;
 const remote=git(['ls-remote','--heads','origin',ref]).split(/\s+/);
 if(!oid.test(remote[0])||remote[1]!==ref)throw Error('Missing origin branch: '+name);
 return remote[0];
}
function objectTree(commit){
 return git(['rev-parse','--verify',commit+'^{tree}']);
}
function siteTree(commit){
 return git(['rev-parse','--verify',commit+':site']);
}
function verifyCataloguePayloads(tree){
 const script=git(['show',tree+':catalogue.js']);
 const prefix='window.CATALOGUE = ';
 if(!script.startsWith(prefix)||!script.endsWith(';'))throw Error('Invalid published catalogue.js.');
 const {payloads,fullText}=JSON.parse(script.slice(prefix.length,-1));
 if(!payloads||typeof payloads!=='object'||Array.isArray(payloads)||!Object.keys(payloads).length){
  throw Error('Published catalogue has no data payloads.');
 }
 for(const [kind,file] of Object.entries(payloads)){
  if(typeof file!=='string'||!/^data\/[A-Za-z]+\.[a-f0-9]{12}\.js$/.test(file)){
   throw Error('Invalid data path in catalogue: '+kind);
  }
  if(git(['ls-tree','--name-only',tree,'--',file])!==file){
   throw Error('Catalogue data file is missing from the site tree: '+file);
  }
 }
 if(typeof fullText!=='string'||!/^pagefind\/[a-f0-9]{12}\/pagefind\.js$/.test(fullText)){
  throw Error('Invalid search entry point in catalogue.');
 }
 if(git(['ls-tree','--name-only',tree,'--',fullText])!==fullText){
  throw Error('Search entry point is missing from the site tree: '+fullText);
 }
}
function deployedSource(pagesCommit,pagesTree,head){
 const message=git(['show','-s','--format=%B',pagesCommit]);
 const marker=message.match(/^Source-Main: ([a-f0-9]{40,64})$/m)?.[1];
 if(marker){
  git(['merge-base','--is-ancestor',marker,head]);
  if(siteTree(marker)!==pagesTree)throw Error('Published tree does not match the recorded main commit.');
  return marker;
 }
 // Bootstrap existing subtree releases once without rewriting their history.
 const history=git(['log','--format=%H',head,'--','site']).split('\n');
 for(const commit of history){
  if(oid.test(commit)&&siteTree(commit)===pagesTree)return commit;
 }
 throw Error('Published site does not match any site tree on main.');
}
function main(){
 const flags=process.argv.slice(2);
 if(flags.length>1||flags.length===1&&flags[0]!=='--publish')throw Error('Usage: node publish-pages.cjs [--publish]');
 const tracked=git(['status','--porcelain','--untracked-files=all','--','site']);
 if(tracked)throw Error('Commit or resolve changes under site/ before publishing.');
 const head=git(['rev-parse','HEAD']);
 const mainTip=tip('main');
 if(head!==mainTip)throw Error('Push the tested main commit first. HEAD is not origin/main.');
 const pagesTip=tip('gh-pages');
 // Explicitly fetch the observed ref. Recheck its tip if it moved during the fetch.
 try{objectTree(pagesTip);}
 catch{
  git(['fetch','--no-tags','origin','refs/heads/gh-pages']);
  if(tip('gh-pages')!==pagesTip)throw Error('The publication branch moved during fetch. Run again.');
 }
 const from=objectTree(pagesTip), to=siteTree(head);
 verifyCataloguePayloads(to);
 if(from===to){
  console.log('Site tree is already on origin/gh-pages. Nothing to publish.');
  return;
 }
 const source=deployedSource(pagesTip,from,head);
 const changed=git(['diff','--shortstat',from,to]);
 console.log('Site update '+source.slice(0,8)+' ? '+head.slice(0,8)+(changed?'\n'+changed:''));
 if(!flags.includes('--publish')){
  console.log('Dry run. To publish this tested tree: node publish-pages.cjs --publish');
  return;
 }
 if(tip('main')!==head)throw Error('origin/main advanced during publication. Run again.');
 require('./test-reader-budget.cjs').checkReaderBudget();
 const message='Publish encyclopedia site\n\nSource-Main: '+head+'\n';
 const release=git(['commit-tree',to,'-p',pagesTip,'-F','-'],{input:message});
 if(objectTree(release)!==to)throw Error('Generated publication tree does not match main:site.');
 git(['push','origin',release+':refs/heads/gh-pages'],{stdio:['ignore','pipe','inherit']});
 if(tip('gh-pages')!==release)throw Error('The deployment branch did not retain the expected commit.');
 console.log('Published '+release.slice(0,12)+' to origin/gh-pages.');
}
try{main();}catch(e){console.error(e.message);process.exitCode=1;}
