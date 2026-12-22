"""python tools/text.py  (potřebuje pymupdf) -> src/pdf/*.pdf převede na text se značkami <b> <i> <u> do src/rich/ a na obrázky stran do src/img/"""
import sys
for stream in (sys.stdout,sys.stderr):
    if stream: stream.reconfigure(encoding='utf-8')
import os,re,glob
import pymupdf as fitz
def bez_mezer(ch):
    """mezera, přes kterou je vysázené další písmeno, ve slově ve skutečnosti není („fi lm“)"""
    out=[]
    for i,c in enumerate(ch):
        if c[0]==' ' and 0<i<len(ch)-1 and ch[i+1][0]!=' ' and (ch[i+1][1]<c[1]+.3*(c[2]-c[1]) or c[1]<ch[i-1][2]-1.5 and ch[i+1][1]<ch[i-1][2]+.5): continue
        out.append(c)
    return out
def rozdel(ln):
    """řádek (znaky zleva) na úseky oddělené větší mezerou"""
    s=[];px=None
    for c in (c for r in ln for c in r[2]):
        if px is None or c[1]-px>12: s.append([])
        s[-1].append(c); px=c[2]
    return s
CAST=re.compile(r'\(?(\d)\)|\d\.|([B-F])\)')
KONEC=re.compile(r'TEXT \d|VÝCHOZÍ|max\.|\d bod|\((?!\d\))\D')
def sloupce(rows):
    """sloupce (báseň, číslované věty, možnosti) přeskládá pod sebe, tabulky nechá"""
    out=[];i=0
    txt=lambda s:''.join(c[0] for c in s).strip()
    def verse(x):                                      # aspoň čtyři řádky po sobě mají druhý sloupec na stejném místě a tvoří ho víc slov
        n=[]
        for r in rows[i:]:
            w=rozdel(r)
            if len(w)<2 or abs(w[1][0][1]-x)>3 or re.match(r'[A-F]\)|\d+\.\d',txt(w[0])): break
            n+=[txt(w[0]),txt(w[1])]
        return len(n)>7 and sum(len(a.split()) for a in n)/len(n)>=2.5 and max(map(len,n))<60
    while i<len(rows):
        u=rozdel(rows[i]); x=u[1][0][1] if len(u)>1 and (CAST.match(txt(u[1])) or verse(u[1][0][1])) else None
        if x is None: out.append(rows[i]); i+=1; continue
        L=[];P=[];j=i;n=0
        while j<len(rows):
            w=rozdel(rows[j]); y=rows[j][0][0]
            if j>i and (y-rows[j-1][0][0]>45 or KONEC.match(txt([c for s in w for c in s]))): break
            l=[c for s in w if s[0][1]<x-8 for c in s]; p=[c for s in w if s[0][1]>=x-8 for c in s]
            if l and l[-1][2]>x-2: break               # řádek přes celou šířku
            if l: L.append([(y,l[0][1],l)])
            if p: P.append([(y,p[0][1],p)]); n+=1
            j+=1
        if n<2 and not CAST.match(txt(rozdel(rows[i])[0])): out.append(rows[i]); i+=1; continue
        # části podle čísel, jinak nejdřív celý levý sloupec
        casti=[]
        for r in L+sloupce(P):
            m=re.match(r'\((\d)\)',txt(r[0][2]))
            if m or not casti: casti.append((int(m[1]) if m else 0,[]))
            casti[-1][1].append(r)
        if casti[0][0]: casti.sort(key=lambda c:c[0])
        out+=[r for _,c in casti for r in c]; i=j
    return out
