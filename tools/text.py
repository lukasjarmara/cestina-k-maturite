"""python tools/text.py  (potřebuje pymupdf) -> src/pdf/*.pdf převede na text se značkami <b> <i> <u> do src/rich/ a na obrázky stran do src/img/"""
import sys
for stream in (sys.stdout,sys.stderr):
    if stream: stream.reconfigure(encoding='utf-8')
import os,re,glob
import pymupdf as fitz
from concurrent.futures import ProcessPoolExecutor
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
            if chars: rows.append((chars[0][3],chars[0][1],chars))
    rows.sort(key=lambda r:(r[0],r[1])); out=[];cur=[];y=None
    for r in rows:
        if y is not None and abs(r[0]-y)>3.5: out.append(cur);cur=[]
        if not cur: y=r[0]
        cur.append(r)
    if cur: out.append(cur)
    res=[]
    for ln in out:
        ln.sort(key=lambda r:r[1]); s='';px=None;st=(0,0,0)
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
    with ProcessPoolExecutor() as e:
        for r in e.map(go,sorted(glob.glob('src/pdf/*.pdf'))): print(*r)
