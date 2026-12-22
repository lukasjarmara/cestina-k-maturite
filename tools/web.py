"""převod nahraných PDF v prohlížeči (Pyodide): používá stejné text.py a draft.py jako skripty"""
import re,json
import pymupdf
import text,draft
TERMIN={'01':'j','02':'m','04':'p'}
def prevod(soubory):
    """soubory: dvojice (název, bytes) -> JSON s hrubým převodem a textem klíče"""
    testy=[];klice=[]
    for nazev,b in soubory:
        try: d=pymupdf.open(stream=bytes(b),filetype='pdf')
        except Exception: raise ValueError(f'Soubor {nazev} není čitelné PDF.')
        t=text.oprav('\n'.join(f'\n===== STRANA {i+1} =====\n'+text.page_text(p) for i,p in enumerate(d)))
        s=draft.strip(t); m=re.search(r'CJ(M|I)ZD(\d\d)C[0O][TK](\d\d)',s)
        kod=m and '20'+m[2]+('i' if m[1]=='I' else TERMIN.get(m[3],''))
        if len(re.sub(r'\s','',s))<300: raise ValueError(f'Soubor {nazev} neobsahuje text, je to jen obrázek.')
        if s.count('Zdůvodnění')>5 or re.search(r'KOMENTOVANÁ\s+ŘEŠENÍ',s): raise ValueError(f'Soubor {nazev} je komentované řešení. Vyberte zadání a klíč správných řešení.')
        (testy if re.search(r'VÝCHOZÍ\s+TEXTY?\s+K\s+ÚLO',s) else klice).append((nazev,kod,t))
    if len(testy)!=1: raise ValueError('Vyberte jedno zadání didaktického testu a jeho klíč.' if not testy else 'Vyberte najednou jen jedno zadání a jeho klíč.')
    if not klice: raise ValueError('Chybí klíč správných řešení. Vyberte ho společně se zadáním.')
    nazev,kod,t=testy[0]
    if not kod or len(kod)!=5: raise ValueError(f'Soubor {nazev} není didaktický test z češtiny.')
    for n,k,_ in klice:
        if k and k!=kod and kod[4]!='i': raise ValueError(f'Klíč {n} patří k jinému termínu než zadání.')
    J=draft.prevod(kod,t,[k for _,_,k in klice])
    if len(J['ulohy'])!=32 or sum(q['body'] for q in J['ulohy'])!=50: raise ValueError(f'Ze souboru {nazev} se nepodařilo načíst všech 32 úloh.')
    klic=re.sub(r'[ \t\u00a0\u2000-\u200a]+',' ',re.sub(r'\n===== STRANA \d+ =====\n','',draft.strip('\n'.join(k for _,_,k in klice))))
    J['klic']=re.sub(r'\n\s*\n+','\n',klic).strip()
    return json.dumps(J,ensure_ascii=False)
