"""python3 tools/draft.py  -> z src/rich/ udělá hrubý převod draft/<test>.json: texty, zadání, možnosti a odpovědi z klíče"""
import sys
for stream in (sys.stdout,sys.stderr):
    if stream: stream.reconfigure(encoding='utf-8')
import re,json,glob,os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.makedirs('draft',exist_ok=True)
strip=lambda s:re.sub(r'</?[biu]>','',s)
def tidy(s):
    s=s.replace('\t',' ')
    for _ in range(3):
        s=re.sub(r'</([biu])>(\s*)<\1>',r'\2',s); s=re.sub(r'<([biu])>(\s*)</\1>',r'\2',s)
    s=re.sub(r'(\s+)(</[biu]>)',r'\2\1',s); s=re.sub(r'(<[biu]>)(\s+)',r'\2\1',s)
    return s
def join(lines,keep=None):
    """lines raw with indent -> text; prose joined, verse kept"""
    L=[l for l in lines if strip(l).strip()]
    if not L: return ''
    ln=[len(strip(l).strip()) for l in L]; ind=[len(l)-len(l.lstrip()) for l in L]
    verse=keep if keep is not None else sorted(ln)[len(ln)//2]<58 and len(L)>3
    base=sorted(ind)[len(ind)//2]; out=''
    for i,l in enumerate(L):
        s=l.strip()
        if i==0: out=s
        elif verse or ind[i]>=base+2 or ln[i-1]<60: out+='\n'+s
        else: out+=' '+s
    out=tidy(out); return re.sub(r'[ ]{2,}',' ',out).strip()
def parse(t):
    raw=open(f'src/rich/{t}_test.txt',encoding='utf-8').read().replace('Ɣ','•'); raw=re.sub('[\u00a0\u2000-\u200a\u202f]',' ',re.sub('[\x00-\x08\u200b\u00ad]','',raw)); raw=raw[raw.index('STRANA 2 ='):]
    lines=[l for l in raw.split('\n')[1:] if strip(l).strip() and 'STRANA' not in l and 'ZKONTROLUJTE' not in l and 'zjišťování výsledků' not in l and not strip(l).strip().startswith('©')]
    texty=[];ul=[];mode=None;pts=None;cur=None
    for l in lines:
        p=strip(l).strip()
        m=re.match(r'^(max\.)?(\d)bod(y|ů)?$',re.sub(r'\s','',p))
        if m: pts=int(m[2]); mode=None; continue
        m=re.match(r'^VÝCHOZÍ +TEXT(Y)? +K +ÚLO[^\d]*(\d+)(?:\s*[–−-]\s*(\d+))?',p,re.I)
        if m:
            a=int(m[2]);b=int(m[3] or a); tx={'id':f't{a}','od':a,'do':b,'l':[]}; texty.append(tx); mode='t'; multi=bool(m[1]); continue
        if mode=='t':
            m=re.match(r'^TEXT (\d)$',p)
            if m:
                if tx['l']or 'n' in tx: tx={'id':f"t{a}-{m[1]}",'od':a,'do':b,'l':[]}; texty.append(tx)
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
    for kf in glob.glob(f'src/rich/{t}_klic*.txt'):
        for l in re.sub('[\u00a0\u2000-\u200a\u202f]',' ',strip(open(kf,encoding='utf-8').read())).replace('\t',' ').split('\n'):
            m=re.match(r'^\s*(\d{1,2}(?:\.\d)?)\s+([A-F]|ANO|NE)(\s|$)',l)
            if m: key.setdefault(m[1],m[2][0] if m[2] in('ANO','NE') else m[2])
    J={'test':t,'texty':[],'ulohy':[]}
    clean=lambda s:re.sub(r'\s*[\ue000-\uf8ff]+','',s).strip()
    for x in texty:
        d={'id':x['id'],'html':join(x['l'])}
        if 'n' in x: d['nadpis']=x['n']
        J['texty'].append(d)
    for u in ul:
        st=' '.join(s.strip() for s in u['stem']); st=re.sub(r'\s+',' ',tidy(st)).strip()
        bold=' '.join(re.findall(r'<b>(.*?)</b>',st)); rest=re.sub(r'<b>.*?</b>','',st)
        an=bool(re.search(r'\bA\s*N\s*$',strip(st))) 
        rest=re.sub(r'\bA\s*N\s*$','',strip(rest)).strip() if an else rest.strip()
        bold=re.sub(r'\s+(<[iu]>)?A\s*N\s*$','',bold)
        q={'c':u['c'],'typ':'','body':u['body'],'texty':[x['id'] for x in texty if x['od']<=u['c']<=x['do']],'forma':'','zadani':clean(re.sub(r'\s+',' ',bold)),'pozn':clean(re.sub(r'\s+',' ',rest))}
        o={k:clean(join(v,False).replace('\n',' ')) for k,v in u['opt']}; s=[(k,clean(join(v))) for k,v in u['sub']]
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
    json.dump(J,open(f'draft/{t}.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    miss=[q['c'] for q in J['ulohy'] if q['forma'] in('vyber',) and not q['odp'] or q['forma'] in('an','prirad') and any(not p['odp'] for p in q['pod']) or q['forma']=='serad' and None in q['odp']]
    from collections import Counter
    print(t,len(ul),'b',sum(u['body'] for u in ul),dict(Counter(q['forma'] for q in J['ulohy'])),'texty',len(texty),'bez klice',miss)
for f in sorted(glob.glob('src/rich/*_test.txt')): parse(os.path.basename(f)[:5])
