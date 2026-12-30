"""how each hand-typed page joins its neighbours in the built book: end of the text before the page mark | start of the text after it.  python tools/joins.py [page ...]"""
import glob,re,os,sys
W=[int(x) for x in sys.argv[1:]] or sorted({q for f in glob.glob('tools/hand/p*.md') for q in (int(re.search(r'p(\d{4})',f)[1]),int(re.search(r'p(\d{4})',f)[1])+1) if q<1049})
W=set(W)
for f in sorted(glob.glob('book/*/*.md')):
    t=open(f,encoding='utf8').read();t=re.sub(r'!\[.*?\]\(.*?\)','',t)
    for m in re.finditer(r'\[p\. (\d+)\]',t):
        if int(m[1]) in W:print(m[1],os.path.basename(f)[:7],repr(t[max(0,m.start()-60):m.start()]),'|',repr(t[m.end():m.end()+60]))
