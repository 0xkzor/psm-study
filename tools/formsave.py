"""formulas typed by eye:  python tools/formsave.py < lines   "PDFPAGE side(0 left,1 right,2 whole) y0 y1 | title | formula ( // = new line )"
-> an area (kind table, number f1, f2 ...) in tools/regions.json, the typed text in tables_src/, and the words found inside (to see that no ordinary text was swallowed)"""
import sys,json,os,re,subprocess
from PIL import Image
R=json.load(open('tools/regions.json',encoding='utf8'));pages=[]
for l in sys.stdin.buffer.read().decode('utf8').splitlines():
    if not l.strip():continue
    h,t,f=[q.strip() for q in l.split('|',2)];n,s,y0,y1=[int(v) for v in h.split()[:4]];k=h.split()[4] if len(h.split())>4 else None
    p=n-12 if n<=635 else (n-11 if n<=691 else (n-12 if n<=1012 else n-13))
    W=Image.open(f'raw/str/{n:04d}.jpg').width
    q=[x for L in json.load(open(f'raw/final/{n:04d}.json',encoding='utf8'))['lines'] for x in L if isinstance(x,list) and x[0] and y0<=x[2]+x[4]/2<=y1 and (s==2 or (x[1]+x[3]/2>W*.485)==bool(s))]
    if not q:print('NO WORDS',l);continue
    b=[max(0,int(min(x[1] for x in q))-14),y0,min(W,int(max(x[1]+x[3] for x in q))+16),y1]
    r=R.setdefault(str(n),{"drop":[],"add":[]})
    if not k:k='f'+str(1+sum(1 for x in r['add'] if re.fullmatch(r'f\d+',str(x['num']))))
    r['add']=[x for x in r['add'] if x['num']!=k]+[{"kind":"table","num":k,"box":b,"title":t}]
    open(f'tables_src/p{p:04d}_t{k}.md','w',encoding='utf8',newline='\n').write(f'# Formula (p. {p}): {t}\n'+'\n\n'.join(v.strip() for v in f.split('//'))+'\n')
    print(n,k,b,'|',' '.join(x[0] for x in q)[:230]);pages.append(n)
json.dump(R,open('tools/regions.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
for n in sorted(set(pages)):subprocess.run([sys.executable,'tools/tlist.py',str(n),str(n)],stdout=subprocess.DEVNULL)
