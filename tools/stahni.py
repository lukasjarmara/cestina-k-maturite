"""python3 tools/stahni.py  -> stáhne zadání, klíče a komentáře z webu CERMATu do src/pdf/ (jen to, co ještě chybí)"""
import sys
for stream in (sys.stdout,sys.stderr):
    if stream: stream.reconfigure(encoding='utf-8')
import html,os,re,time,urllib.parse,urllib.request
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WEB='https://maturita.cermat.gov.cz'
STRANKA=WEB+'/menu/testy-a-zadani-z-predchozich-obdobi/cesky-jazyk-a-literatura/testy-a-zadani-cesky-jazyk'
def nacti(u): return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'cestina-k-maturite'}),timeout=60).read()
cisty=lambda s:re.sub(r'\s+',' ',re.sub('<[^>]+>','',html.unescape(s))).strip()
sec=None;out={}
for m in re.finditer(r'<h[1-6][^>]*>(.*?)</h[1-6]>|<a[^>]*href="(/files[^"]+)"[^>]*>(.*?)</a>',nacti(STRANKA).decode('utf-8'),re.S):
    if m[1] is not None:
        h=cisty(m[1]); y=re.search(r'zkouška (\d{4}) ?\W ?(jaro|podzim)',h)
        if y: sec=y[1]+('j' if y[2]=='jaro' else 'p')
        elif h.startswith('Ilustra'): sec='2015i'
        elif 'Mimořádný' in h: sec='2021m'
        elif 'Řádný' in h: sec='2021j'
        elif h.startswith('Soubor'): sec=None
        continue
    if not sec: continue
    u=urllib.parse.unquote(html.unescape(m[2])); l=cisty(m[3])
    k='test' if 'Zadání didaktického' in l or l in('Didaktický test','Ilustrační test') else 'klic' if l.startswith('Klíč') else 'kom' if l.startswith('Komentovaná') else 'klic2' if u.endswith('CJL_MZ2024J_KSŘ.pdf') else None
    if k: out[f'{sec}_{k}']=WEB+urllib.parse.quote(u)
os.makedirs('src/pdf',exist_ok=True); nove=0
for n,u in out.items():
    f=f'src/pdf/{n}.pdf'
    if os.path.exists(f): continue
    b=nacti(u)
    if b[:4]!=b'%PDF': print('není PDF:',n,u); continue
    open(f,'wb').write(b); nove+=1; print(n); time.sleep(.5)
print(f'souborů {len(out)}, nově staženo {nove}, testů {len({n[:5] for n in out})}')
