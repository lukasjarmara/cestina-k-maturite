// npm test  – každá úloha v dist/cestina-k-maturite.html: bodování a šířka 360 px. Prohlížeč: npx playwright install chromium, nebo cesta v CHROME.
const {pathToFileURL}=require('node:url');
const { chromium } = require('playwright'), path = require('path');
(async () => {
  const b = await chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {}), chyby = [];
  const p = await (await b.newContext({ viewport: { width: 360, height: 740 } })).newPage();
  p.on('pageerror', e => chyby.push(e.message));
  await p.goto(pathToFileURL(path.resolve(__dirname, '../dist/cestina-k-maturite.html')).href);
  await p.waitForSelector('.uvod');
  const r = await p.evaluate(() => {
    const v = [], suma = {}; let n = 0;
    for (const q of Object.values(Q)) {
      n++; suma[q.t] = (suma[q.t] || 0) + q.body;
      const pole = q.forma === 'vyber' || q.forma === 'serad';
      const spravne = pole ? q.odp : q.forma === 'otevrena' ? Object.fromEntries(casti(q).map((x, i) => [i, x.odp.slice(0, poli(q, x)).map(z => z[z.length - 1]).reverse()])) : Object.fromEntries(q.pod.map(x => [x.id, x.odp]));
      const spatne = q.forma === 'vyber' ? Object.keys(q.moznosti).find(l => l !== q.odp) : q.forma === 'serad' ? [...q.odp].reverse() : q.forma === 'otevrena' ? { 0: ['blbost'] } : Object.fromEntries(q.pod.map(x => [x.id, x.odp === 'A' ? 'N' : 'A']));
      const h = hodnot(q, spravne), e = hodnot(q, undefined);
      if (!h.ok || h.b !== q.body) v.push(['správná odpověď nemá plný počet', q.id, h.b, q.body]);
      if (e.ok || e.b) v.push(['prázdná odpověď má body', q.id, e.b]);
      if (hodnot(q, spatne).ok) v.push(['uznána špatná odpověď', q.id]);
      for (const hot of [false, true]) {
        S.sess = { key: 'mix', ids: [q.id], i: 0, od: { [q.id]: { a: spravne, hot } }, konec: false }; kresliDril();
        if (document.documentElement.scrollWidth > 360) v.push(['přetéká', q.id]);
        if (/undefined|\[object|NaN|&lt;/.test(app.innerText)) v.push(['rozbitý text', q.id]);
      }
    }
    if (!D.ukazka) for (const [t, x] of Object.entries(suma)) if (x !== 50) v.push(['test nemá 50 bodů', t, x]);
    return { n, v };
  });
  // Veřejná verze se sestaví i v čistém checkoutu bez soukromých dat.
  const root=path.resolve(__dirname,'..');
  require('node:child_process').execFileSync(process.platform==='win32'?'python':'python3',['tools/build.py','--web'],{cwd:root});
  const w=await b.newPage({viewport:{width:360,height:740}});
  w.on('pageerror',e=>chyby.push(e.message));
  await w.route('https://**',route=>route.abort());
  await w.goto(pathToFileURL(path.join(root,'web/index.html')).href);
  w.setDefaultTimeout(4000);
  const assert=require('node:assert/strict');
  const priklad=require('../ukazka/2000i.json');
  const cast=(od,doC)=>({...priklad,id:'2001j',nazev:'<img src=x onerror=alert(1)>',ulohy:priklad.ulohy.slice(od,doC)});
  const soubor=d=>({name:'test.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(d))});
  const sirka=async()=>assert.equal(await w.evaluate(()=>document.documentElement.scrollWidth),360);
  const sprava=()=>w.click('.sprava');
  await w.waitForSelector('#prompt');
  await sirka();
  assert(await w.evaluate(()=>D.testy.length===0&&D.prompt.includes('ROZHODOVACÍ PRAVIDLA')&&!D.prompt.includes('{{TYPY}}')));
  await w.setInputFiles('#soubory',soubor(cast(0,2)));
  await w.waitForSelector('.sprava');
  assert.match(await w.innerText('main'),/Chybí úlohy 3–32/i);
  assert.equal(await w.locator('img,[href="#testy"]').count(),0);
  await sirka();
  await w.evaluate(()=>zapis('2001j-1',true));
  await sprava();
  await w.fill('#json','\uFEFFTady je test:\n```json\n'+JSON.stringify([cast(2)])+'\n```\nHotovo.');
  await w.click('#vlozit');
  await w.waitForSelector('.sprava');
  await w.waitForFunction(()=>JSON.parse(localStorage.getItem(KEY))?.p['2001j-1']);
  await w.reload();
  await w.waitForSelector('.sprava');
  assert.equal(await w.evaluate(()=>Object.keys(Q).length),6);
  await sprava();
  for(const zmena of [{typ:'neplatny'},{zadani:'<svg onload=alert(1)>'},{pod:[{id:'1.1',obr:'data:image/png;base64,AA" onerror="alert(1)'},{}],forma:'an'}]){
    const vadny=cast(0,1);
    vadny.ulohy=[{...vadny.ulohy[0],...zmena}];
    await w.setInputFiles('#soubory',[soubor({...cast(0,1),id:'2002p'}),soubor(vadny)]);
    await w.waitForSelector('#chyba button');
    assert.match(await w.innerText('#chyba'),/úloha 1/);
    await sirka();
  }
  // Všechny chyby najednou, aby je chat opravil jednou zprávou.
  const vice=cast(0);
  vice.ulohy=vice.ulohy.map(q=>q.c===2?{...q,odp:'Z'}:q.c===4?{...q,spatne:undefined}:q);
  await w.setInputFiles('#soubory',soubor(vice));
  await w.waitForSelector('#chyba button');
  assert.match(await w.innerText('#chyba'),/úloha 2: odp[^]*úloha 4: spatne/);
  await sirka();
  await w.fill('#json','{"id":"<svg onload=alert(1)>"}');
  await w.click('#vlozit');
  await w.waitForSelector('#chyba button');
  assert.equal(await w.locator('img,[onload],[onerror]').count(),0);
  await w.reload();
  await w.waitForSelector('#vyber');
  assert.deepEqual(await w.evaluate(()=>[D.testy.length,Object.keys(Q).length,S.p['2001j-1'].o]),[1,6,1]);
  await w.evaluate(d=>{
    const dt=new DataTransfer();
    dt.items.add(new File([JSON.stringify(d)],'test.json',{type:'application/json'}));
    document.querySelector('#vyber').dispatchEvent(new DragEvent('drop',{dataTransfer:dt}));
  },cast(0));
  await w.waitForSelector('.sprava');
  assert.equal(await w.evaluate(()=>S.p['2001j-1'].o),1);
  await sprava();
  w.once('dialog',d=>d.accept());
  await w.click('[data-id]');
  await w.waitForSelector('#ukazka');
  await w.reload();
  await w.waitForSelector('#ukazka');
  // Shoda obou převodů na vymyšlených úlohách.
  await w.click('#ukazka');
  await w.waitForSelector('.sprava');
  if(await p.evaluate(()=>D.ukazka)){
    const vzor=JSON.parse(require('node:fs').readFileSync(path.join(root,'dist/data.json'),'utf8'));
    assert.deepEqual(await w.evaluate(()=>D.testy),vzor.testy);
  }
  await sprava();
  await w.setInputFiles('#soubory',path.join(root,'dist/data.json'));
  await w.waitForSelector('.sprava');
  assert.equal(await w.evaluate(()=>Object.keys(Q).length),r.n+(await p.evaluate(()=>D.ukazka?0:6)));
  await sirka();
  if(!await p.evaluate(()=>D.ukazka)){
    await w.click('[href="#testy"]');
    await w.waitForSelector('.rok');
    assert.equal(await w.locator('[href="#test-2000i"]').count(),0);
    await sirka();
  }
  console.log('Nahrání, části, kontrola dat, uložení a odebrání OK');
  await b.close();
  console.log('úloh', r.n, 'problémy', JSON.stringify(r.v), 'chyby stránky', JSON.stringify(chyby));
  if (r.v.length || chyby.length) process.exit(1);
})().catch(e => { console.error(e); process.exit(1); });
