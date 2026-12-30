"""sentences that begin or stop in the middle (built book): list per printed page -> raw/t/brokenpages.txt, worst first.  python tools/broken.py"""
import glob,re,os,collections
hand={int(re.search(r'p(\d{4})',f)[1]) for f in glob.glob('tools/hand/p*.md')}
B=[]  # (page, kind, text)
for f in sorted(glob.glob('book/*/*.md')):
    if os.path.basename(os.path.dirname(f))[:2] in('00','26','27'):continue
    t=re.sub(r'<!--.*?-->','',open(f,encoding='utf8').read(),flags=re.S);pg=None;ref=False;B.append((0,'cut',''))
    for q in re.split(r'\n\s*\n',t):
        q=q.strip()
        if not q:continue
        m=re.fullmatch(r'\[p\. (\d+)\]',q)
        if m:pg=int(m[1]);B.append((pg,'pg',''));continue
        # page mark inside a running paragraph
        k='h' if q[0]=='#' else 'x' if q[:1] in '|!<*' or q.startswith('**') or re.match(r'(Source|What the figure|Labels in|Note)',q) else 'li' if re.match(r'(- |\d{1,3}[A-Z]?[.)] )',q) else 'p'
        if k=='h':ref=bool(re.search(r'References',q,re.I))
        if ref and k!='h':k='ref'
        B.append((pg,k,q))
        for m in re.finditer(r'\[p\. (\d+)\]',q):pg=int(m[1])
out=collections.defaultdict(list);last=None
def en(t):return re.sub(r'(\s*\(\d[\d, A-Za-z–-]*\)|[*_"”\'’])+$','',t.rstrip()).rstrip()
prev=('h',0,'')
for pg,k,q in B:
    if k in('pg',):continue
    if k in('x','ref','cut'):
        if k=='cut':prev=('h',0,'')
        continue
    if k=='p':
        s=re.sub(r'\[p\. \d+\]','',q).strip()
        first=re.sub(r'^[*"“\'‘(]+','',s)[:1]
        if first.islower() and not re.match(r'\(?[ivxl]{1,5}[^a-zA-Z ]?\)|[a-z][: ] ?[A-Z]|\(?[a-z][.)]|or$|[ivx]+[.)]|e\.g\.|and$|pH|mm|mg|km|via|per ',s) :
            if prev[0]=='h' or re.search(r'[.?!]$',en(prev[2])) :out[pg].append('START '+s[:60])
        e=en(s)
        prev=(k,pg,s)
        last=(pg,e)
    elif k=='li':
        prev=(k,pg,q)
    elif k=='h':
        if prev[0]=='p' and prev[2] and not re.search(r'[.?!:;–)\]%0-9]$',en(prev[2])) and len(prev[2])>60:out[prev[1]].append('STOP '+prev[2][-60:])
        prev=(k,pg,q)
L=sorted(((len(v),p,v) for p,v in out.items() if p and p not in hand),key=lambda x:(-x[0],x[1]))
with open('raw/t/brokenpages.txt','w',encoding='utf8') as f:
    for n,p,v in L:f.write(f'{p} n {n} : '+' || '.join(x.replace('\n',' ') for x in v)+'\n')
print('pages',len(L),'places',sum(x[0] for x in L),'| in hand pages',sum(len(v) for p,v in out.items() if p in hand))
