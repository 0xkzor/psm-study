"""Words of the built book that no word list knows -> list for the eye.  python tools/unknown.py [chapter folders...] > raw/t/unk.txt
word | count | p. N: words around it .  Right repairs go into tools/word_fixes.json {"wrong": "right"} (whole words, may contain spaces)."""
import re,json,sys,glob,collections,os
sys.path.insert(0,'raw/lib');from wordfreq import zipf_frequency as z
OK=set(w.strip().lower() for w in open('tools/word_ok.txt',encoding='utf8')) if os.path.exists('tools/word_ok.txt') else set()
OT=collections.Counter()
for d in ('../ent-study/book','../ophthalmology-study/book','../harrison-study'):       # words of the other books (only read)
    c='raw/words_'+re.sub(r'\W','_',d)+'.json'
    if not os.path.exists(c):
        k=collections.Counter()
        for f in glob.glob(d+'/**/*.md',recursive=True):k.update(re.findall(r"[a-z]{3,}",open(f,encoding='utf8',errors='ignore').read().lower()))
        json.dump({a:b for a,b in k.items() if b>1},open(c,'w'))
    OT.update(json.load(open(c)))
def parts(t):
    pg='?'
    for m in re.finditer(r'\[p\. (\d+)\]|[^\W\d_]+(?:[\'’][a-z]+)?',t):
        if m[1]:pg=m[1]
        else:yield pg,m[0],m.start()
C=collections.defaultdict(list)
for f in sorted(glob.glob('book/[012]*/ch*.md')):
    if len(sys.argv)>1 and not any(a in f for a in sys.argv[1:]):continue
    t=open(f,encoding='utf8').read();t=re.sub(r'!\[.*?\]\(.*?\)|<!--.*?-->',lambda m:' '*len(m[0]),t,flags=re.S)
    for pg,w,i in parts(t):
        l=re.sub(r"['’].*",'',w).lower()
        if len(l)<2 or l in OK:continue
        C[l].append((pg,w,t[max(0,i-45):i+len(w)+30].replace('\n',' ')))
for l,o in sorted(C.items(),key=lambda q:(int(q[1][0][0]) if q[1][0][0].isdigit() else 0,q[0])):
    k=z(l,'en')
    if k>=2.3 or OT[l]>=3 or (len(o)>=4 and k>0) or len(o)>=8:continue
    if len(l)<=4 and all(x[1].isupper() for x in o):continue
    print(f"{o[0][1]} | {len(o)} | p. {o[0][0]}: {o[0][2]}")