def page_text(p):
    lines=[]
    for d in p.get_drawings():
        for it in d['items']:
            if it[0]=='l' and abs(it[1].y-it[2].y)<1: a,b=sorted((it[1].x,it[2].x)); lines.append((a,b,it[1].y))
            elif it[0]=='re' and it[1].height<2 and it[1].width>3: lines.append((it[1].x0,it[1].x1,(it[1].y0+it[1].y1)/2))
    rows=[]
    for b in p.get_text('rawdict')['blocks']:
        for l in b.get('lines',[]):
            if abs(l['dir'][0])<.9: continue
            chars=[]
            for s in l['spans']:
                f=s['font'].lower(); bold='bold' in f or 'black' in f or s['flags']&16; it='ital' in f or 'obli' in f or s['flags']&2
                for c in s['chars']:
                    x0,y0,x1,y1=c['bbox']; m=(x0+x1)/2; base=c['origin'][1]
                    u=any(a-1<=m<=z+1 and base-0.5<=y<=base+4.5 for a,z,y in lines)
                    chars.append((c['c'],x0,x1,base,bool(bold),bool(it),u))
            chars=bez_mezer(chars)
            if chars: rows.append((chars[0][3],chars[0][1],chars))
    rows.sort(key=lambda r:(r[0],r[1])); out=[];cur=[];y=None
    for r in rows:
        if y is not None and abs(r[0]-y)>3.5: out.append(cur);cur=[]
        if not cur: y=r[0]
        cur.append(r)
    if cur: out.append(cur)
    for ln in out: ln.sort(key=lambda r:r[1])
    out=sloupce(out)
    kroky=sorted(b[0][0]-a[0][0] for a,b in zip(out,out[1:]) if 8<b[0][0]-a[0][0]<20); krok=kroky[len(kroky)//2] if kroky else 14
    res=[];y=None
    for ln in out:
        if y is not None and (ln[0][0]-y>1.3*krok or ln[0][0]<y): res.append('')      # mezera mezi odstavci nebo slokami
        y=ln[0][0]; s='';px=None;st=(0,0,0)
        for _,x,ch in ln:
            for c,x0,x1,_,b,i,u in ch:
                if px is not None and x0-px>12:
                    for t,o in zip('uib',(st[2],st[1],st[0])):
                        if o: s+=f'</{t}>'
                    st=(0,0,0); s+=' '*max(1,int((x0-px)/6))
                elif px is None: s+=' '*int(x0/8)
                ns=(b,i,u) if c.strip() else (st if c==' ' else st)
                if tuple(ns)!=tuple(st):
                    for t,o in zip('uib',(st[2],st[1],st[0])):
                        if o: s+=f'</{t}>'
                    for t,o in zip('biu',ns):
                        if o: s+=f'<{t}>'
                    st=ns
                s+=c; px=x1
        for t,o in zip('uib',(st[2],st[1],st[0])):
            if o: s+=f'</{t}>'
        res.append(s)
    return '\n'.join(res)
def oprav(t):
    """některá PDF mají špatně zakódovaná písma: přehozená česká písmena, nebo znaky posunuté o 29"""
    if re.search('[ƎĢƽ]',t):
        for a,b in zip('ěĢƎēƽŸїͲƛ','ďěřčůň→-ť'): t=t.replace(a,b)
    if '&HONHP' in t and 'max' not in t:      # jinde je takhle rozbitá jen hlavička
        mp=dict(zip('ĜêåãþČpit~èÒvĤĢQ','řýžščěéáíúůÚóůďn'))
        t=''.join(x if x[:1] in('<','\n','=') else ''.join(c if c==' ' else chr(ord(c)+29) if ord(c)<=93 else mp.get(c,c) for c in x) for x in re.split(r'(</?[biu]>|\n|=====.*?=====)',t))
    return t
def go(f):
    n=os.path.basename(f)[:-4]; d=fitz.open(f)
    t='\n'.join(f'\n===== STRANA {i+1} =====\n'+page_text(p) for i,p in enumerate(d))
    t=oprav(t); open(f'src/rich/{n}.txt','w',encoding='utf-8').write(t)
    if n.endswith('_test'): os.makedirs('src/img/'+n[:5],exist_ok=True)
    if not n.endswith('_kom'):                  # komentáře stačí jako text
        for i,p in enumerate(d): p.get_pixmap(dpi=90).save(f'src/img/{n[:5]}/s-{i+1:02}.png' if n.endswith('_test') else f'src/img/{n}-{i+1}.png')
    return n,len(t),'znaků'
if __name__=='__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    os.makedirs('src/rich',exist_ok=True); os.makedirs('src/img',exist_ok=True)
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor() as e:
        for r in e.map(go,sorted(glob.glob('src/pdf/*.pdf'))): print(*r)
