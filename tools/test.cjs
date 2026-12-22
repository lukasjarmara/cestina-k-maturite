// npm test  – každá úloha v dist/cestina-k-maturite.html: bodování a šířka 360 px. Prohlížeč: npx playwright install chromium, nebo cesta v CHROME.
const { chromium } = require('playwright'), path = require('path');
(async () => {
  const b = await chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {}), chyby = [];
  const p = await (await b.newContext({ viewport: { width: 360, height: 740 } })).newPage();
  p.on('pageerror', e => chyby.push(e.message));
  await p.goto('file://' + path.resolve(__dirname, '../dist/cestina-k-maturite.html'));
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
  await b.close();
  console.log('úloh', r.n, 'problémy', JSON.stringify(r.v), 'chyby stránky', JSON.stringify(chyby));
  if (r.v.length || chyby.length) process.exit(1);
})().catch(e => { console.error(e); process.exit(1); });
