"""python3 tools/build.py            data/ -> dist/ (index.html + data.json, cestina-k-maturite.html = vše v jednom souboru)
python3 tools/build.py --web      veřejný web bez soukromých úloh -> web/
python3 tools/build.py --ukazka   totéž z vymyšlených úloh v ukazka/"""
import base64,json,os,re,sys
from pathlib import Path
for stream in (sys.stdout,sys.stderr):
    if stream: stream.reconfigure(encoding='utf-8')
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
typy=[]
for l in open('tools/typy.txt',encoding='utf-8'):
    if '|' in l: a=[x.strip() for x in l.split('|')]; typy.append(dict(id=a[0],nazev=a[1],popis=a[2],skup=a[3]))
def read(path): return Path(path).read_text(encoding='utf-8')
h=read('app/index.html')
tag='<script type="application/json" id="data">'
if '--web' in sys.argv:
    if sys.argv[1:]!=['--web']: sys.exit('Volbu --web použijte samostatně.')
    prompt=read('docs/CHAT.md').replace('{{TYPY}}',read('tools/typy.txt'))
    web=dict(typy=typy,testy=[],prompt=prompt,priklad=json.loads(read('ukazka/2000i.json')),prevod={n:read('tools/'+n) for n in('text.py','draft.py','web.py')})
    js=json.dumps(web,ensure_ascii=False).replace('<','\\u003c')
    h=h.replace('/* nahrani */',read('app/nahrani.js')).replace(tag,tag+js)
    Path('web').mkdir(exist_ok=True)
    Path('web/index.html').write_text(h,encoding='utf-8')
    sys.exit(0)

# Zdroje soukromého sestavení vybíráme až po ukončení veřejného sestavení.
UK='--ukazka' in sys.argv; SL='ukazka' if UK else 'data'
def naz(t): return {'i':'Ilustrační test','j':'Jaro','p':'Podzim','m':'Mimořádný termín'}[t[4]]+' '+t[:4]
W=re.compile(r"[^\W\d_]+(?:-[^\W\d_]+)*")
def ed(a,b):                                   # Levenshteinova vzdálenost
    p=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        c=[i]
        for j,y in enumerate(b,1): c.append(min(p[j]+1,c[-1]+1,p[j-1]+(x!=y)))
        p=c
    return p[-1]
if not os.path.isdir(SL) or not any(f.endswith('.json') for f in os.listdir(SL)):
    sys.exit('Složka data/ je prázdná. Postup je v docs/PROMPT.md, ukázku sestavíte přes --ukazka.')
testy=[]
for t in sorted((f[:-5] for f in os.listdir(SL) if f.endswith('.json')),key=lambda t:(t[:4],'ijmp'.index(t[4])),reverse=True):
    d=json.load(open(f'{SL}/{t}.json',encoding='utf-8'))
    ul=[{k:v for k,v in q.items() if v not in('',[],None) or k in('texty','pozn','zadani','odp')} for q in d['ulohy']]
    pouz={i for q in ul for i in q['texty']}
    T=dict(id=t,nazev=d.get('nazev') or naz(t),texty={x['id']:{k:x[k] for k in('nadpis','html') if x.get(k)} for x in d['texty'] if x['id'] in pouz},ulohy=ul)
    for q in ul:
        for x in q.get('pod',[]):
            if x.get('obr'): x['obr']='data:image/png;base64,'+base64.b64encode(open(x['obr'],'rb').read()).decode()
        if q['forma']!='otevrena' or not q['texty']: continue
        w=W.findall('\n'.join(re.sub(r'<[^>]+>','',T['texty'][i]['html']) for i in q['texty']))
        if q['typ']=='pravopis-oprav-text':    # které slovo v textu je chybné: nejpodobnější správnému tvaru, pokud ho neurčuje "spatne"
            if 'spatne' not in q: q['spatne']=[min((x for x in w if x!=v[0]),key=lambda x:ed(v[0].split()[0],x)) for v in q['odp']]
            for b in q['spatne']:
                if w.count(b)!=1: sys.exit(f'{t} úloha {q["c"]}: chybné slovo "{b}" není v textu právě jednou, doplňte "spatne"')
        else:                                  # celá odpověď je v textu, dá se tedy vybrat klepnutím
            m={x.lower() for x in w}
            if all(any(W.findall(o) and all(z.lower() in m for z in W.findall(o)) for o in v) for x in q.get('pod') or [q] for v in x['odp']): q['tuk']=1
    testy.append(T)
js=json.dumps(dict(typy=typy,testy=testy,**({'ukazka':1} if UK else {})),ensure_ascii=False,separators=(',',':'))
js=re.sub(r'x{5}|•{5}','*****',js)             # vynechané místo se v testech značí různě
os.makedirs('dist',exist_ok=True)
open('dist/index.html','w',encoding='utf-8').write(h); open('dist/data.json','w',encoding='utf-8').write(js)
open('dist/cestina-k-maturite.html','w',encoding='utf-8').write(h.replace(tag,tag+js.replace('<','\\u003c')))
print(sum(len(t['ulohy']) for t in testy),'úloh,',len(js.encode())//1000,'kB')
