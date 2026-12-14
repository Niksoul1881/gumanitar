const fs=require('node:fs/promises'),http=require('node:http'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve('site');
const mime={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css','.xml':'application/xml','.svg':'image/svg+xml','.woff2':'font/woff2'};
(async()=>{
  const server=http.createServer(async(req,res)=>{try{
    const u=new URL(req.url,'http://127.0.0.1'),p=path.resolve(root,'.'+(u.pathname==='/'?'/index.html':u.pathname));assert(p.startsWith(root+path.sep));
    const b=await fs.readFile(p);res.writeHead(200,{'content-type':mime[path.extname(p)]||'application/octet-stream'}).end(b);
  }catch{res.writeHead(404).end()}});
  await new Promise(ok=>server.listen(0,'127.0.0.1',ok));
  let b;
  try {
    b=await require(process.env.PLAYWRIGHT_MODULE||'playwright').webkit.launch();
    const p=await b.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
    const errors=[];p.on('pageerror',err=>errors.push(err.message));
    const base=process.env.GUMANITAR_PUBLIC||('http://127.0.0.1:'+server.address().port+'/');
    await p.goto(base+'read/E-01.html?library-cold='+Date.now());
    await p.locator('#mobile-search').waitFor();
    assert.equal(await p.evaluate(()=>window.ENCYCLOPEDIA_DATA.books),undefined);
    await p.locator('#mobile-search').click();
    await p.locator('#command-query').fill('Лунь юй');
    const bookResult=p.locator('#command-results').getByRole('link',{name:/Беседы и суждения/});
    await bookResult.click();
    await p.locator('#library-list .library-card > ul > li > a[href="#H-08"]').waitFor();
    await p.goto(base+'?library-check='+Date.now()+'#library');
    await p.locator('#library-query').fill('Psychology 2e');
    const card=p.locator('#library-list').getByRole('link',{name:'Psychology 2e',exact:true});
    await card.click();
    await p.locator('#library-list .library-card > ul > li > a[href="#K-03"]').waitFor();
    await p.locator('#library-list .library-card > ul > li > a[href="#source-OPENSTAX-MEM-FUNCTION"]').waitFor();
    const {books,areas,chapters}=await p.evaluate(()=>({...window.CATALOGUE,books:window.ENCYCLOPEDIA_DATA.books}));
    assert.deepEqual(books.find(x=>x.title==='Psychology 2e').chapters.filter(x=>x.startsWith('K-')),['K-01','K-02','K-03','K-05','K-07','K-08','K-09','K-11','K-12']);
    assert.equal(new Set(books.map(b=>b.id)).size,books.length);
    await p.goto(base+'?library-check='+Date.now()+'#library');
    await p.locator('#library-query').fill('Causal Inference');
    await p.locator('#library-list').getByRole('link',{name:'Causal Inference: What If',exact:true}).click();
    for(const id of ['O-13','M-05','M-06']) await p.locator('#library-list .library-card > ul > li > a[href="#'+id+'"]').waitFor();
    await p.goto(base+'?library-check='+Date.now()+'#library');
    await p.locator('#library-query').fill('Risk, Uncertainty, and Profit');
    await p.locator('#library-list').getByRole('link',{name:'Risk, Uncertainty, and Profit',exact:true}).click();
    await p.locator('#library-list .library-card > ul > li > a[href="#K-13"]').waitFor();
    await p.locator('#library-list .library-card > ul > li > a[href="#source-KNIGHT-RISK-UNCERTAINTY"]').waitFor();
    await p.goto(base+'?library-check='+Date.now()+'#library');
    await p.locator('#library-query').fill('Лунь юй');
    await p.locator('#library-list').getByRole('link',{name:'Лунь юй (Беседы и суждения)',exact:true}).click();
    for(const id of ['H-08','X-07']) await p.locator('#library-list .library-card > ul > li > a[href="#'+id+'"]').waitFor();
    for(const id of ['COLUMBIA-ANALECTS-2-3','CTEXT-ANALECTS-WEI-ZHENG']){
      await p.locator('#library-list .library-card > ul > li > a[href="#source-'+id+'"]').waitFor();
    }
    const hallaq = books.filter(b=>b.author==='Ваэль Халляк');
    assert.equal(hallaq.length,2);
    assert.deepEqual(hallaq.map(x=>x.sources),[['X18-HALLAQ-INTRO'],['X18-HALLAQ-LEGAL-THEORIES']]);
    const atus='https://www.bls.gov/news.release/archives/atus_06262025.htm';
    for(const [chapter,expected,wrong] of [['E-01','таблица 4','Таблица 1'],['S-05','Таблица 1','таблица 4']]){
     await p.goto(base+'read/'+chapter+'.html?bibliography-check='+Date.now());
     await p.locator('#lesson-evidence-summary').click();
     const entry=p.locator('#lesson-evidence-list li').filter({has:p.locator('a[href="#source-S05-REV-08"]')});
     await entry.locator('.lesson-source-use').waitFor();
     assert((await entry.locator('.lesson-source-use').innerText()).includes(expected));
     assert(!(await entry.locator('.lesson-source-use').innerText()).includes(wrong));
     assert.equal(await entry.locator('a').first().getAttribute('href'),atus);
     assert(!(await entry.locator('a').first().innerText()).includes('таблица 1'));
     await entry.locator('a[href="#source-S05-REV-08"]').click();
     const references=p.locator('#source-S05-REV-08');
     await references.getByRole('heading',{name:/результаты 2024 года/}).waitFor();
     assert((await references.innerText()).includes('таблица 4'));
     assert((await references.innerText()).includes('Таблица 1'));
    }
    await p.goto(base+'#library');
    await p.getByRole('link',{name:'Исходный список чтения',exact:true}).click();
    await p.getByRole('heading',{name:'Исходный список чтения',exact:true}).waitFor();
    assert.equal(new URL(p.url()).pathname,new URL('reading-plan.html',base).pathname);
    const readingList=await fs.readFile('vault/05_Книги/Список чтения.md','utf8');
    const originalParts=readingList.split('## МЕТОДОЛОГИЯ ЧТЕНИЯ')[0];
    const partCount=[...originalParts.matchAll(/^## ЧАСТЬ /gm)].length;
    const rowCount=[...originalParts.matchAll(/^- /gm)].length;
    const parts=p.locator('.plan-body section');
    assert.equal(await parts.count(),partCount);
    assert.equal(await parts.getByRole('listitem').count(),rowCount);
    const jumpMenu=p.locator('.plan-jumps');
    assert.equal(await jumpMenu.getAttribute('open'),null);
    assert.ok((await parts.first().getByRole('listitem').first().boundingBox()).y<844);
    await jumpMenu.locator('summary').click();
    await jumpMenu.locator('a').last().click();
    assert.equal(new URL(p.url()).hash,'#part-xii');
    assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>document.documentElement.clientWidth+1),false);
    const readingGroups=[
      ['Достоевский — полное собрание романов', ['Братья Карамазовы','Преступление и наказание']],
      ['Чехов — рассказы и пьесы', ['Студент','Вишнёвый сад']],
      ['Ли Куан Ю — мемуары', ['Из третьего мира в первый']]
    ];
    for(const [label,titles] of readingGroups){
      const entry=parts.getByRole('listitem').filter({hasText:label});
      assert.deepEqual((await entry.getByRole('link').allTextContents()).sort(),titles.sort(),label);
    }
    const sophocles=parts.getByRole('listitem').filter({hasText:'Софокл'});
    assert.deepEqual(await sophocles.getByRole('link').allTextContents(),['Антигона','Царь Эдип']);
    await sophocles.getByRole('link',{name:'Антигона',exact:true}).click();
    await p.locator('#library-list .library-card > ul > li > a[href="#source-L09-REV-REF-01"]').waitFor();
    await p.locator('#library-list .library-card > ul > li > a[href="#L-09"]').click();
    await p.locator('#reading').getByText(/неписаные установления/).first().waitFor();
    const response=await p.request.get(base+'sitemap.xml?library-check='+Date.now());
    assert(response.ok());
    const publicRoot='https://niksoul1881.github.io/gumanitar/';
    const sitemap=Array.from((await response.text()).matchAll(/<loc>(.*?)<\/loc>/g), m=>m[1]).sort();
    assert.deepEqual(sitemap,[publicRoot,publicRoot+'reading-plan.html',...Object.keys(areas).map(code=>publicRoot+'area/'+code+'.html'),...Object.keys(chapters).map(id=>publicRoot+'read/'+id+'.html')].sort());
    assert.deepEqual(errors,[]);
    console.log('Library WebKit: OpenStax, causal-inference and Knight books, exact source links, reading plan and full sitemap coverage');
  } finally {if(b) await b.close();server.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});
