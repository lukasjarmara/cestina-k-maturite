"""python3 tools/merge.py 2026j  -> sloučí draft+patch do data/, vypíše CHYBY a VAROVÁNÍ"""
import sys
for stream in (sys.stdout,sys.stderr):
    if stream: stream.reconfigure(encoding='utf-8')
import json,re,glob,os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PATCH=os.environ.get('PATCH_DIR','patch'); DATA=os.environ.get('DATA_DIR','data')
strip=lambda s:re.sub(r'</?[biu]>','',s)
sq=lambda s:re.sub(r'[\s\ue000-\uf8ff\x00-\x08\u200b\u00ad]+','',strip(s)).replace('Ɣ','•').lower()
TYPY=[l.split('|')[0].strip() for l in open('tools/typy.txt',encoding='utf-8') if '|' in l] if os.path.exists('tools/typy.txt') else []
os.makedirs(DATA,exist_ok=True)
def run(t):
    E=[];W=[]
    d=json.load(open(f'draft/{t}.json',encoding='utf-8')); orig=json.load(open(f'draft/{t}.json',encoding='utf-8'))
    try: p=json.load(open(f'{PATCH}/{t}.json',encoding='utf-8'))
    except Exception as e: print(t,'CHYBA: patch nelze načíst:',e); return 1
    tx={x['id']:x for x in d['texty']}
    for k,v in p.get('texty',{}).items():
        if k not in tx: tx[k]={'id':k,'html':''}; d['texty'].append(tx[k])
        for a,b in v.get('nahrad',[]):
            if tx[k]['html'].count(a)!=1: E.append(f'text {k}: "{a[:40]}" se nenachází právě jednou')
            tx[k]['html']=tx[k]['html'].replace(a,b)
        tx[k].update({a:b for a,b in v.items() if a!='nahrad'})
    P=p.get('ulohy',{})
    for q in d['ulohy']:
        c=str(q['c']); u=P.get(c)
        if u is None: E.append(f'{c}: chybí v patchi'); continue
        for k,v in u.items():
            if k=='pod':
                have={x['id']:x for x in q.setdefault('pod',[])}
                for i,x in v.items():
                    if i not in have: have[i]={'id':i,'text':''}; q['pod'].append(have[i])
                    have[i].update(x)
            elif k=='moznosti': q.setdefault('moznosti',{}).update(v)
            else: q[k]=v
        f=q['forma']; o=q.get('moznosti',{})
        if q.get('typ') not in TYPY: E.append(f'{c}: neznámý typ {q.get("typ")!r}')
        if f not in('vyber','an','prirad','serad','otevrena'): E.append(f'{c}: forma {f}')
        if f=='vyber' and q.get('odp') not in o: E.append(f'{c}: odp není v možnostech')
        if f in('vyber','prirad','serad'):
            ks=list(o)
            if ks!=list('ABCDEF')[:len(ks)] or len(ks)<3: E.append(f'{c}: možnosti {ks}')
        if f=='serad' and sorted(x or '' for x in q['odp'])!=sorted(o): E.append(f'{c}: odp serad {q["odp"]}')
        if f in('an','prirad'):
            if len(q.get('pod',[]))<2: E.append(f'{c}: málo podúloh')
            for x in q.get('pod',[]):
                if x.get('odp') not in (list('AN') if f=='an' else list(o)): E.append(f'{x["id"]}: odp {x.get("odp")!r}')
                if len(x.get('vysv',''))<15: E.append(f'{x["id"]}: chybí vysv')
        elif len(q.get('vysv',''))<40: E.append(f'{c}: chybí/krátké vysv')
        if f=='otevrena':
            ok=lambda o:bool(o) and isinstance(o,list) and all(isinstance(a,list) and a and all(isinstance(z,str) and z for z in a) for a in o)
            if q.get('pod'):
                for x in q['pod']:
                    if not ok(x.get('odp')): E.append(f'{x["id"]}: odp musí být [["varianta","varianta"],["další slovo"]]')
            elif not ok(q.get('odp')): E.append(f'{c}: odp musí být [["varianta","varianta"],["další slovo"]]')
            if 'presne' not in q: E.append(f'{c}: chybí presne true/false')
        if q.get('typ')=='pravopis-oprav-text':
            w=re.findall(r"[^\W\d_]+(?:-[^\W\d_]+)*",'\n'.join(re.sub(r'<[^>]+>','',tx[i]['html']) for i in q['texty'] if i in tx)); z=q.get('spatne')
            if not z: W.append(f'{c}: chybí "spatne" (chybná slova z textu), program by je jen odhadoval')
            elif len(z)!=len(q.get('odp') or []): E.append(f'{c}: "spatne" má mít stejně slov jako odp')
            else: E+=[f'{c}: spatne „{b}“ není v textu právě jednou' for b in z if w.count(b)!=1]
        for i in q['texty']:
            if i not in tx: E.append(f'{c}: text {i} neexistuje')
        if re.search('výchozí|TEXTU',strip(q['zadani'])) and not q['texty']: W.append(f'{c}: zadání mluví o výchozím textu, ale žádný není přiřazen')
    src=sq(re.sub(r'===== STRANA \d+ =====','',open(f'src/rich/{t}_test.txt',encoding='utf-8').read()))
    def chk(w,s):
        for part in s.split('\n'):
            a=sq(part)
            if a and a not in src:
                lo=0
                while lo<len(a) and a[:lo+1] in src: lo+=1
                W.append(f'{w}: neodpovídá zdroji od „{a[max(0,lo-25):lo]}|{a[lo:lo+15]}“')
    for x in d['texty']:
        if not x['html']: E.append(f'text {x["id"]} prázdný')
        chk('text '+x['id'],x['html'])
    for q in d['ulohy']:
        chk(f'{q["c"]} zadani',q['zadani'])
        for k,v in q.get('moznosti',{}).items(): chk(f'{q["c"]}{k}',v)
        for x in q.get('pod',[]): chk(x['id'],x['text'])
        for k,v in list(q.get('moznosti',{}).items())+[(x['id'],x['text']) for x in q.get('pod',[])]+[('zadani',q['zadani']),('vysv',q.get('vysv',''))]:
            if re.search(r'[\ue000-\uf8ff]',v): E.append(f'{q["c"]} {k}: rozbitý znak')
            if len(re.findall(r'<[biu]>',v))!=len(re.findall(r'</[biu]>',v)): E.append(f'{q["c"]} {k}: nepárové tagy')
            if re.search(r'<(?!/?[biu]>)',v): E.append(f'{q["c"]} {k}: nepovolený tag')
    for a,b in zip(orig['ulohy'],d['ulohy']):
        if a['forma']!=b['forma']: W.append(f'{b["c"]}: změna formy {a["forma"]}->{b["forma"]}'); continue
        if a['forma'] in('vyber','serad') and a['odp'] and None not in list(a['odp']) and a['odp']!=b['odp']: W.append(f'{b["c"]}: odpověď {b["odp"]} se liší od klíče {a["odp"]}')
        if a['forma'] in('an','prirad'):
            for x,y in zip(a['pod'],b['pod']):
                if x['odp'] and x['odp']!=y['odp']: W.append(f'{y["id"]}: odpověď {y["odp"]} se liší od klíče {x["odp"]}')
        if b['forma']=='otevrena':
            kl=re.sub('[()]','',sq(''.join(open(f,encoding='utf-8').read() for f in glob.glob(f'src/rich/{t}_klic*.txt'))))
            for w,o in [(str(b['c']),b.get('odp') or [])]+[(x['id'],x.get('odp') or []) for x in b.get('pod',[])]:
                for g in o:
                    if isinstance(g,list) and not any(re.sub('[()]','',sq(z)) in kl for z in g if isinstance(z,str)): W.append(f'{w}: {g} není v klíči')
    if sum(q['body'] for q in d['ulohy'])!=50 or len(d['ulohy'])!=32: E.append('počet úloh/bodů')
    json.dump(d,open(f'{DATA}/{t}.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print(f'{t}: CHYB {len(E)}, VAROVÁNÍ {len(W)}')
    for e in E: print('  CHYBA',e)
    for w in W: print('  varování',w)
    return len(E)
if __name__=='__main__':
    a=sys.argv[1:] or sorted(os.path.basename(f)[:5] for f in glob.glob(PATCH+'/*.json'))
    sys.exit(1 if sum([run(t) for t in a]) else 0)
