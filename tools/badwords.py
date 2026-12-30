"""How damaged is the text of each printed page in the built book?  python tools/badwords.py [min]  -> raw/t/badpages.txt (worst first): page, number of words no list knows, examples.
Tables, figures, reference lists and pages typed by hand are left out."""
import re,json,sys,glob,collections,os
sys.path.insert(0,'raw/lib');sys.path.insert(0,'tools');from wordfreq import zipf_frequency as z
from pagemap import pdf
VOC=json.load(open('raw/vocab.json',encoding='utf8'));OT=collections.Counter()
for c in glob.glob('raw/words_*.json'):OT.update(json.load(open(c)))
OK=set(w.strip().lower() for w in open('tools/word_ok.txt',encoding='utf8')) if os.path.exists('tools/word_ok.txt') else set()
B=collections.defaultdict(list);BK=collections.Counter();N=collections.Counter()
T=[]
for f in sorted(glob.glob('book/[012]*/ch*.md')):
    t=open(f,encoding='utf8').read();pg=None;ref=False
    for l in t.split('\n'):
        if l.startswith('#'):ref=bool(re.match(r'#+ *References',l))
        for q in re.split(r'(\[p\. \d+\])',l):
            m=re.match(r'\[p\. (\d+)\]',q)
            if m:pg=int(m[1]);continue
            if ref or q.startswith(('|','!','<!--','**')) or 'Labels in the figure' in q:continue
            for w in re.findall(r"[^\s–—/()\[\],;:\"“”]+",q):T.append((pg,w))
for _,w in T:BK[re.sub(r'\W','',w).lower()]+=1
for pg,w in T:
    N[pg]+=1;s=w.strip(".'’!?*-•‘");l=s.lower();a=re.sub(r"['’]s?$",'',l)
    if not a:
        if w not in('.','-','*','•',"'",'?','!'):B[pg].append(w)
        continue
    if re.fullmatch(r'[\d.,%+=<>×x°$₹~²³¼½¾±µ·*#&-]+[a-z]{0,2}',a) or re.fullmatch(r'\d+(st|nd|rd|th|mg|ml|kg|cm|mm|km|g|l)',a):continue
    if re.search(r'[A-Za-z]\d|\d[A-Za-z]|[^\w\s\'’.&+%°µßαβγ₀-₉⁰¹²³½¼¾-]',s) and not s.isupper() and BK[re.sub(r'\W','',w).lower()]<3:B[pg].append(w);continue
    P=[p for p in re.split(r"[-.&+']",a) if p]
    bad=[p for p in P if len(p)>1 and not p.isdigit() and p not in OK and not(z(p,'en')>=2.2 or OT[p]>=3 or VOC.get(p,(0,0))[0]>=4 and BK[p]>=4)]
    if bad and not(s.isupper() and len(s)<=5) and BK[re.sub(r'\W','',w).lower()]<2:B[pg].append(w)
    elif len(a)==1 and a not in 'aibcdefghx' and not a.isdigit() and s.islower():B[pg].append(w)
hand={int(f[-7:-3]) for f in glob.glob('tools/hand/p*.md')}
mn=int(sys.argv[1]) if len(sys.argv)>1 else 6
R=sorted(((len(v),p) for p,v in B.items() if p and p not in hand),reverse=True)
with open('raw/t/badpages.txt','w',encoding='utf8') as o:
    for n,p in R:
        if n>=mn:print(p,'pdf',pdf(p),'bad',n,'of',N[p],':',' '.join(B[p][:14]),file=o)
print('pages:',len(R),'| >=30:',sum(n>=30 for n,_ in R),'| >=20:',sum(n>=20 for n,_ in R),'| >=12:',sum(n>=12 for n,_ in R),'| >=8:',sum(n>=8 for n,_ in R),'| >=5:',sum(n>=5 for n,_ in R),'| words in all',sum(n for n,_ in R))
