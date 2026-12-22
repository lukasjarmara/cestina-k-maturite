// Jednotlivé odpovědi chatu, případně několik bloků v jedné zprávě.
function rozbal(s){
  const bloky=[...s.matchAll(/```(?:json)?\s*([\s\S]*?)```/gi)];
  return (bloky.length?bloky.map(m=>m[1]):[s]).flatMap(b=>{
    const i=b.search(/\[\s*[{\]]|\{\s*["}]/),j=b.lastIndexOf(b[i]==='['?']':'}');
    let d;
    try{d=JSON.parse(b.slice(i,j+1))}
    catch{throw Error('JSON nelze přečíst. Zkontrolujte, že máte celou odpověď včetně poslední závorky.')}
    const a=Array.isArray(d)?d:d?.testy??[d];
    if(!Array.isArray(a)||!a.length)throw Error('V JSONu chybí test.');
    return a;
  });
}
function vzdalenost(a,b){
  let p=Array.from({length:b.length+1},(_,i)=>i);
  for(let i=1;i<=a.length;i++){
    const r=[i];
    for(let j=1;j<=b.length;j++)r.push(Math.min(p[j]+1,r[j-1]+1,p[j-1]+(a[i-1]!==b[j-1])));
    p=r;
  }
  return p[b.length];
}
const retezec=s=>typeof s==='string'&&s.trim().length>0;
const objekt=o=>o&&typeof o==='object'&&!Array.isArray(o);
function priprav(d,stary){
  const id=d?.id??d?.test;
  let kde='Test';
  function over(ok,zprava){if(!ok)throw Error(kde+': '+zprava+'.')}
  function text(s,pole){
    over(typeof s==='string',pole+' musí být text');
    over(!/<(?!\/?[biu]>)|[\ue000-\uf8ff]/.test(s),pole+' obsahuje nepovolenou značku nebo rozbitý znak');
    const otevrene=[];
    for(const [tag] of s.matchAll(/<\/?[biu]>/g)){
      if(tag[1]==='/')over(otevrene.pop()===tag[2],pole+' má nesprávně uzavřené značky');
      else otevrene.push(tag[1]);
    }
    over(!otevrene.length,pole+' má neuzavřenou značku');
  }
  over(retezec(id)&&/^\d{4}[ijmp]$/.test(id),'id musí být rok a písmeno termínu, například 2000j');
  kde=id;
  over(Array.isArray(d.ulohy)&&d.ulohy.length,'chybí pole ulohy');
  over(Array.isArray(d.texty)||objekt(d.texty),'chybí texty');
  const nazev=d.nazev||stary?.nazev||({i:'Ilustrační test',j:'Jaro',p:'Podzim',m:'Mimořádný termín'}[id[4]]+' '+id.slice(0,4));
  over(retezec(nazev),'nazev musí být text');
  const texty=Object.create(null);
  for(const [k,x] of Object.entries(d.texty)){
    const i=Array.isArray(d.texty)?x?.id:k;
    over(retezec(i)&&/^t\d+(-\d+)?$/.test(i)&&!texty[i],'neplatné nebo opakované id textu '+i);
    kde=id+', text '+i;
    over(retezec(x?.html),'chybí html');
    text(x.html,'html');
    if(x.nadpis)text(x.nadpis,'nadpis');
    texty[i]=x.nadpis?{nadpis:x.nadpis,html:x.html}:{html:x.html};
  }
  const mapa=new Map();
  for(const q of d.ulohy){
    kde=id+', úloha '+q?.c;
    over(Number.isInteger(q?.c)&&q.c>=1&&q.c<=32&&!mapa.has(q.c),'c musí být jedinečné číslo od 1 do 32');
    mapa.set(q.c,q);
  }
  // Kontrolujeme i starší úlohy, protože mohou používat změněný společný text.
  for(const q of stary?.ulohy||[])if(!mapa.has(q.c)){
    mapa.set(q.c,structuredClone(q));
    for(const i of q.texty)texty[i]??=stary.texty[i];
  }
  const ulohy=[...mapa.values()].sort((a,b)=>a.c-b.c),pouzite=new Set();
  for(const q of ulohy){
    kde=id+', úloha '+q.c;
    for(const [k,v] of Object.entries(q))if((v===''||v===null||Array.isArray(v)&&!v.length)&&!['texty','pozn','zadani','odp'].includes(k))delete q[k];
    delete q.tuk;
    const {forma,moznosti:o,odp,pod}=q;
    over(D.typy.some(t=>t.id===q.typ),'neznámý typ '+q.typ);
    over(['vyber','an','prirad','serad','otevrena'].includes(forma),'neznámá forma');
    over(Number.isInteger(q.body)&&q.body>0,'body musí být kladné celé číslo');
    over(Array.isArray(q.texty),'texty musí být pole');
    for(const i of q.texty){
      over(retezec(i)&&texty[i],'chybí výchozí text '+i);
      pouzite.add(i);
    }
    text(q.zadani,'zadani');
    for(const k of ['pozn','kde','vysv'])if(q[k]!=null)text(q[k],k);
    if(['vyber','prirad','serad'].includes(forma)){
      const keys=objekt(o)?Object.keys(o):[];
      over(keys.length>=3&&keys.length<=6&&keys.every((k,i)=>k==='ABCDEF'[i]),'možnosti musí jít po sobě od A do C až F');
      for(const k of keys){text(o[k],'možnost '+k);over(retezec(o[k]),'prázdná možnost '+k)}
      if(forma==='vyber')over(keys.includes(odp),'odp není v možnostech');
      if(forma==='serad')over(Array.isArray(odp)&&odp.length===keys.length&&keys.every(k=>odp.includes(k)),'odp musí obsahovat každou možnost právě jednou');
    }
    const dilci=['an','prirad'].includes(forma);
    if(dilci)over(Array.isArray(pod)&&pod.length>=2,'chybí alespoň dvě podúlohy');
    else over(q.vysv?.trim().length>=40,'vysv musí mít alespoň 40 znaků');
    if(pod){
      over(Array.isArray(pod)&&(dilci||forma==='otevrena'),'neplatné podúlohy');
      pod.forEach((x,j)=>{
        const n=q.c+'.'+(j+1);
        over(x?.id===n,'očekává se podúloha '+n);
        if(x.obr!=null)over(bezpecnyObr(x.obr)&&retezec(x.popis),n+' vyžaduje obrázek PNG, JPEG nebo WebP v base64 a popis');
        else text(x.text,n);
        if(x.vysv!=null)text(x.vysv,n+' vysv');
        if(dilci){
          over((forma==='an'?['A','N']:Object.keys(o)).includes(x.odp),n+' má neplatnou odpověď');
          over(x.vysv?.trim().length>=15,n+' vyžaduje vysv alespoň 15 znaků');
        }
      });
    }
    const oprava=q.typ==='pravopis-oprav-text';
    over(!oprava||forma==='otevrena'&&!pod&&q.texty.length,'oprava vyžaduje otevřenou úlohu s textem bez podúloh');
    over(oprava||!q.spatne,'spatne patří jen k opravě chyb');
    if(forma!=='otevrena')continue;
    over(typeof q.presne==='boolean','presne musí být true nebo false');
    for(const x of casti(q)){
      over(Array.isArray(x.odp)&&x.odp.length&&x.odp.every(v=>Array.isArray(v)&&v.length&&v.every(retezec)),(x.id||'')+' odp musí mít tvar [["slovo","varianta"],["další slovo"]]');
      const n=x.staci??q.staci;
      if(n!=null)over(Number.isInteger(n)&&n>=1&&n<=x.odp.length,'neplatný počet staci');
    }
    if(!q.texty.length)continue;
    const slova=s=>s.match(SLOVO)||[];
    const w=slova(q.texty.map(i=>holy(texty[i].html)).join('\n'));
    if(oprava){
      if(!q.spatne)q.spatne=odp.map(([v])=>{
        let min=Infinity,slovo;
        for(const z of w)if(z!==v){
          const n=vzdalenost(v.trim().split(/\s/)[0],z);
          if(n<min){min=n;slovo=z}
        }
        return slovo;
      });
      over(Array.isArray(q.spatne)&&new Set(q.spatne).size===odp.length&&q.spatne.length===odp.length,'spatne musí obsahovat jedno chybné slovo pro každou odpověď');
      for(const z of q.spatne)over(w.filter(x=>x===z).length===1,'slovo „'+z+'“ ze spatne musí být v textu právě jednou');
    }else{
      const m=new Set(w.map(z=>z.toLowerCase()));
      if(casti(q).every(x=>x.odp.every(v=>v.some(o=>slova(o).length&&slova(o).every(z=>m.has(z.toLowerCase()))))))q.tuk=1;
    }
  }
  kde=id;
  const body=ulohy.reduce((s,q)=>s+q.body,0);
  over(body+32-ulohy.length<=50&&(ulohy.length<32||body===50),'celý test musí mít 32 úloh za 50 bodů, nyní má '+ul(ulohy.length)+' za '+bodu(body));
  for(const i in texty)if(!pouzite.has(i))delete texty[i];
  return JSON.parse(JSON.stringify({id,nazev,texty,ulohy}).replace(/x{5}|•{5}/g,'*****'));
}

let dbTesty;
async function databaze(){
  dbTesty=await new Promise((resolve,reject)=>{
    const r=indexedDB.open('cjl-testy',1);
    r.onupgradeneeded=()=>r.result.createObjectStore('testy',{keyPath:'id'});
    r.onsuccess=()=>resolve(r.result);
    r.onerror=()=>reject(r.error);
  });
  return new Promise((resolve,reject)=>{
    const r=dbTesty.transaction('testy').objectStore('testy').getAll();
    r.onsuccess=()=>resolve(r.result);
    r.onerror=()=>reject(r.error);
  });
}
function zmen(davka,odebrat){
  // Čtení i celý zápis v jedné transakci, včetně souběžných importů ve více kartách.
  return new Promise((resolve,reject)=>{
    const tx=dbTesty.transaction('testy','readwrite'),store=tx.objectStore('testy'),r=store.getAll();
    let testy;
    tx.onabort=()=>reject(Error('Testy nelze uložit. Zkontrolujte volné místo v prohlížeči.'));
    tx.oncomplete=()=>resolve([...testy.values()]);
    r.onsuccess=()=>{
      try{
        testy=new Map(r.result.map(t=>[t.id,t]));
        if(odebrat){testy.delete(odebrat);store.delete(odebrat)}
        for(const d of davka){
          const t=priprav(d,testy.get(d?.id??d?.test));
          testy.set(t.id,t);store.put(t);
        }
      }catch(e){reject(e);tx.abort()}
    };
  });
}
function chybejici(t){
  const chybi=Array.from({length:32},(_,i)=>i+1).filter(c=>!t.ulohy.some(q=>q.c===c));
  return chybi.map((c,i)=>chybi[i-1]===c-1?'':c+(chybi[i+1]===c+1?'–'+chybi.slice(i).filter((n,j)=>n===c+j).at(-1):'')).filter(Boolean).join(', ');
}
function sprava(){
  const ma=D.testy.length;
  app.innerHTML=(ma?lista('prehled','Přidat test'):'')+`<div class="str uzke import">
    ${ma?'':'<div class="uvod"><h1>Čeština k&nbsp;maturitě</h1></div>'}
    <ol><li>Na <a href="https://maturita.cermat.gov.cz/menu/testy-a-zadani-z-predchozich-obdobi/cesky-jazyk-a-literatura/testy-a-zadani-cesky-jazyk" target="_blank" rel="noopener">webu CERMATu</a> vyberte zadání a klíč ze stejného termínu.</li>
    <li>Obě PDF přiložte v chatu (Gemini, Claude nebo ChatGPT) a pošlete s tímto promptem.
    <button class="btn hl" id="prompt">Zkopírovat prompt</button></li>
    <li>Odpověď z chatu nahrajte jako soubor nebo vložte jako text.
    <input type="file" id="soubory" multiple accept=".json,.txt" hidden>
    <button class="btn" id="vyber">Vybrat soubory JSON <span>nebo je sem přetáhněte</span></button>
    <textarea rows="3" id="json" aria-label="Odpověď z chatu" placeholder="Vložte JSON z chatu" spellcheck="false"></textarea>
    <button class="btn" id="vlozit">Načíst text</button></li></ol>
    <div id="chyba" role="alert"></div>
    <p class="tl">Nahrané testy zůstanou jen v tomto prohlížeči.</p>
    ${ma?`<section><h2>Nahrané testy</h2>${D.testy.map(t=>`<div class="radek"><div>${esc(t.nazev)}<p class="tl">${chybejici(t)?'Chybí úlohy '+chybejici(t):ul(t.ulohy.length)}</p></div><button class="btn" data-id="${esc(t.id)}" aria-label="Odebrat ${esc(t.nazev)}">Odebrat</button></div>`).join('')}</section>`:'<button class="btn" id="ukazka">Vyzkoušet vymyšlené úlohy</button>'}
  </div>`;
  obyc();
  const chyba=$('#chyba'),pole=$('#soubory'),vyber=$('#vyber');
  function kopie(b,s){
    b.setAttribute('aria-live','polite');
    b.onclick=async()=>{
      try{await navigator.clipboard.writeText(s);b.textContent='Zkopírováno'}
      catch{
        const t=document.createElement('textarea');t.value=s;t.setAttribute('aria-label','Text ke zkopírování');
        b.after(t);t.select();b.textContent='Zkopírujte označený text';b.onclick=()=>t.select();
      }
    };
  }
  kopie($('#prompt'),D.prompt);
  async function nahrat(soubory,odebrat){
    chyba.replaceChildren();
    try{
      if(!dbTesty)throw Error('Povolte ukládání dat pro tento web a obnovte stránku.');
      const davka=(await Promise.all([...soubory].map(s=>typeof s==='string'?s:s.text()))).flatMap(rozbal);
      const nove=await zmen(davka,odebrat);
      if(!odebrat)navigator.storage?.persist?.().catch(()=>{});
      D.testy=nove;
      indexuj();
      uloz();
      if(location.hash!=='#prehled')location.hash='prehled';else kresli();
    }catch(e){
      chyba.textContent=e.message;
      if(dbTesty&&!odebrat){
        const b=document.createElement('button');b.className='btn';b.textContent='Zkopírovat chybu pro chat';
        chyba.append(b);kopie(b,'Oprav poslední JSON a vrať znovu celý test nebo jeho opravovanou část. '+e.message);
      }
      chyba.scrollIntoView({block:'nearest'});
    }
  }
  vyber.onclick=()=>pole.click();
  pole.onchange=()=>{if(pole.files.length)nahrat(pole.files);pole.value=''};
  vyber.ondragover=e=>{e.preventDefault();vyber.classList.add('nad')};
  vyber.ondragleave=()=>vyber.classList.remove('nad');
  vyber.ondrop=e=>{e.preventDefault();vyber.ondragleave();if(e.dataTransfer.files.length)nahrat(e.dataTransfer.files)};
  $('#vlozit').onclick=()=>nahrat([$('#json').value]);
  if(!ma)$('#ukazka').onclick=()=>nahrat([JSON.stringify(D.priklad)]);
  for(const b of $$('[data-id]'))b.onclick=()=>{
    if(confirm('Odebrat test '+T[b.dataset.id].nazev+'? Postup zůstane uložený.'))nahrat([],b.dataset.id);
  };
  if(ma){$('h1').tabIndex=-1;$('h1').focus({preventScroll:true})}
  if(!dbTesty)chyba.textContent='Povolte ukládání dat pro tento web a obnovte stránku.';
}
