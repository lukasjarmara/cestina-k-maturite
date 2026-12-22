"""python3 tools/draft.py  -> z src/rich/ udělá hrubý převod draft/<test>.json: texty, zadání, možnosti a odpovědi z klíče"""
import sys
for stream in (sys.stdout,sys.stderr):
    if stream: stream.reconfigure(encoding='utf-8')
import re,json,glob,os
strip=lambda s:re.sub(r'</?[biu]>','',s)
def tidy(s):
    s=s.replace('\t',' ')
    for _ in range(3):
        s=re.sub(r'</([biu])>(\s*)<\1>',r'\2',s); s=re.sub(r'<([biu])>(\s*)</\1>',r'\2',s)
    s=re.sub(r'(\s+)(</[biu]>)',r'\2\1',s); s=re.sub(r'(<[biu]>)(\s+)',r'\2\1',s)
    return s
ODRAZKA=re.compile(r'[•–] |\d\. |\(\d\)( |$)')
def join(lines,keep=None):
    """lines raw with indent -> text; prose joined, verse kept"""
    L=[];sloka=set()
    for l in lines:
        if strip(l).strip(): L.append(l)
        elif L: sloka.add(len(L))
    if not L: return ''
    ln=[len(strip(l).strip()) for l in L]; ind=[len(l)-len(l.lstrip()) for l in L]
    verse=keep if keep is not None else sorted(ln)[len(ln)//2]<58 and len(L)>3
    base=sorted(ind)[len(ind)//2]; out=''; kratky=min(60,.75*max(ln))
    for i,l in enumerate(L):
        s=l.strip(); tab=len(re.findall(r'\S {3,}(?=\S)',strip(s)))>1; s=re.sub(' {3,}','\x01',s) if tab else s     # řádek tabulky
        if i==0: out=s
        elif verse or tab or ptab or ind[i]>=base+2 or ln[i-1]<kratky or ODRAZKA.match(strip(s)): out+='\n'*(1+(verse and i in sloka))+s
        else: out+=' '+s
        ptab=tab
    out=tidy(out); return re.sub(r'[ ]{2,}',' ',out).replace('\x01','  ').strip()
def zadani(s):
    """tučné zadání i s tím, co je mezi jeho částmi (posuzovaná tvrzení, vynechaná místa), a poznámka za ním"""
    u=[x for x in re.split(r'(<b>.*?</b>)',s,flags=re.S) if x]; k=max([i for i,x in enumerate(u) if x[:3]=='<b>'],default=-1)
    z=''
    for i,x in enumerate(u[:k+1]):
        if x[:3]=='<b>': x=x[3:-4]
        elif len(re.sub(r'[\Wx]','',strip(x)))>8: x=re.sub(r'\s+$','',x)+'\n'
        z+=x
    p=''.join(u[k+1:]).strip()
    m=re.match(r'[).?!:]+(?=\s|$)',p) if z else None          # interpunkce zadání, která už není tučná
    if m: z+=m[0]; p=p[m.end():].strip()
    return re.sub(r' *\n *','\n',re.sub(r'[ ]{2,}',' ',tidy(z))).strip(),p
ZDROJ=re.compile(r'\s*(<i>\([^()]*\)</i>|\((?:<i>[^()]*(?:\([^()]*\)[^()]*)*</i>|[^()]*(?:upraveno|CZVV|uvedeny\.?)[^()]*)\))$')
def prevod(t,raw,klice):
    """t: označení testu, raw: text zadání, klice: texty klíče -> hrubý převod"""
    raw=re.sub('[\u00a0\u2000-\u200a\u202f]',' ',re.sub('[\x00-\x08\u200b\u00ad]','',raw.replace('Ɣ','•').replace('\uf0b7','•').replace('\uf020',''))); raw=re.sub(r'(?m)^( *)x (?=\S)',r'\1• ',raw[raw.index('STRANA 2 ='):])
    lines=[l for l in raw.split('\n')[1:] if 'STRANA' not in l and 'ZKONTROLUJTE' not in l and 'zjišťování výsledků' not in l and not strip(l).strip().startswith('©')]
    texty=[];ul=[];mode=None;pts=None;cur=None
    for l in lines:
        p=strip(l).strip()
        if not p:
            if mode=='t': tx['l'].append(l)
            continue
        m=re.match(r'^(max\.)?(\d)bod(y|ů)?$',re.sub(r'\s','',p))
        if m: pts=int(m[2]); mode=None; continue
        m=re.match(r'^VÝCHOZÍ +TEXT(Y)? +K +ÚLO[^\d]*(\d+)(?:\s*[–−-]\s*(\d+))?',p,re.I)
        if m:
            a=int(m[2]);b=int(m[3] or a); tx={'id':f't{a}','od':a,'do':b,'l':[]}; texty.append(tx); mode='t'; multi=bool(m[1]); continue
        if mode=='t':
            m=re.match(r'^TEXT (\d)$',p)
            if m:
                if any(x.strip() for x in tx['l']) or 'n' in tx: tx={'id':f"t{a}-{m[1]}",'od':a,'do':b,'l':[]}; texty.append(tx)
                else: tx['id']=f"t{a}-{m[1]}"
                tx['n']=p; continue
        m=re.match(r'^(\d{1,2})(\s+\S.*)?$',p.replace('\t',' '))
        if pts and m and int(m[1])==len(ul)+1:
            cur={'c':len(ul)+1,'body':pts,'stem':[re.sub(r'\d{1,2}',' ',l,count=1)],'sub':[],'opt':[]}; ul.append(cur); mode='q'; pts=None; tgt=cur['stem']; continue
        if re.match(r'^\d{1,2}$',p): continue
        if mode=='t': tx['l'].append(l); continue
        if cur is None: continue
        m=re.match(r'^((?:<[biu]>)*)\s*(%d\.\d)\s*(.*)'%cur['c'],l.strip())
        if m: cur['sub'].append([m[2],[m[1]+m[3]]]); tgt=cur['sub'][-1][1]; continue
        m=re.match(r'^((?:<[biu]>)*)([A-F])\)\s*(.*)',l.strip())
        if m: cur['opt'].append([m[2],[m[1]+m[3]]]); tgt=cur['opt'][-1][1]; continue
        tgt.append(l)
    # klic
    key={}
    for k in klice:
        for l in re.sub('[\u00a0\u2000-\u200a\u202f]',' ',strip(k)).replace('\t',' ').split('\n'):
            m=re.match(r'^\s*(\d{1,2}(?:\.\d)?)\s+([A-F]|ANO|NE)(\s|$)',l)
            if m: key.setdefault(m[1],m[2][0] if m[2] in('ANO','NE') else m[2])
    J={'test':t,'texty':[],'ulohy':[]}
    clean=lambda s:re.sub(r'\s*[\ue000-\uf8ff]+','',s).strip()
    for x in texty:
        d={'id':x['id'],'html':join(x['l'])}
        if 'n' in x: d['nadpis']=x['n']
        J['texty'].append(d)
    for u in ul:
        st=re.sub(r'\s+',' ',tidy(' '.join(s.strip() for s in u['stem']))).strip()
        an=bool(re.search(r'\bA\s*N\s*$',strip(st)))
        if an: st=tidy(re.sub(r'A((?:\s|</?[biu]>)*)N((?:\s|</?[biu]>)*)$',r'\1\2',st)).strip()
        if not u['opt'] and re.search(r'Seřaďte.*\(A\) .*\(B\) ',strip(st)):       # možnosti značené (A) místo A)
            m=re.split(r'\(([A-F])\) ',re.sub(r'\s+',' ',re.sub(r'</?[bu]>','',st))); st='<b>'+m[0].strip()+'</b>'
            u['opt']=[[k,[v]] for k,v in zip(m[1::2],m[2::2])]
        bold,rest=zadani(st)
        q={'c':u['c'],'typ':'','body':u['body'],'texty':[x['id'] for x in texty if x['od']<=u['c']<=x['do']],'forma':'','zadani':clean(bold),'pozn':clean(re.sub(r'\s+',' ',rest))}
        o={k:clean(join(v,False).replace('\n',' ')) for k,v in u['opt']}; s=[(k,clean(join(v))) for k,v in u['sub']]
        def oddel(v):                                  # zdroj nebo poznámka k celé úloze za poslední položkou
            m=ZDROJ.search(v)
            if m: q['pozn']=(q['pozn']+'\n'+m[1]).strip()
            return v[:m.start()] if m else v
        if s and not o and not an and 'Rozhodněte' not in bold:
            for i,(k,v) in enumerate(s):
                if '<b>' in v:
                    z,p=zadani(v); s[i]=(k,z)
                    if p: q['pozn']=(q['pozn']+'\n'+p.replace('\n',' ')).strip()
        elif o: k=list(o)[-1]; o[k]=oddel(o[k])
        if s and o: s[-1]=(s[-1][0],oddel(s[-1][1]))
        seq=re.search('Seřaďte',bold.replace(' ',''))
        if s and an or (s and not o and 'Rozhodněte' in bold): q['forma']='an'
        elif seq: q['forma']='serad'
        elif s and o: q['forma']='prirad'
        elif o: q['forma']='vyber'
        else: q['forma']='otevrena'
        if o: q['moznosti']=o
        n=str(u['c'])
        if q['forma']=='serad':
            q['odp']=[key.get(f'{n}.{i}') for i in range(1,len(o)+1)]
        elif s:
            q['pod']=[{'id':k,'text':re.sub(r'[_\s]{3,}','',v),'odp':key.get(k) if q['forma']!='otevrena' else []} for k,v in s]
        elif q['forma']=='vyber': q['odp']=key.get(n)
        else: q['odp']=[]
        q['vysv']=''
        J['ulohy'].append(q)
    return J
def parse(t):
    J=prevod(t,open(f'src/rich/{t}_test.txt',encoding='utf-8').read(),[open(f,encoding='utf-8').read() for f in glob.glob(f'src/rich/{t}_klic*.txt')])
    json.dump(J,open(f'draft/{t}.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    miss=[q['c'] for q in J['ulohy'] if q['forma'] in('vyber',) and not q['odp'] or q['forma'] in('an','prirad') and any(not p['odp'] for p in q['pod']) or q['forma']=='serad' and None in q['odp']]
    from collections import Counter
    print(t,len(J['ulohy']),'b',sum(q['body'] for q in J['ulohy']),dict(Counter(q['forma'] for q in J['ulohy'])),'texty',len(J['texty']),'bez klice',miss)
if __name__=='__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.makedirs('draft',exist_ok=True)
    for f in sorted(glob.glob('src/rich/*_test.txt')): parse(os.path.basename(f)[:5])
